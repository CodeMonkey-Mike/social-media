"""batch_verdict.py: decides whether a batch is complete (cut from batch_graph.py, order D3-1).

The final check says where each lane stands, in a word, and the batch is complete when every lane is home. Everything
here gets what was read passed in, and reads no file. batch_graph.py keeps `verify_batch`, which reads progress.json, the
queues and the registry entry: the checks set fakes on batch_graph, and a copy of a path in here would go past them
(test_batch_graph_faked_names.py).
"""
from __future__ import annotations

from collections.abc import Collection, Mapping
from typing import Any

from short_row import is_built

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
