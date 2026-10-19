# Keyboards Reference

Практическое руководство: [Inline-клавиатуры](../keyboards.md).

## Builder

::: aiomax2.utils.InlineKeyboardBuilder
    options:
      members_order: source
      show_source: false

## Keyboard models

::: aiomax2.types.Keyboard
    options:
      show_source: false

::: aiomax2.types.InlineKeyboardAttachmentRequest
    options:
      show_source: false

## Buttons

| MAX type | Модель |
|---|---|
| `callback` | `CallbackButton` |
| `link` | `LinkButton` |
| `request_contact` | `RequestContactButton` |
| `request_geo_location` | `RequestGeoLocationButton` |
| `message` | `MessageButton` |
| `open_app` | `OpenAppButton` |
| `clipboard` | `ClipboardButton` |

::: aiomax2.types.attachments
    options:
      members:
        - CallbackButton
        - LinkButton
        - RequestContactButton
        - RequestGeoLocationButton
        - MessageButton
        - OpenAppButton
        - ClipboardButton
      members_order: source
      show_source: false

