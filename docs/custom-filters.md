# Собственные filters

Создайте наследника `Filter`, если условие сложнее одного выражения `F`:

```python
from aiomax2.filters import Filter
from aiomax2.types import Message


class IsAdmin(Filter):
    def __init__(self, admin_ids: set[int]) -> None:
        self.admin_ids = admin_ids

    async def __call__(self, message: Message) -> bool:
        return message.user_id in self.admin_ids


@router.message(IsAdmin({100, 200}))
async def admin_only(message: Message) -> None:
    await message.answer("Доступ разрешён")
```

`Filter.__call__()` может вернуть `bool` или `dict`.

## Передача данных в handler

Возвращённый `dict` добавляется в dependency context:

```python
from aiomax2.filters import Filter
from aiomax2.types import Message


class OrderFilter(Filter):
    async def __call__(self, message: Message) -> bool | dict[str, int]:
        text = message.text or ""
        if not text.startswith("order:"):
            return False
        raw_id = text.removeprefix("order:")
        if not raw_id.isdigit():
            return False
        return {"order_id": int(raw_id)}


@router.message(OrderFilter())
async def order(message: Message, order_id: int) -> None:
    await message.answer(f"Заказ {order_id}")
```

Значения доступны и следующим filters того же handler.

## Функции вместо класса

Observer принимает любую callable-функцию. Она может быть sync или async и
также может вернуть `bool` либо `dict`:

```python
def private_message(message: Message) -> bool:
    return message.chat_id is None


@router.message(private_message)
async def direct(message: Message) -> None: ...
```

Класс удобнее, если filter имеет настройки, переиспользуется или должен иметь
понятное публичное имя.

## Dependency injection внутри filter

Filter вызывается тем же механизмом dependency injection, что и handler:

```python
from aiomax2 import Bot


class BotKnown(Filter):
    async def __call__(self, message: Message, bot: Bot) -> bool:
        return bot.id is not None
```

Не выполняйте долгие blocking-вызовы внутри filter: он находится на пути
обработки каждого подходящего события.

См. [Filters](filters.md), [Dependency Injection](dependency-injection.md) и
[Filters API Reference](reference/filters.md).

