# Кнопки и callback

Клавиатура в MAX прикрепляется к сообщению. Собрать её проще всего через
`InlineKeyboardBuilder`:

```python
from aiomax2 import F, Router
from aiomax2.filters import Command
from aiomax2.types import CallbackQuery, Message
from aiomax2.utils import InlineKeyboardBuilder

router = Router()


@router.message(Command("buy"))
async def buy(message: Message) -> None:
    keyboard = InlineKeyboardBuilder()
    keyboard.callback(text="Чай", payload="buy:tea")
    keyboard.callback(text="Кофе", payload="buy:coffee")
    keyboard.link(text="Каталог", url="https://example.com")
    keyboard.adjust(2, 1)

    await message.answer("Что закажете?", reply_markup=keyboard.as_markup())
```

`adjust(2, 1)` раскладывает кнопки по рядам: две в первом, одна во втором.

## Обработать нажатие

Нажатие кнопки `callback` приходит в `router.callback_query`. Значение
`payload` то же, что вы задали при создании:

```python
@router.callback_query(F.action == "buy")
async def bought(callback: CallbackQuery) -> None:
    await callback.answer(text=f"Заказано: {callback.param}", attachments=[])
```

Для `payload` вида `действие:значение` есть готовые поля: у `buy:tea` в
`callback.action` будет `buy`, а в `callback.param` — `tea`.

| Поле | Значение |
|---|---|
| `payload` | Данные кнопки |
| `user` | Кто нажал |
| `message` | Сообщение с кнопкой. Может быть `None`, если его уже удалили |

## Ответить на нажатие

`callback.answer()` меняет сообщение с кнопкой, показывает уведомление или
делает и то и другое:

```python
@router.callback_query(F.payload == "like")
async def like(callback: CallbackQuery) -> None:
    await callback.answer(text="Спасибо за оценку!", notification="Учтено")
```

Клавиатура при этом остаётся на месте. Как её убрать, описано ниже.

!!! note "Уведомление без текста"

    При проверке на реальном MAX ответ с одним `notification` принимался
    сервером, но на экране мог не появиться. Если сообщение важно, меняйте
    `text`.

### Убрать клавиатуру { #remove }

Удалять сообщение для этого не нужно. Измените его и передайте
`attachments=[]`:

```python
@router.callback_query(F.action == "rate")
async def rated(callback: CallbackQuery) -> None:
    await callback.answer(text=f"Ваша оценка: {callback.param}", attachments=[])
```

То же работает и с `edit_text()`. После него всё равно ответьте на нажатие,
иначе MAX будет считать, что бот не отреагировал:

```python
@router.callback_query(F.action == "rate")
async def rated_with_edit(callback: CallbackQuery) -> None:
    if callback.message is not None:
        await callback.message.edit_text("Спасибо за оценку!", attachments=[])
    await callback.answer()
```

!!! warning "`reply_markup=None` не убирает клавиатуру"

    `reply_markup=None` означает «клавиатуру не трогать», и она остаётся на
    месте. Убирает её только `attachments=[]`. Вместе с клавиатурой удаляются
    и остальные вложения сообщения: картинку или файл, которые нужно
    сохранить, передайте в `attachments` заново.

Чтобы отправить новое сообщение, а не менять старое, используйте
`callback.message`:

```python
@router.callback_query(F.payload == "more")
async def more(callback: CallbackQuery) -> None:
    if callback.message is not None:
        await callback.message.answer("Подробности…")
```

## Виды кнопок

| Метод | Что происходит при нажатии |
|---|---|
| `callback(text=, payload=)` | Бот получает событие |
| `link(text=, url=)` | Открывается ссылка |
| `message(text=)` | Пользователь отправляет боту этот текст |
| `clipboard(text=, payload=)` | `payload` копируется в буфер обмена |
| `request_contact(text=)` | Пользователь делится своим контактом |
| `request_geo_location(text=, quick=)` | Пользователь отправляет геопозицию. `quick=True` — без подтверждения |
| `open_app(text=, web_app=, payload=)` | Открывается [мини-приложение](web-apps.md). `web_app` — имя бота, к которому оно подключено |

Контакт и геопозиция приходят обычным сообщением с вложением. Пример
обработки есть в [рецептах](recipes.md#contact).

## Разложить по рядам

```python
from collections.abc import Sequence

from aiomax2.types import InlineKeyboardAttachmentRequest


def numbers(values: Sequence[int]) -> InlineKeyboardAttachmentRequest:
    keyboard = InlineKeyboardBuilder()
    for value in values:
        keyboard.callback(text=str(value), payload=f"number:{value}")
    return keyboard.adjust(3).as_markup()
```

| Метод | Что делает |
|---|---|
| `adjust(3)` | По три кнопки в каждом ряду |
| `adjust(1, 2)` | Одна, затем по две |
| `adjust(1, 2, repeat=True)` | Чередует ряды из одной и двух |
| `row(*buttons)` | Добавляет отдельный ряд |
| `attach(other)` | Присоединяет ряды другой клавиатуры |

## Ограничения MAX

- до 30 рядов и 210 кнопок в клавиатуре;
- до 7 кнопок в ряду;
- до 3 кнопок в ряду, если в нём есть `link`, `open_app`, `request_contact`
  или `request_geo_location`;
- текст кнопки — до 128 символов;
- `payload` — до 1024 символов, у `open_app` — до 512 латинских букв, цифр,
  `_` и `-`;
- ссылка — до 2048 символов.

Библиотека проверяет это до отправки и сообщает об ошибке сразу.

Если переслать сообщение с кнопками в другой чат, кнопок там не будет. Обычной
клавиатуры под полем ввода, как Reply Keyboard в Telegram, в MAX нет.

Готовые модели кнопок описаны в
[справочнике](reference/keyboards.md).
