"""fake_world.py: keeps the outside world out of a test. A connection, a listening port, a process, a changed file outside
the test's folder or an opened queue is refused; what a poster needs of the outside (the clock, chance, the console, a
program it starts) is a stand-in that goes through the test's scenario (fake_scenario.py).
"""
from __future__ import annotations

import builtins
import datetime
import os
import random
import socket
import subprocess
import sys
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from typing import Any, Self

import pytest

from fake_scenario import Scenario

THIS_PC = datetime.timedelta(hours=7)       # its own time is 7 hours ahead, so a mix-up with UTC shows

# Python's own names for what a process does (its audit events), from any module and under any name.
REACHES_OUT = {"socket.connect", "socket.bind", "socket.sendto", "subprocess.Popen", "os.system", "os.startfile",
               "os.exec", "os.spawn", "os.posix_spawn", "webbrowser.open"}
CHANGES_A_FOLDER = {"os.mkdir", "os.remove", "os.rename", "os.rmdir", "shutil.rmtree", "shutil.move"}
# Where the real queues are, in any checkout: a file in one of these is not even read.
QUEUE_FOLDERS = {("schedule-tweets", "data"), ("x-reply-guy", "data")}


class FakeDatetime(datetime.datetime):
    @classmethod
    def now(cls, tz: datetime.tzinfo | None = None) -> Self:
        moment = cls.combine(MOMENT.date(), MOMENT.timetz())
        return moment.astimezone(tz) if tz else (moment + THIS_PC).replace(tzinfo=None)


MOMENT = FakeDatetime(2026, 1, 2, 3, 4, 5, 678000, tzinfo=datetime.timezone.utc)


class Guard:
    """What the outside world is replaced with, for one test. `folder` is the only place it may change files in."""

    def __init__(self, scenario: Scenario, folder: Path) -> None:
        self.scenario, self.folder = scenario, folder
        self._mkdir, self._print = os.mkdir, print

    def watch(self, event: str, args: tuple[Any, ...]) -> None:
        """Python reports here what the process does, so there is no way round it."""
        if event in REACHES_OUT:
            self.scenario.refuse(f"{event}: {args[1:]}")
        opens = event == "open"
        named = args[:1] if opens else args
        paths = [Path(os.path.abspath(arg)) for arg in named if isinstance(arg, (str, os.PathLike))]
        if opens and any(path.parent.parts[-2:] in QUEUE_FOLDERS for path in paths):
            self.scenario.refuse(f"a real queue was opened: {args[0]}")
        writes = opens and args[2] & (os.O_WRONLY | os.O_RDWR)
        if (event in CHANGES_A_FOLDER or writes) and not all(map(self._inside, paths)):
            self.scenario.refuse(f"{event} outside the test's folder: {args}")

    def _inside(self, path: str | os.PathLike[str]) -> bool:
        return Path(os.path.abspath(path)).is_relative_to(self.folder)

    def put_in_place(self, patch: pytest.MonkeyPatch) -> None:
        """Each stand-in on its own module, so it holds wherever the poster's code is."""
        for owner, name, stand_in in (
                (time, "sleep", self.sleep), (time, "monotonic", lambda: self.scenario.now),
                (time, "time", MOMENT.timestamp), (datetime, "datetime", FakeDatetime),
                (random, "randint", self.randint), (builtins, "print", self.print), (os, "mkdir", self.mkdir),
                (subprocess, "run", partial(self.scenario.question, "subprocess.run")),
                (subprocess, "Popen", fake_popen(self.scenario)),
                (socket, "create_connection", self.create_connection),
                (socket.socket, "connect", staticmethod(partial(self.scenario.question, "socket.connect"))),
                (Path, "write_text", fake_write_text(self.scenario, self.folder))):
            patch.setattr(owner, name, stand_in)

    def sleep(self, seconds: float) -> None:
        self.scenario.step("time.sleep", seconds)
        self.scenario.now += seconds

    def randint(self, a: int, b: int) -> int:
        self.scenario.step("random.randint", a, b)
        return (a + b) // 2

    def print(self, *values: object, sep: str = " ", end: str = "\n", file: Any = None, flush: bool = False) -> None:
        text = (sep.join(map(str, values)) + end).removesuffix("\n")
        self.scenario.journal.append(f"{'stderr' if file is sys.stderr else 'stdout'}: {text}")
        self._print(*values, sep=sep, end=end, file=file, flush=flush)

    def mkdir(self, path: str | os.PathLike[str], mode: int = 0o777, *, dir_fd: int | None = None) -> None:
        if self.scenario.importing and not self._inside(path):
            self.scenario.journal.append(f"mkdir {path}: not made")
        else:
            self._mkdir(path, mode, dir_fd=dir_fd)

    def create_connection(self, address: tuple[str, int], *args: Any, **options: Any) -> socket.socket:
        self.scenario.question("socket.create_connection", address, *args, **options)
        return socket.socket()


def fake_write_text(scenario: Scenario, folder: Path) -> Callable[..., int]:
    writes = Path.write_text        # a function and not a method: it needs the path it is called on

    def write_text(path: Path, data: str, encoding: str | None = None, **options: Any) -> int:
        count = writes(path, data, encoding, **options)
        name = path.relative_to(folder).as_posix()
        scenario.journal.append(f"write {name} ({encoding})")
        scenario.written.setdefault(name, []).append(data)
        return count
    return write_text


def fake_popen(scenario: Scenario) -> type[subprocess.Popen[bytes]]:
    """A class, because the posters write subprocess.Popen[bytes] in their annotations. A test that answers
    `subprocess.Popen([...])` with None lets the poster start that program: nothing starts."""
    class FakePopen(subprocess.Popen[bytes]):
        def __init__(self, args: Any, **options: Any) -> None:
            scenario.question("subprocess.Popen", args, **options)

        def kill(self) -> None:
            scenario.step("process.kill")
    return FakePopen


GUARDS: list[Guard] = []        # the one in force. The hook can't be taken off again: without a guard it does nothing.
sys.addaudithook(lambda event, args: GUARDS[-1].watch(event, args) if GUARDS else None)


@contextmanager
def outside_world_kept_out(scenario: Scenario, folder: Path) -> Generator[None]:
    guard = Guard(scenario, folder)
    with pytest.MonkeyPatch.context() as patch:
        guard.put_in_place(patch)
        GUARDS.append(guard)
        try:
            yield
        finally:
            GUARDS.remove(guard)
