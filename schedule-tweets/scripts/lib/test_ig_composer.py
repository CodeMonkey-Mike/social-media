"""ig_composer opens Instagram's composer on both sidebars (2026-12-21: the Create button became a "Post" item that
opens the composer by itself, and every IG poster timed out at `text="Create"`).

A fake page stands in for Playwright: what is on it is a set of selector keys, and a click can add keys (the menu,
the file input). No browser starts. The three posters and the diagnostic are read as SOURCE, never imported.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_ig_composer.py
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

from ig_composer import COMPOSER_FILE_INPUT, open_new_post_dialog

NEW_POST = 'a:has(svg[aria-label="Post"])'
OLD_CREATE = 'a[href="/create/select-type/"]'
MENU_LINK = "role:link"


class FakeLocator:
    def __init__(self, page: FakePage, key: str) -> None:
        self.page, self.key = page, key

    @property
    def first(self) -> FakeLocator:
        return self

    def count(self) -> int:
        return int(self.key in self.page.present)

    def or_(self, other: FakeLocator) -> FakeLocator:
        return self if self.count() else other

    def filter(self, **_: object) -> FakeLocator:
        return FakeLocator(self.page, "filter:" + self.key)


class FakePage:
    def __init__(self, present: set[str], on_click: dict[str, set[str]]) -> None:
        self.present, self.on_click, self.clicks = set(present), on_click, []

    def locator(self, selector: str) -> FakeLocator:
        return FakeLocator(self, selector)

    def get_by_role(self, role: str, **_: object) -> FakeLocator:
        return FakeLocator(self, f"role:{role}")

    def wait_for_timeout(self, _ms: int) -> None:
        pass


def click(page: FakePage, locator: FakeLocator) -> None:
    page.clicks.append(locator.key)
    page.present |= page.on_click.get(locator.key, set())


def test_new_sidebar_clicks_post_once_and_never_the_menu() -> None:
    # The sidebar Post is itself a link named "Post": clicking it again would hit it behind the open dialog.
    page = FakePage({NEW_POST, MENU_LINK}, {NEW_POST: {COMPOSER_FILE_INPUT}})
    open_new_post_dialog(page, click)
    assert page.clicks == [NEW_POST]
    assert COMPOSER_FILE_INPUT in page.present


def test_new_sidebar_never_clicks_the_menu_while_the_composer_is_still_loading() -> None:
    # The file input is not there yet after the settle wait (a slow load): the caller's own wait for it covers that,
    # and a second "Post" click would land on the sidebar item behind the dialog.
    page = FakePage({NEW_POST, MENU_LINK}, {})
    open_new_post_dialog(page, click)
    assert page.clicks == [NEW_POST]


def test_old_sidebar_clicks_create_then_the_menu_post() -> None:
    page = FakePage({OLD_CREATE}, {OLD_CREATE: {MENU_LINK}, MENU_LINK: {COMPOSER_FILE_INPUT}})
    open_new_post_dialog(page, click)
    assert page.clicks == [OLD_CREATE, MENU_LINK]


def test_old_sidebar_skips_the_menu_when_the_composer_is_already_open() -> None:
    page = FakePage({OLD_CREATE}, {OLD_CREATE: {COMPOSER_FILE_INPUT, MENU_LINK}})
    open_new_post_dialog(page, click)
    assert page.clicks == [OLD_CREATE]


def test_no_button_raises_before_any_click() -> None:
    page = FakePage(set(), {})
    with pytest.raises(RuntimeError, match="no Post or Create button"):
        open_new_post_dialog(page, click)
    assert page.clicks == []


SCRIPTS = Path(__file__).resolve().parents[1]


def test_each_poster_opens_the_composer_through_the_helper() -> None:
    for name in ("post_ig_single.py", "post_ig_reel.py", "post_ig_carousel.py"):
        source = (SCRIPTS / name).read_text(encoding="utf-8")
        calls = [n for n in ast.walk(ast.parse(source))
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "open_new_post_dialog"]
        assert len(calls) == 1, name
        assert 'text="Create"' not in source, f"{name} still has its own copy of the old Create lookup"


def test_the_diagnostic_finds_the_button_through_the_helper() -> None:
    source = (SCRIPTS / "_diag_ig_create.py").read_text(encoding="utf-8")
    assert "find_create_button(page)" in source
    assert 'text="Create"' not in source
