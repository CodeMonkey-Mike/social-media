"""fake_browser.py: puts together the stand-in browser of one test. For the tests of the scripts that post, only: those in
schedule-tweets/scripts and in x-reply-guy/scripts (order D3-2, 2026-12-27). Nothing that posts imports it.

THE POSTERS POST FOR REAL, ON MIKE'S LOGGED-IN ACCOUNTS. So a test file starts with this fixture, and imports its poster
through it, never at the top of the file:

    @pytest.fixture(name="browser", autouse=True)
    def stand_in(tmp_path: Path) -> Generator[FakeBrowser]:
        with fake_browser(tmp_path) as browser:
            yield browser

    poster = browser.load("post_x_short")

To run its `main` and compare all it did, build on ScriptRun (fake_run.py), as test_post_x_short.py does.

A SCRIPT IN ANOTHER FOLDER (x-reply-guy/scripts). The strict type check doesn't know the fake_ modules there. So each one
is typed Any, what the fixture gives is too, and a Run holds a ScriptRun instead of building on it. A whole test file:

    import importlib
    import sys
    from collections.abc import Generator
    from pathlib import Path
    from typing import Any

    import pytest

    HERE = Path(__file__).resolve().parent
    sys.path.insert(0, str(HERE.parents[1] / "schedule-tweets/scripts/lib"))
    fakes: Any = importlib.import_module("fake_browser")
    runs: Any = importlib.import_module("fake_run")

    class Run:
        def __init__(self, browser: Any) -> None:
            self.script: Any = runs.ScriptRun(browser, "post_replies")      # with its main, did and poster

    @pytest.fixture(name="browser", autouse=True)
    def stand_in(tmp_path: Path) -> Generator[Any]:
        with fakes.fake_browser(tmp_path, scripts=HERE) as browser:
            yield browser

    def test_nothing_happens_while_it_is_imported(browser: Any) -> None:
        Run(browser).script.did([])

While the stand-in is in force `playwright` and `requests` are made-up modules (GitHub's check has neither). A connection,
a listening port, a new process, a changed file outside the test's folder and an opened queue of schedule-tweets/data/
or x-reply-guy/data/ are refused; the top of fake_world.py says how far that reaches. `Refused` is not an Exception: the
posters catch Exception around almost every step and go on.

THE FIXTURE TAKES NO `monkeypatch`. That one is undone after the `with`, and what it puts back then is the stand-in's
own time.sleep, or print, for every later test. What the fixture has to patch goes in the `with` itself:

        with fake_browser(tmp_path) as browser, pytest.MonkeyPatch.context() as patch:
            patch.delenv("XS_ACTION_MIN", raising=False)
            yield browser

A test may take `monkeypatch`: it is undone before the fixture ends. The `with` fails when something it replaced is still
patched at its end.

THE JOURNAL. `browser.journal` holds every call in order, written the way the poster wrote it, with all its arguments,
between the prints, the pauses random.randint picks and the files Path.write_text, write_bytes and unlink change:

    page.locator('[data-testid="toast"]').wait_for(timeout=30000)
    random.randint(4000, 7000)
    stdout: Posted.
    write shorts.json (utf-8)
    write replies_to_post.json (bytes)
    unlink auto_reply_pending.json

A file is named by its place in the test's folder, however the poster wrote its path. All that was written is in
`browser.written["shorts.json"]`, a text or the bytes for each time. A test lays its own files with write_bytes, and
deletes one with unlink: from a test_ file these two leave no line. Other ways to change a file (open(..., "w"),
os.remove, shutil.copyfile) and sys.stdout.write leave none either, also from the poster: the test looks at the file
itself, or at what `capsys` caught.

Making a locator does nothing in a browser, so it writes nothing: the line of the call that uses it holds the whole way
to it (`page.locator('video').first.count()`). The first page is `page`, the next one `page2`.

THE ANSWERS. A step (a click, a key, a goto) works by itself. A question (a count, an evaluate, a wait for something to
appear) has to be answered by the test, or the test fails:

    browser.answer("page.locator('video').first.count()", 0, 1)            # first 0, then 1, then no more
    browser.answer("page.wait_for_selector('video')", None)                # one answer: the same every time
    browser.answer("page.wait_for_selector('video')", Timeout("..."))      # an exception is raised
    browser.answer("page.evaluate('() => 1')", what_it_gives)              # a function is called with the arguments

The call is its line in the journal, with or without its keyword arguments; an answer with them goes first. A step takes
an answer too: an exception, or what page.goto gives back (a PageResponse). expect_page and expect_popup are answered
with browser.another_page(), expect_file_chooser with browser.file_chooser, a program that may start with None. A call
the stand-in doesn't have is refused; a test that needs one sets it on the part itself: `setattr(browser.page, "on", ...)`.

What the poster does in the `with` of an expect_ call stands between two lines, and the answer comes after the second. A
click behind that line came too late: a real browser waits in vain for its file chooser.

    page.expect_file_chooser(timeout=5000)
    page.locator('#upload').click()
    page.expect_file_chooser: the block ends

THE CLOCK. time.sleep and wait_for_timeout take no time and move time.monotonic. The wall clock (datetime.now and
time.time) stands still at MOMENT, on a PC whose own time is 7 hours ahead of UTC, wherever the test runs:
datetime.fromtimestamp counts with that too. Not replaced, because no script here uses them: datetime.utcnow, date.today,
time.strftime and time.localtime. random.randint gives the middle of its two limits, so a pause is neither of them. Two
things of x-reply-guy's scripts need a line of their own in the test's fixture: random.uniform is still the real one, and
a loop that waits for time.time to pass (reply_verify.py) never ends while that stands still:

    def middle(a: float, b: float) -> float:
        return (a + b) / 2

    with fakes.fake_browser(tmp_path, scripts=HERE) as browser, pytest.MonkeyPatch.context() as patch:
        patch.setattr(random, "uniform", middle)
        patch.setattr(time, "time", lambda: browser.now)
        yield browser

WHERE THE REST IS. Each module has one job, and imports only the ones above it:

    fake_scenario.py     the journal, the answers, how far the clock is; Refused
    fake_playwright.py   the page, the locators, Chrome; Error, Timeout, PageResponse
    fake_requests.py     requests; HttpResponse
    fake_patch.py        puts the stand-ins in place, and notices a patch of the test that stays too long
    fake_world.py        what is refused, and what the clock, print, a write and a program are replaced with; MOMENT
    fake_console.py      pytest's own stdout, under a script that wraps it anew
    fake_imports.py      an import that is new in each test
    fake_browser.py      this one
    fake_run.py          ScriptRun
"""
from __future__ import annotations

import importlib
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from fake_console import console_left_open
from fake_imports import imported_anew
from fake_playwright import Context, Page, Part, playwright_modules
from fake_requests import requests_modules
from fake_scenario import Scenario
from fake_world import outside_world_kept_out

SCRIPTS = Path(__file__).resolve().parents[1]


class FakeBrowser(Scenario):
    """The scenario of one test, with its browser. `folder` is the only place the poster may change files in."""

    def __init__(self, folder: Path) -> None:
        super().__init__()
        self.folder = folder
        self._pages = 0
        self.context = Context(self, "context", self.another_page)
        self.page = self.another_page()
        self.context.pages.append(self.page)
        self.file_chooser = Part(self, "file_chooser", steps={"set_files": 1})

    def another_page(self) -> Page:
        """A page that opens during the test: `page2`, `page3`. The answer to expect_page and expect_popup."""
        self._pages += 1
        return Page(self, "page" if self._pages == 1 else f"page{self._pages}", self.context)

    def load(self, name: str) -> Any:
        """Import a posting script by its name, new for this test. A folder it makes for its debug files while it is
        imported is written down and not made: the script names a real one, and no test has changed that name yet."""
        self.importing = True
        try:
            return importlib.import_module(name)
        finally:
            self.importing = False


@contextmanager
def fake_browser(folder: Path, scripts: Path = SCRIPTS) -> Generator[FakeBrowser]:
    """The stand-in and the guard, for the length of a `with`. `scripts` is the folder the poster is in. A refusal the
    poster swallowed still fails the test."""
    browser = FakeBrowser(folder)
    made_up = {**playwright_modules(browser, browser.context), **requests_modules(browser)}
    with console_left_open(), imported_anew(scripts, made_up), outside_world_kept_out(browser, folder):
        yield browser
    assert not browser.refused, f"refused, and the poster went on: {browser.refused}"
