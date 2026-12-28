"""fake_playwright.py: everything a poster gets from Playwright, as stand-ins. Each one passes the calls made on it to the
test's scenario (fake_scenario.py). A call that is in none of its tables is refused, so a misspelled one shows.
"""
from __future__ import annotations

from collections.abc import Callable, Generator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from functools import partial
from types import ModuleType, SimpleNamespace
from typing import Any

from fake_scenario import Call, Scenario

Calls = Mapping[str, int]       # a call, and how many arguments Playwright 1.58 takes by position (the rest: keywords)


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


class Part:
    """One thing a poster holds: the calls it has, and what else it `holds`. `path` is how the poster got to it."""
    steps: Calls = {}           # Scenario.step
    questions: Calls = {}       # Scenario.question
    arrivals: Calls = {}        # Scenario.arrival
    locators: Calls = {}
    picks: tuple[str, ...] = ()

    def __init__(self, scenario: Scenario, path: str, **holds: object) -> None:
        self._scenario, self._path = scenario, path
        vars(self).update(holds)

    def __repr__(self) -> str:
        return self._path

    def __getattr__(self, name: str) -> Any:
        if name.startswith("__"):
            raise AttributeError(name)
        if name in self.picks:
            return Locator(self._scenario, f"{self._path}.{name}")
        for table, does in ((self.steps, self._scenario.step), (self.questions, self._scenario.question),
                            (self.arrivals, self._scenario.arrival), (self.locators, self._locator)):
            if name in table:
                return partial(self._call, does, name, table[name])
        self._scenario.refuse(f"the stand-in has no such call, and the test no answer: {self._path}.{name}")

    def _call(self, does: Callable[..., Any], name: str, by_position: int, /, *args: Any, **options: Any) -> Any:
        if len(args) > by_position:
            self._scenario.refuse(f"{self._path}.{name} takes {by_position} arguments by position, not {len(args)}")
        return does(f"{self._path}.{name}", *args, **options)

    def _locator(self, name: str, /, *args: Any, **options: Any) -> Locator:
        return Locator(self._scenario, str(Call(name, args, options)))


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

    def __init__(self, scenario: Scenario, path: str, context: Context) -> None:
        super().__init__(scenario, path)
        self.context = context
        self.keyboard = Part(scenario, f"{path}.keyboard",
                             steps={"type": 1, "press": 1, "insert_text": 1, "down": 1, "up": 1})
        self.mouse = Part(scenario, f"{path}.mouse",
                          steps={"click": 2, "dblclick": 2, "move": 2, "wheel": 2, "down": 0, "up": 0})

    @property
    def url(self) -> Any:
        return self._scenario.look(f"{self._path}.url")

    def wait_for_timeout(self, timeout: float) -> None:
        self._scenario.step(f"{self._path}.wait_for_timeout", timeout)
        self._scenario.now += timeout / 1000

    def wait_for_function(self, expression: str, **options: Any) -> SimpleNamespace:
        """The answer is what the function gave; the poster reads it with json_value()."""
        value = self._scenario.question(f"{self._path}.wait_for_function", expression, **options)
        return SimpleNamespace(json_value=lambda: value)


class Context(Part):
    """Chrome opens a profile with one page in it (FakeBrowser puts it there). A test that empties `pages` sees the
    poster open one."""
    steps = {"add_init_script": 1, "close": 0, "set_default_timeout": 1, "grant_permissions": 1}
    arrivals = {"expect_page": 1}

    def __init__(self, scenario: Scenario, path: str, another_page: Callable[[], Page]) -> None:
        super().__init__(scenario, path)
        self._another_page = another_page
        self.pages: list[Page] = []
        self.request = Part(scenario, f"{path}.request", questions={"get": 1, "post": 1, "put": 1, "head": 1})

    def new_page(self) -> Page:
        self._scenario.step(f"{self._path}.new_page")
        self.pages.append(self._another_page())
        return self.pages[-1]

    def new_cdp_session(self, page: Page) -> Part:
        self._scenario.step(f"{self._path}.new_cdp_session", page)
        return Part(self._scenario, "cdp", steps={"detach": 0}, questions={"send": 2})


class Chromium(Part):
    def __init__(self, scenario: Scenario, path: str, context: Context) -> None:
        super().__init__(scenario, path)
        self._context = context

    def launch_persistent_context(self, user_data_dir: str, **options: Any) -> Context:
        self._scenario.step(f"{self._path}.launch_persistent_context", user_data_dir, **options)
        return self._context

    def connect_over_cdp(self, endpoint_url: str, **options: Any) -> Part:
        self._scenario.step(f"{self._path}.connect_over_cdp", endpoint_url, **options)
        return Part(self._scenario, "browser", steps={"close": 0}, contexts=[self._context])


def playwright_modules(scenario: Scenario, context: Context) -> dict[str, ModuleType]:
    """`playwright`. It is no package, so nothing else of the real one can be imported either."""
    @contextmanager
    def sync_playwright() -> Generator[Part]:
        scenario.journal.append("playwright starts")
        try:
            yield Part(scenario, "playwright", chromium=Chromium(scenario, "chromium", context))
        finally:
            scenario.journal.append("playwright stops")
    fakes = {name: ModuleType(name) for name in ("playwright", "playwright.sync_api")}
    vars(fakes["playwright.sync_api"]).update(sync_playwright=sync_playwright, Error=Error, TimeoutError=Timeout)
    return fakes
