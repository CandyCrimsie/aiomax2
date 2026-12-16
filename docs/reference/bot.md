# Методы Bot

`Bot` — клиент MAX API. Таблицы помогают найти нужный метод, а полные сигнатуры
[собраны ниже](#signatures).

```python
import os

from aiomax2 import Bot


async def main() -> None:
    async with Bot(os.environ["MAX_BOT_TOKEN"]) as bot:
        print(await bot.get_my_info())
```

Без `async with` закройте соединения сами: `await bot.close()`. При Long
Polling это делает `Dispatcher`.

## Параметры

| Параметр | По умолчанию | Назначение |
|---|---|---|
| `token` | — | Токен бота |
| `timeout` | `30.0` | Время на один запрос, в секундах |
| `max_retries` | `3` | [Повторы](../errors.md) при сбоях |
| `rate_limit` | `30` | Запросов в секунду |
| `ca_file` | `None` | Файл с [сертификатами](../certificates.md) |
| `ssl_context` | `None` | Свой `SSLContext` вместо `ca_file` |
| `verify_ssl` | `True` | `False` отключает проверку сертификата |
| `session` | `None` | Своя `aiohttp.ClientSession`. Закрываете её вы |
| `attachment_retries` | `3` | Повторы, пока [файл обрабатывается](../uploads.md) |
| `attachment_retry_base_delay` | `0.5` | Первая пауза перед таким повтором |
| `base_url` | `https://platform-api2.max.ru` | Адрес API |

`bot.id` и `bot.username` заполняются после `get_my_info()`.

## Сообщения

Руководства: [Сообщения](../messages.md), [Кнопки](../keyboards.md).

| Метод | Что делает | Возвращает |
|---|---|---|
| `send_message()` | Отправляет сообщение | `Message` |
| `edit_message()` | Изменяет | `bool` |
| `delete_message()` | Удаляет | `bool` |
| `get_message()` | Получает одно | `Message` |
| `get_messages()` | Получает историю или сообщения по ID | `list[Message]` |
| `answer_callback()` | Отвечает на нажатие кнопки | `bool` |
| `answer_callback_result()` | То же, но с причиной отказа | `SimpleQueryResult` |

## Файлы

Руководство: [Фото и файлы](../uploads.md).

| Метод | Что делает | Возвращает |
|---|---|---|
| `upload_image()` | Загружает фото | `PhotoAttachmentRequest` |
| `upload_video()` | Загружает видео | `VideoAttachmentRequest` |
| `upload_audio()` | Загружает аудио | `AudioAttachmentRequest` |
| `upload_file()` | Загружает файл | `FileAttachmentRequest` |
| `upload_media()` | Загружает файл указанного типа | `AttachmentRequest` |
| `get_upload_url()` | Получает адрес для загрузки | `UploadEndpoint` |
| `get_video_attachment_details()` | Получает ссылки на видео | `VideoAttachmentDetails` |

## Чаты

Руководство: [Чаты и участники](../chats.md).

| Метод | Что делает | Возвращает |
|---|---|---|
| `get_chat()` | Получает чат | `Chat` |
| `edit_chat()` | Меняет название, описание, иконку | `Chat` |
| `send_action()` | Показывает «печатает…» | `bool` |
| `get_pinned_message()` | Получает закреплённое сообщение | `Message` или `None` |
| `pin_message()` | Закрепляет сообщение | `bool` |
| `unpin_message()` | Открепляет сообщение | `bool` |
| `get_members()` | Получает участников | `ChatMembersList` |
| `add_members()` | Добавляет участников | `ModifyMembersResult` |
| `remove_member()` | Удаляет участника | `bool` |
| `get_admins()` | Получает администраторов | `list[ChatMember]` |
| `set_admins()` | Назначает администраторов | `bool` |
| `revoke_admin()` | Снимает права администратора | `bool` |
| `get_membership()` | Показывает права бота в чате | `ChatMember` |
| `leave_chat()` | Выходит из чата | `bool` |

## Комментарии

Руководство: [Комментарии](../comments.md).

| Метод | Что делает | Возвращает |
|---|---|---|
| `send_comment()` | Пишет комментарий | `CommentMessage` |
| `edit_comment()` | Изменяет | `bool` |
| `delete_comment()` | Удаляет | `bool` |
| `get_comment()` | Получает один | `CommentMessage` |
| `get_comments()` | Получает список | `list[CommentMessage]` |

## Бот и события

| Метод | Что делает | Возвращает |
|---|---|---|
| `get_my_info()` | Получает данные бота | `BotInfo` |
| `edit_my_commands()` | Задаёт [меню команд](../filters.md#command). `None` очищает | `list[BotCommand]` или `None` |
| `subscribe()` | Включает [Webhook](../webhook.md) | `bool` |
| `unsubscribe()` | Отключает Webhook | `bool` |
| `get_subscriptions()` | Показывает подписки | `list[Subscription]` |
| `get_updates()` | Один запрос [Long Polling](../polling.md) | `UpdateList` |
| `request()` | Любой запрос к MAX API | JSON |
| `close()` | Закрывает соединения | `None` |

## Сигнатуры { #signatures }

::: aiomax2.Bot
    options:
      members_order: source
      show_bases: false
      show_root_heading: false
      filters: ["!^_", "^__init__$", "!^token$", "!^transport$", "!^attachment_retr"]
