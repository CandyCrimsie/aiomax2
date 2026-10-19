# Dependency Injection

`aiomax2` подставляет аргументы handler, filter и middleware из context. Это
позволяет не хранить глобальные ссылки на `Bot`, `Dispatcher` или FSM:

```python
from aiomax2 import Bot
from aiomax2.filters import Command, CommandObject
from aiomax2.fsm import FSMContext
from aiomax2.types import Message


@router.message(Command("start"))
async def handler(
    message: Message,
    bot: Bot,
    state: FSMContext,
    command: CommandObject,
) -> None:
    await state.clear()
    await message.answer(f"args={command.args!r}; bot_id={bot.id}")
```

## Стандартные значения context

| Имя | Значение | Когда доступно |
|---|---|---|
| event-параметр (`message`, `callback_query`, …) | Объект выбранного observer | Всегда |
| `event` | Тот же event object | Всегда |
| `bot` | Текущий `Bot` | Всегда |
| `dispatcher` | Корневой `Dispatcher` | Всегда |
| `router` | Router, который сейчас маршрутизирует событие | Всегда |
| `update` / `event_update` | Исходный typed `Update` | Всегда |
| `state` | `FSMContext` | Если FSM не отключён |
| `raw_state` | Текущее имя state или `None` | Если FSM не отключён |
| `command` | `CommandObject` | После успешного `Command` |
| filter-produced values | Значения из `dict` filter | После этого filter |
| middleware data | Значения, записанные в `data` | После middleware |
| workflow data | Значения из `Dispatcher(...)`, `dispatcher[key]` или feed kwargs | По конфигурации |

Для конкретных observers context также содержит wire-имя события, например
`message_created`, `message_callback` или `user_added`.

## Исходный Update рядом с event object

Message handler обычно получает удобный `Message`, но envelope доступен
отдельно:

```python
from aiomax2.types import Message, MessageCreatedUpdate


@router.message()
async def handler(
    message: Message,
    event_update: MessageCreatedUpdate,
) -> None:
    print(message.text)
    print(event_update.timestamp, event_update.user_locale)
```

## Workflow data

Значения можно передать при создании Dispatcher:

```python
dispatcher = Dispatcher(repository=repository, settings=settings)
```

или добавить позже:

```python
dispatcher["repository"] = repository
```

Handler получает их по имени:

```python
@router.message()
async def handler(message: Message, repository: Repository) -> None:
    await repository.save(message)
```

Аннотация здесь помогает IDE, но пользовательские dependencies разрешаются по
имени ключа. Event object дополнительно может быть найден по совместимой
аннотации или как первый positional parameter.

## Данные из middleware

```python
class RequestIdMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        data["request_id"] = "generated-id"
        return await handler(event, data)


@router.message()
async def handler(message: Message, request_id: str) -> None:
    print(request_id)
```

Продолжение: [Middleware](middleware.md), [FSM](fsm.md),
[собственные filters](custom-filters.md).
