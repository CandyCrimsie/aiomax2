# Все события

Обычно хватает двух событий: `router.message` для сообщений и
`router.callback_query` для нажатий на кнопки. Остальные пригодятся, когда бот
работает в группах и каналах.

| Что произошло | Декоратор | Что получает обработчик |
|---|---|---|
| Новое сообщение | `@router.message()` | `Message` |
| Нажата кнопка | `@router.callback_query()` | `CallbackQuery` |
| Сообщение изменено | `@router.message_edited()` | `Message` |
| Сообщение удалено | `@router.message_removed()` | `MessageRemovedUpdate` |
| **Диалог с ботом** | | |
| Пользователь запустил бота | `@router.bot_started()` | `BotStartedUpdate` |
| Пользователь остановил бота | `@router.bot_stopped()` | `BotStoppedUpdate` |
| История очищена | `@router.dialog_cleared()` | `DialogClearedUpdate` |
| Диалог удалён | `@router.dialog_removed()` | `DialogRemovedUpdate` |
| Уведомления выключены | `@router.dialog_muted()` | `DialogMutedUpdate` |
| Уведомления включены | `@router.dialog_unmuted()` | `DialogUnmutedUpdate` |
| **Группы и каналы** | | |
| Бота добавили | `@router.bot_added()` | `BotAddedToChatUpdate` |
| Бота удалили | `@router.bot_removed()` | `BotRemovedFromChatUpdate` |
| Добавлен участник | `@router.user_added()` | `UserAddedToChatUpdate` |
| Удалён участник | `@router.user_removed()` | `UserRemovedFromChatUpdate` |
| Изменилось название | `@router.chat_title_changed()` | `ChatTitleChangedUpdate` |
| Изменились права бота | `@router.bot_admin_permissions_changed()` | `BotAdminPermissionsChangedUpdate` |
| **Комментарии к постам** | | |
| Новый комментарий | `@router.comment_created()` | `Message` |
| Комментарий изменён | `@router.comment_edited()` | `Message` |
| Комментарий удалён | `@router.comment_removed()` | `CommentRemovedUpdate` |

Имя декоратора совпадает с `update_type` в MAX. Исключений два:
`router.message` соответствует `message_created`, а `router.callback_query` —
`message_callback`. Полные имена тоже работают.

Все поля перечислены в [справочнике типов](reference/types.md#updates).

## Запуск бота и стартовая ссылка

`bot_started` приходит, когда пользователь нажимает кнопку запуска. Если он
перешёл по ссылке вида `https://max.ru/<имя_бота>?start=promo42`, значение
после `start=` окажется в `payload`:

```python
from aiomax2 import Bot, Router
from aiomax2.types import BotStartedUpdate

router = Router()


@router.bot_started()
async def started(event: BotStartedUpdate, bot: Bot) -> None:
    text = f"Промокод {event.payload}" if event.payload else "Добро пожаловать!"
    await bot.send_message(text, user_id=event.user.user_id)
```

У этого события нет метода `answer()`, поэтому ответ отправляют через `bot`.
Метод есть только у `Message` и `CallbackQuery`.

## Бот в группе или канале

```python
from aiomax2.types import BotAddedToChatUpdate, UserAddedToChatUpdate


@router.bot_added()
async def added(event: BotAddedToChatUpdate) -> None:
    who = event.user.full_name if event.user else "неизвестно"
    print(f"Чат {event.chat_id}, добавил: {who}")


@router.user_added()
async def welcome(event: UserAddedToChatUpdate, bot: Bot) -> None:
    await bot.send_message(
        f"Добро пожаловать, {event.user.first_name}!",
        chat_id=event.chat_id,
    )
```

В `bot_added` и `bot_removed` поле `user` для каналов равно `None`: MAX его не
передаёт.

Метода, который вернул бы список всех чатов бота, в MAX нет. Если он вам нужен,
сохраняйте `chat_id` из `bot_added` и убирайте его по `bot_removed`.

## Права администратора

`bot_admin_permissions_changed` MAX присылает только через
[Webhook](webhook.md). При Long Polling этого события не будет.

## Любое событие

`router.update()` принимает события всех типов, включая те, о которых
библиотека ещё не знает. Они приходят как базовый `Update`, а незнакомые поля
сохраняются:

```python
from aiomax2.types import Update


def is_unknown(update: Update) -> bool:
    return type(update) is Update


@router.update(is_unknown)
async def unknown(update: Update) -> None:
    print("Новый тип события:", update.update_type)
```

!!! warning "Это не способ логировать всё подряд"

    Если `router.update()` обработал событие, обработчики конкретных типов уже
    не сработают. Для логов используйте [middleware](middleware.md).

`router.update()` не влияет на список событий, которые запрашивает бот. Если
кроме него есть другие обработчики, перечислите нужные типы явно в
[`allowed_updates`](polling.md) или [`update_types`](webhook.md).

## Исходное событие

`Message` и `CallbackQuery` — это содержимое события. Если нужны поля самого
события, например язык пользователя, запросите аргумент `event_update`:

```python
from aiomax2.types import Message, MessageCreatedUpdate


@router.message()
async def with_locale(message: Message, event_update: MessageCreatedUpdate) -> None:
    print(event_update.user_locale)
```
