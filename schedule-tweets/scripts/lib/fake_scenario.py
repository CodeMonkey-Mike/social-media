"""fake_scenario.py: plays one test's scenario to a poster: each call it makes is written down, then answered the way the
test scripted it. What makes the calls (a page, the clock, `requests`) is built on it, in the other fake_ modules; how a
test uses it is at the top of fake_browser.py.
"""
from __future__ import annotations

from collections.abc import Generator, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from itertools import repeat
from types import SimpleNamespace
from typing import Any, NoReturn

NOTHING = object()                          # no answer was scripted


class Refused(BaseException):
    """What the guard forbids, or a call the test scripted no answer for."""


def shown(value: object) -> str:
    """An argument as the journal writes it. An object with no text of its own is only its class: no address."""
    return f"<{type(value).__name__}>" if type(value).__repr__ is object.__repr__ else repr(value)


@dataclass(frozen=True)
class Call:
    """One call the way the poster made it."""
    name: str                                                               # page.locator('video').first.count
    args: tuple[Any, ...] = ()
    options: Mapping[str, Any] = field(default_factory=dict[str, Any])
    looks: bool = False                                                     # an attribute: page.url has no brackets

    def __str__(self) -> str:
        given = [*map(shown, self.args), *(f"{name}={shown(value)}" for name, value in self.options.items())]
        return self.name if self.looks else f"{self.name}({', '.join(given)})"


class NoAnswer:
    """What a step gives back when the test scripted nothing for it: to be thrown away. Looking at it is refused."""

    def __init__(self, scenario: Scenario, call: Call) -> None:
        self._scenario, self._call = scenario, call

    def __repr__(self) -> str:
        return str(self._call)

    def __getattr__(self, name: str) -> NoReturn:
        if name.startswith("__"):
            raise AttributeError(name)
        self._scenario.refuse(f"the stand-in has no such call, and the test no answer: {self}.{name}")

    def __bool__(self) -> bool:
        self._scenario.refuse(f"what this gave back was used, and the test scripted nothing for it: {self}")


class Scenario:
    """The journal, the answers and the clock of one test."""

    def __init__(self) -> None:
        self.journal: list[str] = []
        self.refused: list[str] = []                # every refusal, also one the poster swallowed
        self.written: dict[str, list[str | bytes]] = {}     # all of each write, by the file's path in the folder
        self.now = 5000.0                           # time.monotonic; it doesn't start at 0
        self.importing = False                      # the poster is only being imported: its `main` doesn't run yet
        self._answers: dict[str, Iterator[object]] = {}

    def answer(self, call: str, *values: object) -> None:
        """What `call` gives: one value every time, or several in turn. See the top of fake_browser.py."""
        assert values, f"no answer given for {call}"
        assert not any(isinstance(value, type) for value in values), "give the exception to raise, not its class"
        self._answers[call] = repeat(values[0]) if len(values) == 1 else iter(values)

    def refuse(self, what: str) -> NoReturn:
        self.refused.append(what)
        raise Refused(what)

    def step(self, name: str, /, *args: Any, **options: Any) -> Any:
        """A call the poster makes for what it does."""
        call = Call(name, args, options)
        self.journal.append(str(call))
        value = self._scripted(call)
        return NoAnswer(self, call) if value is NOTHING else value

    def question(self, name: str, /, *args: Any, **options: Any) -> Any:
        """A call whose answer, or whose timeout, decides what the poster does next."""
        self.journal.append(str(Call(name, args, options)))
        return self._answer_to(Call(name, args, options))

    def look(self, name: str) -> Any:
        """The same for an attribute: page.url."""
        self.journal.append(name)
        return self._answer_to(Call(name, looks=True))

    @contextmanager
    def arrival(self, name: str, /, *args: Any, **options: Any) -> Generator[SimpleNamespace]:
        """`with page.expect_popup() as info:` the answer is looked up when the block ends, which has its own line."""
        self.journal.append(str(Call(name, args, options)))
        info = SimpleNamespace()
        yield info
        self.journal.append(f"{name}: the block ends")
        info.value = self._answer_to(Call(name, args, options))

    def _answer_to(self, call: Call) -> Any:
        value = self._scripted(call)
        if value is NOTHING:
            self.refuse(f"the test scripted no answer for {call}")
        return value

    def _scripted(self, call: Call) -> object:
        answers = self._answers.get(str(call)) or self._answers.get(str(replace(call, options={})))
        if answers is None:
            return NOTHING
        value = next(answers, NOTHING)
        if value is NOTHING:
            self.refuse(f"asked more often than the test has answers: {call}")
        if callable(value):
            value = value(*call.args, **call.options)
        if isinstance(value, BaseException):
            raise value
        return value
