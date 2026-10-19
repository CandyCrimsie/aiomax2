# Структура приложения

Для небольшого бота достаточно одного файла. Когда handlers становится много,
разделите routers по функциональности, а создание `Bot` и `Dispatcher` оставьте
в точке входа.

```text
project/
├── app.py
└── handlers/
    ├── __init__.py
    ├── common.py
    └── orders.py
```

`handlers/common.py`:

```python
from aiomax2 import Router
from aiomax2.filters import Command
from aiomax2.types import Message

router = Router(name=__name__)


@router.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer("Привет")
```

`handlers/orders.py`:

```python
from aiomax2 import F, Router
from aiomax2.types import Message

router = Router(name=__name__)


@router.message(F.text.startswith("order:"))
async def order(message: Message) -> None:
    await message.answer("Заказ получен")
```

`app.py`:

```python
import asyncio
import os

from aiomax2 import Bot, Dispatcher

from handlers.common import router as common_router
from handlers.orders import router as orders_router


async def main() -> None:
    bot = Bot(os.environ["MAX_BOT_TOKEN"])
    dispatcher = Dispatcher()
    dispatcher.include_routers(common_router, orders_router)

    try:
        await dispatcher.start_polling(bot)
    finally:
        await bot.close()
        await dispatcher.close()


if __name__ == "__main__":
    asyncio.run(main())
```

Router можно вкладывать друг в друга. Один Router нельзя включить дважды или
создать циклическую структуру.

Для production замените точку запуска на [Webhook](webhook.md), сохранив те же
`Bot`, `Dispatcher` и routers. Подробнее: [Router и Dispatcher](router.md),
[Dependency Injection](dependency-injection.md), [Middleware](middleware.md).

