"""ScriptRun runs a script's `main` to its end and compares all of it (fake_run.py; order D3-2, 2026-12-28).

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_fake_run.py
"""
from __future__ import annotations

from collections.abc import Callable, Generator
from pathlib import Path

import pytest

from fake_browser import fake_browser
from fake_run import ScriptRun

POSTER = """import sys
def main():
    print("a")
    print("b")
"""


@pytest.fixture(name="script")
def the_scripts_folder(tmp_path: Path) -> Generator[Callable[[str], ScriptRun]]:
    """Makes a script whose `main` ends with these words, on the stand-in browser."""
    with fake_browser(tmp_path, scripts=tmp_path) as browser:
        def script(ends: str) -> ScriptRun:
            (tmp_path / "made_up_poster.py").write_bytes(f"{POSTER}    {ends}\n".encode())
            return ScriptRun(browser, "made_up_poster")
        yield script


@pytest.mark.parametrize(("ends", "code"), [
    ("return", "returned"), ("sys.exit(0)", 0), ("sys.exit(1)", 1), ("sys.exit()", None)])
def test_main_gives_how_the_script_ended(script: Callable[[str], ScriptRun], ends: str, code: object) -> None:
    run = script(ends)
    assert run.main() == code
    run.did(["stdout: a"], [], ["stdout: b"])


def test_a_main_that_gives_something_back_is_no_end(script: Callable[[str], ScriptRun]) -> None:
    with pytest.raises(AssertionError):
        script("return 0").main()


def test_an_error_comes_through(script: Callable[[str], ScriptRun]) -> None:
    with pytest.raises(ZeroDivisionError):
        script("1 / 0").main()


@pytest.mark.parametrize("stages", [
    [["stdout: a"]], [["stdout: b"], ["stdout: a"]], [["stdout: a", "stdout: b"], ["stdout: b"]], [[]]],
    ids=["one missing", "another order", "one too many", "none"])
def test_did_takes_the_whole_journal_and_nothing_less(script: Callable[[str], ScriptRun],
                                                      stages: list[list[str]]) -> None:
    run = script("return")
    run.main()
    with pytest.raises(AssertionError):
        run.did(*stages)


def test_it_holds_the_script_the_browser_and_the_folder(script: Callable[[str], ScriptRun], tmp_path: Path) -> None:
    run = script("return")
    assert run.poster.__name__ == "made_up_poster"
    assert run.browser.folder == run.folder == tmp_path
