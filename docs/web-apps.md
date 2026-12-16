# Мини-приложения

Мини-приложение — это ваш сайт, который открывается внутри MAX. Открыть его
можно кнопкой `open_app`:

```python
from aiomax2.types import Message
from aiomax2.utils import InlineKeyboardBuilder


async def open_shop(message: Message) -> None:
    keyboard = InlineKeyboardBuilder()
    keyboard.open_app(text="Открыть магазин", web_app="my_bot", payload="sale")
    await message.answer("Загляните к нам", reply_markup=keyboard.as_markup())
```

`web_app` — публичное имя бота, к которому подключено приложение.

## Проверить пользователя

MAX передаёт странице строку `window.WebApp.initData` с данными пользователя и
подписью. Отправьте её на свой сервер и проверьте, прежде чем доверять
содержимому:

```python
import os
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException

from aiomax2.exceptions import InitDataError
from aiomax2.utils import validate_init_data

app = FastAPI()


@app.get("/api/me")
async def me(x_init_data: Annotated[str, Header()]) -> dict[str, int | None]:
    try:
        data = validate_init_data(
            x_init_data,
            os.environ["MAX_BOT_TOKEN"],
            max_age=3600,
        )
    except InitDataError as error:
        raise HTTPException(status_code=401) from error
    return {"user_id": data.user.id if data.user else None}
```

В `max_age` указывают срок действия в секундах. Без него перехваченную строку
можно использовать сколько угодно.

| Поле результата | Значение |
|---|---|
| `user` | Кто открыл приложение |
| `chat` | Из какого чата |
| `start_param` | Параметр запуска |
| `auth_date` | Время запуска в **секундах** |
| `query_id`, `ip` | ID запуска и адрес пользователя |

Любое поле может быть `None`.

!!! danger "Токен остаётся на сервере"

    Не передавайте токен бота в код страницы: с ним можно полностью управлять
    ботом.
