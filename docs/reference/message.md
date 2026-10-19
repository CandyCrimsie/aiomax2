# `Message` Reference

Message handlers получают bound `Message`, поэтому могут вызывать shortcuts:

```python
@router.message()
async def handler(message: Message) -> None:
    await message.answer("Ответ")
    await message.reply("Reply")
```

## Поля и convenience properties

| Поле | Тип | Назначение |
|---|---|---|
| `sender` | `User \| None` | Отправитель |
| `recipient` | `Recipient` | Получатель MAX |
| `timestamp` | `int` | Unix time |
| `link` | `LinkedMessage \| None` | Reply/forward link |
| `body` | `MessageBody \| None` | Текст, ID, attachments, markup |
| `stat` | `MessageStat \| None` | Статистика, если доступна |
| `url` | `str \| None` | Public URL, если доступен |
| `message_id` | `str \| None` | Convenience для `body.mid` |
| `text` | `str \| None` | Convenience для `body.text` |
| `chat_id` | `int \| None` | Convenience для recipient chat |
| `user_id` | `int \| None` | Пользователь текущего контекста |

## Shortcuts

| Метод | Возвращает | Назначение |
|---|---|---|
| `answer()` | `Message` | Отправить новое сообщение тому же target |
| `reply()` | `Message` | Ответить link-ом на текущий message |
| `edit_text()` | `bool` | Изменить текущее сообщение бота |
| `delete()` | `bool` | Удалить текущее сообщение бота |

Shortcuts требуют, чтобы объект был получен от bound `Bot`. Для ручной модели
без bind будет выброшен `BotNotBoundError`.

Практика: [Сообщения](../messages.md). Low-level API:
[Bot Reference](bot.md).

::: aiomax2.types.Message
    options:
      members_order: source
      show_bases: false
      show_source: false

