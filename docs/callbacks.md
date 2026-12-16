# Callback: кнопка → handler → ответ

Полный flow состоит из клавиатуры, события `message_callback` и ответа через
`POST /answers`:

```text
inline keyboard
      ↓
пользователь нажимает кнопку
      ↓
@router.callback_query(...)
      ↓
CallbackQuery
      ↓
callback.answer(...)
```

## Рабочий пример

```python
from aiomax2 import F, Router
from aiomax2.types import CallbackQuery, Message
from aiomax2.utils import InlineKeyboardBuilder

router = Router()


@router.message(F.text == "buttons")
async def buttons(message: Message) -> None:
    keyboard = (
        InlineKeyboardBuilder()
        .callback(text="Подтвердить", payload="confirm")
        .callback(text="Отменить", payload="cancel")
        .adjust(2)
        .as_markup()
    )
    await message.answer("Выберите действие", reply_markup=keyboard)


@router.callback_query(F.payload == "confirm")
async def confirm(callback: CallbackQuery) -> None:
    await callback.answer(
        notification="Подтверждено",
        text="Готово",
    )


@router.callback_query(F.payload == "cancel")
async def cancel(callback: CallbackQuery) -> None:
    await callback.answer(text="Отменено")
```

`router.callback_query` и `router.message_callback` — alias одного observer:

```python
router.callback_query is router.message_callback
```

## Поля `CallbackQuery`

| Поле | Назначение |
|---|---|
| `callback_id` | ID для ответа через `POST /answers` |
| `payload` | Payload callback-кнопки либо `None` |
| `user` | Пользователь, нажавший кнопку |
| `message` | Исходный `Message` либо `None` |
| `timestamp` | Время события |
| `user_locale` | Locale, если MAX его передал |

Фильтруйте callback относительно этих полей:

```python
@router.callback_query(
    F.payload == "confirm",
    F.user.user_id == ADMIN_ID,
)
async def admin_confirm(callback: CallbackQuery) -> None: ...
```

## Payload с параметром

Для payload вида `действие:параметр` есть готовые свойства `action` и `param`:

```python
# Кнопка: payload="delete:42"
@router.callback_query(F.action == "delete")
async def delete_item(callback: CallbackQuery) -> None:
    await callback.answer(text=f"Удалено: {callback.param}")
```

Строка делится по первому двоеточию. Без параметра `param` равен `None`.

## Варианты ответа

Изменить сообщение:

```python
async def update_message(callback: CallbackQuery) -> None:
    await callback.answer(text="Новый текст")
```

Добавить notification и изменить сообщение одновременно:

```python
async def notify_and_update(callback: CallbackQuery) -> None:
    await callback.answer(
        notification="Сохранено",
        text="Настройки обновлены",
    )
```

Передать готовый `NewMessageBody`:

```python
from aiomax2.types import NewMessageBody


async def answer_with_body(callback: CallbackQuery) -> None:
    await callback.answer(
        notification="Сохранено",
        message=NewMessageBody(text="Настройки обновлены"),
    )
```

Не передавайте `message=` одновременно с convenience-полями `text`,
`attachments`, `reply_markup` или `format`.

`CallbackQuery.answer()` возвращает `bool`. Если нужен diagnostic `message`
ответа MAX, используйте low-level метод:

```python
from aiomax2 import Bot


async def inspect_result(bot: Bot, callback: CallbackQuery) -> None:
    result = await bot.answer_callback_result(
        callback.callback_id,
        text="Готово",
    )

    print(result.success, result.code, result.message)
```

## Notification-only

```python
async def notification_only(callback: CallbackQuery) -> None:
    await callback.answer(notification="Готово")
```

`aiomax2` сериализует это как `{"notification": "Готово"}` без
`message: null`. Live-наблюдение показывало `success=true`, `message=null`, но
Web, Android и iOS могли не отображать notification. Библиотека не создаёт
искусственный message fallback.

## Исходное сообщение может отсутствовать

```python
@router.callback_query()
async def callback_handler(callback: CallbackQuery) -> None:
    if callback.message is None:
        await callback.answer(notification="Сообщение недоступно")
        return

    print(callback.message.message_id, callback.message.chat_id)
    await callback.answer(text="Обработано")
```

Для FSM и target limiter в этом случае используется `callback.user.user_id`.

## Регистрация без decorator

```python
async def confirm(callback: CallbackQuery) -> None:
    await callback.answer(text="Готово")


router.callback_query.register(confirm, F.payload == "confirm")
```

Продолжение: [Inline-клавиатуры](keyboards.md),
[Magic Filter `F`](magic-filter.md),
[CallbackQuery Reference](reference/callback-query.md).
