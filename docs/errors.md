# Ошибки и лимиты

Все исключения библиотеки наследуются от `Aiomax2Error`.

```python
from aiomax2 import Bot
from aiomax2.exceptions import ForbiddenError, MaxAPIError, NetworkError


async def safe_send(bot: Bot, user_id: int) -> bool:
    try:
        await bot.send_message("Привет", user_id=user_id)
    except ForbiddenError:
        return False  # например, пользователь остановил бота
    except MaxAPIError as error:
        print(error.status, error.code, error.message)
        return False
    except NetworkError:
        return False  # сообщение могло дойти, могло и нет
    return True
```

| Исключение | Когда возникает |
|---|---|
| `BadRequestError` | 400 — MAX не принял параметры |
| `UnauthorizedError` | 401 — неверный токен |
| `ForbiddenError` | 403 — нет доступа |
| `NotFoundError` | 404 — чат или сообщение не найдены |
| `RateLimitError` | 429 — слишком много запросов, повторы не помогли |
| `ServerError` | 5xx — ошибка на стороне MAX |
| `MaxAPIError` | Общий класс для всех ответов MAX с ошибкой |
| `RequestTimeoutError` | MAX не ответил вовремя |
| `NetworkError` | Нет соединения, в том числе из-за [сертификата](certificates.md). Включает `RequestTimeoutError` |
| `ValidationError` | Неверные аргументы, запрос не отправлялся |

Длину текста, сочетание вложений и размер клавиатуры проверяют модели pydantic,
поэтому такие ошибки приходят как `pydantic.ValidationError`.

## Метод вернул False { #false }

Иногда MAX отвечает успешно, но операцию не выполняет. Методы, которые
возвращают `bool`, дают в этом случае `False`, а причина попадает в лог.
Включите его, чтобы её увидеть:

```python
import logging

logging.basicConfig(level=logging.INFO)
```

Для ответа на кнопку причину можно получить и в коде — методом
`bot.answer_callback_result()`.

## Общий обработчик ошибок { #middleware }

Чтобы не писать `try` в каждом обработчике, добавьте middleware:

```python
import logging
from typing import Any

from aiomax2 import BaseMiddleware, Dispatcher
from aiomax2.dispatcher import NextMiddleware


class ErrorMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: NextMiddleware,
        event: Any,
        data: dict[str, Any],
    ) -> Any:
        try:
            return await handler(event, data)
        except Exception:
            logging.exception("Ошибка при обработке %s", event.update_type)
            return None


dp = Dispatcher()
dp.update.outer_middleware(ErrorMiddleware())
```

При Webhook такой middleware ещё и отменяет повторную доставку: MAX получит
успешный ответ. Если событие терять нельзя, вызовите в конце `raise`.

## Что повторяется автоматически

| Ситуация | Поведение |
|---|---|
| 429 | Пауза по заголовку `Retry-After` и повтор |
| Сбой сети или 5xx при чтении, изменении, удалении | Повтор с растущей паузой |
| Сбой сети или 5xx при отправке сообщения | Ошибка сразу: повтор мог бы создать дубль |
| [Файл ещё обрабатывается](uploads.md) | До трёх повторов |

Число повторов задаёт `Bot(token, max_retries=3)`.

## Лимиты MAX { #limits }

- **30 запросов в секунду** на весь API;
- **2 операции в секунду** на один чат: отправка, изменение, удаление
  сообщений и ответы на кнопки.

Библиотека соблюдает их сама. Если запросов слишком много, она делает паузу, и
вызов просто выполняется дольше. Рассылку можно писать обычным циклом:

```python
from collections.abc import Iterable


async def broadcast(bot: Bot, user_ids: Iterable[int], text: str) -> int:
    sent = 0
    for user_id in user_ids:
        try:
            await bot.send_message(text, user_id=user_id)
            sent += 1
        except MaxAPIError as error:
            logging.warning("Не доставлено %s: %s", user_id, error)
    return sent
```

!!! note "Указывайте чат при изменении"

    `bot.edit_message()`, `bot.delete_message()` и `bot.answer_callback()` не
    знают, к какому чату относится вызов. Передайте `chat_id` или `user_id`,
    иначе все такие вызовы попадут под один общий лимит в 2 операции в секунду.
    `message.edit_text()`, `message.delete()` и `callback.answer()` делают это
    сами.

Счётчики живут в памяти объекта `Bot`. Если бот запущен в нескольких процессах,
вместе они могут превысить лимит. Уменьшите долю каждого: для трёх процессов
подойдёт `Bot(token, rate_limit=10)`. Лимит на чат так не разделить, поэтому
события одного чата лучше обрабатывать в одном процессе.
