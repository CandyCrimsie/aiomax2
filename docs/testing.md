# Тестирование

Обработчики можно проверять без сети и токена. Передайте событие в
`Dispatcher`, а отправку подмените заглушкой.

Допустим, `create_dispatcher()` [создаёт диспетчер](application-structure.md) с
такими обработчиками:

```python
from aiomax2 import Dispatcher
from aiomax2.filters import Command
from aiomax2.types import Message


def create_dispatcher() -> Dispatcher:
    dp = Dispatcher()

    @dp.message(Command("start"))
    async def start(message: Message) -> None:
        await message.answer("Привет!")

    return dp
```

Тогда тест выглядит так:

```python
import asyncio
from typing import Any
from unittest.mock import AsyncMock, patch

from aiomax2 import Bot


def message_event(text: str) -> dict[str, Any]:
    return {
        "update_type": "message_created",
        "timestamp": 1_700_000_000_000,
        "message": {
            "sender": {"user_id": 1, "first_name": "Анна", "is_bot": False},
            "recipient": {"chat_id": 10, "chat_type": "dialog", "user_id": 2},
            "timestamp": 1_700_000_000_000,
            "body": {"mid": "mid.1", "seq": 1, "text": text},
        },
    }


def test_start() -> None:
    bot = Bot("test-token")
    with patch.object(bot, "send_message", AsyncMock()) as send_message:
        asyncio.run(
            create_dispatcher().feed_raw_update(bot, message_event("/start")),
        )

    send_message.assert_awaited_once()
    assert send_message.await_args.kwargs["text"] == "Привет!"
    assert send_message.await_args.kwargs["chat_id"] == 10
```

`message.answer()` внутри вызывает `bot.send_message()`, поэтому достаточно
подменить один метод. Для кнопок подменяйте `answer_callback`.

`feed_raw_update()` проходит весь путь: разбор события, middleware, фильтры,
FSM и обработчик. Исключение из обработчика дойдёт до теста.
