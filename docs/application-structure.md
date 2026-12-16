# Структура проекта

Пока обработчиков мало, хватит одного файла. Дальше удобнее держать каждую
функцию бота в своём роутере, а `Bot` и `Dispatcher` создавать в одном месте:

```text
project/
├── app.py
└── handlers/
    ├── __init__.py
    ├── common.py
    └── orders.py
```

=== "handlers/common.py"

    ```python
    from aiomax2 import Router
    from aiomax2.filters import Command
    from aiomax2.types import Message

    router = Router(name="common")


    @router.message(Command("start"))
    async def start(message: Message) -> None:
        await message.answer("Привет!")
    ```

=== "handlers/orders.py"

    ```python
    from aiomax2 import Router
    from aiomax2.filters import Command
    from aiomax2.types import Message

    router = Router(name="orders")


    @router.message(Command("order"))
    async def order(message: Message) -> None:
        await message.answer("Что закажете?")
    ```

=== "app.py"

    ```python
    import asyncio
    import os

    from aiomax2 import Bot, Dispatcher
    from handlers import common, orders


    def create_dispatcher() -> Dispatcher:
        dp = Dispatcher()
        dp.include_routers(common.router, orders.router)
        return dp


    async def main() -> None:
        bot = Bot(os.environ["MAX_BOT_TOKEN"])
        await create_dispatcher().start_polling(bot)


    if __name__ == "__main__":
        asyncio.run(main())
    ```

Функция `create_dispatcher()` пригодится и для [Webhook](webhook.md), и в
[тестах](testing.md): обработчики останутся теми же, поменяется только запуск.

## Общие объекты

Базу данных, настройки и другие зависимости передайте в `Dispatcher`.
Обработчик получит их по имени аргумента:

```python
from aiomax2 import Dispatcher, Router
from aiomax2.filters import Command
from aiomax2.types import Message


class Orders:
    async def create(self, user_id: int | None) -> int:
        return 42


router = Router()
dp = Dispatcher(orders=Orders())
dp.include_router(router)


@router.message(Command("buy"))
async def buy(message: Message, orders: Orders) -> None:
    number = await orders.create(message.user_id)
    await message.answer(f"Заказ №{number} создан")
```

Подробнее — в разделе
[Middleware и зависимости](middleware.md#context).
