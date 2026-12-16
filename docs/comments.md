# Комментарии

Бот может читать и писать комментарии к постам в каналах. Пост указывают по
`message_id`.

```python
from aiomax2 import Bot


async def comments(bot: Bot, post_id: str) -> None:
    comment = await bot.send_comment(post_id, "Спасибо за вопросы!")
    comment_id = comment.body.mid

    await bot.edit_comment(post_id, comment_id, text="Спасибо за ваши вопросы!")

    for item in await bot.get_comments(post_id, count=50):
        print(item.body.text)

    await bot.delete_comment(post_id, comment_id)
```

Вложения, клавиатуру, ссылки и упоминания в комментариях MAX не поддерживает.
Остальная [разметка](formatting.md) работает.

## Новые комментарии

```python
from aiomax2 import Router
from aiomax2.types import CommentRemovedUpdate, Message

router = Router()


@router.comment_created()
async def created(message: Message, bot: Bot) -> None:
    post_id = message.recipient.post_id
    if post_id is not None:
        await bot.send_comment(post_id, "Спасибо за комментарий!")


@router.comment_removed()
async def removed(event: CommentRemovedUpdate) -> None:
    print("Удалён комментарий", event.message_id, "к посту", event.post_id)
```

!!! warning "Отвечайте через `send_comment()`"

    Обработчик получает обычный `Message`, но `message.answer()` отправит
    сообщение в сам канал, а не комментарий к посту.
