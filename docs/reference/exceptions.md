# Exceptions Reference

Все framework exceptions наследуются от `Aiomax2Error`.

```python
from aiomax2 import Bot
from aiomax2.exceptions import MaxAPIError, NetworkError


async def inspect_bot(bot: Bot) -> None:
    try:
        await bot.get_my_info()
    except NetworkError as error:
        print("Сеть или timeout", error)
    except MaxAPIError as error:
        print(error.status, error.message, error.payload)
```

| Группа | Классы |
|---|---|
| Configuration/client | `ConfigurationError`, `ValidationError`, `BotNotBoundError`, `RouterError` |
| Transport | `ClientError`, `NetworkError`, `RequestTimeoutError`, `ResponseDecodeError` |
| MAX HTTP | `BadRequestError`, `UnauthorizedError`, `ForbiddenError`, `NotFoundError`, `MethodNotAllowedError`, `RateLimitError`, `ServerError` |
| Webhook | `WebhookSecretError`, `WebhookPayloadError` |
| Handler flow | `SkipHandler` |

Практика: [Обработка ошибок](../errors.md).

::: aiomax2.exceptions
    options:
      members: true
      members_order: source
      show_source: false
