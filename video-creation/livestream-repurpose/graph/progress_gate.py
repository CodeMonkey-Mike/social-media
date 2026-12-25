"""progress_gate.py: checks that a batch's progress.json has its clips at the gate a segment ends at (cut from
shorts_graph.py, order D3-1).
"""
from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from pathlib import Path
from typing import Any, NamedTuple

from intake_graph import read_json

Row = Mapping[str, Any]     # one clip's entry in progress.json


class Gate(NamedTuple):
    """Where a segment leaves its clips."""
    phase: str              # what `phase` says there, of a clip and of the batch
    gate: str               # what a clip's `gate` says
    called: str             # its name in an error


def progress_fault(out_base: Path, judge: Callable[[Mapping[str, Any]], str | None]) -> str | None:
    """What is wrong with the batch's progress.json, None when nothing is. `judge`: says it of one that can be read."""
    progress = read_json(out_base / "progress.json", None)
    if not isinstance(progress, dict):
        return f"progress.json missing/unparseable in {out_base}"
    return judge(progress)


def batch_fault(phase: object, rows: Iterable[Row], slugs: Iterable[str], gate: Gate) -> str | None:
    """What is wrong when the whole batch should be at the gate: its own `phase`, then the row of each clip in `slugs`.
    Rows of other clips are passed over: they are the ones deleted at an earlier gate."""
    if phase != gate.phase:
        return f"progress.json phase {phase!r} != '{gate.phase}'"
    by_slug = {row.get("slug"): row for row in rows}
    return clips_fault(((slug, by_slug.get(slug, {})) for slug in slugs), gate)


def clips_fault(clips: Iterable[tuple[object, Row]], gate: Gate) -> str | None:
    """Which clips are not at the gate. `clips`: each one's slug and its row."""
    bad = [slug for slug, row in clips if row.get("phase") != gate.phase or row.get("gate") != gate.gate]
    return f"progress.json clips not at the {gate.called} gate: {bad}" if bad else None
