"""built_clips.py: says whether progress.json has a clip as built, at phase `7-built` with a PASS gate, the two marks its
builder leaves there (cut from shorts_graph.py, order D3-1).
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

BUILT = "7-built"
Row = Mapping[str, Any]     # one clip's entry in progress.json


def rows_by_number(rows: Iterable[Row]) -> dict[object, Row]:
    """The last row of a number counts. One without a slug is no clip."""
    return {row.get("n"): row for row in rows if row.get("slug")}


def build_fault(row: Row | None) -> str | None:
    """What is wrong with a clip's row, None when the clip is built. `row`: None when it has none."""
    if row is None:
        return "no progress.json entry"
    phase, gate = str(row.get("phase", "")), str(row.get("gate", ""))
    if phase != BUILT:
        return (f"phase {phase!r} != '{BUILT}' "
                "(a builder wrote a near-miss label? normalize it — the "
                "publish front door requires the exact string)")
    if "PASS" not in gate:
        return f"gate {gate!r} carries no PASS"
    return None
