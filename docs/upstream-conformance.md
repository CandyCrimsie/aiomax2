# Сверка с официальной реализацией MAX

Аудит выполнен 16 декабря 2026 года по upstream-источникам:

- OpenAPI `0.0.34`, repository HEAD `0016ff3b8cd54c3842b662c8a440eb87ed9cb2b1`;
- официальный Go SDK, ветка `v2`, commit `b85ecfb4115ddd29cf76cd267eecd399edddca68`;
- официальный Go SDK, ветка `v3` (release candidate), commit `1e40528942fb8f28c049c0883ad2da2c4fc5c399`;
- [история изменений API](https://dev.max.ru/docs-api/changelog-api/).

Wire contract определяется актуальной OpenAPI и воспроизводимым поведением
MAX. Go SDK используется как behavioral reference: для request construction,
updates, uploads, errors и retries. Он не задаёт архитектуру Python API.

## Результат по областям

| Область | Результат сверки |
|---|---|
| Bot, chats, messages, comments | Текущие endpoints, query/body shapes и response models покрыты high-level методами, кроме удалённых операций |
| Updates | Все 19 discriminator OpenAPI типизированы; 36 update/Webhook fixtures Go SDK v2 проходят parsing |
| Attachments и keyboards | Все текущие attachment и семь button types представлены; документированные сочетания вложений проверяются локально |
| Uploads | Multipart field `data`, type-specific token source и XML/empty responses согласованы с Go SDK и документацией |
| Errors и retries | Wire error сохраняется в `payload`; timeout отделён от прочих network errors; повторяется только безопасный или явно разрешённый запрос |
| Polling и Webhook | Marker, cancellation, filters, secret и HTTP response semantics сверены; механизмы доставки одновременно не запускаются |

## Осознанные различия

### Удалённые и legacy API

Удалённые и устаревшие методы намеренно не возвращались в `aiomax2`:

- `GET /chats` отсутствует в актуальной OpenAPI и текущем Go SDK v2.
  Официальная документация сообщает, что метод больше не поддерживается
  с июня 2026 года.
- `DELETE /chats/{chatId}` и `PATCH /me` присутствуют в Go SDK v2, но
  отсутствуют в актуальной OpenAPI и удалены из Go SDK v3.
- Поля Webhook-подписки `version` и `self_signed_cert` всё ещё присутствуют
  в Go SDK v2, но отсутствуют в актуальной OpenAPI. `aiomax2` их не отправляет.
- Поле `BotInfo.is_official` присутствует в Go SDK v2, но отсутствует
  в актуальной OpenAPI и документации MAX, поэтому не является частью
  типизированного публичного API `aiomax2`.

### Отличия реализации

- Go upload client не добавляет Authorization на upload host. Текущий media
  guide MAX явно требует token для image upload, поэтому `aiomax2` добавляет
  его только для image flow. Video, audio и file upload не наследуют API
  Authorization.
- Go `updateRaw.FromRaw()` сводит wire events к одной плоской структуре.
  `aiomax2` сохраняет исходные typed update models. Для FSM callback actor
  берётся из `callback.user`, а не из recipient исходного сообщения: это
  пользователь, фактически нажавший кнопку.
- `bot_admin_permissions_changed` присутствует в актуальной OpenAPI,
  Webhook и Go SDK v3, но пока недоступен через Long Polling.
- `VideoAttachment.video_type` есть только в Go SDK v2, а
  `AudioAttachment.duration` — в Go SDK v2 и v3. В OpenAPI их нет, поэтому
  оба поля optional.
- `validate_init_data()` проверяет подпись до разбора содержимого и, как
  требует документация MAX, отклоняет повторяющиеся параметры. Go SDK
  принимает первый из нескольких `hash`.
- Как и Go SDK, `aiomax2` передаёт заголовки `X-Max-Client-Name`,
  `X-Max-Client-Version` и `X-Max-Client-Runtime` с названием и версией
  библиотеки и версией Python.
- Client-side rate limiting, строгий TLS, typed exception hierarchy и
  bounded `attachment.not.ready` retry — дополнительные защитные свойства
  Python-клиента, не меняющие wire contract MAX.

## Известные особенности MAX

- Comment update payload в OpenAPI называется `message` и ссылается на
  обычный `Message`, хотя comment endpoints возвращают `CommentMessage`.
  `aiomax2` следует discriminator contract без искусственной конвертации.
- Notification-only callback сериализуется по OpenAPI и в live-наблюдении
  возвращал `success=true`, `message=null`, но уведомление могло не
  отображаться в Web, Android и iOS. Библиотека не создаёт message fallback.
- Устаревшее поле `User.name` всё ещё возвращается MAX и присутствует в
  официальных Go fixtures. Оно типизировано как optional; для нового кода
  используйте `first_name` и `last_name`.
- Неизвестный будущий `update_type` остаётся generic `Update`, а новые поля
  сохраняются благодаря `extra="allow"`.

Полная таблица endpoints и эксплуатационных ограничений находится в
[покрытии API](api-coverage.md).
