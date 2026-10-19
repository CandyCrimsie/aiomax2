# `Dispatcher` API Reference

`Dispatcher` — корневой `Router`: он связывает входящие updates, вложенные
routers, middleware, FSM и выбранный delivery mode.

```python
from aiomax2 import Bot, Dispatcher, Router


async def run(bot: Bot, router: Router) -> None:
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    try:
        await dispatcher.start_polling(bot)
    finally:
        await dispatcher.close()
```

## Основные методы

| Метод | Назначение |
|---|---|
| `feed_raw_update(bot, mapping, **kwargs)` | Распарсить raw JSON и запустить pipeline |
| `feed_update(bot, update, **kwargs)` | Обработать готовый typed `Update` |
| `start_polling(bot, ...)` | Асинхронный Long Polling loop |
| `run_polling(bot, ...)` | Синхронная точка входа через `asyncio.run()` |
| `stop_polling()` | Остановить активный polling loop |
| `webhook_router(path, bot=..., secret=...)` | Создать FastAPI `APIRouter` |
| `resolve_used_update_types()` | Собрать события handlers, включая nested routers |
| `close()` | Закрыть FSM storage |

`Dispatcher(storage=..., fsm_strategy=..., disable_fsm=..., **workflow_data)`
настраивает FSM и application dependencies.

Guides: [Структура приложения](../application-structure.md),
[Long Polling](../polling.md), [Webhook](../webhook.md),
[Dependency Injection](../dependency-injection.md).

::: aiomax2.Dispatcher
    options:
      members_order: source
      show_bases: false
      show_source: false

