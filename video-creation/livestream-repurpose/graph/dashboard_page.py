"""dashboard_page.py: checks that a batch's dashboard.html shows what a segment should have put on it (cut from
shorts_graph.py, order D3-1).

What must be there comes in as marks: a segment lists its own, with what is wrong when one is missing.
"""
from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import NamedTuple


class Mark(NamedTuple):
    """One text the page must hold."""
    text: str
    missing: str            # what is wrong when it doesn't


def dashboard_fault(page: Path, marks: Iterable[Mark]) -> str | None:
    """What is wrong with the page, None when nothing is. The marks are looked for one by one, in their order: the next
    is only asked for once this one was found."""
    html = _read(page)
    if html is None:
        return f"dashboard missing/empty: {page}"
    return next((mark.missing for mark in marks if mark.text not in html), None)


def _read(page: Path) -> str | None:
    """The page's HTML, None when the file is missing or empty."""
    if not page.is_file() or page.stat().st_size == 0:
        return None
    return page.read_text(encoding="utf-8", errors="replace")


def status_mark(status: str) -> Mark:
    """The status a segment gives its clips on the page."""
    return Mark(status, f"dashboard.html carries no '{status}' status — rebuilt from the wrong stage?")


def chip_mark(n: int | None) -> Mark:
    """The clip's number, by which Mike names it at his review."""
    return Mark(f"Clip {n}", f"dashboard.html has no 'Clip {n}' chip (numbering broke?)")
