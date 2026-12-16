# Диалоги (FSM)

FSM помогает вести разговор из нескольких шагов: бот запоминает, на каком шаге
пользователь и что он уже ответил.

## Пример: анкета

```python
from aiomax2 import Router
from aiomax2.filters import Command
from aiomax2.fsm import FSMContext, State, StatesGroup
from aiomax2.types import Message

router = Router()


class Form(StatesGroup):
    name = State()
    age = State()


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Отменено")


@router.message(Command("form"))
async def start_form(message: Message, state: FSMContext) -> None:
    await state.set_state(Form.name)
    await message.answer("Как вас зовут?")


@router.message(Form.name)
async def get_name(message: Message, state: FSMContext) -> None:
    if not message.text:
        await message.answer("Напишите имя текстом")
        return
    await state.update_data(name=message.text)
    await state.set_state(Form.age)
    await message.answer("Сколько вам лет?")


@router.message(Form.age)
async def get_age(message: Message, state: FSMContext) -> None:
    if not message.text or not message.text.isdecimal():
        await message.answer("Напишите возраст числом")
        return
    data = await state.get_data()
    await state.clear()
    await message.answer(f"Записал: {data['name']}, {message.text}")
```

Как это работает:

1. `StatesGroup` перечисляет шаги.
2. `set_state()` переводит пользователя на шаг.
3. `Form.name` в декораторе — фильтр: обработчик сработает только на этом шаге.
4. `update_data()` сохраняет ответ, `get_data()` возвращает все ответы.
5. `clear()` завершает диалог и удаляет данные.

`/cancel` зарегистрирован первым. Иначе на шаге `Form.name` бот принял бы
текст «/cancel» за имя.

## Методы FSMContext

| Метод | Что делает |
|---|---|
| `set_state(state)` | Переходит к шагу |
| `get_state()` | Возвращает имя шага, например `"Form:name"`, или `None` |
| `update_data(**values)` | Дополняет сохранённые данные |
| `get_data()` | Возвращает данные |
| `set_data(data)` | Заменяет данные целиком |
| `clear()` | Сбрасывает шаг и данные |

## Несколько шагов в одном фильтре

```python
from aiomax2.filters import StateFilter


@router.message(Command("status"), StateFilter(Form.name, Form.age))
async def in_form(message: Message) -> None:
    await message.answer("Вы заполняете анкету")


@router.message(Command("status"), StateFilter(None))
async def no_form(message: Message) -> None:
    await message.answer("Анкета не начата")
```

`StateFilter(None)` срабатывает, когда диалога нет.

Как и `/cancel`, такие команды регистрируйте выше обработчиков шагов, иначе их
текст примут за ответ.

## Чьё это состояние

По умолчанию у каждого пользователя своё состояние в каждом чате. Это можно
изменить:

```python
from aiomax2 import Dispatcher
from aiomax2.fsm import FSMStrategy

dp = Dispatcher(fsm_strategy=FSMStrategy.CHAT)
```

| Стратегия | Состояние общее для |
|---|---|
| `USER_IN_CHAT` | Одного пользователя в одном чате |
| `CHAT` | Всех участников чата |
| `GLOBAL_USER` | Одного пользователя во всех чатах |

Если FSM не нужен, отключите его: `Dispatcher(disable_fsm=True)`.

## Где хранятся данные

По умолчанию всё лежит в памяти процесса (`MemoryStorage`). Данные пропадут
при перезапуске, а несколько процессов не увидят состояния друг друга.

Для постоянного хранения напишите своё хранилище на основе `BaseStorage`.
Пример с JSON-файлом показывает, какие методы нужны:

```python
import json
from pathlib import Path
from typing import Any

from aiomax2.fsm import BaseStorage, StorageKey


class JsonStorage(BaseStorage):
    """Учебный пример: для рабочего бота возьмите базу данных."""

    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self.records: dict[str, dict[str, Any]] = {}
        if self.path.exists():
            self.records = json.loads(self.path.read_text("utf-8"))

    def _save(self, key: StorageKey, field: str, value: Any) -> None:
        name = f"{key.bot_id}:{key.chat_id}:{key.user_id}"
        self.records.setdefault(name, {})[field] = value
        self.path.write_text(json.dumps(self.records), "utf-8")

    def _load(self, key: StorageKey) -> dict[str, Any]:
        return self.records.get(f"{key.bot_id}:{key.chat_id}:{key.user_id}", {})

    async def set_state(self, key: StorageKey, state: str | None) -> None:
        self._save(key, "state", state)

    async def get_state(self, key: StorageKey) -> str | None:
        return self._load(key).get("state")

    async def set_data(self, key: StorageKey, data: dict[str, Any]) -> None:
        self._save(key, "data", data)

    async def get_data(self, key: StorageKey) -> dict[str, Any]:
        return dict(self._load(key).get("data", {}))
```

Передайте хранилище в `Dispatcher(storage=JsonStorage("fsm.json"))`. Если ему
нужно закрывать соединение, переопределите `close()` и вызывайте
`await dp.close()` при остановке бота.

!!! note "Ключ состояния"

    Пока бот не вызвал `get_my_info()`, вместо его ID в ключе используется хеш
    токена. С постоянным хранилищем вызывайте `get_my_info()` до начала
    обработки событий, чтобы ключи всегда были одинаковыми.

Сигнатуры всех классов — в [справочнике FSM](reference/fsm.md).
