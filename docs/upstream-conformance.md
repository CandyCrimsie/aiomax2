# Соответствие MAX API

Библиотека сверена с официальными источниками **16 декабря 2026 года**:

| Источник | Версия |
|---|---|
| [OpenAPI-схема](https://github.com/max-messenger/api-schema) | `0.0.34`, коммит `0016ff3` |
| [Go SDK](https://github.com/max-messenger/max-bot-api-client-go), ветка `v2` | коммит `b85ecfb` |
| Go SDK, ветка `v3` (предварительная) | коммит `1e40528` |
| [История изменений API](https://dev.max.ru/docs-api/changelog-api/) | на дату сверки |

Если источники расходятся, в первую очередь учитывается проверенное поведение
MAX и схема, затем документация и Go SDK.

## Покрытие

Поддержаны все 19 типов событий и все методы схемы:

| Метод MAX | Метод `Bot` |
|---|---|
| `GET /me` | `get_my_info` |
| `PATCH /me/commands` | `edit_my_commands` |
| `GET /chats/{chatId}` | `get_chat` |
| `PATCH /chats/{chatId}` | `edit_chat` |
| `POST /chats/{chatId}/actions` | `send_action` |
| `GET /chats/{chatId}/pin` | `get_pinned_message` |
| `PUT /chats/{chatId}/pin` | `pin_message` |
| `DELETE /chats/{chatId}/pin` | `unpin_message` |
| `GET /chats/{chatId}/members` | `get_members` |
| `POST /chats/{chatId}/members` | `add_members` |
| `DELETE /chats/{chatId}/members` | `remove_member` |
| `GET /chats/{chatId}/members/me` | `get_membership` |
| `DELETE /chats/{chatId}/members/me` | `leave_chat` |
| `GET /chats/{chatId}/members/admins` | `get_admins` |
| `POST /chats/{chatId}/members/admins` | `set_admins` |
| `DELETE /chats/{chatId}/members/admins/{userId}` | `revoke_admin` |
| `GET /messages` | `get_messages` |
| `POST /messages` | `send_message` |
| `PUT /messages` | `edit_message` |
| `DELETE /messages` | `delete_message` |
| `GET /messages/{messageId}` | `get_message` |
| `GET`, `POST`, `PUT`, `DELETE` для комментариев | `get_comments`, `get_comment`, `send_comment`, `edit_comment`, `delete_comment` |
| `GET /videos/{videoToken}` | `get_video_attachment_details` |
| `POST /answers` | `answer_callback`, `answer_callback_result` |
| `POST /uploads` | `get_upload_url`, `upload_*` |
| `GET /subscriptions` | `get_subscriptions` |
| `POST /subscriptions` | `subscribe` |
| `DELETE /subscriptions` | `unsubscribe` |
| `GET /updates` | `get_updates` |

Загрузка файлов по частям пока не реализована: файл отправляется целиком.

Формат запросов и разбор ответов проверяются автоматическими тестами. Это не
заменяет [проверку на реальном MAX](live-testing.md).

## Чего нет намеренно

- **`GET /chats`** — MAX не поддерживает его с июня 2026 года.
- **`DELETE /chats/{chatId}` и `PATCH /me`** — остались только в Go SDK v2, из
  схемы и v3 удалены.
- **`version` и `self_signed_cert`** в подписке — удалены из схемы.
- **`BotInfo.is_official`** — есть только в Go SDK v2.

## Отличия от схемы

- `user` в `bot_added` и `bot_removed` необязателен: для каналов MAX его больше
  не передаёт, хотя в схеме он остался.
- `VideoAttachment.video_type` и `AudioAttachment.duration` взяты из Go SDK. В
  схеме их нет, поэтому значение может быть `None`.
- Неизвестный тип события разбирается как базовый `Update`.
- `User.name` устарело, но MAX его ещё присылает. Используйте `first_name`,
  `last_name` или `full_name`.
- `notify` в методах комментариев игнорируется: в схеме его нет. Параметр
  оставлен для совместимости и вызывает `DeprecationWarning`.

## Отличия от Go SDK

- Токен добавляется к загрузке фото, как требует документация MAX. Для видео,
  аудио и файлов он на сервер загрузки не передаётся.
- Если в данных мини-приложения параметр повторяется, проверка подписи не
  проходит. Go SDK берёт первое значение.
- В FSM пользователь при нажатии кнопки — тот, кто её нажал.
- Встроены лимиты запросов и проверка сочетаний вложений.
