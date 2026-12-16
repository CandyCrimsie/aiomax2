# Типы

Все модели импортируются из `aiomax2.types`, перечисления — из `aiomax2.enums`.
Если MAX добавит новое поле, модель сохранит его, даже если библиотека о нём не
знает.

## Сообщения { #messages }

::: aiomax2.types.message
    options:
      members:
        - Message
        - MessageBody
        - Recipient
        - LinkedMessage
        - NewMessageLink
        - NewMessageBody
        - MessageStat
        - CommentMessage
        - CommentMessageBody
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false

## Нажатия кнопок { #callback }

::: aiomax2.types.callback
    options:
      members:
        - CallbackQuery
        - Callback
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false

## События { #updates }

::: aiomax2.types.update
    options:
      members:
        - Update
        - MessageCreatedUpdate
        - MessageCallbackUpdate
        - MessageEditedUpdate
        - MessageRemovedUpdate
        - CommentCreatedUpdate
        - CommentEditedUpdate
        - CommentRemovedUpdate
        - BotAddedToChatUpdate
        - BotRemovedFromChatUpdate
        - UserAddedToChatUpdate
        - UserRemovedFromChatUpdate
        - BotStartedUpdate
        - BotStoppedUpdate
        - DialogClearedUpdate
        - DialogRemovedUpdate
        - DialogMutedUpdate
        - DialogUnmutedUpdate
        - ChatTitleChangedUpdate
        - BotAdminPermissionsChangedUpdate
        - parse_update
        - UpdateList
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false

## Пользователи и чаты { #users }

::: aiomax2.types.user
    options:
      members:
        - User
        - UserWithPhoto
        - BotCommand
        - BotInfo
        - ChatMember
        - ChatAdmin
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false

::: aiomax2.types.chat
    options:
      members:
        - Image
        - Chat
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false

## Вложения { #attachments }

Входящие вложения называются `...Attachment`, исходящие —
`...AttachmentRequest`. Кнопки описаны на странице [Клавиатуры](keyboards.md).

::: aiomax2.types.attachments
    options:
      members:
        - PhotoAttachment
        - PhotoAttachmentPayload
        - VideoAttachment
        - AudioAttachment
        - FileAttachment
        - ContactAttachment
        - ContactAttachmentPayload
        - StickerAttachment
        - StickerAttachmentPayload
        - ShareAttachment
        - LocationAttachment
        - PhotoAttachmentRequest
        - VideoAttachmentRequest
        - AudioAttachmentRequest
        - FileAttachmentRequest
        - ContactAttachmentRequest
        - ContactAttachmentRequestPayload
        - StickerAttachmentRequest
        - ShareAttachmentRequest
        - LocationAttachmentRequest
        - MarkupElement
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false

## Ответы API { #api }

::: aiomax2.types.api
    options:
      members:
        - SimpleQueryResult
        - SendMessageResult
        - SendCommentResult
        - MessageList
        - CommentMessageList
        - BotCommandsInfo
        - GetPinnedMessageResult
        - ChatMembersList
        - ChatAdminsList
        - FailedUserDetails
        - ModifyMembersResult
        - Subscription
        - GetSubscriptionsResult
        - UploadEndpoint
        - VideoUrls
        - VideoAttachmentDetails
        - CallbackAnswer
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false

## Мини-приложения { #web-app }

::: aiomax2.utils.validate_init_data

::: aiomax2.types.web_app
    options:
      members:
        - WebAppUser
        - WebAppChat
        - WebAppInitData
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false

## Перечисления { #enums }

::: aiomax2.enums
    options:
      members:
        - ChatType
        - ChatStatus
        - ChatAdminPermission
        - TextFormat
        - MessageLinkType
        - UploadType
        - SenderAction
        - UpdateType
        - AttachmentType
        - VideoType
        - MarkupType
        - ButtonType
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false
