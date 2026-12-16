# aiomax2

[![PyPI](https://img.shields.io/pypi/v/aiomax2)](https://pypi.org/project/aiomax2/)
[![Python](https://img.shields.io/pypi/pyversions/aiomax2)](https://pypi.org/project/aiomax2/)
[![License](https://img.shields.io/badge/license-MIT-blue)](https://github.com/CandyCrimsie/aiomax2/blob/main/LICENSE)

Асинхронный Python-фреймворк для ботов в мессенджере MAX. Устроен как
aiogram 3: роутеры, фильтры, middleware и FSM.

**[Документация](https://candycrimsie.github.io/aiomax2/)** ·
[Первый бот](https://candycrimsie.github.io/aiomax2/quickstart/) ·
[Рецепты](https://candycrimsie.github.io/aiomax2/recipes/) ·
[Примеры](https://github.com/CandyCrimsie/aiomax2/tree/main/examples)

## Установка

Нужен Python 3.12 или новее.

```bash
pip install aiomax2
```

Документация описывает ветку `main`.
[Чем она отличается от версии на PyPI](https://candycrimsie.github.io/aiomax2/installation/#main)

## Пример

```python
import asyncio
import os

from aiomax2 import Bot, Dispatcher, F
from aiomax2.filters import Command
from aiomax2.types import CallbackQuery, Message
from aiomax2.utils import InlineKeyboardBuilder

dp = Dispatcher()


@dp.message(Command("start"))
async def start(message: Message) -> None:
    keyboard = InlineKeyboardBuilder().callback(text="Нажми", payload="hello")
    await message.answer("Привет из MAX!", reply_markup=keyboard.as_markup())


@dp.callback_query(F.payload == "hello")
async def hello(callback: CallbackQuery) -> None:
    await callback.answer(text="Кнопка работает")


async def main() -> None:
    bot = Bot(os.environ["MAX_BOT_TOKEN"])
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
```

Long Polling из примера подходит для разработки. На сервере используйте
[Webhook](https://candycrimsie.github.io/aiomax2/webhook/).

> **Ошибка `CERTIFICATE_VERIFY_FAILED`?** Серверу MAX нужны сертификаты
> Минцифры. [Как их установить](https://candycrimsie.github.io/aiomax2/certificates/)

## Возможности

- все события и методы актуального MAX Bot API;
- вложенные роутеры, `Command`, фильтр `F`, свои фильтры и middleware;
- диалоги с состояниями (FSM);
- конструктор клавиатур со всеми видами кнопок MAX;
- загрузка фото, видео, аудио и файлов;
- Webhook на FastAPI и Long Polling;
- соблюдение лимитов MAX и безопасные повторы запросов;
- проверка подписи мини-приложений;
- полная типизация.

Библиотека сверена с OpenAPI-схемой MAX `0.0.34` и официальным Go SDK.
[Подробности](https://candycrimsie.github.io/aiomax2/upstream-conformance/)

## Участие

Ошибки и предложения — в
[Issues](https://github.com/CandyCrimsie/aiomax2/issues). Как подготовить
изменение, описано в
[CONTRIBUTING.md](https://github.com/CandyCrimsie/aiomax2/blob/main/CONTRIBUTING.md),
об уязвимостях сообщайте по инструкции из
[SECURITY.md](https://github.com/CandyCrimsie/aiomax2/blob/main/SECURITY.md).

Проект не связан с командой MAX. Лицензия —
[MIT](https://github.com/CandyCrimsie/aiomax2/blob/main/LICENSE).
