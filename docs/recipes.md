# Шпаргалка

Короткие snippets для типовых задач. Они предполагают, что `router`, `bot` и
`dispatcher` созданы как в [первом боте](quickstart.md). В каждом блоке
показаны необходимые для него imports; полные объяснения находятся по ссылкам.

## `/start` и аргументы

```python
from aiomax2.filters import Command, CommandObject
from aiomax2.types import Message


@router.message(Command("start"))
async def start(message: Message, command: CommandObject) -> None:
    await message.answer(f"payload={command.args!r}")
```

## Любое текстовое сообщение

```python
from aiomax2 import F
from aiomax2.types import Message


@router.message(F.text)
async def text(message: Message) -> None:
    await message.answer(message.text)
```

## Сообщение конкретного пользователя

```python
from aiomax2 import F
from aiomax2.types import Message

ADMIN_ID = 123456


@router.message(F.user_id == ADMIN_ID)
async def admin(message: Message) -> None: ...
```

## Callback

```python
from aiomax2 import F
from aiomax2.types import CallbackQuery, Message
from aiomax2.utils.keyboard import InlineKeyboardBuilder


@router.message(F.text == "confirm")
async def ask_confirmation(message: Message) -> None:
    keyboard = (
        InlineKeyboardBuilder().callback(text="OK", payload="confirm").as_markup()
    )
    await message.answer("Подтвердить?", reply_markup=keyboard)


@router.callback_query(F.payload == "confirm")
async def confirm(callback: CallbackQuery) -> None:
    await callback.answer(text="Готово")
```

## Regexp

```python
import re

from aiomax2 import F
from aiomax2.types import Message


@router.message(F.text.regexp(r"^order:(\d+)$").as_("match"))
async def order(message: Message, match: re.Match[str]) -> None:
    await message.answer(match.group(1))
```

## FSM state

```python
from aiomax2.filters import Command
from aiomax2.fsm.context import FSMContext
from aiomax2.fsm.state import State, StatesGroup
from aiomax2.types import Message


class Form(StatesGroup):
    name = State()


@router.message(Command("form"))
async def form(message: Message, state: FSMContext) -> None:
    await state.set_state(Form.name)
    await message.answer("Ваше имя?")


@router.message(Form.name)
async def name(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(f"Привет, {message.text}")
```

## Отправить image или file

```python
from aiomax2 import Bot
from aiomax2.filters import Command
from aiomax2.types import Message


@router.message(Command("files"))
async def files(message: Message, bot: Bot) -> None:
    image = await bot.upload_image("photo.png")
    await message.answer("Фото", attachments=[image])

    document = await bot.upload_file("report.pdf")
    await message.answer("Файл", attachments=[document])
```

## HTML и Markdown

```python
from aiomax2.enums import TextFormat
from aiomax2.types import Message


@router.message()
async def formatted(message: Message) -> None:
    await message.answer("<b>HTML</b>", format=TextFormat.HTML)
    await message.answer("**Markdown**", format=TextFormat.MARKDOWN)
```

## Middleware

```python
from aiomax2 import BaseMiddleware


class LoggingMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        print(type(event).__name__)
        return await handler(event, data)


router.message.outer_middleware(LoggingMiddleware())
```

## Собственный filter

```python
from aiomax2.filters import Filter
from aiomax2.types import Message


class HasText(Filter):
    async def __call__(self, message: Message) -> bool:
        return message.text is not None


@router.message(HasText())
async def text(message: Message) -> None: ...
```

## Вложенный Router

```python
from aiomax2 import F, Router
from aiomax2.types import Message

orders = Router(name="orders")
dispatcher.include_router(orders)


@orders.message(F.text.startswith("order:"))
async def order(message: Message) -> None: ...
```

## Long Polling

```python
async def main() -> None:
    try:
        await dispatcher.start_polling(bot)
    finally:
        await dispatcher.close()
```

## Webhook route

```python
from fastapi import FastAPI

app = FastAPI()

app.include_router(
    dispatcher.webhook_router(
        "/webhook",
        bot=bot,
        secret=MAX_WEBHOOK_SECRET,
    )
)
```

Навигация: [Handlers](handlers.md), [Filters](filters.md),
[клавиатуры](keyboards.md), [FSM](fsm.md), [uploads](uploads.md),
[Webhook](webhook.md).
