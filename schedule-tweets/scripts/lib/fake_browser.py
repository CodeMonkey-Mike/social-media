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

A poster in another folder, with HERE the folder of its test file: `fake_browser(tmp_path, scripts=HERE)`, after
`sys.path.insert(0, str(HERE.parents[1] / "schedule-tweets/scripts/lib"))` at the top of the file.

While it is in force `playwright` and `requests` are made-up modules (GitHub's check has neither). A connection, a
listening port, a process, a changed file outside the test's folder and an opened queue of schedule-tweets/data/ or
x-reply-guy/data/ are refused. `Refused` is not an Exception: the posters catch Exception around almost every step and
go on.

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
with browser.another_page(), expect_file_chooser with browser.file_chooser, a program that may start with None. A call
the stand-in doesn't have is refused; a test that needs one sets it on the part itself: `browser.page.on = ...`.

THE CLOCK. time.sleep and wait_for_timeout take no time and move time.monotonic. The wall clock (datetime.now and
time.time) stands still at MOMENT. random.randint gives the middle of its two limits, so a pause is neither of them.
Two things of x-reply-guy's scripts need a line of their own in the test's fixture: random.uniform is still the real one,
and a loop that waits for time.time to pass (reply_verify.py) never ends while that stands still:

    with fake_browser(tmp_path, scripts=HERE) as browser, pytest.MonkeyPatch.context() as patch:
        patch.setattr(random, "uniform", lambda a, b: (a + b) / 2)
        patch.setattr(time, "time", lambda: browser.now)
        yield browser

Not with a `monkeypatch` fixture that is undone after the `with`: it would put the stand-in's own clock back, for every
later test.

WHERE THE REST IS. Each module has one job, and imports only the ones above it:

    fake_scenario.py     the journal, the answers, how far the clock is; Refused
    fake_playwright.py   the page, the locators, Chrome; Error, Timeout, PageResponse
    fake_requests.py     requests; HttpResponse
    fake_world.py        what is refused, and what the clock, print and a program are replaced with; MOMENT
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
