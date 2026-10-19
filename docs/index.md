# aiomax2

`aiomax2` — асинхронный Python-фреймворк для актуального MAX Bot API. Он
предоставляет `Bot`, `Dispatcher`, `Router`, filters, middleware, FSM, Long
Polling и Webhook, сохраняя реальные модели и ограничения MAX.

Текущая стабильная версия — `0.1.0`.

## Установка

Требуется Python 3.12 или новее:

```bash
pip install aiomax2
```

## Минимальный бот

```python
import asyncio
import os

from aiomax2 import Bot, Dispatcher, Router
from aiomax2.filters import Command
from aiomax2.types import Message

router = Router()


@router.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer("Привет из MAX!")


async def main() -> None:
    bot = Bot(os.environ["MAX_BOT_TOKEN"])
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    try:
        await dispatcher.start_polling(bot)
    finally:
        await dispatcher.close()


if __name__ == "__main__":
    asyncio.run(main())
```

## Что дальше

- [Написать handler](handlers.md) — первое сообщение, команда и callback.
- [Посмотреть все события](events.md) — все observers и объекты handlers.
- [Настроить filters](filters.md) — `Command`, `F` и собственные фильтры.
- [Отправлять сообщения](messages.md) — `Bot.send_message()` и shortcuts
  `Message.answer()` / `reply()`.
- [Собрать клавиатуру](keyboards.md) — семь актуальных типов кнопок MAX.
- [Выбрать режим запуска](polling.md) — Long Polling для разработки или
  [Webhook](webhook.md) для production.

## Быстрые ссылки

| Задача | Страница |
|---|---|
| Найти готовый snippet | [Шпаргалка](recipes.md) |
| Обработать `/start` | [Command](commands.md) |
| Отфильтровать событие | [Magic Filter `F`](magic-filter.md) |
| Сохранить состояние диалога | [FSM](fsm.md) |
| Посмотреть все методы клиента | [Bot API Reference](reference/bot.md) |
| Посмотреть поля сообщения | [Message Reference](reference/message.md) |
| Разобраться с типами MAX | [Types Reference](reference/types.md) |

Рабочие примеры находятся в каталоге
[`examples/`](https://github.com/CandyCrimsie/aiomax2/tree/main/examples).
Wire semantics и ограничения сверяются с
[официальной документацией MAX](https://dev.max.ru/docs-api).
