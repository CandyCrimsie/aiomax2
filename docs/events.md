# Все handlers и события

Эта страница отвечает на два вопроса: какой observer использовать и какой
объект получит handler. Для большинства ботов достаточно
`router.message()` и `router.callback_query()`.

```python
from aiomax2 import Router

router = Router()
```

## Полная таблица observers

| Что произошло | Handler | Получает | MAX `update_type` | Полезные поля |
|---|---|---|---|---|
| Получено сообщение | `@router.message()` | `Message` | `message_created` | `text`, `message_id`, `chat_id`, `user_id`, `sender` |
| Нажата callback-кнопка | `@router.callback_query()` | `CallbackQuery` | `message_callback` | `callback_id`, `payload`, `user`, `message` |
| Сообщение изменено | `@router.message_edited()` | `Message` | `message_edited` | `text`, `message_id`, `chat_id` |
| Сообщение удалено | `@router.message_removed()` | `MessageRemovedUpdate` | `message_removed` | `message_id`, `chat_id`, `user_id` |
| Комментарий создан | `@router.comment_created()` | `Message` | `comment_created` | `message_id`, `text`, `chat_id` |
| Комментарий изменён | `@router.comment_edited()` | `Message` | `comment_edited` | `message_id`, `text`, `chat_id` |
| Комментарий удалён | `@router.comment_removed()` | `CommentRemovedUpdate` | `comment_removed` | `message_id`, `post_id`, `chat_id`, `user_id` |
| Бот добавлен в чат | `@router.bot_added()` | `BotAddedToChatUpdate` | `bot_added` | `chat_id`, `user`, `is_channel` |
| Бот удалён из чата | `@router.bot_removed()` | `BotRemovedFromChatUpdate` | `bot_removed` | `chat_id`, `user`, `is_channel` |
| Пользователь добавлен | `@router.user_added()` | `UserAddedToChatUpdate` | `user_added` | `chat_id`, `user`, `inviter_id` |
| Пользователь удалён | `@router.user_removed()` | `UserRemovedFromChatUpdate` | `user_removed` | `chat_id`, `user`, `admin_id` |
| Пользователь запустил бота | `@router.bot_started()` | `BotStartedUpdate` | `bot_started` | `chat_id`, `user`, `payload`, `user_locale` |
| Пользователь остановил бота | `@router.bot_stopped()` | `BotStoppedUpdate` | `bot_stopped` | `chat_id`, `user`, `user_locale` |
| История диалога очищена | `@router.dialog_cleared()` | `DialogClearedUpdate` | `dialog_cleared` | `chat_id`, `user` |
| Диалог удалён | `@router.dialog_removed()` | `DialogRemovedUpdate` | `dialog_removed` | `chat_id`, `user` |
| Диалог заглушён | `@router.dialog_muted()` | `DialogMutedUpdate` | `dialog_muted` | `chat_id`, `user`, `muted_until` |
| Заглушение снято | `@router.dialog_unmuted()` | `DialogUnmutedUpdate` | `dialog_unmuted` | `chat_id`, `user` |
| Изменено название чата | `@router.chat_title_changed()` | `ChatTitleChangedUpdate` | `chat_title_changed` | `chat_id`, `title`, `user` |
| Изменены права бота | `@router.bot_admin_permissions_changed()` | `BotAdminPermissionsChangedUpdate` | `bot_admin_permissions_changed` | `chat_id`, `bot_id`, `is_admin`, `permissions` |
| Любой typed/unknown update | `@router.update()` | `Update` или подкласс | любое | `update_type`, `timestamp` |

Aliases:

```python
router.message is router.message_created
router.callback_query is router.message_callback
```

## Сообщения

```python
from aiomax2.types import Message, MessageRemovedUpdate


@router.message()
async def created(message: Message) -> None:
    await message.answer(f"Получено: {message.text!r}")


@router.message_edited()
async def edited(message: Message) -> None:
    print("edited", message.message_id, message.text)


@router.message_removed()
async def removed(update: MessageRemovedUpdate) -> None:
    print("removed", update.message_id, update.chat_id, update.user_id)
```

Removed event не содержит полноценный `Message`, поэтому shortcuts
`answer()` / `reply()` у него отсутствуют.

## Callback

```python
from aiomax2 import F
from aiomax2.types import CallbackQuery


@router.callback_query(F.payload == "confirm")
async def callback(callback_query: CallbackQuery) -> None:
    print(callback_query.user.user_id)
    await callback_query.answer(text="Подтверждено")
```

`callback_query.message` имеет тип `Message | None`: исходное сообщение могло
стать недоступным. Полный flow с клавиатурой: [Callback](callbacks.md).

## Комментарии

```python
from aiomax2.types import CommentRemovedUpdate, Message


@router.comment_created()
async def comment_created(message: Message) -> None:
    print("created", message.message_id, message.text)


@router.comment_edited()
async def comment_edited(message: Message) -> None:
    print("edited", message.message_id, message.text)


@router.comment_removed()
async def comment_removed(update: CommentRemovedUpdate) -> None:
    print("removed", update.message_id, update.post_id)
```

MAX update contract использует `Message` для создания/изменения комментария.
Ответы comment API используют отдельный `CommentMessage`.

## Бот в чате

```python
from aiomax2.types import BotAddedToChatUpdate, BotRemovedFromChatUpdate


@router.bot_added()
async def bot_added(update: BotAddedToChatUpdate) -> None:
    # Для каналов MAX не передаёт user
    user_id = update.user.user_id if update.user is not None else None
    print(update.chat_id, user_id, update.is_channel)


@router.bot_removed()
async def bot_removed(update: BotRemovedFromChatUpdate) -> None:
    print(update.chat_id, update.is_channel)
```

Поле `user` в этих двух событиях равно `None` для каналов: MAX перестал
передавать его в `bot_added` с ноября, а в `bot_removed` с декабря 2026 года.

## Участники чата

```python
from aiomax2.types import UserAddedToChatUpdate, UserRemovedFromChatUpdate


@router.user_added()
async def user_added(update: UserAddedToChatUpdate) -> None:
    print(update.chat_id, update.user.user_id, update.inviter_id)


@router.user_removed()
async def user_removed(update: UserRemovedFromChatUpdate) -> None:
    print(update.chat_id, update.user.user_id, update.admin_id)
```

`inviter_id` и `admin_id` могут быть `None`.

## Запуск и остановка бота

```python
from aiomax2.types import BotStartedUpdate, BotStoppedUpdate


@router.bot_started()
async def bot_started(update: BotStartedUpdate) -> None:
    print(update.chat_id, update.user.user_id, update.payload)


@router.bot_stopped()
async def bot_stopped(update: BotStoppedUpdate) -> None:
    print(update.chat_id, update.user.user_id)
```

`BotStartedUpdate.payload` — start payload MAX, если он был передан.

## События диалога

```python
from aiomax2.types import (
    DialogClearedUpdate,
    DialogMutedUpdate,
    DialogRemovedUpdate,
    DialogUnmutedUpdate,
)


@router.dialog_cleared()
async def cleared(update: DialogClearedUpdate) -> None:
    print(update.chat_id)


@router.dialog_removed()
async def removed_dialog(update: DialogRemovedUpdate) -> None:
    print(update.chat_id)


@router.dialog_muted()
async def muted(update: DialogMutedUpdate) -> None:
    print(update.chat_id, update.muted_until)


@router.dialog_unmuted()
async def unmuted(update: DialogUnmutedUpdate) -> None:
    print(update.chat_id)
```

## Название чата и права бота

```python
from aiomax2.types import (
    BotAdminPermissionsChangedUpdate,
    ChatTitleChangedUpdate,
)


@router.chat_title_changed()
async def title_changed(update: ChatTitleChangedUpdate) -> None:
    print(update.chat_id, update.title, update.user.user_id)


@router.bot_admin_permissions_changed()
async def permissions_changed(
    update: BotAdminPermissionsChangedUpdate,
) -> None:
    print(update.chat_id, update.bot_id, update.is_admin, update.permissions)
```

!!! note

    `bot_admin_permissions_changed` поддерживается Webhook, но в текущем MAX
    не доставляется через Long Polling.

## Общий `router.update`

```python
from aiomax2.types import Update


def unknown_only(update: Update) -> bool:
    return type(update) is Update


@router.update(unknown_only)
async def unknown(update: Update) -> None:
    print("Unknown MAX update", update.update_type)
```

!!! warning

    `router.update()` не является пассивным logger. Если его handler обработал
    событие, конкретный observer этого router больше не запускается. Для
    сквозного logging используйте outer [middleware](middleware.md).

Unknown `update_type` сохраняется как generic `Update`, включая дополнительные
поля. Это обеспечивает forward compatibility.

## Wire update и event object

Handler сообщения получает `Message`, а исходный envelope остаётся доступен
через `event_update` / `update`:

```python
from aiomax2.types import Message, MessageCreatedUpdate


@router.message()
async def handler(
    message: Message,
    event_update: MessageCreatedUpdate,
) -> None:
    print(message.text, event_update.timestamp)
```

См. [Dependency Injection](dependency-injection.md),
[Updates Reference](reference/updates.md) и [Message Reference](reference/message.md).
