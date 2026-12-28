"""fake_browser.py: a stand-in for the browser of the posting scripts in schedule-tweets/scripts, for their tests only
(order D3-2, 2026-12-27). Nothing that posts imports it.

THE POSTERS POST FOR REAL, ON MIKE'S LOGGED-IN ACCOUNTS. So a test file starts with this fixture, and imports its poster
through it, never at the top of the file:

    @pytest.fixture(name="browser", autouse=True)
    def stand_in(tmp_path: Path) -> Generator[FakeBrowser]:
        with fake_browser(tmp_path) as browser:
            yield browser

    poster = browser.load("post_x_short")

While it is in force `playwright` and `requests` are made-up modules (GitHub's check has neither). A connection, a
listening port, a process, a changed file outside the test's folder and an opened queue of schedule-tweets/data/ are
refused. `Refused` is not an Exception: the posters catch Exception around almost every step and go on.

THE JOURNAL. `browser.journal` holds every call in order, written the way the poster wrote it, with all its arguments,
between the prints, the pauses random.randint picks and the files written:

    page.locator('[data-testid="toast"]').wait_for(timeout=30000)
    random.randint(4000, 7000)
    stdout: Posted.
    write shorts.json (utf-8)

Making a locator does nothing in a browser, so it writes nothing: the line of the call that uses it holds the whole way
to it (`page.locator('video').first.count()`). The first page is `page`, the next one `page2`.

THE ANSWERS. A step (a click, a key, a goto) works by itself. A question (a count, an evaluate, a wait for something to
appear) has to be answered by the test, or the test fails:

    browser.answer("page.locator('video').first.count()", 0, 1)            # first 0, then 1, then no more
    browser.answer("page.wait_for_selector('video')", None)                # one answer: the same every time
    browser.answer("page.wait_for_selector('video')", Timeout("..."))      # an exception is raised
    browser.answer("page.evaluate('() => 1')", lambda *args: ...)          # a function is called with the arguments

The call is its line in the journal, with or without its keyword arguments; an answer with them goes first. A step takes
an answer too: an exception, or what page.goto gives back (a PageResponse). expect_page and expect_popup are answered
with browser.another_page(), expect_file_chooser with browser.file_chooser, a program that may start with None.

THE CLOCK. time.sleep and wait_for_timeout take no time and move time.monotonic. The wall clock (datetime.now and
time.time) stands still at MOMENT. random.randint gives the middle of its two limits, so a pause is neither of them.
"""
from __future__ import annotations

import builtins
import datetime
import importlib
import os
import random
import socket
import subprocess
import sys
import time
from collections.abc import Callable, Generator, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from functools import partial
from itertools import repeat
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any, NoReturn, Self

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
THIS_PC = datetime.timedelta(hours=7)       # its own time is 7 hours ahead, so a mix-up with UTC shows
NOTHING = object()                          # no answer was scripted

# Python's own names for what a process does (its audit events), from any module and under any name.
REACHES_OUT = {"socket.connect", "socket.bind", "socket.sendto", "subprocess.Popen", "os.system", "os.startfile",
               "os.exec", "os.spawn", "os.posix_spawn", "webbrowser.open"}
CHANGES_A_FOLDER = {"os.mkdir", "os.remove", "os.rename", "os.rmdir", "shutil.rmtree", "shutil.move"}


class Refused(BaseException):
    """What the guard forbids, or a call the test scripted no answer for."""


class Error(Exception):
    """Playwright's Error."""


class Timeout(Error):
    """Playwright's TimeoutError, which is the name a poster prints."""


Timeout.__name__ = "TimeoutError"


@dataclass(frozen=True)
class PageResponse:
    """What page.goto and context.request.get give back."""
    status: int = 200
    body: str = ""

    def text(self) -> str:
        return self.body


@dataclass(frozen=True)
class HttpResponse:
    """What requests.get, post and put give back."""
    status_code: int = 200
    text: str = ""
    data: Any = None
    headers: dict[str, str] = field(default_factory=dict[str, str])

    def json(self) -> Any:
        return self.data


class FakeDatetime(datetime.datetime):
    @classmethod
    def now(cls, tz: datetime.tzinfo | None = None) -> Self:
        moment = cls.combine(MOMENT.date(), MOMENT.timetz())
        return moment.astimezone(tz) if tz else (moment + THIS_PC).replace(tzinfo=None)


MOMENT = FakeDatetime(2026, 1, 2, 3, 4, 5, 678000, tzinfo=datetime.timezone.utc)


def shown(value: object) -> str:
    """An argument as the journal writes it. An object with no text of its own is only its class: no address."""
    return f"<{type(value).__name__}>" if type(value).__repr__ is object.__repr__ else repr(value)


# ── what a poster holds: a page, a locator, the keyboard ────────────────────────────────────────────────────────────
Calls = Mapping[str, int]       # a call, and how many arguments Playwright 1.58 takes by position (the rest: keywords)


class Part:
    """One thing a poster holds: the calls it has, and what else it `holds`. `path` is how the poster got to it."""
    steps: Calls = {}           # FakeBrowser.step
    questions: Calls = {}       # FakeBrowser.question
    arrivals: Calls = {}        # FakeBrowser.arrival
    locators: Calls = {}
    picks: tuple[str, ...] = ()

    def __init__(self, browser: FakeBrowser, path: str, **holds: object) -> None:
        self._browser, self._path = browser, path
        vars(self).update(holds)

    def __repr__(self) -> str:
        return self._path

    def __getattr__(self, name: str) -> Any:
        if name.startswith("__"):
            raise AttributeError(name)
        if name in self.picks:
            return Locator(self._browser, f"{self._path}.{name}")
        for table, does in ((self.steps, self._browser.step), (self.questions, self._browser.question),
                            (self.arrivals, self._browser.arrival), (self.locators, self._locator)):
            if name in table:
                return partial(self._call, does, name, table[name])
        self._browser.refuse(f"the stand-in has no such call, and the test no answer: {self._path}.{name}")

    def _call(self, does: Callable[..., Any], name: str, by_position: int, /, *args: Any, **options: Any) -> Any:
        if len(args) > by_position:
            self._browser.refuse(f"{self._path}.{name} takes {by_position} arguments by position, not {len(args)}")
        return does(f"{self._path}.{name}", *args, **options)

    def _locator(self, name: str, /, *args: Any, **options: Any) -> Locator:
        return Locator(self._browser, str(Call(name, args, options)))


class NoAnswer(Part):
    """What a step gives back when the test scripted nothing for it: to be thrown away. Looking at it is refused."""

    def __bool__(self) -> bool:
        self._browser.refuse(f"what this gave back was used, and the test scripted nothing for it: {self}")


FINDS = {"locator": 1, "get_by_role": 1, "get_by_text": 1, "get_by_label": 1, "get_by_placeholder": 1,
         "get_by_test_id": 1, "get_by_title": 1}


class Locator(Part):
    steps = {"click": 0, "dblclick": 0, "hover": 0, "focus": 0, "fill": 1, "type": 1, "press": 1, "clear": 0,
             "check": 0, "press_sequentially": 1, "uncheck": 0, "select_option": 1, "set_input_files": 1,
             "dispatch_event": 2, "scroll_into_view_if_needed": 0, "screenshot": 0}
    questions = {"wait_for": 0, "evaluate": 2, "evaluate_all": 2, "count": 0, "bounding_box": 0, "is_visible": 0,
                 "is_hidden": 0, "is_checked": 0, "is_enabled": 0, "is_disabled": 0, "get_attribute": 1,
                 "inner_text": 0, "text_content": 0, "input_value": 0, "inner_html": 0, "all_text_contents": 0,
                 "all_inner_texts": 0}
    locators = {**FINDS, "nth": 1, "filter": 0, "or_": 1, "and_": 1}
    picks = ("first", "last")


class Page(Part):
    steps = {"goto": 1, "reload": 0, "wait_for_load_state": 1, "screenshot": 0, "bring_to_front": 0, "close": 0,
             "click": 1, "fill": 2, "press": 2, "set_input_files": 2, "add_init_script": 1, "set_default_timeout": 1}
    questions = {"wait_for_selector": 1, "wait_for_url": 1, "evaluate": 2, "eval_on_selector": 3,
                 "eval_on_selector_all": 3, "title": 0, "content": 0, "is_visible": 1, "is_checked": 1, "is_closed": 0,
                 "get_attribute": 2, "inner_text": 1, "input_value": 1}
    arrivals = {"expect_file_chooser": 1, "expect_popup": 1}
    locators = FINDS

    def __init__(self, browser: FakeBrowser, path: str) -> None:
        super().__init__(browser, path)
        self.keyboard = Part(browser, f"{path}.keyboard",
                             steps={"type": 1, "press": 1, "insert_text": 1, "down": 1, "up": 1})
        self.mouse = Part(browser, f"{path}.mouse",
                          steps={"click": 2, "dblclick": 2, "move": 2, "wheel": 2, "down": 0, "up": 0})

    @property
    def context(self) -> Context:
        return self._browser.context

    @property
    def url(self) -> Any:
        return self._browser.look(f"{self._path}.url")

    def wait_for_timeout(self, timeout: float) -> None:
        self._browser.step(f"{self._path}.wait_for_timeout", timeout)
        self._browser.now += timeout / 1000

    def wait_for_function(self, expression: str, **options: Any) -> SimpleNamespace:
        """The answer is what the function gave; the poster reads it with json_value()."""
        value = self._browser.question(f"{self._path}.wait_for_function", expression, **options)
        return SimpleNamespace(json_value=lambda: value)


class Context(Part):
    """Chrome opens a profile with one page in it. A test that empties `pages` sees the poster open one."""
    steps = {"add_init_script": 1, "close": 0, "set_default_timeout": 1, "grant_permissions": 1}
    arrivals = {"expect_page": 1}

    def __init__(self, browser: FakeBrowser, path: str) -> None:
        super().__init__(browser, path)
        self.pages = [browser.page]
        self.request = Part(browser, f"{path}.request", questions={"get": 1, "post": 1, "put": 1, "head": 1})

    def new_page(self) -> Page:
        self._browser.step(f"{self._path}.new_page")
        self.pages.append(self._browser.another_page())
        return self.pages[-1]

    def new_cdp_session(self, page: Page) -> Part:
        self._browser.step(f"{self._path}.new_cdp_session", page)
        return Part(self._browser, "cdp", steps={"detach": 0}, questions={"send": 2})


class Chromium(Part):
    def launch_persistent_context(self, user_data_dir: str, **options: Any) -> Context:
        self._browser.step(f"{self._path}.launch_persistent_context", user_data_dir, **options)
        return self._browser.context

    def connect_over_cdp(self, endpoint_url: str, **options: Any) -> Part:
        self._browser.step(f"{self._path}.connect_over_cdp", endpoint_url, **options)
        return Part(self._browser, "browser", steps={"close": 0}, contexts=[self._browser.context])


# ── what a test holds ───────────────────────────────────────────────────────────────────────────────────────────────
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


class FakeBrowser:
    """The journal, the answers and the clock of one test. `folder` is the only place it may change files in."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.journal: list[str] = []
        self.refused: list[str] = []                # every refusal, also one the poster swallowed
        self.written: dict[str, list[str]] = {}     # the whole text of each write, by the file's path in the folder
        self.now = 5000.0                           # time.monotonic; it doesn't start at 0
        self.importing = False
        self._answers: dict[str, Iterator[object]] = {}
        self._pages = 0
        self.page = self.another_page()
        self.context = Context(self, "context")
        self.file_chooser = Part(self, "file_chooser", steps={"set_files": 1})

    def another_page(self) -> Page:
        """A page that opens during the test: `page2`, `page3`. The answer to expect_page and expect_popup."""
        self._pages += 1
        return Page(self, "page" if self._pages == 1 else f"page{self._pages}")

    def load(self, name: str) -> Any:
        """Import a posting script of this folder, new for this test. A folder it makes for its debug files while it is
        imported is written down and not made: the script names a real one, and no test has changed that name yet."""
        self.importing = True
        try:
            return importlib.import_module(name)
        finally:
            self.importing = False

    def answer(self, call: str, *values: object) -> None:
        """What `call` gives: one value every time, or several in turn. See the top of this file."""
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
        return NoAnswer(self, str(call)) if value is NOTHING else value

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
        """`with page.expect_popup() as info:` the answer is looked up after the step inside."""
        self.journal.append(str(Call(name, args, options)))
        info = SimpleNamespace()
        yield info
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


# ── the guard ───────────────────────────────────────────────────────────────────────────────────────────────────────
class Guard:
    """What the outside world is replaced with, for one FakeBrowser."""

    def __init__(self, browser: FakeBrowser) -> None:
        self.browser = browser
        self._mkdir, self._print = os.mkdir, print

    def watch(self, event: str, args: tuple[Any, ...]) -> None:
        """Python reports here what the process does, so there is no way round it."""
        if event in REACHES_OUT:
            self.browser.refuse(f"{event}: {args[1:]}")
        opens = event == "open"
        named = args[:1] if opens else args
        paths = [Path(os.path.abspath(arg)) for arg in named if isinstance(arg, (str, os.PathLike))]
        if opens and any(path.parent.parts[-2:] == ("schedule-tweets", "data") for path in paths):
            self.browser.refuse(f"a real queue was opened: {args[0]}")
        writes = opens and args[2] & (os.O_WRONLY | os.O_RDWR)
        if (event in CHANGES_A_FOLDER or writes) and not all(map(self._inside, paths)):
            self.browser.refuse(f"{event} outside the test's folder: {args}")

    def _inside(self, path: str | os.PathLike[str]) -> bool:
        return Path(os.path.abspath(path)).is_relative_to(self.browser.folder)

    def put_in_place(self, patch: pytest.MonkeyPatch) -> None:
        """Each stand-in on its own module, so it holds wherever the poster's code is."""
        for owner, name, stand_in in (
                (time, "sleep", self.sleep), (time, "monotonic", lambda: self.browser.now),
                (time, "time", MOMENT.timestamp), (datetime, "datetime", FakeDatetime),
                (random, "randint", self.randint), (builtins, "print", self.print), (os, "mkdir", self.mkdir),
                (subprocess, "run", partial(self.browser.question, "subprocess.run")),
                (subprocess, "Popen", fake_popen(self.browser)),
                (socket, "create_connection", self.create_connection),
                (socket.socket, "connect", staticmethod(partial(self.browser.question, "socket.connect"))),
                (Path, "write_text", fake_write_text(self.browser)),
                (sys, "path", [str(SCRIPTS), *sys.path]), (sys, "dont_write_bytecode", True)):
            patch.setattr(owner, name, stand_in)

    def sleep(self, seconds: float) -> None:
        self.browser.step("time.sleep", seconds)
        self.browser.now += seconds

    def randint(self, a: int, b: int) -> int:
        self.browser.step("random.randint", a, b)
        return (a + b) // 2

    def print(self, *values: object, sep: str = " ", end: str = "\n", file: Any = None, flush: bool = False) -> None:
        text = (sep.join(map(str, values)) + end).removesuffix("\n")
        self.browser.journal.append(f"{'stderr' if file is sys.stderr else 'stdout'}: {text}")
        self._print(*values, sep=sep, end=end, file=file, flush=flush)

    def mkdir(self, path: str | os.PathLike[str], mode: int = 0o777, *, dir_fd: int | None = None) -> None:
        if self.browser.importing and not self._inside(path):
            self.browser.journal.append(f"mkdir {path}: not made")
        else:
            self._mkdir(path, mode, dir_fd=dir_fd)

    def create_connection(self, address: tuple[str, int], *args: Any, **options: Any) -> socket.socket:
        self.browser.question("socket.create_connection", address, *args, **options)
        return socket.socket()


def fake_write_text(browser: FakeBrowser) -> Callable[..., int]:
    writes = Path.write_text        # a function and not a method: it needs the path it is called on

    def write_text(path: Path, data: str, encoding: str | None = None, **options: Any) -> int:
        count = writes(path, data, encoding, **options)
        name = path.relative_to(browser.folder).as_posix()
        browser.journal.append(f"write {name} ({encoding})")
        browser.written.setdefault(name, []).append(data)
        return count
    return write_text


def fake_popen(browser: FakeBrowser) -> type[subprocess.Popen[bytes]]:
    """A class, because the posters write subprocess.Popen[bytes] in their annotations. A test that answers
    `subprocess.Popen([...])` with None lets the poster start that program: nothing starts."""
    class FakePopen(subprocess.Popen[bytes]):
        def __init__(self, args: Any, **options: Any) -> None:
            browser.question("subprocess.Popen", args, **options)

        def kill(self) -> None:
            browser.step("process.kill")
    return FakePopen


def fake_modules(browser: FakeBrowser) -> dict[str, ModuleType]:
    """`playwright` and `requests`. Neither is a package, so nothing else of the real ones can be imported either."""
    @contextmanager
    def sync_playwright() -> Generator[SimpleNamespace]:
        browser.journal.append("playwright starts")
        try:
            yield SimpleNamespace(chromium=Chromium(browser, "chromium"))
        finally:
            browser.journal.append("playwright stops")
    fakes = {name: ModuleType(name) for name in ("playwright", "playwright.sync_api", "requests")}
    vars(fakes["playwright.sync_api"]).update(sync_playwright=sync_playwright, Error=Error, TimeoutError=Timeout)
    vars(fakes["requests"]).update({name: partial(browser.question, f"requests.{name}")
                                    for name in ("get", "post", "put", "head")})
    return fakes


def of_this_test(name: str, module: ModuleType) -> bool:
    """A module that must not be another test's: a made-up one, and a posting script or a helper of one, which holds the
    stand-ins of the test it was imported in."""
    file = os.path.normcase(getattr(module, "__file__", None) or "")
    return name.partition(".")[0] in ("playwright", "requests") or (
        file.startswith(os.path.normcase(SCRIPTS)) and not name.startswith(("test_", "fake_")))


@contextmanager
def imported_anew(fakes: Mapping[str, ModuleType]) -> Generator[None]:
    before = dict(sys.modules)

    def forget() -> None:
        for name in [name for name, module in sys.modules.items() if of_this_test(name, module)]:
            del sys.modules[name]
    forget()
    sys.modules.update(fakes)
    try:
        yield
    finally:
        forget()
        sys.modules.update(before)


GUARDS: list[Guard] = []        # the one in force. The hook can't be taken off again: without a guard it does nothing.
sys.addaudithook(lambda event, args: GUARDS[-1].watch(event, args) if GUARDS else None)


@contextmanager
def fake_browser(folder: Path) -> Generator[FakeBrowser]:
    """The stand-in and the guard, for the length of a `with`. A refusal the poster swallowed still fails the test."""
    browser = FakeBrowser(folder)
    guard = Guard(browser)
    with pytest.MonkeyPatch.context() as patch, imported_anew(fake_modules(browser)):
        guard.put_in_place(patch)
        GUARDS.append(guard)
        try:
            yield browser
        finally:
            GUARDS.remove(guard)
    assert not browser.refused, f"refused, and the poster went on: {browser.refused}"
