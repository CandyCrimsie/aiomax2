# Middleware и зависимости

## Что можно получить в обработчике { #context }

Фреймворк смотрит на имена аргументов и подставляет подходящие объекты. Это
работает в обработчиках и фильтрах:

```python
from aiomax2 import Bot, Router
from aiomax2.fsm import FSMContext
from aiomax2.types import Message

router = Router()


@router.message()
async def handler(message: Message, bot: Bot, state: FSMContext) -> None: ...
```

| Имя аргумента | Что это |
|---|---|
| `event` | Событие. Первый аргумент можно назвать как угодно |
| `bot` | Текущий `Bot` |
| `state` | [Состояние диалога](fsm.md) |
| `raw_state` | Имя текущего состояния или `None` |
| `event_update` | Исходное событие MAX целиком |
| `dispatcher`, `router` | Корневой и текущий роутеры |
| `command` | Разобранная команда, если сработал [`Command`](filters.md#command) |

Значения подбираются **по имени**, аннотация типа нужна только редактору и
mypy. Если объекта с таким именем нет, вы получите `TypeError`.

## Свои зависимости

Передайте их при создании `Dispatcher` или добавьте позже:

```python
from aiomax2 import Dispatcher
from aiomax2.filters import Command


class Database:
    async def count_users(self) -> int:
        return 1


dp = Dispatcher(db=Database())
dp["version"] = "1.0"


@dp.message(Command("stats"))
async def stats(message: Message, db: Database, version: str) -> None:
    await message.answer(f"v{version}: {await db.count_users()} пользователей")
```

## Middleware

Middleware выполняется вокруг обработчика. В нём удобно писать логи, замерять
время, открывать транзакции и ловить ошибки:

```python
import logging
import time
from typing import Any

from aiomax2 import BaseMiddleware
from aiomax2.dispatcher import NextMiddleware


class TimingMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: NextMiddleware,
        event: Any,
        data: dict[str, Any],
    ) -> Any:
        started = time.monotonic()
        try:
            return await handler(event, data)
        finally:
            logging.info("Обработано за %.3f с", time.monotonic() - started)


router.message.middleware(TimingMiddleware())
```

`await handler(event, data)` передаёт событие дальше. Без этого вызова
обработка остановится. Результат вызова обязательно верните через `return`:
по нему фреймворк понимает, сработал ли обработчик.

Всё, что вы положите в `data`, обработчик может запросить по имени:

```python
class UserMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: NextMiddleware,
        event: Any,
        data: dict[str, Any],
    ) -> Any:
        data["is_admin"] = event.user_id in {100, 200}
        return await handler(event, data)


router.message.outer_middleware(UserMiddleware())


@router.message(Command("me"))
async def me(message: Message, is_admin: bool) -> None:
    await message.answer("Вы администратор" if is_admin else "Вы пользователь")
```

## Внешний и внутренний

| Регистрация | Когда выполняется |
|---|---|
| `router.message.outer_middleware(...)` | До фильтров, даже если подходящего обработчика нет |
| `router.message.middleware(...)` | После фильтров, вокруг выбранного обработчика |

Если значение из `data` нужно фильтрам, берите внешний вариант.

Чтобы охватить события **всех** типов, зарегистрируйте внешний middleware на
`update` корневого диспетчера:

```python
class LoggingMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: NextMiddleware,
        event: Any,
        data: dict[str, Any],
    ) -> Any:
        logging.info("Событие %s", event.update_type)
        return await handler(event, data)


dp.update.outer_middleware(LoggingMiddleware())
```

Несколько middleware выполняются в порядке регистрации.
