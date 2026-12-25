"""segment_start.py: says what a run of one of run.py's segments starts with (cut from run.py, order D3-1).

A segment's command works it out from its options (cut_command.py, tighten_command.py), and segment_run.py runs the
segment's graph from it.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class SegmentStart:
    state: Mapping[str, object]     # what the graph starts with
    thread: str                     # the thread its checkpoints are kept under: a batch is resumed by it, days later too
    banner: str                     # the first line of the run
    batch: str | None               # whose run the live heartbeat says it is; None for a stub: nobody's
    requested: str                  # what the run record says was asked for
    stub: str = ""                  # ok | fail: a structural test, "" for a real run


def stub_start(segment: str, stub: str, state: Mapping[str, object], thread: str | None) -> SegmentStart:
    """`thread`: --thread, when it was given."""
    return SegmentStart(state=state, thread=thread or f"{segment}-stub-{datetime.now():%Y%m%d-%H%M%S}",
                        banner=f"{segment.capitalize()} graph | STUB MODE: {stub}", batch=None, requested="stub",
                        stub=stub)


def thread_of_today(segment: str, batch: str) -> str:
    return f"{segment}-{batch}-{date.today():%Y%m%d}"
