# `Bot` API Reference

`Bot` — асинхронный high-level клиент MAX API. Для первого запуска смотрите
[Первый бот](../quickstart.md), для прикладной работы —
[Сообщения](../messages.md), [Uploads](../uploads.md) и
[Чаты](../chats.md).

## Создание и lifecycle

```python
import os

from aiomax2 import Bot


async def inspect_bot() -> None:
    bot = Bot(os.environ["MAX_BOT_TOKEN"])
    try:
        me = await bot.get_my_info()
        print(me)
    finally:
        await bot.close()
```

Основные параметры конструктора:

| Параметр | Назначение |
|---|---|
| `token` | MAX bot token |
| `timeout` | Общий timeout HTTP request |
| `max_retries` | Retry budget transport для безопасных случаев |
| `rate_limit` | Process-local глобальный limiter |
| `ca_file` | Дополнительный CA bundle поверх системного trust store |
| `ssl_context` | Пользовательский проверяющий `SSLContext` |
| `verify_ssl` | `False` — явный небезопасный diagnostic mode |
| `session` | Пользовательская `aiohttp.ClientSession` |
| `attachment_retries` | Число retries для `attachment.not.ready` |

TLS-настройки подробно описаны в [руководстве по сертификатам](../certificates.md).

## Bot information

| Метод | Основные параметры | Возвращает | Назначение |
|---|---|---|---|
| `get_my_info()` | — | `BotInfo` | Информация о боте; заполняет `bot.id` |
| `edit_my_commands(commands)` | sequence или `None` | `list[BotCommand] \| None` | Заменить команды; `None` очищает список |

## Chats

| Метод | Основные параметры | Возвращает | Назначение |
|---|---|---|---|
| `get_chat()` | `chat_id` | `Chat` | Получить чат/канал |
| `edit_chat()` | `chat_id`, `icon`, `title`, `description`, `pin`, `notify` | `Chat` | Изменить чат |
| `send_action()` | `chat_id`, `action` | `bool` | Отправить действие бота |
| `get_pinned_message()` | `chat_id` | `Message \| None` | Получить закреплённое сообщение |
| `pin_message()` | `chat_id`, `message_id`, `notify` | `bool` | Закрепить сообщение |
| `unpin_message()` | `chat_id` | `bool` | Снять закрепление |

Примеры: [Чаты и участники](../chats.md).

## Members и admins

| Метод | Основные параметры | Возвращает | Назначение |
|---|---|---|---|
| `get_membership()` | `chat_id` | `ChatMember` | Участие текущего бота |
| `leave_chat()` | `chat_id` | `bool` | Покинуть чат |
| `get_admins()` | `chat_id` | `list[ChatMember]` | Получить admins |
| `set_admins()` | `chat_id`, `admins` | `bool` | Установить права перечисленных admins |
| `revoke_admin()` | `chat_id`, `user_id` | `bool` | Отозвать права admin |
| `get_members()` | `chat_id`, `user_ids`, `marker`, `count` | `ChatMembersList` | Получить страницу участников |
| `remove_member()` | `chat_id`, `user_id`, `block` | `bool` | Удалить/заблокировать участника |

## Messages

| Метод | Основные параметры | Возвращает | Назначение |
|---|---|---|---|
| `send_message()` | `text`, ровно один из `chat_id`/`user_id`, attachments, format | `Message` | Отправить сообщение |
| `edit_message()` | `message_id`, text/attachments/format | `bool` | Изменить сообщение бота |
| `delete_message()` | `message_id` | `bool` | Удалить сообщение бота |
| `get_message()` | `message_id` | `Message` | Получить одно сообщение |
| `get_messages()` | ровно один из `chat_id`/`message_ids`, pagination | `list[Message]` | Получить историю или выбранные сообщения |

`reply_markup` — convenience для MAX keyboard attachment. При edit
`attachments=[]` удаляет все вложения. Примеры: [Сообщения](../messages.md).

## Comments

| Метод | Основные параметры | Возвращает | Назначение |
|---|---|---|---|
| `get_comments()` | `message_id`, filters/pagination | `list[CommentMessage]` | Получить комментарии |
| `get_comment()` | `message_id`, `comment_id` | `CommentMessage` | Получить один комментарий |
| `send_comment()` | `message_id`, text/link/format | `CommentMessage` | Создать комментарий |
| `edit_comment()` | `message_id`, `comment_id`, text/link/format | `bool` | Изменить комментарий |
| `delete_comment()` | `message_id`, `comment_id` | `bool` | Удалить комментарий |

Примеры: [Комментарии](../comments.md).

## Callback answers

| Метод | Возвращает | Назначение |
|---|---|---|
| `answer_callback()` | `bool` | Ответить и вернуть только `success` |
| `answer_callback_result()` | `SimpleQueryResult` | Сохранить `success` и diagnostic `message` MAX |

Оба принимают `callback_id`, optional `notification` и изменение сообщения
через `message=` либо convenience-поля. Примеры: [Callback](../callbacks.md).

## Uploads и video

| Метод | Возвращает | Назначение |
|---|---|---|
| `get_upload_url(upload_type)` | `UploadEndpoint` | Low-level `POST /uploads` |
| `upload_media(...)` | `AttachmentRequest` | Общий multipart helper |
| `upload_image(...)` | `PhotoAttachmentRequest` | Загрузить image |
| `upload_video(...)` | `VideoAttachmentRequest` | Загрузить video |
| `upload_audio(...)` | `AudioAttachmentRequest` | Загрузить audio |
| `upload_file(...)` | `FileAttachmentRequest` | Загрузить file |
| `get_video_attachment_details(token)` | `VideoAttachmentDetails` | Получить video URLs и metadata |

Для `bytes` и file-like object требуется `filename`. Подробнее:
[Загрузка файлов](../uploads.md).

## Subscriptions и updates

| Метод | Возвращает | Назначение |
|---|---|---|
| `get_subscriptions()` | `list[Subscription]` | Текущие Webhook subscriptions |
| `subscribe()` | `bool` | Создать subscription на HTTPS URL |
| `unsubscribe()` | `bool` | Удалить subscription по URL |
| `get_updates()` | `UpdateList` | Один Long Polling request |

Обычному приложению удобнее использовать `Dispatcher.start_polling()` или
`Dispatcher.webhook_router()`. См. [Long Polling](../polling.md) и
[Webhook](../webhook.md).

## Low-level и ресурсы

| API | Назначение |
|---|---|
| `request(method, path, **kwargs)` | Прямой MAX API request с TLS, auth, limiter и error mapping |
| `close()` | Закрыть принадлежащие Bot HTTP sessions |
| `id` | ID после успешного `get_my_info()`, иначе `None` |

## Исключения

- Некорректные комбинации аргументов методов отклоняются `ValidationError`.
- Ошибки соединения и timeout представлены `NetworkError` и
  `RequestTimeoutError`.
- Ответы MAX с ошибкой представлены `MaxAPIError` и более конкретными
  подклассами, например `UnauthorizedError` или `RateLimitError`.

Полная иерархия и примеры обработки: [Ошибки](../errors.md) и
[Exceptions Reference](exceptions.md).

## Полная сигнатура

Ниже signatures генерируются непосредственно из текущего source code.

::: aiomax2.Bot
    options:
      members_order: source
      show_bases: false
      show_source: false

