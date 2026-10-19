# `Router` API Reference

`Router` группирует observers и может включать дочерние routers.

```python
from aiomax2 import Router

root = Router(name="root")
orders = Router(name="orders")
root.include_router(orders)
```

## Public API

| API | Назначение |
|---|---|
| `include_router(router)` | Подключить один дочерний Router |
| `include_routers(*routers)` | Подключить несколько routers |
| `resolve_used_update_types()` | Отсортированный список используемых MAX update types |
| `propagate_event(update, data)` | Низкоуровневая маршрутизация typed Update |
| `router.<event>` | `EventObserver` для регистрации handlers |

`message` — alias `message_created`, а `callback_query` — alias
`message_callback`. Полный список: [Все события](../events.md).

::: aiomax2.Router
    options:
      members_order: source
      show_bases: false
      show_source: false

