# `CallbackQuery` Reference

`router.callback_query()` получает `CallbackQuery`, собранный из MAX
`MessageCallbackUpdate`.

```python
@router.callback_query(F.payload == "confirm")
async def confirm(callback: CallbackQuery) -> None:
    await callback.answer(text="Готово")
```

| Поле | Тип | Назначение |
|---|---|---|
| `timestamp` | `int` | Время callback |
| `callback_id` | `str` | ID для `POST /answers` |
| `payload` | `str \| None` | Payload кнопки |
| `user` | `User` | Нажавший пользователь |
| `message` | `Message \| None` | Исходное сообщение |
| `user_locale` | `str \| None` | Locale пользователя |

Унаследованный `answer()` принимает `notification`, готовый `message` или
convenience-поля `text`, `attachments`, `reply_markup`, `format` и возвращает
`bool`.

Практический flow: [Callback](../callbacks.md).

::: aiomax2.types.CallbackQuery
    options:
      members_order: source
      show_bases: true
      show_source: false
