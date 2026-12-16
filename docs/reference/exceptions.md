# Исключения

Руководство: [Ошибки и лимиты](../errors.md).

```text
Aiomax2Error
├── MaxAPIError                 MAX ответил ошибкой
│   ├── BadRequestError         400
│   ├── UnauthorizedError       401
│   ├── ForbiddenError          403
│   ├── NotFoundError           404
│   ├── MethodNotAllowedError   405
│   ├── RateLimitError          429
│   └── ServerError             5xx
├── ClientError                 корректного ответа нет
│   ├── NetworkError
│   │   └── RequestTimeoutError
│   └── ResponseDecodeError
├── ValidationError             неверные аргументы
│   └── InitDataError           подпись мини-приложения не прошла проверку
├── WebhookSecretError          неверный секрет
├── WebhookPayloadError         тело запроса — не событие MAX
├── BotNotBoundError            объект создан вручную и не связан с Bot
├── RouterError                 ошибка подключения роутера
├── ConfigurationError
├── UnsupportedUpdateError
└── SkipHandler                 передать событие следующему обработчику
```

::: aiomax2.exceptions
    options:
      members:
        - Aiomax2Error
        - ConfigurationError
        - ClientError
        - NetworkError
        - RequestTimeoutError
        - ResponseDecodeError
        - MaxAPIError
        - BadRequestError
        - UnauthorizedError
        - ForbiddenError
        - NotFoundError
        - MethodNotAllowedError
        - RateLimitError
        - ServerError
        - ValidationError
        - InitDataError
        - BotNotBoundError
        - RouterError
        - UnsupportedUpdateError
        - WebhookSecretError
        - WebhookPayloadError
        - SkipHandler
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false
