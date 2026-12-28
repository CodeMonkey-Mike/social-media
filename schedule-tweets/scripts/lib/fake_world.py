"""fake_world.py: keeps the outside world out of a test. A connection, a listening port, a new process, a changed file
outside the test's folder or an opened queue is refused; what a poster needs of the outside (the clock, chance, the
console, its files, a program it starts) is a stand-in that goes through the test's scenario (fake_scenario.py).

HOW FAR THE GUARD REACHES. Python tells what a process is about to do (its audit events), whatever module or name it is
done by, and what it tells under a name in the tables below is refused. It doesn't tell everything, so there are ways round
the guard: what compiled code does by itself (a DLL called with ctypes), a file that was opened before the guard was in
force, and a hard link that was made before it. No script here uses one (looked for on 2026-12-28).
"""
from __future__ import annotations

import builtins
import datetime
import inspect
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

from fake_patch import in_place
from fake_scenario import Scenario

THIS_PC = datetime.timedelta(hours=7)       # its own time is 7 hours ahead, so a mix-up with UTC shows

# Python's own names for what a process does: a connection (a name looked up is one too), a port, a new process.
REACHES_OUT = {"socket.connect", "socket.bind", "socket.sendto", "socket.sendmsg", "socket.getaddrinfo",
               "socket.gethostbyname", "socket.gethostbyaddr", "socket.getnameinfo", "webbrowser.open",
               "subprocess.Popen", "os.system", "os.startfile", "os.exec", "os.spawn", "os.posix_spawn", "os.fork",
               "os.forkpty", "_winapi.CreateProcess"}
# Each may change every file it names. A link does too: what is written to the one name is in the file of the other.
CHANGES = {"os.mkdir", "os.remove", "os.rename", "os.rmdir", "os.link", "os.symlink", "os.truncate", "os.chmod",
           "os.chown", "os.utime", "shutil.rmtree", "shutil.move", "sqlite3.connect", "_winapi.CreateFile",
           "_winapi.CreateJunction"}
COPIES = {"_winapi.CopyFile2"}      # shutil.copy2: it only reads the first. (shutil.copy opens both, as any script does.)
# How a file is opened to change it. With the last one Windows deletes it as soon as it is closed.
OPENED_TO_CHANGE = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | getattr(os, "O_TEMPORARY", 0)
A_DEVICE = "\\\\.\\"             # a pipe between two processes is one. To ask for its real name would use it up.
# Where the real queues are, in any checkout: a file in one of these is not even read.
QUEUE_FOLDERS = {("schedule-tweets", "data"), ("x-reply-guy", "data")}


class FakeDatetime(datetime.datetime):
    @classmethod
    def now(cls, tz: datetime.tzinfo | None = None) -> Self:
        return cls.fromtimestamp(MOMENT.timestamp(), tz)

    @classmethod
    def fromtimestamp(cls, timestamp: float, tz: datetime.tzinfo | None = None) -> Self:
        moment = super().fromtimestamp(timestamp, datetime.timezone.utc)
        return moment.astimezone(tz) if tz else (moment + THIS_PC).replace(tzinfo=None)


MOMENT = FakeDatetime(2026, 1, 2, 3, 4, 5, 678000, tzinfo=datetime.timezone.utc)


def really(path: str | bytes | os.PathLike[Any]) -> Path:
    """The file a path leads to, whichever way it is written: as bytes, with a short name, through a link."""
    name = os.fsdecode(path)
    return Path(name if name.startswith(A_DEVICE) else os.path.realpath(name))


def paths_in(args: tuple[Any, ...]) -> list[Path]:
    """The files among what Python tells of a call; the rest are numbers."""
    return [really(arg) for arg in args if isinstance(arg, (str, bytes, os.PathLike))]


def is_a_queue(path: Path) -> bool:
    """Windows doesn't care for the case of a folder's name."""
    return tuple(part.lower() for part in path.parent.parts[-2:]) in QUEUE_FOLDERS


class Guard:
    """What the outside world is replaced with, for one test. `folder` is the only place it may change files in."""

    def __init__(self, scenario: Scenario, folder: Path) -> None:
        self.scenario, self._real_folder = scenario, really(folder)
        self._mkdir, self._print = os.mkdir, print

    def watch(self, event: str, args: tuple[Any, ...]) -> None:
        """Python calls this with each thing the process is about to do; the top of this file says what it leaves out."""
        if event in REACHES_OUT:
            self.scenario.refuse(f"{event}: {[arg for arg in args if not isinstance(arg, socket.socket)]}")
        if event == "open":
            opened = paths_in(args[:1])
            self._watch_files(f"{event}{args}", opened, opened if args[2] & OPENED_TO_CHANGE else [])
        elif event in CHANGES:
            self._watch_files(f"{event}{args}", paths_in(args), paths_in(args))
        elif event in COPIES:
            self._watch_files(f"{event}{args}", paths_in(args), paths_in(args[1:]))

    def _watch_files(self, call: str, named: list[Path], changed: list[Path]) -> None:
        if any(map(is_a_queue, named)):
            self.scenario.refuse(f"a real queue: {call}")
        if not all(map(self._inside, changed)):
            self.scenario.refuse(f"outside the test's folder: {call}")

    def _inside(self, path: Path) -> bool:
        return path.is_relative_to(self._real_folder)

    def stand_ins(self) -> list[tuple[Any, str, object]]:
        """Each one on its own module, so it holds wherever the poster's code is."""
        return [
            (time, "sleep", self.sleep), (time, "monotonic", lambda: self.scenario.now),
            (time, "time", MOMENT.timestamp), (datetime, "datetime", FakeDatetime),
            (random, "randint", self.randint), (builtins, "print", self.print), (os, "mkdir", self.mkdir),
            (subprocess, "run", partial(self.scenario.question, "subprocess.run")),
            (subprocess, "Popen", fake_popen(self.scenario)),
            (socket, "create_connection", self.create_connection),
            (socket.socket, "connect", staticmethod(partial(self.scenario.question, "socket.connect"))),
            *((Path, name, stand_in) for name, stand_in in fake_changes(self.scenario, self._real_folder).items())]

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
        if self.scenario.importing and not self._inside(really(path)):
            self.scenario.journal.append(f"mkdir {path}: not made")
        else:
            self._mkdir(path, mode, dir_fd=dir_fd)

    def create_connection(self, address: tuple[str, int], *args: Any, **options: Any) -> socket.socket:
        self.scenario.question("socket.create_connection", address, *args, **options)
        return socket.socket()


def the_test_calls() -> bool:
    """Whether the stand-in that asks this was called by the code of a test file, and not by the poster."""
    frame = inspect.currentframe()
    for _ in ("the stand-in", "who called it"):
        frame = frame and frame.f_back
    return frame is not None and Path(frame.f_code.co_filename).name.startswith("test_")


def fake_changes(scenario: Scenario, real_folder: Path) -> dict[str, Callable[..., object]]:
    """What a script changes a file with, by its name on Path, with a line in the journal when it worked. Functions and
    not methods: each needs the path it is called on. A test lays its files with write_bytes and unlink: no line."""
    writes_text, writes_bytes, unlinks = Path.write_text, Path.write_bytes, Path.unlink

    def wrote(path: Path, data: str | bytes, how: str | None) -> None:
        name = really(path).relative_to(real_folder).as_posix()
        scenario.journal.append(f"write {name} ({how})")
        scenario.written.setdefault(name, []).append(data)

    def write_text(path: Path, data: str, encoding: str | None = None, **options: Any) -> int:
        count = writes_text(path, data, encoding, **options)
        wrote(path, data, encoding)
        return count

    def write_bytes(path: Path, data: bytes) -> int:
        count = writes_bytes(path, data)
        if not the_test_calls():
            wrote(path, bytes(data), "bytes")
        return count

    def unlink(path: Path, missing_ok: bool = False) -> None:
        file = really(path)         # before it is gone: after that Windows no longer tells how its name is written
        unlinks(path, missing_ok=missing_ok)
        if not the_test_calls():
            scenario.journal.append(f"unlink {file.relative_to(real_folder).as_posix()}")
    return {"write_text": write_text, "write_bytes": write_bytes, "unlink": unlink}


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
    with in_place(*guard.stand_ins()):
        GUARDS.append(guard)
        try:
            yield
        finally:
            GUARDS.remove(guard)
