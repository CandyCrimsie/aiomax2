# Dispatcher и Router

Руководства: [Обработчики и роутеры](../handlers.md),
[Long Polling](../polling.md), [Webhook](../webhook.md).

## Dispatcher

| Метод | Что делает |
|---|---|
| `start_polling()` | Запускает Long Polling |
| `run_polling()` | То же, но сам вызывает `asyncio.run()` |
| `stop_polling()` | Останавливает Long Polling |
| `webhook_router()` | Создаёт роутер FastAPI для Webhook |
| `feed_raw_update()` | Обрабатывает событие из словаря |
| `feed_update()` | Обрабатывает готовый `Update` |
| `close()` | Закрывает хранилище FSM |

::: aiomax2.Dispatcher
    options:
      members:
        - __init__
        - start_polling
        - run_polling
        - stop_polling
        - webhook_router
        - feed_raw_update
        - feed_update
        - close
      members_order: source
      show_bases: false
      show_root_heading: false

## Router

| Метод | Что делает |
|---|---|
| `include_router()`, `include_routers()` | Подключает вложенные роутеры |
| `resolve_used_update_types()` | Возвращает типы событий, для которых есть обработчики |

Декораторы событий перечислены на странице [Все события](../events.md).

::: aiomax2.Router
    options:
      members:
        - __init__
        - include_router
        - include_routers
        - resolve_used_update_types
        - propagate_event
      members_order: source
      show_bases: false
      show_root_heading: false

## BaseMiddleware

Руководство: [Middleware и зависимости](../middleware.md).

::: aiomax2.BaseMiddleware
    options:
      show_root_heading: false
