from __future__ import annotations

from typing import TYPE_CHECKING, Any

from aiomax2.enums import TextFormat

from .attachments import AttachmentRequest, InlineKeyboardAttachmentRequest
from .base import MAXObject
from .message import Message, NewMessageBody
from .user import User

if TYPE_CHECKING:
    from aiomax2.bot import Bot


class Callback(MAXObject):
    timestamp: int
    callback_id: str
    payload: str | None = None
    user: User

    @property
    def action(self) -> str | None:
        """Part of an ``action:param`` payload before the first colon."""

        return self.payload.partition(":")[0] or None if self.payload else None

    @property
    def param(self) -> str | None:
        """Part of an ``action:param`` payload after the first colon."""

        return self.payload.partition(":")[2] or None if self.payload else None

    async def answer(
        self,
        *,
        notification: str | None = None,
        message: NewMessageBody | None = None,
        text: str | None = None,
        attachments: list[AttachmentRequest | dict[str, Any]] | None = None,
        reply_markup: InlineKeyboardAttachmentRequest | None = None,
        format: TextFormat | str | None = None,
        disable_link_preview: bool | None = None,
    ) -> bool:
        callback_message = getattr(self, "message", None)
        chat_id = (
            callback_message.chat_id if isinstance(callback_message, Message) else None
        )
        return await self.require_bot().answer_callback(
            self.callback_id,
            notification=notification,
            message=message,
            text=text,
            attachments=attachments,
            reply_markup=reply_markup,
            format=format,
            disable_link_preview=disable_link_preview,
            chat_id=chat_id,
            user_id=None if chat_id is not None else self.user.user_id,
        )


class CallbackQuery(Callback):
    message: Message | None = None
    user_locale: str | None = None

    def bind(self, bot: Bot) -> CallbackQuery:
        super().bind(bot)
        if self.message is not None:
            self.message.bind(bot)
        return self
