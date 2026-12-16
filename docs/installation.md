# Установка

Нужен Python 3.12 или новее.

```bash
pip install aiomax2
```

Проверьте, что пакет установлен:

```bash
python -c "import aiomax2; print(aiomax2.__version__)"
```

## Токен бота

Бота создают на
[платформе MAX для партнёров](https://dev.max.ru/docs/chatbots/bots-create).
После модерации токен можно скопировать в разделе **Чат-боты** → **⋮** →
**Настройки**.

Храните токен в переменной окружения, а не в коде:

=== "Linux и macOS"

    ```bash
    export MAX_BOT_TOKEN="ваш-токен"
    ```

=== "Windows PowerShell"

    ```powershell
    $env:MAX_BOT_TOKEN = "ваш-токен"
    ```

## Проверка подключения

Этот скрипт запрашивает у MAX имя бота:

```python
import asyncio
import os

from aiomax2 import Bot


async def main() -> None:
    async with Bot(os.environ["MAX_BOT_TOKEN"]) as bot:
        me = await bot.get_my_info()
        print(me.full_name, me.username)


if __name__ == "__main__":
    asyncio.run(main())
```

| Что вы видите | Что делать |
|---|---|
| Имя бота | Всё готово, переходите к [первому боту](quickstart.md) |
| `CERTIFICATE_VERIFY_FAILED` | [Установите сертификаты Минцифры](certificates.md) |
| `UnauthorizedError` | Проверьте токен |

## Версия из репозитория { #main }

В ветке `main` могут быть изменения, которых ещё нет на PyPI. Они перечислены
в начале [CHANGELOG](https://github.com/CandyCrimsie/aiomax2/blob/main/CHANGELOG.md).

```bash
pip install "aiomax2 @ git+https://github.com/CandyCrimsie/aiomax2.git"
```

Как подготовить окружение для разработки самой библиотеки, описано в
[CONTRIBUTING.md](https://github.com/CandyCrimsie/aiomax2/blob/main/CONTRIBUTING.md).
