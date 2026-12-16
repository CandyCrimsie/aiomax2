# Обработчики и роутеры

Обработчик — асинхронная функция, которая отвечает на событие. Её регистрируют
в роутере через декоратор с названием события:

```python
from aiomax2 import F, Router
from aiomax2.filters import Command
from aiomax2.types import CallbackQuery, Message

router = Router()


@router.message(Command("help"))
async def help_command(message: Message) -> None:
    await message.answer("Чем помочь?")


@router.callback_query(F.payload == "close")
async def close(callback: CallbackQuery) -> None:
    await callback.answer(text="Закрыто", attachments=[])


@router.message_edited()
async def edited(message: Message) -> None:
    print("Сообщение изменено:", message.text)
```

В скобках указывают [фильтры](filters.md). Без фильтров обработчик принимает
любое событие своего типа. Весь список — на странице [Все события](events.md).

То же самое без декоратора:

```python
router.message.register(help_command, Command("help"))
```

## Какой обработчик сработает

Обработчики проверяются в порядке регистрации, и срабатывает **первый**, чьи
фильтры пропустили событие. Остальные его уже не увидят. Поэтому ставьте точные
условия выше общих:

```python
@router.message(Command("price"))
async def price(message: Message) -> None:
    await message.answer("100 ₽")


@router.message()
async def fallback(message: Message) -> None:
    await message.answer("Не понял. Попробуйте /help")
```

Чтобы передать событие дальше, вызовите исключение `SkipHandler`:

```python
from aiomax2.exceptions import SkipHandler


@router.message(F.text)
async def count_messages(message: Message) -> None:
    print("Ещё одно сообщение")
    raise SkipHandler
```

Если действие нужно выполнять для каждого события, лучше подойдёт
[middleware](middleware.md).

## Аргументы

Первым аргументом обработчик получает само событие. Остальные запрашивают по
имени:

```python
from aiomax2 import Bot
from aiomax2.filters import CommandObject
from aiomax2.fsm import FSMContext


@router.message(Command("reset"))
async def reset(
    message: Message,
    bot: Bot,
    state: FSMContext,
    command: CommandObject,
) -> None:
    await state.clear()
    await message.answer(f"Сброшено: {command.args or 'всё'}")
```

Что ещё доступно и как добавить своё, описано в разделе
[Middleware и зависимости](middleware.md#context).

## Роутеры

Роутер объединяет обработчики одной части бота. `Dispatcher` — это корневой
роутер, к нему подключают остальные:

```python
from aiomax2 import Dispatcher

admin = Router(name="admin")
shop = Router(name="shop")

dp = Dispatcher()
dp.include_routers(admin, shop)
```

Сначала проверяются обработчики самого роутера, затем вложенные роутеры в
порядке подключения. Роутер можно подключить только один раз, повторная попытка
вызовет `RouterError`.

Общее условие можно задать сразу для всех обработчиков роутера:

```python
ADMINS = {100, 200}

admin.message.filter(F.user_id.in_(ADMINS))


@admin.message(Command("stats"))
async def stats(message: Message) -> None:
    await message.answer("Только для администраторов")
```

Такой фильтр относится к одному типу событий. Для кнопок добавьте отдельный
`admin.callback_query.filter(...)`. На вложенные роутеры он не
распространяется.

## Ошибки в обработчике

Исключение не останавливает бота. При Long Polling оно попадает в лог. При
Webhook MAX получает ответ 500 и позже присылает событие ещё раз. Как
обрабатывать ошибки централизованно, показано на странице
[Ошибки и лимиты](errors.md#middleware).
