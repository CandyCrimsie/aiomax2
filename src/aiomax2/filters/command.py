from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from aiomax2.types import Message

from .base import Filter


@dataclass(frozen=True, slots=True)
class CommandObject:
    prefix: str
    command: str
    args: str | None = None
    params: tuple[str, ...] = ()
    mention: str | None = None


class Command(Filter):
    """Match ``/command args`` and the MAX ``@bot /command:p1,p2 args`` form.

    A mention of another bot does not match once this bot's username is known,
    i.e. after ``Bot.get_my_info()``.
    """

    def __init__(
        self,
        *commands: str,
        prefix: str = "/",
        ignore_case: bool = False,
    ) -> None:
        if not commands:
            raise ValueError("at least one command is required")
        normalized: set[str] = set()
        for command in commands:
            command = command.removeprefix(prefix)
            if not command or any(char.isspace() for char in command):
                raise ValueError("command must be non-empty and contain no whitespace")
            normalized.add(command.casefold() if ignore_case else command)
        self.commands = frozenset(normalized)
        self.prefix = prefix
        self.ignore_case = ignore_case
        self._mention = re.compile(rf"@(\S+?)\s*(?={re.escape(prefix)})")

    async def __call__(
        self, event: Any, bot: Any = None, **_: Any
    ) -> bool | dict[str, CommandObject]:
        if not isinstance(event, Message) or not event.text:
            return False
        text = event.text
        mention: str | None = None
        if not text.startswith(self.prefix) and (match := self._mention.match(text)):
            mention = match.group(1)
            username = getattr(bot, "username", None)
            if username and mention.casefold() != username.casefold():
                return False
            text = text[match.end() :]
        if not text.startswith(self.prefix):
            return False
        raw = text[len(self.prefix) :]
        if not raw:
            return False
        parts = raw.split(maxsplit=1)
        command = parts[0]
        args = parts[1] if len(parts) == 2 else None
        params: tuple[str, ...] = ()
        if not self._is_known(command):
            command, _separator, raw_params = command.rpartition(":")
            if not raw_params or not self._is_known(command):
                return False
            params = tuple(raw_params.split(","))
        command_object = CommandObject(
            prefix=self.prefix,
            command=command,
            args=args,
            params=params,
            mention=mention,
        )
        return {"command": command_object}

    def _is_known(self, command: str) -> bool:
        return (command.casefold() if self.ignore_case else command) in self.commands


class CommandStart(Command):
    def __init__(self, *, prefix: str = "/", ignore_case: bool = False) -> None:
        super().__init__("start", prefix=prefix, ignore_case=ignore_case)
