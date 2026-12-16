# Клавиатуры

Руководство: [Кнопки и callback](../keyboards.md).

## InlineKeyboardBuilder

::: aiomax2.utils.InlineKeyboardBuilder
    options:
      members_order: source
      show_root_heading: false

## Модели

`as_markup()` возвращает `InlineKeyboardAttachmentRequest`. Клавиатуру можно
собрать и вручную:

```python
from aiomax2.types import CallbackButton, InlineKeyboardAttachmentRequest, Keyboard

markup = InlineKeyboardAttachmentRequest(
    payload=Keyboard(buttons=[[CallbackButton(text="Да", payload="yes")]])
)
```

::: aiomax2.types.attachments
    options:
      members:
        - InlineKeyboardAttachmentRequest
        - Keyboard
        - CallbackButton
        - LinkButton
        - MessageButton
        - ClipboardButton
        - RequestContactButton
        - RequestGeoLocationButton
        - OpenAppButton
      members_order: source
      show_root_heading: false
      show_root_toc_entry: false
