# Filters: быстрый старт

Filter решает, должен ли конкретный handler получить событие. Вот основные
рецепты:

```python
from aiomax2 import F, Router
from aiomax2.filters import Command
from aiomax2.types import CallbackQuery, Message

router = Router()
ADMIN_ID = 123456


# Любое сообщение
@router.message()
async def any_message(message: Message) -> None: ...


# Команда
@router.message(Command("start"))
async def start(message: Message) -> None: ...


# Точный текст
@router.message(F.text == "hello")
async def hello(message: Message) -> None: ...


# Конкретный пользователь
@router.message(F.user_id == ADMIN_ID)
async def admin(message: Message) -> None: ...


# Callback
@router.callback_query(F.payload == "confirm")
async def confirm(callback: CallbackQuery) -> None: ...


# Несколько условий: логическое AND
@router.message(
    F.text.startswith("order:"),
    F.user_id == ADMIN_ID,
)
async def admin_order(message: Message) -> None: ...
```

## Какие filters встроены

| Задача | Инструмент | Подробнее |
|---|---|---|
| Команды `/start`, `/help` | `Command`, `CommandStart` | [Command](commands.md) |
| Поля и свойства event object | `F` | [Magic Filter](magic-filter.md) |
| Активное FSM state | `State` или `StateFilter` | [FSM](fsm.md) |
| Бизнес-логика | `Filter` или callable | [Собственные filters](custom-filters.md) |

## Как filters выполняются

Все filters одного handler выполняются слева направо как логическое `AND`:

```python
@router.message(F.text, F.user_id == ADMIN_ID)
async def admin_text(message: Message) -> None: ...
```

Если filter вернул `False`, проверка этого handler прекращается. Если filter
вернул `dict`, его значения добавляются в dependency context и доступны
следующим filters, middleware и handler.

Handler без filters принимает любое событие своего observer. Например,
`@router.message()` принимает текстовые сообщения и сообщения только с
attachments; перед чтением `message.text` учитывайте, что оно может быть
`None`.

## Filter для всего observer

Общее условие можно применить ко всем message handlers router:

```python
router.message.filter(F.chat_id == 100500)
```

Root filters выполняются до filters конкретного handler.

## Callable filters

Observer принимает обычную или асинхронную callable-функцию:

```python
from aiomax2.types import Message


def has_text(message: Message) -> bool:
    return message.text is not None


@router.message(has_text)
async def text_message(message: Message) -> None:
    await message.answer("Получен текст")
```

Для переиспользуемой логики используйте класс `Filter`:
[как написать собственный filter →](custom-filters.md).

## Регистрация без decorator

```python
async def hello(message: Message) -> None:
    await message.answer("Привет")


router.message.register(hello, F.text == "hello")
```

## Куда дальше

- [Command и `CommandObject`](commands.md)
- [Все операции `F`](magic-filter.md)
- [Собственные filters](custom-filters.md)
- [Filters API Reference](reference/filters.md)
