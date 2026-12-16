# Long Polling

При Long Polling бот сам спрашивает MAX о новых событиях. Не нужны ни домен, ни
сертификат, поэтому этот способ удобен для разработки.

!!! warning "Только для разработки"

    MAX ограничивает скорость Long Polling и срок хранения событий. На сервере
    используйте [Webhook](webhook.md).

```python
import asyncio
import os

from aiomax2 import Bot, Dispatcher

dp = Dispatcher()


async def main() -> None:
    bot = Bot(os.environ["MAX_BOT_TOKEN"])
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
```

Короткий вариант без `asyncio.run()` — `dp.run_polling(bot)`.

## Бот не получает события

**Проверьте подписку.** Пока у бота есть Webhook, Long Polling не работает.
Удалите подписки:

```python
async def remove_webhooks(bot: Bot) -> None:
    for subscription in await bot.get_subscriptions():
        await bot.unsubscribe(subscription.url)
```

**Проверьте тип события.** Бот запрашивает только те типы, для которых
зарегистрированы обработчики. Изменения прав бота через Long Polling не
приходят совсем.

**Проверьте, что бот запущен один раз.** Вторая копия с тем же токеном может
забрать события первой.

## Параметры

| Параметр | По умолчанию | Что делает |
|---|---|---|
| `polling_timeout` | `30` | Сколько секунд ждать событий в одном запросе |
| `limit` | `100` | Сколько событий получать за раз |
| `handle_as_tasks` | `True` | Обрабатывать события одновременно. С `False` — строго по очереди |
| `allowed_updates` | `None` | Типы событий. По умолчанию определяются по обработчикам |
| `close_bot_session` | `True` | Закрыть `Bot` после остановки |

Остальные именованные аргументы станут доступны в обработчиках:
`start_polling(bot, db=database)`.

## Остановка

Нажмите `Ctrl+C` или вызовите `await dp.stop_polling()` из другой задачи. Перед
выходом бот завершит текущий запрос и дождётся обработчиков, которые уже
работают.
