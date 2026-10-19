# Filter `Command`

`Command` выбирает текстовые `Message`, начинающиеся с заданной команды:

```python
from aiomax2 import Router
from aiomax2.filters import Command, CommandObject
from aiomax2.types import Message

router = Router()


@router.message(Command("start"))
async def start(message: Message, command: CommandObject) -> None:
    await message.answer(f"Аргументы: {command.args!r}")
```

Для сообщения `/start 123` значение `command.args` равно `"123"`.

## Несколько команд

Один handler может принять несколько имён:

```python
@router.message(Command("help", "about"))
async def information(message: Message, command: CommandObject) -> None:
    await message.answer(f"Команда: {command.command}")
```

Специализированный `CommandStart()` эквивалентен `Command("start")`:

```python
from aiomax2.filters import CommandStart


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Start")
```

## `CommandObject`

Filter добавляет объект в context под именем `command`. Поэтому аргумент
handler должен называться `command`:

| Поле | Для `/start 123` |
|---|---|
| `command.prefix` | `"/"` |
| `command.command` | `"start"` |
| `command.args` | `"123"` |

Без аргументов `command.args` равен `None`.

## Поддерживаемые настройки

```python
# Собственный префикс
Command("help", prefix="!")

# Без учёта регистра: /START тоже подходит
Command("start", ignore_case=True)

# Имя с префиксом при конфигурации допустимо
Command("/start")
```

Текущая реализация намеренно компактна. Она не поддерживает regexp-команды,
bot mentions (`/start@bot`) или параметры aiogram вроде `ignore_mention` и
`magic`. Эти возможности нельзя считать доступными в aiomax2.

Команда должна быть непустой и не содержать whitespace. Аргументы пользователя
не включайте в имя filter:

```python
# Неправильно
Command("start 123")

# Правильно
Command("start")
```

## Регистрация через `register()`

```python
async def start(message: Message, command: CommandObject) -> None:
    await message.answer(command.args or "Без аргументов")


router.message.register(start, Command("start"))
```

См. также [Filters](filters.md), [Dependency Injection](dependency-injection.md)
и [Filters Reference](reference/filters.md).
