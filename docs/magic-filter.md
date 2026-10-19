# Magic Filter `F`

`F` строит условие относительно event object выбранного observer:

```python
from aiomax2 import F, Router
from aiomax2.types import CallbackQuery, Message

router = Router()


@router.message(F.text == "hello")
async def hello(message: Message) -> None:
    await message.answer("Привет")


@router.callback_query(F.payload == "confirm")
async def confirm(callback: CallbackQuery) -> None:
    await callback.answer(text="Готово")
```

Для `router.message` путь начинается от `Message`, для
`router.callback_query` — от `CallbackQuery`, а для редких observers — от
соответствующего Update-класса.

## Частые пути

| Observer | Полезные выражения |
|---|---|
| `router.message` | `F.text`, `F.message_id`, `F.chat_id`, `F.user_id`, `F.sender.user_id` |
| `router.callback_query` | `F.payload`, `F.callback_id`, `F.user.user_id`, `F.message.chat_id` |
| `router.user_added` | `F.chat_id`, `F.user.user_id`, `F.inviter_id` |
| `router.bot_started` | `F.chat_id`, `F.user.user_id`, `F.payload` |

Отсутствующий промежуточный атрибут не вызывает исключение: filter просто не
проходит.

## Операции

| Задача | Выражение |
|---|---|
| Существование / truthiness | `F.text` |
| Равенство | `F.text == "hello"` |
| Неравенство | `F.text != "hello"` |
| Больше / больше или равно | `F.timestamp > 1000`, `F.timestamp >= 1000` |
| Меньше / меньше или равно | `F.timestamp < 2000`, `F.timestamp <= 2000` |
| Начинается с | `F.text.startswith("order:")` |
| Заканчивается на | `F.text.endswith("!")` |
| Содержит | `F.text.contains("MAX")` |
| Входит в набор | `F.user_id.in_({1, 2, 3})` |
| Нижний / верхний регистр | `F.text.lower()`, `F.text.upper()` |
| Длина | `F.text.len() >= 10` |
| Regexp | `F.text.regexp(r"^order:(\d+)$")` |
| Передать значение в handler | `F.user_id.as_("sender_id")` |
| Логическое AND | `(F.text) & (F.user_id == 1)` |
| Логическое OR | `(F.text == "yes") \| (F.text == "да")` |
| Отрицание truthiness | `~F.text` |

## Строки и преобразования

```python
@router.message(F.text.lower() == "привет")
async def greeting(message: Message) -> None: ...


@router.message(F.text.len() > 100)
async def long_text(message: Message) -> None: ...


@router.message(F.text.startswith("order:"))
async def order(message: Message) -> None: ...
```

## Regexp и `as_()`

`regexp()` использует `re.search()`. С `as_()` handler получает объект
`re.Match`:

```python
import re

from aiomax2 import F
from aiomax2.types import Message


@router.message(F.text.regexp(r"^order:(\d+)$").as_("match"))
async def order(message: Message, match: re.Match[str]) -> None:
    await message.answer(f"Заказ {match.group(1)}")
```

Для простого пути `as_()` передаёт найденное значение:

```python
@router.message(F.user_id.as_("sender_id"))
async def sender(message: Message, sender_id: int) -> None:
    print(sender_id)
```

## Несколько условий

Несколько аргументов observer работают как `AND` и особенно удобны вместе с
`as_()`:

```python
@router.message(
    F.text.regexp(r"^order:(\d+)$").as_("match"),
    F.user_id == 123,
)
async def admin_order(message: Message, match: re.Match[str]) -> None: ...
```

Внутри одного выражения используйте `&` и `|`, обязательно со скобками:

```python
@router.message((F.text == "yes") | (F.text == "да"))
async def yes(message: Message) -> None: ...
```

Python `and` и `or` применять нельзя: `MagicFilter` намеренно запрещает
преобразование выражения в обычный `bool`.

Для бизнес-логики, внешних запросов и переиспользуемых вычислений используйте
[собственный Filter](custom-filters.md). Полная сигнатура доступна в
[Filters Reference](reference/filters.md).
