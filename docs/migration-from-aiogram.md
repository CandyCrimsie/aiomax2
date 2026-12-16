# Миграция с aiogram

Роутеры, фильтры, middleware и FSM устроены почти так же, как в aiogram 3.
Часто достаточно заменить импорты:

```python
from aiomax2 import F, Router  # было: aiogram
from aiomax2.filters import Command  # было: aiogram.filters
from aiomax2.types import Message  # было: aiogram.types

router = Router()


@router.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer("Привет!")
```

Отличия начинаются там, где различаются сами платформы.

## Что заменить

| aiogram | aiomax2 |
|---|---|
| `message.chat.id` | `message.chat_id` |
| `message.from_user` | `message.sender` |
| `message.from_user.id` | `message.user_id` |
| `message.reply_to_message` | `message.link` |
| `message.photo`, `message.document` | `message.body.attachments` |
| `callback.data` | `callback.payload` |
| `callback.from_user` | `callback.user` |
| `callback.answer("Текст")` | `callback.answer(notification="Текст")` |
| `callback.message.edit_text(...)` | `callback.answer(text=...)` |
| `bot.send_message(chat_id, text)` | `bot.send_message(text, chat_id=...)` |
| `bot.send_photo(...)` | `upload_image()` и `attachments=[...]` |
| `bot.set_my_commands(...)` | `bot.edit_my_commands(...)` |
| `bot.set_webhook(url)` | `bot.subscribe(url)` |
| `bot.delete_webhook()` | `bot.unsubscribe(url)` |
| `parse_mode="HTML"` | `format="html"` |
| `from aiogram.fsm.context import FSMContext` | `from aiomax2.fsm import FSMContext` |

`message.message_id` — это строка, а не число.

## На что обратить внимание

**Старт бота.** Нажатие кнопки запуска приходит событием
[`bot_started`](events.md), а не сообщением `/start`. Туда же попадает параметр
из ссылки.

**ID пользователя и чата.** В личной переписке `chat_id` и `user_id` — разные
числа. Чтобы написать человеку, передайте `user_id=`.

**Редактирование.** Если не указать клавиатуру при изменении, она останется. В
Telegram она пропадает. Чтобы убрать её, передайте `attachments=[]`.

**Клавиатуры.** Есть только inline. Reply Keyboard, `ReplyKeyboardRemove` и
`ForceReply` в MAX не существуют. `InlineKeyboardBuilder` понимает и знакомую
запись `button(text=..., callback_data=...)`.

**Форматирование.** `format` указывают в каждом вызове, общего значения для
`Bot` нет. Markdown в MAX [свой](formatting.md).

**Запуск.** Long Polling подходит только для разработки, на сервере нужен
[Webhook](webhook.md).

**Сертификаты.** Для подключения к MAX обычно нужны
[сертификаты Минцифры](certificates.md).

## Чего пока нет

- хранилища FSM в Redis: есть `MemoryStorage` и
  [базовый класс](fsm.md) для своего;
- `CallbackData`: вместо него поля
  [`action` и `param`](keyboards.md);
- `router.errors`: ошибки ловит [middleware](errors.md#middleware);
- `dp.startup` и `dp.shutdown`: пишите код до и после запуска;
- отправки через `return message.answer(...)`: методы вызывайте с `await`.
