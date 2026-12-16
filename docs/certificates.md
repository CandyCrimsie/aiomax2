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

## Сертификат для Webhook

Всё описанное выше касается запросов **от бота к MAX**. Адресу, на который MAX
присылает события, нужен свой публичный сертификат, и `verify_ssl` на него не
влияет. Подробности — в разделе [Webhook](webhook.md#https).
