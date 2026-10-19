# Комментарии

Comment API работает с комментарием к сообщению/посту, идентифицированному
`message_id`.

## Создать комментарий

```python
from aiomax2 import Bot, TextFormat


async def create_comment(bot: Bot, message_id: str) -> None:
    comment = await bot.send_comment(
        message_id,
        "**Новый комментарий**",
        format=TextFormat.MARKDOWN,
    )

    print(comment.body.mid, comment.body.text)
```

`send_comment()` возвращает `CommentMessage`. В актуальном MAX
`NewCommentBody` не содержит attachments и `notify`; compatibility-аргумент
`notify` устарел, игнорируется и не попадает в wire JSON.

## Получить комментарии

```python
async def read_comments(bot: Bot, message_id: str, comment_id: str) -> None:
    comments = await bot.get_comments(
        message_id,
        count=50,
    )

    selected = await bot.get_comments(
        message_id,
        comment_ids=["comment.1", "comment.2"],
    )

    comment = await bot.get_comment(message_id, comment_id)
    print(comments, selected, comment)
```

## Изменить и удалить

```python
async def update_comment(bot: Bot, message_id: str, comment_id: str) -> None:
    await bot.edit_comment(
        message_id,
        comment_id,
        text="Исправленный текст",
    )

    await bot.delete_comment(message_id, comment_id)
```

## Comment update events

MAX update contract использует обычный `Message` для создания и изменения
комментария:

```python
from aiomax2.types import CommentRemovedUpdate, Message


@router.comment_created()
async def created(message: Message) -> None:
    print(message.message_id, message.text)


@router.comment_edited()
async def edited(message: Message) -> None:
    print(message.message_id, message.text)


@router.comment_removed()
async def removed(update: CommentRemovedUpdate) -> None:
    print(update.message_id, update.post_id)
```

Не смешивайте event object `Message` с `CommentMessage`, возвращаемым
low-level comment methods. Полная карта событий: [Все события](events.md).

Сигнатуры методов: [Bot Reference](reference/bot.md). Форматирование
комментариев имеет ограничения MAX, описанные на странице
[Форматирование](formatting.md).

