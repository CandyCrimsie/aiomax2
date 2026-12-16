"""Regression tests for MAX API changes between October and December 2026."""

from __future__ import annotations

import logging
from typing import Any, cast

import pytest

from aiomax2 import Bot, Dispatcher, F
from aiomax2.client import AiohttpSession
from aiomax2.exceptions import ForbiddenError, ValidationError
from aiomax2.types import (
    AudioAttachment,
    CallbackQuery,
    MessageBody,
    UpdateList,
    VideoAttachment,
)

NOT_READY = {"success": False, "code": "attachment.not.ready", "message": "wait"}
FILE = [{"type": "file", "payload": {"token": "file-token"}}]


class FakeTransport:
    def __init__(self, *responses: Any) -> None:
        self.responses = list(responses)
        self.calls: list[tuple[str, str, dict[str, Any]]] = []

    async def request(self, method: str, path: str, **kwargs: Any) -> Any:
        self.calls.append((method, path, kwargs))
        return self.responses.pop(0)


def make_bot(*responses: Any, **kwargs: Any) -> tuple[Bot, FakeTransport]:
    transport = FakeTransport(*responses)
    bot = Bot(
        "token",
        transport=cast(AiohttpSession, transport),
        attachment_retry_base_delay=0,
        **kwargs,
    )
    return bot, transport


@pytest.mark.asyncio
@pytest.mark.parametrize("update_type", ["bot_added", "bot_removed"])
async def test_channel_bot_updates_without_user(update_type: str) -> None:
    batch = UpdateList.model_validate(
        {
            "updates": [
                {
                    "update_type": update_type,
                    "timestamp": 1,
                    "chat_id": -100,
                    "is_channel": True,
                }
            ],
            "marker": 5,
        }
    )
    seen: list[Any] = []
    dispatcher = Dispatcher()

    async def handler(event: Any) -> None:
        seen.append(event)

    dispatcher.observers[update_type].register(handler)
    await dispatcher.feed_update(Bot("token"), batch.updates[0])

    assert len(seen) == 1
    assert seen[0].user is None
    assert seen[0].chat_id == -100


@pytest.mark.asyncio
async def test_attachment_retry_handles_http_200_failure() -> None:
    bot, transport = make_bot(NOT_READY, {"success": True})

    assert await bot.edit_message("mid.1", attachments=list(FILE), chat_id=1)
    assert len(transport.calls) == 2


@pytest.mark.asyncio
async def test_attachment_retry_for_http_200_failure_is_bounded() -> None:
    bot, transport = make_bot(NOT_READY, NOT_READY, attachment_retries=1)

    assert not await bot.edit_message("mid.1", attachments=list(FILE), chat_id=1)
    assert len(transport.calls) == 2


@pytest.mark.asyncio
async def test_rejected_operation_logs_error_code(
    caplog: pytest.LogCaptureFixture,
) -> None:
    bot, _ = make_bot({"success": False, "code": "chat.denied", "message": "no"})

    with caplog.at_level(logging.WARNING, logger="aiomax2.bot"):
        assert await bot.leave_chat(100) is False
    assert "chat.denied" in caplog.text


@pytest.mark.asyncio
async def test_error_code_is_available_on_result_and_exception() -> None:
    bot, _ = make_bot({"success": False, "code": "some.error", "message": None})
    result = await bot.answer_callback_result("cb", notification="x", chat_id=1)

    assert result.code == "some.error"
    assert ForbiddenError(403, "no", payload={"code": "chat.denied"}).code == (
        "chat.denied"
    )
    assert ForbiddenError(403, "no", payload="text").code is None


@pytest.mark.asyncio
async def test_add_members_reports_individual_failures() -> None:
    # Payload of stabs/chats/add-members.json from the official Go SDK v3.
    bot, transport = make_bot(
        {
            "success": True,
            "failed_user_ids": [201201201, 229229229],
            "failed_user_details": [
                {"error_code": "add.participant.privacy", "user_ids": [201201201]},
                {"error_code": "add.participant.not.found", "user_ids": [229229229]},
            ],
        }
    )
    result = await bot.add_members(-100, [201201201, 229229229, 1])

    assert result.failed_user_ids == [201201201, 229229229]
    assert result.failed_user_details is not None
    assert result.failed_user_details[0].error_code == "add.participant.privacy"
    assert transport.calls[0][:2] == ("POST", "/chats/-100/members")


@pytest.mark.asyncio
@pytest.mark.parametrize("user_ids", [[], list(range(101))])
async def test_add_members_validates_batch_size(user_ids: list[int]) -> None:
    bot, transport = make_bot()
    with pytest.raises(ValidationError):
        await bot.add_members(-100, user_ids)
    assert transport.calls == []


def test_media_metadata_is_typed() -> None:
    body = MessageBody.model_validate(
        {
            "mid": "mid.1",
            "seq": 1,
            "attachments": [
                {
                    "type": "video",
                    "payload": {"token": "v"},
                    "duration": 42,
                    "video_type": "video_message",
                },
                {"type": "audio", "payload": {"token": "a"}, "duration": 187},
            ],
        }
    )
    assert body.attachments is not None
    video, audio = body.attachments
    assert isinstance(video, VideoAttachment) and video.video_type == "video_message"
    assert isinstance(audio, AudioAttachment) and audio.duration == 187


# Cases mirror model/callback_test.go of the official Go SDK.
@pytest.mark.parametrize(
    ("payload", "action", "param"),
    [
        ("command_line:333", "command_line", "333"),
        ("command_line", "command_line", None),
        ("command:param1,param2", "command", "param1,param2"),
        ("/command:1/2/3", "/command", "1/2/3"),
        ("some command", "some command", None),
        ("a:b:c", "a", "b:c"),
        ("", None, None),
        (None, None, None),
    ],
)
def test_callback_action_and_param(
    payload: str | None, action: str | None, param: str | None
) -> None:
    callback = CallbackQuery.model_validate(
        {
            "timestamp": 1,
            "callback_id": "cb",
            "payload": payload,
            "user": {"user_id": 1, "first_name": "A", "is_bot": False},
        }
    )
    assert (callback.action, callback.param) == (action, param)
    assert (F.action == action).resolve(callback)
    assert "action" not in callback.model_dump()
