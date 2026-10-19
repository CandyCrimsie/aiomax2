# Сообщения

Используйте `Message` shortcuts внутри handlers и методы `Bot` там, где
исходного сообщения нет.

## Отправить сообщение

```python
from aiomax2 import Bot


async def send_message(bot: Bot) -> None:
    sent = await bot.send_message(
        "Привет",
        chat_id=123456,
    )
    print(sent.message_id)
```

Нужно передать ровно один target: `chat_id` или `user_id`.

В message handler target уже известен:

```python
from aiomax2.types import Message


@router.message()
async def handler(message: Message) -> None:
    sent = await message.answer("Привет")
    print(sent.message_id)
```

## Ответить на сообщение

`reply()` создаёт MAX link типа `reply` на исходный `message_id`:

```python
@router.message()
async def handler(message: Message) -> None:
    await message.reply("Это ответ")
```

## Изменить и удалить

```python
@router.message()
async def handler(message: Message) -> None:
    sent = await message.answer("Черновик")
    await sent.edit_text("Готово")
    await sent.delete()
```

Low-level варианты:

```python
async def edit_and_delete(
    bot: Bot,
    message_id: str,
    chat_id: int,
) -> None:
    await bot.edit_message(message_id, text="Готово", chat_id=chat_id)
    await bot.delete_message(message_id, chat_id=chat_id)
```

`chat_id`/`user_id` в mutation methods дают встроенному limiter правильный
target. Без target используется общий консервативный fallback bucket.

!!! warning

    При edit `attachments=None` и `reply_markup=None` означают «не передано» и
    не удаляют существующие вложения. `attachments=[]` удаляет **все**
    attachments, включая клавиатуру, изображения и файлы.

## Получить сообщения

```python
async def read_messages(bot: Bot) -> None:
    message = await bot.get_message("mid.123")

    history = await bot.get_messages(
        chat_id=123456,
        count=50,
        before=1_800_000_000,
    )

    selected = await bot.get_messages(
        message_ids=["mid.1", "mid.2"],
    )
    print(message, history, selected)
```

`get_messages()` принимает ровно один источник: `chat_id` либо непустой
`message_ids`.

## HTML и Markdown

```python
from aiomax2 import TextFormat
from aiomax2.types import Message


async def send_formatted(message: Message) -> None:
    await message.answer("<b>Готово</b>", format=TextFormat.HTML)
    await message.answer("**Готово**", format=TextFormat.MARKDOWN)
```

`aiomax2` не переписывает разметку. Поддержанный MAX-синтаксис:
[Форматирование](formatting.md).

## Attachment

```python
async def send_image(bot: Bot, message: Message) -> None:
    image = await bot.upload_image("photo.png")
    await message.answer("Фото", attachments=[image])
```

Для image, video, audio и file используйте helpers из
[руководства по uploads](uploads.md).

## Inline-клавиатура

```python
from aiomax2.utils import InlineKeyboardBuilder


async def send_keyboard(message: Message) -> None:
    keyboard = (
        InlineKeyboardBuilder()
        .callback(text="Да", payload="yes")
        .callback(text="Нет", payload="no")
        .adjust(2)
        .as_markup()
    )

    await message.answer("Подтвердить?", reply_markup=keyboard)
```

Следующий шаг: [обработка callback](callbacks.md).

## Полезные поля `Message`

| Поле | Назначение |
|---|---|
| `message.text` | Текст либо `None` |
| `message.message_id` | ID либо `None`, если `body` отсутствует |
| `message.chat_id` | ID группового чата/канала либо `None` |
| `message.user_id` | Пользователь для текущего контекста |
| `message.sender` | Отправитель либо `None` |
| `message.recipient` | Полная модель получателя MAX |
| `message.body.attachments` | Входящие attachments |

Полные поля и signatures shortcuts: [Message Reference](reference/message.md).
Все методы клиента: [Bot Reference](reference/bot.md).

