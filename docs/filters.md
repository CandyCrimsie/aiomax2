# Фильтры

Фильтр решает, получит ли обработчик событие. Фильтры перечисляют в скобках
декоратора, и пропустить событие должны все:

```python
from aiomax2 import F, Router
from aiomax2.filters import Command
from aiomax2.types import CallbackQuery, Message

router = Router()


@router.message(Command("ban"), F.user_id == 100)
async def ban(message: Message) -> None:
    await message.answer("Готово")
```

| Нужно проверить | Используйте |
|---|---|
| Команду `/start` | [`Command`](#command) |
| Текст, автора, чат, данные кнопки | [`F`](#f) |
| Шаг диалога | [состояние FSM](fsm.md) |
| Что-то сложнее | [свой фильтр](#custom) |

## Команды { #command }

```python
from aiomax2.filters import CommandObject


@router.message(Command("find"))
async def find(message: Message, command: CommandObject) -> None:
    if command.args is None:
        await message.answer("Напишите, что искать: /find кофе")
        return
    await message.answer(f"Ищу: {command.args}")
```

Если фильтр сработал, обработчик может запросить аргумент `command`. Он
обязательно должен называться именно так.

| Сообщение | `command` | `args` | `params` | `mention` |
|---|---|---|---|---|
| `/find` | `find` | `None` | `()` | `None` |
| `/find кофе` | `find` | `кофе` | `()` | `None` |
| `/find:city,10 кофе` | `find` | `кофе` | `("city", "10")` | `None` |
| `@my_bot /find кофе` | `find` | `кофе` | `()` | `my_bot` |

Настройки:

```python
Command("help", "about")  # любая из команд
Command("start", ignore_case=True)  # подойдёт и /START
Command("help", prefix="!")  # !help
```

`CommandStart()` — короткая запись `Command("start")`.

!!! tip "Несколько ботов в одной группе"

    Вызовите при запуске `await bot.get_my_info()`. После этого бот знает своё
    имя и пропускает команды, адресованные другому: `@other_bot /start`.

Чтобы команды появились в меню бота, передайте их в MAX:

```python
from aiomax2 import Bot
from aiomax2.types import BotCommand


async def setup_commands(bot: Bot) -> None:
    await bot.edit_my_commands(
        [
            BotCommand(name="start", description="Начать"),
            BotCommand(name="help", description="Помощь"),
        ]
    )
```

## Условия F { #f }

`F` описывает условие на поля события. `F.text` для сообщения — это
`message.text`, а `F.payload` для кнопки — `callback.payload`:

```python
@router.message(F.text == "Привет")
async def hello(message: Message) -> None: ...


@router.callback_query(F.payload.startswith("order:"))
async def order_button(callback: CallbackQuery) -> None: ...


@router.message(F.recipient.chat_type == "dialog")
async def private(message: Message) -> None: ...
```

| Условие | Запись |
|---|---|
| Поле заполнено | `F.text` |
| Поле пустое | `~F.text` |
| Сравнение | `F.user_id == 100`, `F.timestamp > 0` |
| Одно из значений | `F.user_id.in_({100, 200})` |
| Начало и конец строки | `F.text.startswith("a")`, `F.text.endswith("z")` |
| Содержит | `F.text.contains("MAX")` |
| Без учёта регистра | `F.text.lower() == "привет"` |
| Длина | `F.text.len() > 100` |
| Регулярное выражение | `F.text.regexp(r"^\d+$")` |
| Оба условия | `(F.text) & (F.user_id == 100)` |
| Любое из условий | `(F.text == "да") | (F.text == "ок")` |

Если поля нет, условие просто не выполняется, ошибки не будет. Операторы
`and`, `or` и `not` с `F` не работают: пишите `&`, `|` и `~`, а каждое условие
берите в скобки.

### Передать найденное в обработчик

`as_()` сохраняет значение под указанным именем:

```python
import re


@router.message(F.text.regexp(r"^заказ (\d+)$").as_("match"))
async def show_order(message: Message, match: re.Match[str]) -> None:
    await message.answer(f"Заказ №{match.group(1)}")
```

Внутри выражений с `&` и `|` имя теряется. Если условий несколько, передайте их
через запятую.

## Свой фильтр { #custom }

Для простой проверки хватит функции, обычной или асинхронной:

```python
def has_attachments(message: Message) -> bool:
    return bool(message.body and message.body.attachments)


@router.message(has_attachments)
async def with_attachments(message: Message) -> None: ...
```

Если у фильтра есть настройки, сделайте класс:

```python
from aiomax2.filters import Filter


class FromChat(Filter):
    def __init__(self, *chat_ids: int) -> None:
        self.chat_ids = chat_ids

    async def __call__(self, message: Message) -> bool:
        return message.chat_id in self.chat_ids


@router.message(FromChat(-100, -200))
async def from_chat(message: Message) -> None: ...
```

Вместо `True` можно вернуть словарь. Его значения получат следующие фильтры и
обработчик:

```python
class OrderNumber(Filter):
    async def __call__(self, message: Message) -> bool | dict[str, int]:
        text = message.text or ""
        return {"number": int(text)} if text.isdecimal() else False


@router.message(OrderNumber())
async def by_number(message: Message, number: int) -> None:
    await message.answer(f"Заказ №{number}")
```

Фильтр тоже может запросить `bot`, `state` и
[другие объекты](middleware.md#context).

Фильтры вызываются на каждое событие, поэтому не делайте в них долгих запросов.
