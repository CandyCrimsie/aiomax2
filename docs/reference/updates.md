# Updates Reference

`parse_update()` выбирает typed-класс по `update_type`. Неизвестный будущий
discriminator остаётся generic `Update`, а дополнительные поля сохраняются.

| MAX `update_type` | Класс | Event object handler |
|---|---|---|
| `message_created` | `MessageCreatedUpdate` | `Message` |
| `message_callback` | `MessageCallbackUpdate` | `CallbackQuery` |
| `message_edited` | `MessageEditedUpdate` | `Message` |
| `message_removed` | `MessageRemovedUpdate` | тот же Update |
| `comment_created` | `CommentCreatedUpdate` | `Message` |
| `comment_edited` | `CommentEditedUpdate` | `Message` |
| `comment_removed` | `CommentRemovedUpdate` | тот же Update |
| `bot_added` | `BotAddedToChatUpdate` | тот же Update |
| `bot_removed` | `BotRemovedFromChatUpdate` | тот же Update |
| `user_added` | `UserAddedToChatUpdate` | тот же Update |
| `user_removed` | `UserRemovedFromChatUpdate` | тот же Update |
| `bot_started` | `BotStartedUpdate` | тот же Update |
| `bot_stopped` | `BotStoppedUpdate` | тот же Update |
| `dialog_cleared` | `DialogClearedUpdate` | тот же Update |
| `dialog_removed` | `DialogRemovedUpdate` | тот же Update |
| `dialog_muted` | `DialogMutedUpdate` | тот же Update |
| `dialog_unmuted` | `DialogUnmutedUpdate` | тот же Update |
| `chat_title_changed` | `ChatTitleChangedUpdate` | тот же Update |
| `bot_admin_permissions_changed` | `BotAdminPermissionsChangedUpdate` | тот же Update |

Usage и observer names: [Все события](../events.md).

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
        - UpdateList
        - parse_update
      members_order: source
      show_source: false

