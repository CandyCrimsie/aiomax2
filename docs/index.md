# aiomax2

Асинхронный Python-фреймворк для ботов в мессенджере MAX. Если вы писали на
aiogram 3, многое покажется знакомым: `Bot`, `Dispatcher`, `Router`, фильтры,
middleware и FSM.

```python
import asyncio
import os

from aiomax2 import Bot, Dispatcher
from aiomax2.filters import Command
from aiomax2.types import Message

dp = Dispatcher()


@dp.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer("Привет из MAX!")


async def main() -> None:
    bot = Bot(os.environ["MAX_BOT_TOKEN"])
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
```

[Написать первого бота](quickstart.md){ .md-button .md-button--primary }
[Установка](installation.md){ .md-button }

## Что умеет

- обрабатывать все события MAX: сообщения, нажатия кнопок, комментарии,
  изменения в чатах;
- отбирать события командами, фильтром `F` и собственными условиями;
- вести многошаговые диалоги через FSM;
- собирать inline-клавиатуры со всеми типами кнопок MAX;
- загружать фото, видео, аудио и файлы;
- принимать события через Webhook в production и Long Polling при разработке;
- соблюдать лимиты MAX и повторять запросы, когда это безопасно;
- проверять подпись данных мини-приложений.

## Куда идти

| Хочу | Страница |
|---|---|
| Запустить первого бота | [Первый бот](quickstart.md) |
| Исправить ошибку сертификата | [Сертификаты](certificates.md) |
| Понять, как выбирается обработчик | [Обработчики и роутеры](handlers.md) |
| Узнать, какие бывают события | [Все события](events.md) |
| Добавить кнопки | [Кнопки и callback](keyboards.md) |
| Выложить бота на сервер | [Webhook](webhook.md) |
| Найти готовое решение | [Рецепты](recipes.md) |
| Посмотреть все методы | [Методы Bot](reference/bot.md) |
| Перейти с aiogram | [Миграция с aiogram](migration-from-aiogram.md) |

Готовые программы лежат в каталоге
[`examples`](https://github.com/CandyCrimsie/aiomax2/tree/main/examples).
