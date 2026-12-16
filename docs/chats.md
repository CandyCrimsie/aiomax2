# Чаты и участники

Все операции выполняются через `Bot`. Для примеров нужен `chat_id` тестовой
группы или канала.

## Получить и изменить чат

```python
from aiomax2 import Bot


async def edit_chat(bot: Bot, chat_id: int) -> None:
    chat = await bot.get_chat(chat_id)
    print(chat.title, chat.participants_count, chat.status)

    await bot.edit_chat(
        chat_id,
        title="Новое название",
        description="Описание",
    )
```

## Отправить действие

```python
from aiomax2.enums import SenderAction


async def send_typing(bot: Bot, chat_id: int) -> None:
    await bot.send_action(chat_id, SenderAction.TYPING_ON)
```

Доступны значения `typing_on`, `sending_photo`, `sending_video`,
`sending_audio`, `sending_file`, `mark_seen`.

## Закреплённое сообщение

```python
async def manage_pin(bot: Bot, chat_id: int, message_id: str) -> None:
    pinned = await bot.get_pinned_message(chat_id)
    print(pinned)
    await bot.pin_message(chat_id, message_id, notify=True)
    await bot.unpin_message(chat_id)
```

## Участники

```python
async def list_members(bot: Bot, chat_id: int) -> None:
    page = await bot.get_members(chat_id, count=100)

    for member in page.members:
        print(member.user_id, member.full_name, member.is_admin)

    print("next marker", page.marker)
```

Можно запросить конкретных пользователей:

```python
async def selected_members(bot: Bot, chat_id: int) -> None:
    page = await bot.get_members(chat_id, user_ids=[100, 200])
    print(page.members)
```

Добавить до 100 пользователей в групповой чат (не в канал):

```python
async def add_members(bot: Bot, chat_id: int) -> None:
    result = await bot.add_members(chat_id, [100, 200])
    if not result.success:
        print(result.code, result.message)
    for failure in result.failed_user_details or []:
        print(failure.error_code, failure.user_ids)
```

Боту нужно право `add_remove_members`.

!!! warning

    С 9 сентября 2026 года MAX ограничил работу этого метода. Условия
    ограничения в документации не описаны, поэтому всегда проверяйте результат.

## Собственное участие бота

```python
async def inspect_and_leave(bot: Bot, chat_id: int) -> None:
    membership = await bot.get_membership(chat_id)
    print(membership.is_admin, membership.permissions)

    # Изменяющая состояние операция
    await bot.leave_chat(chat_id)
```

## Администраторы

```python
from aiomax2.enums import ChatAdminPermission
from aiomax2.types import ChatAdmin


async def manage_admins(bot: Bot, chat_id: int) -> None:
    admins = await bot.get_admins(chat_id)
    print(admins)

    await bot.set_admins(
        chat_id,
        [
            ChatAdmin(
                user_id=123,
                permissions=[ChatAdminPermission.WRITE],
            )
        ],
    )

    await bot.revoke_admin(chat_id, user_id=123)
```

`set_admins()` передаёт полный набор прав для перечисленных admins. Проверяйте
актуальные разрешения MAX и используйте отдельный тестовый чат.

## Удалить участника

```python
async def remove_member(bot: Bot, chat_id: int) -> None:
    await bot.remove_member(chat_id, user_id=123, block=False)
```

!!! danger

    `remove_member()`, `revoke_admin()` и `leave_chat()` меняют состояние
    реального чата. Не запускайте примеры с production ID без отдельного
    подтверждения.

Signatures и return types: [Bot Reference](reference/bot.md). Typed-модели:
[Types Reference](reference/types.md).

