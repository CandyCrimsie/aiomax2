# Первый бот

Соберём бота, который здоровается, отвечает на команды и показывает кнопки.
Предполагается, что вы уже [установили aiomax2](installation.md) и сохранили
токен в `MAX_BOT_TOKEN`.

## 1. Бот, который отвечает

Создайте файл `bot.py`:

```python
import asyncio
import logging
import os

from aiomax2 import Bot, Dispatcher, Router
from aiomax2.filters import Command
from aiomax2.types import Message

router = Router()


@router.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer("Привет! Напишите мне что-нибудь.")


@router.message()
async def echo(message: Message) -> None:
    if message.text:
        await message.answer(f"Вы написали: {message.text}")


async def main() -> None:
    logging.basicConfig(level=logging.INFO)

    bot = Bot(os.environ["MAX_BOT_TOKEN"])
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
```

Запустите его командой `python bot.py` и напишите боту `/start`. Чтобы
остановить бота, нажмите `Ctrl+C`.

Из чего состоит программа:

- **`Bot`** отправляет запросы в MAX.
- **`Dispatcher`** получает события и передаёт их роутерам.
- **`Router`** хранит обработчики — функции, которые отвечают на события.
- **`Command("start")`** — фильтр. Обработчик сработает, только если фильтр
  пропустил событие.

!!! tip "Порядок важен"

    Срабатывает первый подходящий обработчик. `echo` принимает любые сообщения,
    поэтому стоит последним: выше него он перехватил бы и `/start`.

## 2. Приветствие при запуске

Когда человек впервые открывает бота и нажимает кнопку запуска, MAX присылает
событие `bot_started`, а не сообщение `/start`. Добавьте для него отдельный
обработчик:

```python
from aiomax2.types import BotStartedUpdate


@router.bot_started()
async def greet(event: BotStartedUpdate, bot: Bot) -> None:
    await bot.send_message(
        f"Здравствуйте, {event.user.first_name}!",
        user_id=event.user.user_id,
    )
```

Аргумент `bot` фреймворк подставит сам. Так же можно получить
[другие объекты](middleware.md#context).

## 3. Кнопки

Отправим клавиатуру и обработаем нажатие. Поставьте этот код выше `echo`:

```python
from aiomax2 import F
from aiomax2.types import CallbackQuery
from aiomax2.utils import InlineKeyboardBuilder


@router.message(Command("order"))
async def order(message: Message) -> None:
    keyboard = InlineKeyboardBuilder()
    keyboard.callback(text="Подтвердить", payload="order:yes")
    keyboard.callback(text="Отменить", payload="order:no")
    keyboard.adjust(2)

    await message.answer("Оформить заказ?", reply_markup=keyboard.as_markup())


@router.callback_query(F.payload == "order:yes")
async def order_confirmed(callback: CallbackQuery) -> None:
    await callback.answer(text="Заказ оформлен", attachments=[])


@router.callback_query(F.payload == "order:no")
async def order_cancelled(callback: CallbackQuery) -> None:
    await callback.answer(text="Заказ отменён", attachments=[])
```

`callback.answer(text=...)` меняет сообщение с кнопками, а `attachments=[]`
убирает клавиатуру, чтобы её не нажали второй раз.

## Что дальше

- [Обработчики и роутеры](handlers.md) — как события находят свой обработчик.
- [Фильтры](filters.md) — команды с аргументами и условия `F`.
- [FSM](fsm.md) — диалог из нескольких шагов.
- [Структура проекта](application-structure.md) — как разбить бота на файлы.
- [Webhook](webhook.md) — запуск на сервере. Long Polling из этого примера
  подходит только для разработки.
