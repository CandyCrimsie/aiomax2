# Webhook

При Webhook MAX сам присылает события на ваш сервер. Это основной способ для
рабочего бота.

## Как это устроено { #how-it-works }

В настройке участвуют два разных адреса. Их легко перепутать:

1. **Публичный адрес** — `https://bot.example.ru/webhook`. Его знает MAX и
   отправляет на него события. Вы сообщаете его MAX один раз через
   `bot.subscribe()`.
2. **Внутренний адрес** — `127.0.0.1:8000`. На нём ваше приложение слушает
   запросы на самом сервере. MAX о нём ничего не знает.

Между ними стоит обратный прокси (Caddy, nginx). Он принимает HTTPS на порту
443 и передаёт запросы приложению:

```text
MAX ──HTTPS──▶ bot.example.ru:443 ──▶ Caddy / nginx ──HTTP──▶ 127.0.0.1:8000 ──▶ aiomax2
               (публичный адрес)                              (внутренний адрес)
```

| Что | Пример | Где указывается |
| --- | --- | --- |
| Домен | `https://bot.example.ru` | переменная `MAX_WEBHOOK_BASE_URL`, DNS-запись, настройки прокси |
| Путь | `/webhook` | `WEBHOOK_PATH` в коде, одинаковый для `subscribe()` и `webhook_router()` |
| Публичный порт | `443` | не указывается: в адресе `https://` он подразумевается |
| Внутренний адрес и порт | `127.0.0.1:8000` | переменные `WEBHOOK_HOST` и `WEBHOOK_PORT`, настройки прокси |
| Секрет | случайная строка | переменная `MAX_WEBHOOK_SECRET` |
| Сертификаты Минцифры | `C:\certs\max_ca.pem` | переменная `MAX_CA_FILE`, если они не установлены в систему |

Библиотека сама не выбирает ни домен, ни порт. Домен вы передаёте в
`bot.subscribe()`, а адрес и порт приложения — веб-серверу Uvicorn при запуске.

## Что понадобится { #https }

- домен, DNS-запись которого (A-запись) указывает на IP вашего сервера;
- HTTPS на порту **443**: другие порты MAX не поддерживает, поэтому адрес вида
  `https://bot.example.ru:8443` не подойдёт;
- сертификат от доверенного центра или Минцифры, самоподписанный не подойдёт;
- полная цепочка сертификатов, выданных на ваш домен;
- сертификаты Минцифры с Госуслуг для запросов от бота к MAX, если система им
  ещё не доверяет.

Бесплатный сертификат Let's Encrypt для домена подходит. Caddy получает и
продлевает его сам.

!!! warning "Сертификат с Госуслуг — не сертификат домена"

    Сертификаты Минцифры нужны боту, чтобы обращаться к MAX: вызывать
    `subscribe()` и отправлять ответы. Они подключаются через `ca_file` или
    установку в систему, как описано в разделе [Сертификаты](certificates.md).
    HTTPS для вашего домена они не дают: для него нужен отдельный сертификат.
    Подробнее — в разделе [Сертификат для Webhook](certificates.md#webhook).

## Приложение

Сохраните файл как `main.py`. FastAPI и Uvicorn ставятся вместе с aiomax2.

```python
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from aiomax2 import Bot, Dispatcher
from aiomax2.filters import Command
from aiomax2.types import Message

# Публичный адрес: его MAX получит в bot.subscribe().
PUBLIC_URL = os.environ["MAX_WEBHOOK_BASE_URL"].rstrip("/")
WEBHOOK_PATH = "/webhook"
WEBHOOK_URL = PUBLIC_URL + WEBHOOK_PATH  # https://bot.example.ru/webhook
SECRET = os.environ["MAX_WEBHOOK_SECRET"]

# Внутренний адрес: здесь приложение слушает запросы на сервере.
HOST = os.environ.get("WEBHOOK_HOST", "127.0.0.1")
PORT = int(os.environ.get("WEBHOOK_PORT", "8000"))

# Сертификаты Минцифры для запросов к MAX. Не нужны, если установлены в систему.
bot = Bot(os.environ["MAX_BOT_TOKEN"], ca_file=os.environ.get("MAX_CA_FILE"))
dp = Dispatcher()


@dp.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer("Работаю через Webhook")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Сообщаем MAX, куда присылать события.
    await bot.subscribe(
        WEBHOOK_URL,
        secret=SECRET,
        update_types=dp.resolve_used_update_types(),
    )
    yield
    await bot.close()
    await dp.close()


app = FastAPI(lifespan=lifespan)
# Принимаем события по пути /webhook.
app.include_router(dp.webhook_router(WEBHOOK_PATH, bot=bot, secret=SECRET))

if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT)
```

Что здесь происходит:

- `bot.subscribe()` при запуске сообщает MAX публичный адрес и нужные типы
  событий.
- `dp.webhook_router()` принимает POST-запросы по пути `/webhook`.
- `uvicorn.run()` запускает веб-сервер на `HOST:PORT`.
- `SECRET` подтверждает, что запрос пришёл от MAX. Остальные запросы получат
  ответ 403.

Секрет придумайте сами: от 5 до 256 латинских букв, цифр, `_` и `-`.

## Запуск

Задайте переменные окружения и запустите приложение на сервере:

=== "Linux и macOS"

    ```bash
    export MAX_BOT_TOKEN="ваш-токен"
    export MAX_WEBHOOK_BASE_URL="https://bot.example.ru"
    export MAX_WEBHOOK_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
    export MAX_CA_FILE="/etc/ssl/max_ca.pem"

    python main.py
    ```

=== "Windows (PowerShell)"

    ```powershell
    $env:MAX_BOT_TOKEN = "ваш-токен"
    $env:MAX_WEBHOOK_BASE_URL = "https://bot.example.ru"
    $env:MAX_WEBHOOK_SECRET = python -c "import secrets; print(secrets.token_urlsafe(32))"
    $env:MAX_CA_FILE = "C:\certs\max_ca.pem"

    python main.py
    ```

Приложение запустится на `127.0.0.1:8000`, то есть будет доступно только с
этого же сервера. Так и нужно: снаружи к нему обращается прокси. Другой адрес
или порт задайте переменными `WEBHOOK_HOST` и `WEBHOOK_PORT`.

Вместо `python main.py` можно запустить Uvicorn напрямую. Тогда адрес и порт
передаются в командной строке, а блок `if __name__ == "__main__"` не нужен:

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

Секрет должен оставаться одинаковым между перезапусками и во всех процессах.
Сгенерируйте его один раз и сохраните, например, в файле `.env` или в
настройках сервиса.

### Прокси с HTTPS

Прокси принимает запросы на `bot.example.ru:443` и передаёт их на внутренний
адрес. Адрес в настройках прокси должен совпадать с `HOST:PORT` приложения.

=== "Caddy"

    Caddy сам получит сертификат для домена. Файл `/etc/caddy/Caddyfile`:

    ```caddyfile
    bot.example.ru {
        reverse_proxy 127.0.0.1:8000
    }
    ```

=== "nginx"

    Сертификат нужно получить отдельно, например через certbot:

    ```nginx
    server {
        listen 443 ssl;
        server_name bot.example.ru;

        ssl_certificate     /etc/letsencrypt/live/bot.example.ru/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/bot.example.ru/privkey.pem;

        location /webhook {
            proxy_pass http://127.0.0.1:8000;
        }
    }
    ```

    Указывайте `fullchain.pem`, а не `cert.pem`: MAX нужна полная цепочка.

### Без прокси

Uvicorn умеет принимать HTTPS сам. Тогда он должен слушать все адреса на
порту 443 и получить файлы сертификата:

```bash
uvicorn main:app --host 0.0.0.0 --port 443 \
    --ssl-certfile /etc/letsencrypt/live/bot.example.ru/fullchain.pem \
    --ssl-keyfile /etc/letsencrypt/live/bot.example.ru/privkey.pem
```

На Linux порт 443 доступен только с правами root. Обновлять сертификат и
перезапускать приложение придётся самостоятельно, поэтому прокси удобнее.

### В Docker

Внутри контейнера приложение должно слушать `0.0.0.0`, иначе запросы извне
контейнера до него не дойдут:

```bash
docker run -e WEBHOOK_HOST=0.0.0.0 -p 127.0.0.1:8000:8000 ... my-bot
```

`-p 127.0.0.1:8000:8000` открывает порт только для прокси на этом же сервере.

### Разработка на своём компьютере

MAX не может достучаться до `localhost`. Для разработки проще использовать
[Long Polling](polling.md). Если нужен именно Webhook, временный публичный
HTTPS-адрес дадут туннели вроде cloudflared или ngrok. Этот адрес и укажите в
`MAX_WEBHOOK_BASE_URL`, а туннель направьте на `127.0.0.1:8000`.

## Проверка

1. Откройте в браузере `https://bot.example.ru/webhook`. Ответ
   `{"detail":"Method Not Allowed"}` означает, что прокси, сертификат и
   приложение работают: MAX присылает POST-запросы, а браузер отправил GET.
2. Проверьте подписку:

    ```python
    async def show_subscriptions(bot: Bot) -> None:
        for subscription in await bot.get_subscriptions():
            print(subscription.url, subscription.update_types)
    ```

    В списке должен быть ваш адрес `https://bot.example.ru/webhook`.

3. Напишите боту `/start`. В журнале Uvicorn появится строка
   `"POST /webhook HTTP/1.1" 200`.

### Частые ошибки

| Что видно | Причина |
| --- | --- |
| При запуске `certificate verify failed: unable to get local issuer certificate` | Бот не доверяет сертификату MAX. Укажите `MAX_CA_FILE` или установите сертификаты Минцифры в систему, см. [Сертификаты](certificates.md) |
| При запуске `ssl.SSLError: ... no certificate or crl found` | Файл в `MAX_CA_FILE` в двоичном формате DER, а нужен [PEM](certificates.md#pem) |
| `ValidationError: webhook subscription URL must use https://` | В `MAX_WEBHOOK_BASE_URL` указан `http://` или адрес без схемы |
| Браузер не открывает адрес или ругается на сертификат | Не настроены DNS, прокси или сертификат. MAX тоже не сможет подключиться |
| В браузере `404 Not Found` | Путь в адресе подписки не совпадает с путём в `webhook_router()` или прокси передаёт не тот путь. Например, роутер создан как `webhook_router("/")`, а подписка оформлена на `https://bot.example.ru/webhook` |
| В браузере `502 Bad Gateway` | Приложение не запущено или слушает не тот адрес и порт, что указан в прокси |
| В журнале `403 Forbidden` | Приложение запущено с другим секретом, чем при подписке |
| Подписка есть, но запросов нет | Адрес с портом, отличным от 443, или самоподписанный сертификат |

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
async def switch_off(bot: Bot) -> None:
    await bot.unsubscribe(WEBHOOK_URL)
```

Пока подписка активна, [Long Polling](polling.md) не работает. Для разработки
удобнее завести второго бота.

Если добавили обработчик нового типа событий, подпишитесь заново: список типов
хранится на стороне MAX. В примере выше это происходит при каждом запуске.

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
