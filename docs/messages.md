# Сообщения

## Ответить в обработчике

```python
from aiomax2 import F, Router
from aiomax2.types import Message

router = Router()


@router.message(F.text == "привет")
async def hello(message: Message) -> None:
    await message.answer("Привет!")  # в тот же чат
    await message.reply("Это ответ на ваше сообщение")  # с цитатой
```

Оба метода возвращают отправленное сообщение. Его можно изменить или удалить:

```python
@router.message(F.text == "отчёт")
async def report(message: Message) -> None:
    sent = await message.answer("Готовлю отчёт…")
    await sent.edit_text("Отчёт готов")
    await sent.delete()
```

## Написать первым

Вне обработчика отправляйте сообщения через `Bot`. Укажите что-то одно: либо
пользователя, либо чат.

```python
from aiomax2 import Bot


async def notify(bot: Bot) -> None:
    await bot.send_message("Заказ отправлен", user_id=100)
    await bot.send_message("Новая публикация", chat_id=-200)
```

## Параметры отправки

| Параметр | Что делает |
|---|---|
| `text` | Текст до 4000 символов |
| `format` | [Разметка](formatting.md): `TextFormat.HTML` или `TextFormat.MARKDOWN` |
| `reply_markup` | [Клавиатура](keyboards.md) |
| `attachments` | [Вложения](uploads.md) |
| `notify` | `False` просит не присылать уведомление. В каналах не действует |
| `disable_link_preview` | `True` отключает превью ссылок |

## Изменить сообщение

`edit_text()` и `bot.edit_message()` меняют только то, что вы передали. С
вложениями, к которым относится и клавиатура, это работает так:

| `attachments` | Результат |
|---|---|
| Не указан | Вложения и клавиатура остаются |
| `[]` | Удаляются **все** вложения и клавиатура |
| Список | Заменяет прежние вложения |

!!! warning "`reply_markup=None` не убирает клавиатуру"

    `reply_markup=None` означает «клавиатуру не трогать»: поле `attachments`
    не отправляется, и MAX оставляет вложения как были. Чтобы убрать
    клавиатуру, передайте `attachments=[]`:

    ```python
    async def close_keyboard(message: Message) -> None:
        await message.edit_text("Спасибо!", attachments=[])  # клавиатуры нет
        await message.edit_text("Спасибо!", reply_markup=None)  # клавиатура осталась
    ```

    Если в сообщении есть картинка или файл, которые нужно сохранить, передайте
    их в `attachments` заново.

```python
async def finish(bot: Bot, message_id: str) -> None:
    await bot.edit_message(message_id, text="Готово", attachments=[])
```

Методы изменения и удаления возвращают `False`, если MAX отказал. Причину
библиотека пишет в [лог](errors.md#false).

## Получить сообщения

```python
async def read(bot: Bot, chat_id: int) -> None:
    latest = await bot.get_messages(chat_id=chat_id, count=50)
    one = await bot.get_message("mid.123")
    several = await bot.get_messages(message_ids=["mid.1", "mid.2"])
    print(len(latest), one.text, len(several))
```

История приходит от новых сообщений к старым, до 100 штук за раз. Чтобы
получить следующую часть, передайте в `before` время самого старого из
полученных:

```python
from collections.abc import AsyncIterator


async def history(bot: Bot, chat_id: int) -> AsyncIterator[Message]:
    before: int | None = None
    while page := await bot.get_messages(chat_id=chat_id, before=before, count=100):
        for message in page:
            yield message
        before = page[-1].timestamp
```

Время в MAX API измеряется в миллисекундах.

## Что есть в Message

| Поле | Значение |
|---|---|
| `text` | Текст или `None` |
| `message_id` | ID сообщения |
| `user_id` | ID собеседника |
| `chat_id` | ID чата |
| `sender` | Отправитель. У публикаций от имени канала — `None` |
| `recipient.chat_type` | `dialog`, `chat` или `channel` |
| `body.attachments` | [Вложения](uploads.md#incoming) |
| `link` | Сообщение, на которое ответили или которое переслали |
| `timestamp` | Время отправки в миллисекундах |

`body` равно `None`, если сообщение состоит только из пересланного. Тогда
пусты `text` и `message_id`, а содержимое лежит в `link.message`.

Полный список — в [справочнике типов](reference/types.md#messages).
