from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any
from urllib.parse import quote, urlencode

import pytest

from aiomax2.exceptions import InitDataError
from aiomax2.utils import validate_init_data

TOKEN = "test_token_!@#$%"
USER = {"id": 67890, "first_name": "Макс & Co", "last_name": "A=B+C %20", "x": None}


def sign(params: dict[str, str], token: str = TOKEN) -> str:
    check = "\n".join(f"{key}={params[key]}" for key in sorted(params))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    return hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()


def params(**overrides: str) -> dict[str, str]:
    return {
        "user": json.dumps(USER, ensure_ascii=False),
        "chat": '{"id":12345,"type":"DIALOG"}',
        "ip": "192.168.0.1",
        "query_id": "query-1",
        "auth_date": str(int(time.time())),
        "start_param": "",
        **overrides,
    }


def init_data(**overrides: str) -> str:
    values = params(**overrides)
    return urlencode({**values, "hash": sign(values)}, quote_via=quote)


def test_known_signature_vector() -> None:
    # Computed independently with openssl, following the MAX documentation.
    data = (
        "auth_date=1771409719&query_id=abc&user=%7B%22id%22%3A789%7D"
        "&hash=1cf10af913e615a5500d4856c62d55c3b7a194bc46feabacb2bc9d42fc8ee7a1"
    )
    result = validate_init_data(data, "test_bot_token")
    assert result.user is not None and result.user.id == 789
    assert result.user.first_name is None
    assert result.auth_date == 1771409719


@pytest.mark.parametrize("encode", [str, lambda value: quote(value, safe="")])
def test_valid_init_data(encode: Any) -> None:
    result = validate_init_data(encode(init_data()), TOKEN, max_age=60)

    assert result.user is not None and result.chat is not None
    assert result.user.id == 67890
    assert result.user.first_name == "Макс & Co"
    assert result.user.last_name == "A=B+C %20"
    assert (result.chat.id, result.chat.type) == (12345, "DIALOG")
    assert result.query_id == "query-1"


def test_plus_encoded_spaces() -> None:
    values = params()
    data = urlencode({**values, "hash": sign(values)})
    assert validate_init_data(data, TOKEN).ip == "192.168.0.1"


@pytest.mark.parametrize(
    ("data", "token", "message"),
    [
        ("", TOKEN, "init_data must not be empty"),
        (init_data(), "", "bot_token must not be empty"),
        ("auth_date=1", TOKEN, "does not contain a hash"),
        ("auth_date=1&hash=", TOKEN, "does not contain a hash"),
        ("auth_date=1&hash=неверно", TOKEN, "signature is invalid"),
        (init_data(), "other", "signature is invalid"),
        (init_data() + "&extra=1", TOKEN, "signature is invalid"),
        (init_data() + "&hash=1", TOKEN, "duplicate"),
        (init_data() + "&user=%7B%22id%22%3A1%7D", TOKEN, "duplicate"),
        (init_data(user="not json"), TOKEN, "unexpected structure"),
        (init_data(auth_date="soon"), TOKEN, "unexpected structure"),
    ],
)
def test_invalid_init_data(data: str, token: str, message: str) -> None:
    with pytest.raises(InitDataError, match=message):
        validate_init_data(data, token)


def test_max_age_is_opt_in() -> None:
    old = init_data(auth_date="1000")
    assert validate_init_data(old, TOKEN).auth_date == 1000
    with pytest.raises(InitDataError, match="too old"):
        validate_init_data(old, TOKEN, max_age=3600)
