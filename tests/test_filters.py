from __future__ import annotations

import re
from typing import Any

import pytest

from aiomax2 import Bot, F
from aiomax2.filters import Command
from aiomax2.types import BotInfo, MessageCreatedUpdate, parse_update


@pytest.fixture
def message(message_update: dict[str, Any]) -> Any:
    update = parse_update(message_update)
    assert isinstance(update, MessageCreatedUpdate)
    return update.message


@pytest.mark.asyncio
async def test_command_extracts_args(message: Any) -> None:
    result = await Command("start")(message)

    assert isinstance(result, dict)
    assert result["command"].command == "start"
    assert result["command"].args == "123"


@pytest.mark.asyncio
async def test_command_without_args(message: Any) -> None:
    message.body.text = "/start"
    result = await Command("start")(message)

    assert isinstance(result, dict)
    assert result["command"].args is None


def test_magic_filter_paths_and_composition(message: Any) -> None:
    assert (F.text == "/start 123").resolve(message) is True
    assert (F.sender.user_id == 42).resolve(message) is True
    assert ((F.text.startswith("/start")) & (F.chat_id == 100)).resolve(message)
    assert not (F.sender.user_id == 1).resolve(message)


def test_magic_filter_capture(message: Any) -> None:
    result = F.text.regexp(r"(\d+)$").as_("digits").resolve(message)

    assert isinstance(result, dict)
    assert isinstance(result["digits"], re.Match)
    assert result["digits"].group(1) == "123"


# Cases mirror model/command_test.go of the official Go SDK.
@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("text", "mention", "params", "args"),
    [
        ("@bot/cmd:p1 aaa", "bot", ("p1",), "aaa"),
        ("@bot     /cmd:p1,p2 aaa", "bot", ("p1", "p2"), "aaa"),
        ("/cmd:p1,p2 aaa", None, ("p1", "p2"), "aaa"),
        ("/cmd aaa", None, (), "aaa"),
        ("@bot /cmd", "bot", (), None),
        ("/cmd:p1,p2", None, ("p1", "p2"), None),
    ],
)
async def test_command_params_and_mention(
    message: Any,
    text: str,
    mention: str | None,
    params: tuple[str, ...],
    args: str | None,
) -> None:
    message.body.text = text
    result = await Command("cmd")(message)

    assert isinstance(result, dict)
    command = result["command"]
    assert (command.command, command.mention) == ("cmd", mention)
    assert (command.params, command.args) == (params, args)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "text", ["invalid command", "@bot cmd", "/cmd:", "/other:p1", "hi @bot /cmd"]
)
async def test_command_rejects_other_text(message: Any, text: str) -> None:
    message.body.text = text
    assert await Command("cmd")(message) is False


@pytest.mark.asyncio
async def test_command_with_colon_in_registered_name(message: Any) -> None:
    message.body.text = "/a:b"
    result = await Command("a:b")(message)

    assert isinstance(result, dict)
    assert result["command"].command == "a:b"
    assert result["command"].params == ()


@pytest.mark.asyncio
async def test_command_ignores_mention_of_another_bot(message: Any) -> None:
    bot = Bot("token")
    message.body.text = "@My_Bot /start"
    assert await Command("start")(message, bot=bot)

    bot._me = BotInfo(user_id=1, first_name="B", is_bot=True, username="my_bot")
    assert await Command("start")(message, bot=bot)
    message.body.text = "@other_bot /start"
    assert await Command("start")(message, bot=bot) is False
