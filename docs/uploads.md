# Фото и файлы

Сначала загрузите файл, затем прикрепите его к сообщению:

```python
from aiomax2 import Bot, Router
from aiomax2.filters import Command
from aiomax2.types import Message

router = Router()


@router.message(Command("photo"))
async def photo(message: Message, bot: Bot) -> None:
    image = await bot.upload_image("photo.png")
    await message.answer("Вот фото", attachments=[image])
```

| Метод | Ограничение MAX |
|---|---|
| `upload_image()` | До 50 МБ и 7680×7680 пикселей |
| `upload_video()` | До 250 МБ |
| `upload_audio()` | До 256 МБ или 60 минут |
| `upload_file()` | До 4 ГБ |

Результат загрузки можно использовать повторно, например разослать одно фото в
несколько чатов.

## Файл из памяти

Вместо пути можно передать `bytes` или открытый файл. Имя в этом случае
обязательно:

```python
async def send_report(bot: Bot, chat_id: int, content: bytes) -> None:
    report = await bot.upload_file(
        content,
        filename="report.csv",
        content_type="text/csv",
    )
    await bot.send_message("Отчёт за день", chat_id=chat_id, attachments=[report])
```

## Что можно отправить вместе

| Вложение | С чем сочетается |
|---|---|
| Фото и видео | Друг с другом и с клавиатурой, всего до 12 вложений |
| Аудио, стикер | Только по одному, без других вложений и клавиатуры |
| Файл | Один файл и клавиатура |
| Контакт | Один контакт и клавиатура из одной кнопки |

Другое сочетание библиотека отклонит до отправки.

## Контакт, геопозиция, стикер

Их загружать не нужно:

```python
from aiomax2.types import (
    ContactAttachmentRequest,
    ContactAttachmentRequestPayload,
    LocationAttachmentRequest,
    StickerAttachmentPayload,
    StickerAttachmentRequest,
)


async def send_other(message: Message) -> None:
    contact = ContactAttachmentRequest(
        payload=ContactAttachmentRequestPayload(name="Поддержка", contact_id=100)
    )
    location = LocationAttachmentRequest(latitude=55.75, longitude=37.62)
    sticker = StickerAttachmentRequest(payload=StickerAttachmentPayload(code="код"))

    await message.answer(attachments=[contact])
    await message.answer(attachments=[location])
    await message.answer(attachments=[sticker])
```

## Принять вложение { #incoming }

```python
from aiomax2.types import FileAttachment, PhotoAttachment


@router.message()
async def incoming(message: Message) -> None:
    attachments = (message.body.attachments if message.body else None) or []
    for attachment in attachments:
        if isinstance(attachment, PhotoAttachment):
            await message.answer(f"Фото: {attachment.payload.url}")
        elif isinstance(attachment, FileAttachment):
            await message.answer(f"Файл {attachment.filename}, {attachment.size} байт")
```

Ссылки на видео можно узнать по токену вложения:
`await bot.get_video_attachment_details(token)`.

## Если файл ещё обрабатывается

После загрузки MAX может не сразу подготовить файл и ответить
`attachment.not.ready`. Библиотека сама повторит отправку до трёх раз: через
0,5, 1 и 2 секунды. Для больших видео этого может не хватить, тогда увеличьте
число попыток:

```python
import os


def create_bot() -> Bot:
    return Bot(
        os.environ["MAX_BOT_TOKEN"],
        timeout=300,
        attachment_retries=6,
    )
```

`timeout` — это время на один запрос в секундах, включая саму загрузку. По
умолчанию 30.

Если соединение оборвалось во время загрузки, автоматического повтора не будет.
Вызовите метод ещё раз.
