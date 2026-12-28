"""fake_x_page.py: a made-up X in a made-up Chrome, for test_fetch_x_policy.py (order D3-2, ticket T28, 2026-12-28).

A `Page` shows the screens a test wrote, post by post, and answers the calls fetch-x-policy.py makes on a Playwright page.
Every call goes into a journal, with its arguments, in the order it came. What a call finds behaves as in Playwright: a
locator counts what it found, and reading from anything but exactly one element is an error. One difference: a post that
is gone fails as soon as it is picked with nth(), not at the first reading. Nothing is opened or fetched.
"""
from dataclasses import dataclass, field
from typing import Self

CONTEXT = "[data-testid='socialContext']"       # "Ana reposted", "Pinned"
TEXT = "[data-testid='tweetText']"
TIME = "time"
LINK = "a:has(time)"
LIKE = "[data-testid='like']"


@dataclass
class Element:
    """One element on the page. A None where an Element belongs is one that is gone when the script reads it."""
    text: str = ""
    attributes: dict[str, str | None] = field(default_factory=dict[str, str | None])
    inside: dict[str, list["Element | None"]] = field(default_factory=dict[str, list["Element | None"]])


Screen = list[Element | None]


def post(text: str = "Bill passes", at: str | None = "2026-12-27T10:00:00.000Z", *, href: str | None = "/ana/status/1",
         likes: str | None = "5 Likes. Like", context: str | None = None) -> Element:
    inside: dict[str, list[Element | None]] = {
        TEXT: [Element(text)], TIME: [Element(attributes={"datetime": at})], LINK: [Element(attributes={"href": href})],
        LIKE: [Element(attributes={"aria-label": likes})]}
    if context is not None:
        inside[CONTEXT] = [Element(context)]
    return Element(inside=inside)


def changed(selector: str, found: list[Element | None], at: str = "2026-12-27T10:00:00.000Z") -> Element:
    """A post on which `selector` finds these elements instead."""
    whole = post("A broken post", at)
    whole.inside[selector] = found
    return whole


def options_text(options: dict[str, object]) -> str:
    return "".join(f", {name}={value!r}" for name, value in sorted(options.items()))


class Locator:
    """What a selector found. As in Playwright, reading from anything but exactly one element is an error."""

    def __init__(self, journal: list[str], name: str, found: list[Element | None]) -> None:
        self.journal, self.name, self.found = journal, name, found

    def one(self) -> Element:
        if len(self.found) != 1 or self.found[0] is None:
            raise RuntimeError(f"{self.name}: not one element")
        return self.found[0]

    def count(self) -> int:
        self.journal.append(f"{self.name}.count()")
        return len(self.found)

    def nth(self, index: int) -> "Locator":
        self.journal.append(f"{self.name}.nth({index})")
        if self.found[index] is None:
            raise RuntimeError(f"post {index} is gone")
        return Locator(self.journal, f"post {index}", [self.found[index]])

    @property
    def first(self) -> "Locator":
        self.journal.append(f"{self.name}.first")
        return Locator(self.journal, f"{self.name}.first", self.found[:1])

    def locator(self, selector: str) -> "Locator":
        self.journal.append(f"{self.name}.locator({selector})")
        return Locator(self.journal, f"{self.name} {selector}", self.one().inside.get(selector, []))

    def inner_text(self, **options: object) -> str:
        self.journal.append(f"{self.name}.inner_text({options_text(options)[2:]})")
        return self.one().text

    def get_attribute(self, name: str) -> str | None:
        self.journal.append(f"{self.name}.get_attribute({name})")
        return self.one().attributes.get(name)


class Page:
    """X in one tab: the screens each address shows, one more each time End is pressed, and nothing after the last. An
    address that holds an exception raises it when it is opened."""

    def __init__(self, addresses: dict[str, list[Screen] | BaseException], journal: list[str] | None = None) -> None:
        self.addresses = addresses
        self.journal: list[str] = [] if journal is None else journal
        self.screens: list[Screen] = []
        self.shown = 0
        self.keyboard = Keyboard(self)

    def goto(self, url: str, **options: object) -> None:
        self.journal.append(f"page.goto({url}{options_text(options)})")
        screens = self.addresses[url]
        if isinstance(screens, BaseException):
            raise screens
        self.screens, self.shown = screens, 0

    def wait_for_timeout(self, ms: float) -> None:
        self.journal.append(f"page.wait_for_timeout({ms})")

    def locator(self, selector: str) -> Locator:
        self.journal.append(f"page.locator({selector})")
        return Locator(self.journal, "articles", self.screens[self.shown] if self.shown < len(self.screens) else [])


class Keyboard:
    def __init__(self, page: Page) -> None:
        self.page = page

    def press(self, key: str) -> None:
        self.page.journal.append(f"page.keyboard.press({key})")
        self.page.shown += 1


class Browser:
    """sync_playwright() and the Chrome window it opens. `tabs` are open from the start; `new` is what new_page gives."""

    def __init__(self, journal: list[str], tabs: list[Page], new: Page | None = None) -> None:
        self.journal, self.pages, self.new = journal, tabs, new
        self.launched: list[dict[str, object]] = []
        self.chromium = self

    def __enter__(self) -> Self:
        self.journal.append("Playwright starts")
        return self

    def __exit__(self, *_error: object) -> None:
        self.journal.append("Playwright stops")

    def launch_persistent_context(self, **options: object) -> Self:
        self.launched.append(options)
        return self

    def new_page(self) -> Page:
        assert self.new is not None, "a new tab was opened"
        self.journal.append("ctx.new_page()")
        return self.new

    def close(self) -> None:
        self.journal.append("ctx.close()")
