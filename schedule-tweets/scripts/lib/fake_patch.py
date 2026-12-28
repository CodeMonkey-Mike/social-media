"""fake_patch.py: puts stand-ins in the place of real functions for the length of a `with`, and notices a patch of the test
that is still there at its end.

Such a patch is undone after the `with`, when the real function is back, and puts the stand-in there once more: a later
test whose time.sleep takes no time, or whose print writes into another test's journal. Nothing in that test looks wrong,
so the `with` that ends says it.
"""
from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from typing import Any

import pytest


def must_be_ours(name: str, now: object, ours: object) -> None:
    assert now is ours, (
        f"{name} is still patched by the test at the end of the stand-in's `with`. Undone after it, that patch would leave "
        "the stand-in's own version to every later test. So the fixture around the `with` takes no monkeypatch: patch in "
        "pytest.MonkeyPatch.context() inside the `with`, as the top of fake_browser.py shows")


@contextmanager
def in_place(*stand_ins: tuple[Any, str, object]) -> Generator[None]:
    """Each stand-in under its name on its module or class. An error in the `with` comes through as it is."""
    with pytest.MonkeyPatch.context() as patch:
        for owner, name, stand_in in stand_ins:
            patch.setattr(owner, name, stand_in)
        yield
        for owner, name, stand_in in stand_ins:
            must_be_ours(f"{owner.__name__}.{name}", vars(owner).get(name), stand_in)
