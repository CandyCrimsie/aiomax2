# Форматирование текста

Без параметра `format` текст отправляется как есть. Чтобы включить разметку,
выберите HTML или Markdown:

```python
from aiomax2 import TextFormat
from aiomax2.types import Message


async def formatted(message: Message) -> None:
    await message.answer("<b>Важно:</b> бот обновлён", format=TextFormat.HTML)
    await message.answer("**Важно:** бот обновлён", format=TextFormat.MARKDOWN)
```

Вместо `TextFormat` можно передать строку `"html"` или `"markdown"`.

| Вид | HTML | Markdown |
|---|---|---|
| Жирный | `<b>`, `<strong>` | `**текст**`, `__текст__` |
| Курсив | `<i>`, `<em>` | `*текст*`, `_текст_` |
| Подчёркнутый | `<u>`, `<ins>` | `++текст++` |
| Зачёркнутый | `<s>`, `<del>` | `~~текст~~` |
| Выделенный | `<mark>` | `^^текст^^` |
| Код | `<code>`, `<pre>` | `` `код` `` |
| Ссылка | `<a href="https://max.ru">MAX</a>` | `[MAX](https://max.ru)` |
| Упоминание | `<a href="max://user/100">Имя</a>` | `[Имя](max://user/100)` |
| Заголовок | `<h1>` … `<h6>` | `# Заголовок` |
| Цитата | `<blockquote>` | `> Цитата` |

!!! warning "Текст от пользователя"

    Библиотека не экранирует текст. Если вставляете в HTML то, что написал
    пользователь, обработайте это функцией `html.escape()`:

    ```python
    import html


    async def greet(message: Message) -> None:
        name = html.escape(message.text or "")
        await message.answer(f"Привет, <b>{name}</b>", format=TextFormat.HTML)
    ```

Ссылки и упоминания в [комментариях](comments.md) MAX не поддерживает.

Markdown здесь свой, он отличается от Markdown в Telegram и на GitHub. Полное
описание — в
[документации MAX](https://dev.max.ru/docs-api/use-cases/sending-messages/text-formatting).
