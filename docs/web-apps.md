# Мини-приложения

MAX передаёт мини-приложению строку `window.WebApp.initData` с данными
пользователя и подписью. Отправьте её на свой сервер и проверьте подпись,
прежде чем доверять содержимому:

```python
from aiomax2.exceptions import InitDataError
from aiomax2.utils import validate_init_data


def authenticate(init_data: str, bot_token: str) -> int | None:
    try:
        data = validate_init_data(init_data, bot_token, max_age=3600)
    except InitDataError:
        return None
    return data.user.id if data.user is not None else None
```

Функция возвращает `WebAppInitData` с полями `user`, `chat`, `ip`, `query_id`,
`auth_date` и `start_param`. Любое из них может быть `None`.

`auth_date` — Unix timestamp в секундах. Подпись сама по себе не устаревает,
поэтому задавайте `max_age`, чтобы перехваченную строку нельзя было
использовать бесконечно.

!!! danger

    Не передавайте токен бота в клиентский код: проверка выполняется только на
    сервере.

## Reference

::: aiomax2.utils.validate_init_data
    options:
      show_source: false

Модели описаны в [Types Reference](reference/types.md#mini-apps).
