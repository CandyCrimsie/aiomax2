# Types Reference

Все входящие MAX payload преобразуются в Pydantic-модели с
`extra="allow"`: новые поля upstream не теряются. Главные точки входа:

| Область | Основные типы |
|---|---|
| Пользователи | `User`, `UserWithPhoto`, `BotInfo`, `ChatMember`, `ChatAdmin` |
| Чаты | `Chat`, `Image` |
| Сообщения | `Message`, `MessageBody`, `Recipient`, `CommentMessage` |
| Callback | `Callback`, `CallbackQuery`, `CallbackAnswer` |
| Attachments | `PhotoAttachment`, `VideoAttachment`, request-модели и payloads |
| API responses | `SimpleQueryResult`, `Subscription`, `UploadEndpoint`, list-модели |
| Updates | Все классы перечислены в [Updates Reference](updates.md) |

## Base model

::: aiomax2.types.MAXObject
    options:
      members_order: source
      show_source: false

## Users и bot info

::: aiomax2.types.user
    options:
      members: true
      members_order: source
      show_source: false

## Chats

::: aiomax2.types.chat
    options:
      members: true
      members_order: source
      show_source: false

## Messages и comments

::: aiomax2.types.message
    options:
      members: true
      members_order: source
      show_source: false

## Callback

::: aiomax2.types.callback
    options:
      members: true
      members_order: source
      show_source: false

## Attachments и buttons

::: aiomax2.types.attachments
    options:
      members: true
      members_order: source
      show_source: false

## Mini apps

::: aiomax2.types.web_app
    options:
      members: true
      members_order: source
      show_source: false

## API response models

::: aiomax2.types.api
    options:
      members: true
      members_order: source
      show_source: false

## Enums

::: aiomax2.enums
    options:
      members: true
      members_order: source
      show_source: false

