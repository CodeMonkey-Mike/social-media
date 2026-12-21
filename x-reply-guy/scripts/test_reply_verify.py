"""Tests for reply_verify.py with a stand-in page that plays back what X showed after Post, poll by poll.

Run: python -m pytest -p no:cacheprovider x-reply-guy/scripts/test_reply_verify.py
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("reply_verify", Path(__file__).resolve().parent / "reply_verify.py")
assert _spec is not None and _spec.loader is not None   # a .py path always has a spec and a loader
reply_verify = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reply_verify)

OPEN = {"toast": False, "open": True}            # the inline reply box is still on screen, no toast yet


class StandInPage:
    """Answers page.evaluate() with the next scripted state; an Exception in the script is raised instead."""

    def __init__(self, states: list[dict[str, bool] | Exception]):
        self.states = list(states)
        self.polls = 0

    def evaluate(self, _js: str):
        self.polls += 1
        state = self.states.pop(0) if self.states else OPEN
        if isinstance(state, Exception):
            raise state
        return state

    def wait_for_timeout(self, _ms: int):
        pass


def test_the_toast_counts_even_while_the_composer_stays_on_screen():
    # what happened to the @const_reborn image reply on 2026-12-10: toast seen, composer still "open"
    page = StandInPage([OPEN, OPEN, {"toast": True, "open": True}])
    assert reply_verify.wait_for_sent(page, seconds=5) == (True, False)
    assert reply_verify.outcome(True, False) == "posted"
    assert page.polls == 3                       # stops at the first signal


def test_the_composer_closing_counts_without_a_toast():
    page = StandInPage([OPEN, {"toast": False, "open": False}])
    assert reply_verify.wait_for_sent(page, seconds=5) == (False, True)
    assert reply_verify.outcome(False, True) == "posted"


def test_no_signal_in_the_window_is_uncertain():
    page = StandInPage([])                       # composer open and no toast, every poll
    assert reply_verify.wait_for_sent(page, seconds=0.2, poll_ms=10) == (False, False)
    assert reply_verify.outcome(False, False) == "uncertain"
    assert page.polls >= 1


def test_a_page_mid_navigation_is_looked_at_again():
    page = StandInPage([RuntimeError("Execution context was destroyed"), {"toast": True, "open": True}])
    assert reply_verify.wait_for_sent(page, seconds=5) == (True, False)
