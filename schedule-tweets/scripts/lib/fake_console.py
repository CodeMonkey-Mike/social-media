"""fake_console.py: keeps the console of the test run open under a script that wraps it anew.

Three scripts of x-reply-guy do this while they are imported, to print emoji on Windows:

    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

When such a wrapper is thrown away it closes the stream under it, and in a test that is pytest's own: every later print
fails, in every later test. To put sys.stdout back at the end is not enough: pytest sets it to its own stream between the
fixtures, the test and the clean-up, and throws the script's wrapper away right there.
"""
from __future__ import annotations

import io
import sys
from abc import ABCMeta
from collections.abc import Generator
from contextlib import contextmanager, suppress
from io import TextIOWrapper

import pytest


class AnyTextWrapper(ABCMeta):
    """The scripts ask isinstance(sys.stdout, io.TextIOWrapper) too: true for pytest's own stream, as without a test."""

    def __instancecheck__(cls, instance: object) -> bool:
        return isinstance(instance, TextIOWrapper)


class TextWrapper(TextIOWrapper, metaclass=AnyTextWrapper):
    """io.TextIOWrapper, but one that is thrown away lets go of the stream under it."""

    def __del__(self) -> None:
        with suppress(ValueError):      # it was closed or let go before
            self.detach()


@contextmanager
def console_left_open() -> Generator[None]:
    """sys.stdout and sys.stderr are the script's to replace, for the length of a `with`."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(io, "TextIOWrapper", TextWrapper)
        for name in ("stdout", "stderr"):
            patch.setattr(sys, name, getattr(sys, name))        # nothing changes now: it is put back at the end
        yield
