# Сертификаты

Сервер MAX `platform-api2.max.ru` использует сертификат Минцифры. Многие
системы ему не доверяют, и первый же запрос завершается ошибкой:

```text
certificate verify failed: unable to get local issuer certificate
```

Чтобы её исправить, нужны два готовых сертификата с
[Госуслуг](https://www.gosuslugi.ru/crt): корневой и выпускающий. Создавать
собственный сертификат не требуется.

Есть два способа:

- **[Файл для одного бота](#ca-file)** не меняет настройки системы. Подходит
  для большинства случаев.
- **[Установка в систему](#system)** удобна на сервере, где с MAX работает
  несколько программ.

## Файл для одного бота { #ca-file }

Скачайте сертификаты и объедините их в один файл:

=== "Linux и macOS"

    ```bash
    curl -O https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt
    curl -O https://gu-st.ru/content/lending/russian_trusted_sub_ca_pem.crt
    cat russian_trusted_root_ca_pem.crt russian_trusted_sub_ca_pem.crt > max_ca.pem
    ```

=== "Windows PowerShell"

    ```powershell
    curl.exe -O https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt
    curl.exe -O https://gu-st.ru/content/lending/russian_trusted_sub_ca_pem.crt
    Get-Content russian_trusted_root_ca_pem.crt, russian_trusted_sub_ca_pem.crt |
        Set-Content -Encoding ascii max_ca.pem
    ```

Укажите файл при создании бота:

```python
import os

from aiomax2 import Bot


def create_bot() -> Bot:
    return Bot(os.environ["MAX_BOT_TOKEN"], ca_file="max_ca.pem")
```

Сертификаты из файла добавляются к системным, а не заменяют их.

Относительный путь вроде `"max_ca.pem"` считается от папки, из которой
запущен Python, а не от папки с кодом. Надёжнее указать полный путь. В Windows
поставьте перед строкой `r`, чтобы обратные слэши не испортили путь:

```python
import os

from aiomax2 import Bot


def create_windows_bot() -> Bot:
    return Bot(os.environ["MAX_BOT_TOKEN"], ca_file=r"C:\certs\max_ca.pem")
```

### Формат файла { #pem }

`ca_file` принимает только текстовый формат PEM. Откройте файл в блокноте:

- начинается со строки `-----BEGIN CERTIFICATE-----` — файл подходит;
- выглядит как набор непонятных символов — это двоичный формат DER. Так
  обычно выглядят файлы `.cer` и `.crt`, скачанные со страницы Госуслуг.

Python не прочитает файл DER: бот упадёт при создании с ошибкой `ssl.SSLError`.
Скачайте PEM-версии по ссылкам выше (в их именах есть `_pem`) или установите
скачанные файлы [в систему](#system).

## Установка в систему { #system }

=== "Debian и Ubuntu"

    ```bash
    cd /usr/local/share/ca-certificates
    sudo curl -O https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt
    sudo curl -O https://gu-st.ru/content/lending/russian_trusted_sub_ca_pem.crt
    sudo update-ca-certificates
    ```

=== "Docker"

    ```dockerfile
    FROM python:3.12-slim

    ADD https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt \
        https://gu-st.ru/content/lending/russian_trusted_sub_ca_pem.crt \
        /usr/local/share/ca-certificates/
    RUN update-ca-certificates
    ```

=== "Windows"

    Откройте каждый скачанный файл и нажмите **Установить сертификат**:

    - `russian_trusted_root_ca_pem.crt` — в хранилище «Доверенные корневые
      центры сертификации»;
    - `russian_trusted_sub_ca_pem.crt` — в «Промежуточные центры
      сертификации».

После этого бот работает без дополнительных параметров: `Bot(token)`.

!!! note "macOS"

    Python с сайта python.org не читает системную «Связку ключей», поэтому на
    macOS надёжнее передать `ca_file`.

Корневой сертификат, установленный в систему, действует для всех её программ.
Если это нежелательно, используйте файл для одного бота.

## Собственный SSLContext

Если вам нужен полный контроль, передайте готовый контекст вместо `ca_file`:

```python
import os
import ssl

from aiomax2 import Bot


def create_bot_with_context() -> Bot:
    context = ssl.create_default_context(cafile="max_ca.pem")
    return Bot(os.environ["MAX_BOT_TOKEN"], ssl_context=context)
```

В отличие от `ca_file`, такой вызов `create_default_context()` доверяет только
сертификатам из файла. Контекст с отключённой проверкой библиотека не примет.

## Отключение проверки

`Bot(token, verify_ssl=False)` отключает проверку сертификатов для запросов к
API и загрузки файлов. При создании бота появится предупреждение
`InsecureTLSWarning`.

!!! danger "Только для диагностики"

    Без проверки нельзя убедиться, что на другом конце именно MAX. Тот, кто
    вмешается в соединение, сможет прочитать токен, сообщения и файлы. Не
    используйте этот режим на рабочем боте.

## Сертификат для Webhook { #webhook }

При Webhook участвуют два разных сертификата, и путать их нельзя:

| Направление | Какой сертификат | Где настраивается |
| --- | --- | --- |
| Бот → MAX: `subscribe()`, отправка сообщений | корневой и выпускающий Минцифры с Госуслуг | `ca_file` или установка в систему, как описано выше |
| MAX → ваш сервер: доставка событий | сертификат, выпущенный **на ваш домен** | обратный прокси или Uvicorn |

**Сертификат с Госуслуг нужен и при Webhook.** Приложение само обращается к
MAX: при запуске вызывает `bot.subscribe()`, а в обработчиках отправляет
ответы. Без него первый же вызов `subscribe()` завершится ошибкой
`certificate verify failed`, и приложение не запустится:

```python
import os

from aiomax2 import Bot

bot = Bot(os.environ["MAX_BOT_TOKEN"], ca_file=os.environ["MAX_CA_FILE"])
```

**Для домена он не подходит.** Это сертификаты центра сертификации, они не
выпущены на ваш домен, и HTTPS с ними не настроить. Домену нужен свой
сертификат от доверенного центра, например бесплатный от Let's Encrypt. Caddy
получает и продлевает его сам. Самоподписанный сертификат MAX не примет.
`ca_file` и `verify_ssl` на этот сертификат не влияют.

Настройка домена, прокси и HTTPS описана в разделе
[Webhook](webhook.md#how-it-works).
