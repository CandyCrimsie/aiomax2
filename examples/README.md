# Примеры

Установите библиотеку, задайте токен и запустите любой файл:

```bash
pip install aiomax2
export MAX_BOT_TOKEN="ваш-токен"
python examples/basic_bot.py
```

## Основы

| Файл | Что показывает |
|---|---|
| `basic_bot.py` | Минимальный бот |
| `commands.py` | Команды с аргументами |
| `filters.py` | Условия `F` |
| `routers.py` | Вложенные роутеры и общие зависимости |
| `middleware.py` | Middleware и передача данных в обработчик |
| `fsm.py` | Диалог из двух шагов |
| `errors.py` | Обработка ошибок |

## Возможности MAX

| Файл | Что показывает |
|---|---|
| `message_actions.py` | Ответ, изменение и удаление сообщения |
| `callbacks.py` | Кнопка и ответ на нажатие |
| `keyboards.py` | Все виды кнопок |
| `formatting.py` | HTML и Markdown |
| `uploads.py` | Фото, видео, аудио и файлы |
| `send_action.py` | Статус «печатает…» |
| `comments.py` | Комментарий к посту |

## Запуск и подключение

| Файл | Что показывает |
|---|---|
| `fastapi_webhook.py` | Webhook на FastAPI |
| `modes.py` | Выбор Long Polling или Webhook через `MAX_MODE` |
| `subscriptions.py` | Создание подписки |
| `custom_ca.py` | Файл с сертификатами |
| `custom_session.py` | Своя сессия aiohttp |
| `live_updates.py` | [Проверка библиотеки на реальном MAX](https://candycrimsie.github.io/aiomax2/live-testing/) |

## Webhook

```bash
export MAX_WEBHOOK_BASE_URL="https://bot.example.ru"
export MAX_WEBHOOK_SECRET="случайная-строка-из-латинских-букв"
uvicorn examples.fastapi_webhook:app --host 127.0.0.1 --port 8000
```

Пока подписка активна, Long Polling не работает. Как её удалить, описано в
[документации](https://candycrimsie.github.io/aiomax2/polling/).
