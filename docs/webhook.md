# Webhook

При Webhook MAX сам присылает события на ваш сервер. Это основной способ для
рабочего бота.

## Что понадобится { #https }

- домен и HTTPS на порту **443**: другие порты MAX не поддерживает;
- сертификат от доверенного центра или Минцифры, самоподписанный не подойдёт;
- полная цепочка сертификатов, выданных на ваш домен.

## Приложение

Сохраните файл как `main.py`. FastAPI и Uvicorn ставятся вместе с aiomax2.

```python
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from aiomax2 import Bot, Dispatcher
from aiomax2.filters import Command
from aiomax2.types import Message

SECRET = os.environ["MAX_WEBHOOK_SECRET"]
URL = os.environ["MAX_WEBHOOK_BASE_URL"].rstrip("/") + "/webhook"

bot = Bot(os.environ["MAX_BOT_TOKEN"])
dp = Dispatcher()


@dp.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer("Работаю через Webhook")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await bot.subscribe(
        URL,
        secret=SECRET,
        update_types=dp.resolve_used_update_types(),
    )
    yield
    await bot.close()
    await dp.close()


app = FastAPI(lifespan=lifespan)
app.include_router(dp.webhook_router("/webhook", bot=bot, secret=SECRET))
```

Что здесь происходит:

- `bot.subscribe()` сообщает MAX адрес и нужные типы событий.
- `dp.webhook_router()` принимает запросы по пути `/webhook`.
- `SECRET` подтверждает, что запрос пришёл от MAX. Остальные запросы получат
  ответ 403.

Секрет придумайте сами: от 5 до 256 латинских букв, цифр, `_` и `-`.

## Запуск

```bash
export MAX_BOT_TOKEN="ваш-токен"
export MAX_WEBHOOK_BASE_URL="https://bot.example.ru"
export MAX_WEBHOOK_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"

uvicorn main:app --host 127.0.0.1 --port 8000
```

Принимать HTTPS и передавать запросы приложению должен обратный прокси.
Например, Caddy сам получит сертификат:

```caddyfile
bot.example.ru {
    reverse_proxy 127.0.0.1:8000
}
```

## Отвечайте быстро

MAX ждёт ответ **30 секунд**. Если не дождётся или получит ошибку, повторит
запрос до 10 раз с растущими паузами. После 8 часов без успешных ответов
подписка удаляется.

Библиотека отвечает MAX только после того, как обработчик завершился. Поэтому:

- долгую работу передавайте в очередь или отдельный процесс;
- учитывайте, что одно событие может прийти дважды. Например, проверяйте, не
  создан ли уже заказ.

## Несколько процессов

При запуске `uvicorn --workers 4` каждый процесс живёт отдельно:

- `lifespan` выполнится четыре раза. Подписку лучше создавать отдельной
  командой при развёртывании;
- [состояния диалогов](fsm.md) в памяти не общие, нужно внешнее хранилище;
- [лимиты запросов](errors.md#limits) считаются в каждом процессе отдельно.

## Управление подпиской

```python
async def show_subscriptions(bot: Bot) -> None:
    for subscription in await bot.get_subscriptions():
        print(subscription.url, subscription.update_types)


async def switch_off(bot: Bot) -> None:
    await bot.unsubscribe(URL)
```

Пока подписка активна, [Long Polling](polling.md) не работает. Для разработки
удобнее завести второго бота.

Если добавили обработчик нового типа событий, подпишитесь заново: список типов
хранится на стороне MAX.

## Другой веб-фреймворк

`WebhookHandler` не зависит от FastAPI. Передайте ему тело и заголовки запроса:

```python
from collections.abc import Mapping

from aiomax2.exceptions import WebhookPayloadError, WebhookSecretError
from aiomax2.webhook import WebhookHandler

handler = WebhookHandler(dp, bot, secret=SECRET)


async def handle_request(body: bytes, headers: Mapping[str, str]) -> int:
    try:
        await handler.handle(body, headers=headers)
    except WebhookSecretError:
        return 403
    except WebhookPayloadError:
        return 400
    return 200
```
