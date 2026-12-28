"""fake_run.py: runs the `main` of a script on the stand-in browser, for a test that compares everything it did.

A test file builds its own Run on it and adds what is this script's: its queue, its files, its answers. See
test_post_x_short.py.
"""
from __future__ import annotations

from typing import Any

from fake_browser import FakeBrowser


class ScriptRun:
    """The script `name`, new for this test, with the browser it runs on and the test's folder."""

    def __init__(self, browser: FakeBrowser, name: str) -> None:
        self.browser, self.folder = browser, browser.folder
        self.poster: Any = browser.load(name)

    def main(self) -> object:
        """Runs it: "returned", or the exit code."""
        try:
            assert self.poster.main() is None
        except SystemExit as stop:
            return stop.code
        return "returned"

    def did(self, *stages: list[str]) -> None:
        assert self.browser.journal == [line for stage in stages for line in stage]
