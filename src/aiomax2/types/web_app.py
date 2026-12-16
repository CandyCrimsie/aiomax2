from __future__ import annotations

from .base import MAXObject


class WebAppUser(MAXObject):
    """User who opened a MAX mini app, as passed in ``initData``."""

    id: int
    first_name: str | None = None
    last_name: str | None = None
    username: str | None = None
    language_code: str | None = None
    photo_url: str | None = None


class WebAppChat(MAXObject):
    """Chat a MAX mini app was opened from.

    ``type`` stays a plain string: MAX sends it in upper case here
    (``"DIALOG"``), unlike ``Chat.type``.
    """

    id: int
    type: str | None = None


class WebAppInitData(MAXObject):
    """Verified launch parameters of a MAX mini app."""

    user: WebAppUser | None = None
    chat: WebAppChat | None = None
    ip: str | None = None
    query_id: str | None = None
    # Unix timestamp in seconds, unlike the millisecond Bot API timestamps.
    auth_date: int | None = None
    start_param: str | None = None
