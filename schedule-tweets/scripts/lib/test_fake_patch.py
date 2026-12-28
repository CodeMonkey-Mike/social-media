"""A patch of the test that outlives the stand-in's `with` fails that test, with what to do about it (fake_patch.py; order
D3-2, 2026-12-28). It reaches the later tests all the same: undone after the `with`, it puts the stand-in's own version
back for them.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_fake_patch.py
"""
from __future__ import annotations

import builtins
import importlib
import os
import random
import re
import socket
import subprocess
import sys
import time
from collections.abc import Generator
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from fake_browser import FakeBrowser, fake_browser

# Everything the stand-in puts something in the place of. sys.stdout and sys.stderr are the script's own to replace.
REPLACED: dict[str, tuple[Any, str]] = {
    "time.sleep": (time, "sleep"), "time.monotonic": (time, "monotonic"), "time.time": (time, "time"),
    "datetime.datetime": (importlib.import_module("datetime"), "datetime"), "random.randint": (random, "randint"),
    "builtins.print": (builtins, "print"), "os.mkdir": (os, "mkdir"), "subprocess.run": (subprocess, "run"),
    "subprocess.Popen": (subprocess, "Popen"), "socket.create_connection": (socket, "create_connection"),
    "socket.connect": (socket.socket, "connect"), "Path.write_text": (Path, "write_text"),
    "Path.write_bytes": (Path, "write_bytes"), "Path.unlink": (Path, "unlink"),
    "io.TextIOWrapper": (importlib.import_module("io"), "TextIOWrapper"), "sys.path": (sys, "path"),
    "sys.dont_write_bytecode": (sys, "dont_write_bytecode")}

MADE_UP = ("playwright", "playwright.sync_api", "requests")


@pytest.fixture(name="later")
def patch_that_is_undone_later() -> Generator[pytest.MonkeyPatch]:
    """The `monkeypatch` of a fixture that takes it: undone after the `with`. What it leaves behind then is put right."""
    modules = {name: sys.modules.pop(name) for name in MADE_UP if name in sys.modules}
    with pytest.MonkeyPatch.context() as real, pytest.MonkeyPatch.context() as later:
        for owner, name in REPLACED.values():
            real.setattr(owner, name, getattr(owner, name))
        yield later
    for name in MADE_UP:
        sys.modules.pop(name, None)
    sys.modules.update(modules)


def every_module_and_class() -> list[tuple[Any, dict[str, object]]]:
    """Each one that is loaded, with all its names and what they stand for now."""
    loaded: list[object] = [*sys.modules.values()]              # None stands there for one that may not be imported
    modules = [module for module in loaded if isinstance(module, ModuleType)]
    classes = {value for module in modules for value in vars(module).values() if isinstance(value, type)}
    return [(owner, dict(vars(owner))) for owner in (*modules, *classes)]


def test_every_replaced_name_is_tried_here_and_no_other(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "dont_write_bytecode", False)      # `python -B` sets it for the whole run
    before = every_module_and_class()
    with fake_browser(tmp_path):
        assert {f"{owner.__name__}.{name}" for owner, names in before for name, value in vars(owner).items()
                if name not in names or value is not names[name]} == set(REPLACED)


def what_they_stand_for() -> list[object]:
    return [vars(owner).get(what) for owner, what in REPLACED.values()]


@pytest.mark.parametrize("name", REPLACED)
def test_a_patch_that_is_still_there_at_the_end_fails_with_what_to_do(tmp_path: Path, later: pytest.MonkeyPatch,
                                                                      name: str) -> None:
    owner, what = REPLACED[name]
    before = what_they_stand_for()
    says = rf"{re.escape(name)} is still patched .+ fixture around the `with` takes no monkeypatch: patch in pytest\.Monkey"
    with pytest.raises(AssertionError, match=says):
        with fake_browser(tmp_path):
            later.setattr(owner, what, [*sys.path] if what == "path" else None)
    assert what_they_stand_for() == before


@pytest.mark.parametrize("name", MADE_UP)
def test_a_made_up_module_that_is_still_patched_fails_too(tmp_path: Path, later: pytest.MonkeyPatch, name: str) -> None:
    with pytest.raises(AssertionError, match=re.escape(f"sys.modules['{name}'] is still patched")):
        with fake_browser(tmp_path):
            later.setitem(sys.modules, name, sys)
    assert name not in sys.modules


def test_an_error_of_the_test_comes_through_as_it_is(tmp_path: Path, later: pytest.MonkeyPatch) -> None:
    sleep = time.sleep
    with pytest.raises(ZeroDivisionError):
        with fake_browser(tmp_path) as browser:
            later.setattr(time, "sleep", None)
            later.setitem(sys.modules, "requests", sys)
            browser.refused.append("this one isn't told either")
            assert 1 / 0
    assert time.sleep is sleep


def middle(a: float, b: float) -> float:
    return (a + b) / 2


def test_a_patch_that_was_undone_in_time_is_no_fault(tmp_path: Path) -> None:
    before = random.uniform, time.time, print
    with fake_browser(tmp_path) as browser, pytest.MonkeyPatch.context() as patch:      # the fixture of the how-to
        patch.setattr(random, "uniform", middle)
        patch.setattr(time, "time", lambda: browser.now)
        printed: list[str] = []
        patch.setattr(builtins, "print", printed.append)
        started = time.time()
        time.sleep(random.uniform(1, 2))
        assert time.time() - started == 1.5
        print("not in the journal")
        assert (browser.journal, printed) == (["time.sleep(1.5)"], ["not in the journal"])
    assert (random.uniform, time.time, print) == before


@pytest.fixture(name="browser")
def stand_in(tmp_path: Path) -> Generator[FakeBrowser]:
    """What a poster's test file starts with. A test in it may take pytest's own `monkeypatch`."""
    with fake_browser(tmp_path) as browser:
        yield browser


def test_the_monkeypatch_of_a_test_is_undone_in_time(browser: FakeBrowser, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(time, "sleep", browser.journal.append)
    monkeypatch.setitem(sys.modules, "requests", sys)
    time.sleep(3)
    assert browser.journal == [3]
