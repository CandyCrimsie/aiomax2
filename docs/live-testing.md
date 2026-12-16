# Проверка на реальном MAX

Автоматические тесты не обращаются к MAX. Перед выпуском новой версии стоит
пройти этот список вручную: программа `examples/live_updates.py` показывает все
входящие события и даёт команды для проверки методов.

!!! danger "Только тестовые чаты"

    Заведите отдельного бота, группу, канал и учётные записи. Часть команд
    удаляет участников и снимает права.

## Запуск

Нужен публичный HTTPS-адрес, как для обычного [Webhook](webhook.md).

```bash
export MAX_BOT_TOKEN="..."
export MAX_WEBHOOK_BASE_URL="https://bot.example.ru"
export MAX_WEBHOOK_SECRET="replace-with-random-secret"

# Необязательно, для проверки загрузки:
export MAX_TEST_IMAGE="/path/to/image.png"
export MAX_TEST_FILE="/path/to/file.pdf"
export MAX_TEST_AUDIO="/path/to/audio.mp3"
export MAX_TEST_VIDEO="/path/to/video.mp4"

uvicorn examples.live_updates:app --host 127.0.0.1 --port 8000
```

Для каждого события в консоль выводится тип, класс, ID и содержимое. Токен и
секрет не печатаются.

## События

Проверка пройдена, если событие появилось в консоли, разобрано в указанный
класс и MAX не присылает его повторно.

| Событие | Что сделать | Класс |
|---|---|---|
| `message_created` | Написать боту | `Message` |
| `message_callback` | Отправить `/buttons` и нажать кнопку | `CallbackQuery` |
| `message_edited` | Изменить своё сообщение | `Message` |
| `message_removed` | Удалить своё сообщение | `MessageRemovedUpdate` |
| `comment_created` | Написать комментарий к посту в канале | `Message` |
| `comment_edited` | Изменить комментарий | `Message` |
| `comment_removed` | Удалить комментарий | `CommentRemovedUpdate` |
| `bot_added` | Добавить бота в группу и в канал | `BotAddedToChatUpdate` |
| `bot_removed` | Удалить бота оттуда | `BotRemovedFromChatUpdate` |
| `user_added` | Добавить участника | `UserAddedToChatUpdate` |
| `user_removed` | Удалить участника | `UserRemovedFromChatUpdate` |
| `bot_started` | Запустить бота | `BotStartedUpdate` |
| `bot_stopped` | Остановить бота в настройках | `BotStoppedUpdate` |
| `dialog_cleared` | Очистить историю диалога | `DialogClearedUpdate` |
| `dialog_removed` | Удалить диалог | `DialogRemovedUpdate` |
| `dialog_muted` | Выключить уведомления | `DialogMutedUpdate` |
| `dialog_unmuted` | Включить уведомления | `DialogUnmutedUpdate` |
| `chat_title_changed` | Переименовать группу | `ChatTitleChangedUpdate` |
| `bot_admin_permissions_changed` | Изменить права бота | `BotAdminPermissionsChangedUpdate` |

Действия самого бота событий о комментариях не создают, поэтому пишите их от
другого пользователя.

## Методы

| Команда | Что должно произойти |
|---|---|
| `/start`, `/reply`, `/edit`, `/delete` | Бот отвечает, меняет и удаляет своё сообщение |
| `/buttons`, `/builder` | Видны кнопки всех видов |
| `/fsm`, затем любой текст | Бот помнит шаг диалога |
| `/html`, `/markdown` | Текст отформатирован |
| `/me`, `/subscriptions` | Приходят данные бота и подписки |
| `/image`, `/file`, `/audio`, `/video_upload` | Приходит файл из `MAX_TEST_*` |
| `/ratelimit` | Три сообщения подряд доставлены без ошибок |
| `/request_contact`, `/clipboard` | Кнопки отправляют контакт и копируют текст |
| `/send_contact <user_id>`, `/sticker <code>` | Приходят контакт и стикер |
| `/chat`, `/action` | В группе: данные чата и «печатает…» |
| `/members`, `/admins` | Боту-администратору приходят списки |
| `/comments <post_id>` | Приходят комментарии к посту |
| `/video <video_token>` | Приходят размеры и длительность видео |

## Команды с последствиями

Выполняются, только если дописать `CONFIRM`:

```text
/pin <message_id> CONFIRM
/unpin CONFIRM
/remove_member <user_id> CONFIRM
/revoke_admin <user_id> CONFIRM
/leave_chat CONFIRM
```

`/leave_chat` выполняйте последней: бот покинет чат.
