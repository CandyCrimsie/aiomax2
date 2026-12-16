# Рецепты

Готовые решения частых задач. `router` и `dp` создаются так же, как в
[первом боте](quickstart.md).

## Меню с переходами

Бот меняет одно и то же сообщение, а не присылает новые:

```python
from aiomax2 import F, Router
from aiomax2.filters import Command
from aiomax2.types import CallbackQuery, InlineKeyboardAttachmentRequest, Message
from aiomax2.utils import InlineKeyboardBuilder

router = Router()

PAGES = {
    "home": ("Главное меню", [("Цены", "prices"), ("Контакты", "contacts")]),
    "prices": ("Чай — 100 ₽, кофе — 150 ₽", [("Назад", "home")]),
    "contacts": ("Звоните: +7 000 000-00-00", [("Назад", "home")]),
}


def page(name: str) -> tuple[str, InlineKeyboardAttachmentRequest]:
    text, links = PAGES[name]
    keyboard = InlineKeyboardBuilder()
    for title, target in links:
        keyboard.callback(text=title, payload=f"page:{target}")
    return text, keyboard.adjust(1).as_markup()


@router.message(Command("menu"))
async def menu(message: Message) -> None:
    text, keyboard = page("home")
    await message.answer(text, reply_markup=keyboard)


@router.callback_query(F.action == "page")
async def open_page(callback: CallbackQuery) -> None:
    text, keyboard = page(callback.param or "home")
    await callback.answer(text=text, reply_markup=keyboard)
```

## Получить номер телефона { #contact }

```python
from aiomax2.types import ContactAttachment


@router.message(Command("phone"))
async def ask_phone(message: Message) -> None:
    keyboard = InlineKeyboardBuilder().request_contact(text="Поделиться номером")
    await message.answer("Нужен ваш номер", reply_markup=keyboard.as_markup())


def is_contact(message: Message) -> bool | dict[str, ContactAttachment]:
    attachments = (message.body.attachments if message.body else None) or []
    for attachment in attachments:
        if isinstance(attachment, ContactAttachment):
            return {"contact": attachment}
    return False


@router.message(is_contact)
async def got_contact(message: Message, contact: ContactAttachment) -> None:
    print(contact.payload.vcf_info)  # карточка vCard с номером
    await message.answer("Спасибо!")
```

!!! warning "Чей это номер"

    Пользователь может прислать и чужой контакт. Чтобы убедиться, что номер
    его, сверьте поле `contact.payload.hash`, как описано в
    [документации MAX](https://dev.max.ru/docs-api/use-cases/sending-messages/keyboard).

## Только для администраторов

```python
ADMINS = {100, 200}

admin = Router(name="admin")
admin.message.filter(F.user_id.in_(ADMINS))
admin.callback_query.filter(F.user.user_id.in_(ADMINS))


@admin.message(Command("stats"))
async def stats(message: Message) -> None:
    await message.answer("Статистика")
```

## Отвечать только в личных сообщениях

```python
from aiomax2.enums import ChatType

private = Router(name="private")
private.message.filter(F.recipient.chat_type == ChatType.DIALOG)
```

## Показать «печатает…»

```python
import asyncio

from aiomax2 import Bot
from aiomax2.enums import SenderAction


@router.message(Command("think"))
async def think(message: Message, bot: Bot) -> None:
    if message.chat_id is not None:
        await bot.send_action(message.chat_id, SenderAction.TYPING_ON)
    await asyncio.sleep(2)
    await message.answer("Придумал!")
```

## Несколько фото в одном сообщении

```python
@router.message(Command("album"))
async def album(message: Message, bot: Bot) -> None:
    photos = [await bot.upload_image(name) for name in ("1.png", "2.png")]
    await message.answer("Фотоотчёт", attachments=[*photos])
```

## Напоминание по времени

Задача работает рядом с ботом, пока запущена программа:

```python
import os

from aiomax2 import Dispatcher


async def remind(bot: Bot, user_id: int) -> None:
    while True:
        await asyncio.sleep(24 * 60 * 60)
        await bot.send_message("Пора сделать перерыв", user_id=user_id)


async def main() -> None:
    bot = Bot(os.environ["MAX_BOT_TOKEN"])
    dp = Dispatcher()
    dp.include_routers(admin, private, router)

    reminder = asyncio.create_task(remind(bot, user_id=100))
    try:
        await dp.start_polling(bot)
    finally:
        reminder.cancel()
```

## Вызвать метод, которого нет в библиотеке

`bot.request()` отправит любой запрос к API с токеном, лимитами и обработкой
ошибок:

```python
async def raw_request(bot: Bot) -> None:
    result = await bot.request("GET", "/me")
    print(result)
```

Другие темы: [рассылка](errors.md#limits),
[стартовые ссылки](events.md), [анкета](fsm.md),
[свой фильтр](filters.md#custom).
