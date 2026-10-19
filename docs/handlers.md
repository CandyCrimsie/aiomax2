# Handlers: начало работы

Handler — функция, которую вызывает `Dispatcher`, когда событие прошло filters
выбранного observer. Начните с обычного сообщения:

```python
from aiomax2 import Router
from aiomax2.types import Message

router = Router()


@router.message()
async def handler(message: Message) -> None:
    await message.answer("Hello")
```

Чаще всего понадобятся три регистрации:

```python
from aiomax2 import F
from aiomax2.filters import Command
from aiomax2.types import CallbackQuery, Message


@router.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer("Бот запущен")


@router.callback_query(F.payload == "confirm")
async def confirm(callback: CallbackQuery) -> None:
    await callback.answer(text="Подтверждено")


@router.message_edited()
async def edited(message: Message) -> None:
    print(message.message_id, message.text)
```

[Все observers и события →](events.md)

## Термины

| Термин | В примере | Что это |
|---|---|---|
| Observer | `router.message` | Точка регистрации handlers для одного события |
| Handler | `async def start(...)` | Пользовательская функция обработки |
| Filter | `Command("start")` | Условие выбора handler |
| MAX update | `message_created` | Wire-значение поля `update_type` |
| Event object | `Message` | Объект, переданный handler |
| Alias | `router.message` | Удобное имя существующего observer |

Два основных alias указывают на те же объекты observer:

```python
router.message is router.message_created
router.callback_query is router.message_callback
```

Это не четыре разных механизма. В прикладном коде обычно используйте
`router.message` и `router.callback_query`. Wire names нужны при настройке
`update_types`, чтении raw payload и отладке MAX API.

## Основные observers

| Что произошло | Рекомендуемый handler | Получает | MAX `update_type` | Альтернативное имя |
|---|---|---|---|---|
| Получено сообщение | `@router.message()` | `Message` | `message_created` | `@router.message_created()` |
| Нажата callback-кнопка | `@router.callback_query()` | `CallbackQuery` | `message_callback` | `@router.message_callback()` |
| Сообщение изменено | `@router.message_edited()` | `Message` | `message_edited` | — |
| Сообщение удалено | `@router.message_removed()` | `MessageRemovedUpdate` | `message_removed` | — |
| Получен любой update | `@router.update()` | конкретный `Update` | любое | — |

Полная таблица 19 MAX events с полями и примерами находится на странице
[Все события](events.md).

## Decorator и `register()`

Decorator:

```python
@router.message(F.text == "hello")
async def hello(message: Message) -> None:
    await message.answer("Привет")
```

Эквивалентная явная регистрация:

```python
async def hello(message: Message) -> None:
    await message.answer("Привет")


router.message.register(hello, F.text == "hello")
```

`.register()` есть у каждого observer.

## Порядок обработки

Handlers проверяются в порядке регистрации. Первый handler, у которого прошли
все filters, завершает поиск для observer:

```python
@router.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer("Start")


@router.message()
async def fallback(message: Message) -> None:
    await message.answer("Другая команда или сообщение")
```

Поэтому общий handler без filters регистрируйте после более точных.
`SkipHandler` позволяет текущему handler передать событие следующему:

```python
from aiomax2.exceptions import SkipHandler


@router.message()
async def maybe_handle(message: Message) -> None:
    if message.text is None:
        raise SkipHandler
    await message.answer("Получен текст")
```

## Что можно получить в аргументах

Кроме event object handler может получать `Bot`, `Dispatcher`, `Router`,
исходный `Update`, `FSMContext`, результат `Command` и значения filters или
middleware:

```python
from aiomax2 import Bot
from aiomax2.filters import Command, CommandObject
from aiomax2.fsm import FSMContext


@router.message(Command("start"))
async def start(
    message: Message,
    bot: Bot,
    state: FSMContext,
    command: CommandObject,
) -> None:
    await state.clear()
    await message.answer(f"args={command.args!r}, bot_id={bot.id}")
```

Полный список и правила разрешения аргументов:
[Dependency Injection](dependency-injection.md).

## Следующие шаги

- [Все события и observers](events.md)
- [Filters: быстрый старт](filters.md)
- [Command](commands.md)
- [Magic Filter `F`](magic-filter.md)
- [Message API](reference/message.md)
- [Router и вложенные routers](router.md)
