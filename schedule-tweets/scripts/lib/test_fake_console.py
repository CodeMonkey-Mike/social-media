"""A script that wraps sys.stdout anew while it is imported doesn't close the console of the test run (fake_console.py;
order D3-2, 2026-12-28). The console in these tests is made up: a break in the stand-in would take pytest's own with it.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_fake_console.py
"""
from __future__ import annotations

import gc
import importlib
import io
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from fake_browser import fake_browser

WRAPS = """import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", newline="")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", newline="")
"""


class Console:
    """sys.stdout and sys.stderr the way a Windows console gives them to a script. Made in the test itself: pytest puts
    its own back between a fixture and its test."""

    def __init__(self, patch: pytest.MonkeyPatch) -> None:
        self.bytes = io.BytesIO(), io.BytesIO()
        self.out, self.err = (io.TextIOWrapper(written, encoding="cp1252", newline="") for written in self.bytes)
        patch.setattr(sys, "stdout", self.out)
        patch.setattr(sys, "stderr", self.err)

    def says(self) -> list[str]:
        self.out.flush()
        self.err.flush()
        return [written.getvalue().decode("utf-8") for written in self.bytes]


@pytest.fixture(name="scripts")
def folder_of_a_script_that_wraps(tmp_path: Path) -> Path:
    (tmp_path / "wrapping_poster.py").write_text(WRAPS, encoding="utf-8")
    return tmp_path


def once(_: Console) -> None:
    importlib.import_module("wrapping_poster")


def again(_: Console) -> None:
    """What a test of a setting from outside does. Each wrapper throws the one before it away."""
    for _time in range(2):
        importlib.reload(importlib.import_module("wrapping_poster"))


def in_a_fixture(console: Console) -> None:
    """Between a fixture and its test pytest sets its own streams again, whatever a script put there."""
    importlib.import_module("wrapping_poster")
    sys.stdout, sys.stderr = console.out, console.err


@pytest.mark.parametrize("loaded", [once, again, in_a_fixture])
def test_the_console_is_put_back_and_still_takes_text(scripts: Path, monkeypatch: pytest.MonkeyPatch,
                                                       loaded: Callable[[Console], None]) -> None:
    console = Console(monkeypatch)
    with fake_browser(scripts, scripts=scripts):
        loaded(console)
        gc.collect()
        print("in the test")
        print("in the test", file=sys.stderr)
    gc.collect()                            # the script and its wrappers are gone
    assert sys.stdout is console.out and sys.stderr is console.err
    print("after it")
    print("after it", file=sys.stderr)
    assert console.says() == ["in the test\nafter it\n"] * 2


def test_until_then_the_script_prints_through_its_own_wrapper(scripts: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    console = Console(monkeypatch)
    with fake_browser(scripts, scripts=scripts) as browser:
        browser.load("wrapping_poster")
        assert sys.stdout is not console.out and sys.stderr is not console.err
        print("Posted ✓")                   # cp1252 has no such character
    assert console.says() == ["Posted ✓\n", ""]


def test_a_poster_that_asks_what_kind_of_stream_it_has_is_told_the_same(tmp_path: Path,
                                                                        monkeypatch: pytest.MonkeyPatch) -> None:
    console = Console(monkeypatch)
    with fake_browser(tmp_path) as browser:
        browser.load("post_x_short")        # if isinstance(sys.stdout, io.TextIOWrapper): it sets it to UTF-8
    assert [(stream.encoding, stream.errors) for stream in (console.out, console.err)] == [("utf-8", "replace")] * 2


def test_a_stream_that_was_closed_before_is_thrown_away_quietly(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    complaints: list[object] = []
    monkeypatch.setattr(sys, "unraisablehook", complaints.append)       # an error in a __del__ goes there, and no further
    with fake_browser(tmp_path):
        io.TextIOWrapper(io.BytesIO()).close()
        gc.collect()
    assert complaints == []
