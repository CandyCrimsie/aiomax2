from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any
from urllib.parse import parse_qsl, unquote

from pydantic import ValidationError as PydanticValidationError

from aiomax2.exceptions import InitDataError
from aiomax2.types import WebAppInitData


def validate_init_data(
    init_data: str,
    bot_token: str,
    *,
    max_age: float | None = None,
) -> WebAppInitData:
    """Verify the signature of mini app ``initData`` and return its contents.

    Args:
        init_data: Value of ``window.WebApp.initData``. The still URL-encoded
            ``WebAppData`` fragment value is accepted too.
        bot_token: Token of the bot the mini app belongs to.
        max_age: Optional maximum age of ``auth_date`` in seconds. A signature
            never expires by itself, so set it to limit replay of old data.

    Raises:
        InitDataError: The data is malformed, forged or too old.
    """

    if not init_data:
        raise InitDataError("init_data must not be empty")
    if not bot_token:
        raise InitDataError("bot_token must not be empty")

    if "=" not in init_data:
        init_data = unquote(init_data)
    pairs = parse_qsl(init_data, keep_blank_values=True)
    params = dict(pairs)
    if len(params) != len(pairs):
        raise InitDataError("init_data contains duplicate parameters")
    received_hash = params.pop("hash", None)
    if not received_hash:
        raise InitDataError("init_data does not contain a hash")

    check_string = "\n".join(f"{key}={params[key]}" for key in sorted(params))
    secret_key = _hmac_sha256(b"WebAppData", bot_token)
    expected_hash = _hmac_sha256(secret_key, check_string).hex()
    if not hmac.compare_digest(
        expected_hash.encode(), received_hash.encode("utf-8", errors="replace")
    ):
        raise InitDataError("init_data signature is invalid")

    # Nothing is interpreted before the signature has been verified.
    data: dict[str, Any] = dict(params)
    try:
        for key in ("user", "chat"):
            if key in data:
                data[key] = json.loads(data[key]) if data[key] else None
        result = WebAppInitData.model_validate(data)
    except (json.JSONDecodeError, PydanticValidationError) as exc:
        raise InitDataError("init_data has an unexpected structure") from exc

    if max_age is not None and (
        result.auth_date is None or time.time() - result.auth_date > max_age
    ):
        raise InitDataError("init_data is too old")
    return result


def _hmac_sha256(key: bytes, message: str) -> bytes:
    return hmac.new(
        key, message.encode("utf-8", errors="replace"), hashlib.sha256
    ).digest()
