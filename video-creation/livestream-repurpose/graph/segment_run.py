"""segment_run.py: runs a segment's graph from its start to run.py's exit code (cut from run.py, order D3-1).

Every segment that is one graph ends this way. What differs comes in as values: the start (segment_start.py), the lane's
number, the graph's builder and the report. `batch` and `lane3` run their graphs in ways of their own.
"""
from __future__ import annotations

import sqlite3
import sys
import time
from collections.abc import Callable
from datetime import datetime
from typing import Any, NoReturn

from langgraph.checkpoint.sqlite import SqliteSaver

from intake_graph import CHECKPOINT_DB, DATA, finish_progress, record_run, set_current_batch
from segment_start import SegmentStart
from segment_types import SegmentReport


def run_to_exit(start: SegmentStart, *, lane: int, build_graph: Callable[..., Any], report: SegmentReport, resume: bool,
                afresh: str | None = "batch") -> NoReturn:
    """`lane`: the segment's number in the run records (intake_graph.LANE_NAMES). `resume`: go on from the thread's last
    checkpoint, not from the start's state. `afresh`: what a run without --resume would start, for the hint when a resumed
    run breaks; None leaves the hint out."""
    if start.batch is not None:
        set_current_batch(start.batch)
    app = _on_its_checkpoints(build_graph)

    print(start.banner)
    print(f"thread: {start.thread} | checkpoints: {CHECKPOINT_DB.name}"
          + (" | RESUME" if resume else ""))
    print("-" * 60)

    started_at, t0 = datetime.now().isoformat(timespec="seconds"), time.monotonic()
    try:
        final = app.invoke(None if resume else start.state,
                           config={"configurable": {"thread_id": start.thread}})
    except BaseException as e:
        finish_progress("crashed", f"{type(e).__name__}: {e}")
        if resume and afresh:
            print("\n(--resume needs a thread that already has a checkpoint; run without "
                  f"--resume for a fresh {afresh}.)", file=sys.stderr)
        raise
    print("-" * 60)

    record_run(lane=lane, thread=start.thread, final=final, started_at=started_at,
               ended_at=datetime.now().isoformat(timespec="seconds"),
               duration_s=time.monotonic() - t0, stub=start.stub, requested=start.requested)
    finish_progress(final.get("status", "unknown"), final.get("error"))

    sys.exit(report(final))


def _on_its_checkpoints(build_graph: Callable[..., Any]) -> Any:    # Any: LangGraph's compiled graph
    """The graph, on the one database file that holds the checkpoints of every thread."""
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(CHECKPOINT_DB), check_same_thread=False)
    return build_graph(checkpointer=SqliteSaver(conn))
