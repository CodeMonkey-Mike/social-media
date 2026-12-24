"""batch_verdict.py: decides whether a batch is complete (cut from batch_graph.py, order D3-1).

The final check says where each lane stands, in a word, and the batch is complete when every lane is home. Nothing here
opens a file: judge_batch, the graph's node, asks `tools` for progress.json, the queues and the registry entry, and hands
what it got to the functions that decide. batch_graph.py keeps the name `verify_batch` and makes the tools: the checks set
fakes on batch_graph, and a copy of a path in here would go past them (test_batch_graph_faked_names.py).
"""
from __future__ import annotations

import json
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass
from typing import Any

from batch_state import BatchState
from livestream_types import BatchUpdate
from short_row import is_built, is_deleted
from step_record import record_step

Row = dict[str, Any]    # one short's row in progress.json (parsed JSON)


def lane1_stage(queued: bool, *, skipped: bool) -> str:
    return "queued" if queued else ("skipped" if skipped else "MISSING")


def lane2_stage(clips: list[Row], queued: Collection[str], phase: object, *, skipped: bool) -> str:
    """`clips`: the shorts Mike kept. `queued`: the batch's slugs in the posting queue. `phase`: progress.json's own."""
    if skipped and not clips:
        return "skipped"
    if clips and all(c["slug"] in queued for c in clips):
        return "published"
    if queued:
        return f"partially published ({sum(1 for c in clips if c['slug'] in queued)}/{len(clips)} staged)"
    return _before_staging(clips, phase)


def _before_staging(clips: list[Row], phase: object) -> str:
    if clips and all(is_built(c) for c in clips):
        return "built"
    return str(phase or ("cut" if clips else "not started"))


def is_complete(summary: Mapping[str, object]) -> bool:
    """`summary` is verify_batch's. A run scoped with `--until` leaves Lane 2 where it was told to, never the others."""
    lane3_ok = summary["lane3_repurpose"] == "done"
    lane1_ok = summary["lane1_longform"] in ("queued", "skipped")
    lane2_ok = (summary["lane2_shorts"] in ("published", "skipped")) or bool(summary["until"])
    return lane3_ok and lane1_ok and lane2_ok


# ── the node ────────────────────────────────────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class VerdictTools:
    """What the node asks outside, for one call of it: each looks at the files anew."""
    progress: Callable[[str], dict[str, Any]]       # batch -> its progress.json
    longs_has: Callable[[str], bool]                # batch -> is its longform video in the posting queue?
    queued_slugs: Callable[[str], set[str]]         # batch -> its shorts in the posting queue
    shorts_skipped: Callable[[BatchState], bool]    # is this batch made without its shorts?
    pipelines: Callable[[str], dict[str, Any]]      # batch -> each lane's marker in batches.json
    queue_counts: Callable[[str], dict[str, int]]   # batch -> its lane 3 entries in each posting queue


def judge_batch(state: BatchState, tools: VerdictTools) -> BatchUpdate:
    node = "verify_batch"
    batch = state["batch"]
    if state.get("stub"):
        return {"status": "done", "summary": {"stub": True}, "steps": record_step(state, node, "stub")}
    p = tools.progress(batch)
    clips = [c for c in p.get("clips", []) if not is_deleted(c)]
    queued = tools.queued_slugs(batch)
    summary: dict[str, object] = {
        "batch": batch,
        "lane1_longform": lane1_stage(tools.longs_has(batch), skipped=bool(state.get("skip_longform"))),
        "lane2_shorts": lane2_stage(clips, queued, p.get("phase"), skipped=tools.shorts_skipped(state)),
        "lane2_clips": len(clips),
        "lane3_repurpose": tools.pipelines(batch).get("repurpose", "MISSING"),
        "lane3_queued": tools.queue_counts(batch),
        "until": state.get("until") or "",
    }
    if is_complete(summary):
        return {"status": "done", "summary": summary, "steps": record_step(state, node, "ran")}
    err = f"batch NOT complete: {json.dumps(summary)}"
    return {"status": "failed", "error": err, "summary": summary,
            "steps": record_step(state, node, "failed", err)}
