# Чаты и участники

Методы этого раздела работают с группами и каналами. Для большинства из них
бот должен быть администратором с нужным правом.

## Информация о чате

```python
from aiomax2 import Bot


async def show_chat(bot: Bot, chat_id: int) -> None:
    chat = await bot.get_chat(chat_id)
    print(chat.title, chat.type, chat.participants_count)

    await bot.edit_chat(chat_id, title="Новое название", description="Описание")
```

Получить список всех чатов нельзя: такого метода в MAX больше нет.
[Сохраняйте `chat_id`](events.md), когда бота добавляют в чат.

## «Печатает…» и другие действия

```python
from aiomax2.enums import SenderAction


async def typing(bot: Bot, chat_id: int) -> None:
    await bot.send_action(chat_id, SenderAction.TYPING_ON)
```

Есть также `SENDING_PHOTO`, `SENDING_VIDEO`, `SENDING_AUDIO`, `SENDING_FILE` и
`MARK_SEEN`.

## Закреплённое сообщение

```python
async def pin(bot: Bot, chat_id: int, message_id: str) -> None:
    await bot.pin_message(chat_id, message_id, notify=False)
    pinned = await bot.get_pinned_message(chat_id)
    print(pinned.text if pinned else "Ничего не закреплено")
    await bot.unpin_message(chat_id)
```

## Список участников

Участники приходят частями. `marker` указывает на следующую часть, а в конце
списка равен `None`:

```python
from collections.abc import AsyncIterator

from aiomax2.types import ChatMember


async def all_members(bot: Bot, chat_id: int) -> AsyncIterator[ChatMember]:
    marker: int | None = None
    while True:
        page = await bot.get_members(chat_id, marker=marker, count=100)
        for member in page.members:
            yield member
        if page.marker is None:
            return
        marker = page.marker
```

Проверить конкретных людей:

```python
async def is_member(bot: Bot, chat_id: int, user_id: int) -> bool:
    page = await bot.get_members(chat_id, user_ids=[user_id])
    return bool(page.members)
```

## Добавить и удалить

```python
async def manage_members(bot: Bot, chat_id: int) -> None:
    result = await bot.add_members(chat_id, [100, 200])
    for failure in result.failed_user_details or []:
        print(failure.error_code, failure.user_ids)

    await bot.remove_member(chat_id, 100)
    await bot.remove_member(chat_id, 200, block=True)  # и заблокировать
```

За один вызов можно добавить до 100 человек. Это работает в группах, но не в
каналах.

!!! warning "Метод ограничен"

    С 9 сентября 2026 года MAX ограничил добавление участников, но условия не
    описал. Всегда проверяйте `result.success` и `result.failed_user_details`.

## Администраторы

```python
from aiomax2.enums import ChatAdminPermission
from aiomax2.types import ChatAdmin


async def manage_admins(bot: Bot, chat_id: int) -> None:
    for admin in await bot.get_admins(chat_id):
        print(admin.full_name, admin.permissions)

    await bot.set_admins(
        chat_id,
        [
            ChatAdmin(
                user_id=100,
                permissions=[
                    ChatAdminPermission.WRITE,
                    ChatAdminPermission.PIN_MESSAGE,
                ],
            )
        ],
    )
    await bot.revoke_admin(chat_id, 100)
```

`set_admins()` заменяет права целиком, поэтому перечисляйте все нужные.
`revoke_admin()` снимает права, но оставляет человека в чате.

## Сам бот

```python
async def check_rights(bot: Bot, chat_id: int) -> None:
    me = await bot.get_membership(chat_id)
    if not me.is_admin:
        await bot.leave_chat(chat_id)
```
