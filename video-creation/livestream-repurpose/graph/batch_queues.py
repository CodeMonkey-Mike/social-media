"""batch_queues.py: looks a batch up in the posting queues, schedule-tweets/data/*.json (cut from batch_graph.py, order
D3-1).

A look-up gets a queue file's parsed JSON (None when there is no file) and only reads it: it never writes a queue. The one
function that opens files, read_lane3_queues, is given the folder.

batch_graph.py keeps `longs_has`, `shorts_queued`, `queue_counts`, `_queued_slugs` and `_queued_date`, which read the file
and pass it in: the checks set fakes on batch_graph, and a copy of a path in here would go past them
(test_batch_graph_faked_names.py).
"""
from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from intake_graph import read_json


def _rows(queue: Any, listkey: str) -> Any:
    """A queue file's list: under `listkey`, or the whole file when that is the list. A file with no list in it comes
    back as it is."""
    return queue.get(listkey, queue) if isinstance(queue, dict) else queue


# ── longs.json ──────────────────────────────────────────────────────────────────────────────────────────────────────
def longs_has(longs: Any, batch: str) -> bool:
    items = _rows(longs, "longs")
    if not isinstance(items, list):
        return False
    return any(x.get("batch") == batch or str(x.get("id", "")).endswith(f"-{batch}")
               for x in items if isinstance(x, dict))


# ── shorts.json ─────────────────────────────────────────────────────────────────────────────────────────────────────
def shorts_queued(shorts: Any, batch: str) -> int:
    items = _rows(shorts, "shorts")
    if not isinstance(items, list):
        return 0
    return sum(1 for x in items if isinstance(x, dict) and x.get("batch") == batch)


def queued_slugs(shorts: Any, batch: str) -> set[str]:
    out: set[str] = set()
    for x in _rows(shorts, "shorts") or []:
        if isinstance(x, dict) and x.get("batch") == batch:
            out.add(x.get("source_clip") or x.get("slug") or Path(str(x.get("video_path", ""))).stem)
    return out


def queued_date(shorts: Any, batch: str) -> str | None:
    """The --date the batch was first staged under. publish refuses a second date for a
    staged batch, so every incremental run must reuse it."""
    for x in _rows(shorts, "shorts") or []:
        if isinstance(x, dict) and x.get("batch") == batch:
            m = re.search(r"(\d{4})(\d{2})(\d{2})", str(x.get("id", "")))
            if m:
                return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
            m = re.search(r"(\d{4}-\d{2}-\d{2})", str(x.get("id", "")))
            if m:
                return m.group(1)
    return None


# ── the six Lane 3 queues ───────────────────────────────────────────────────────────────────────────────────────────
def read_lane3_queues(folder: Path, queue_files: Mapping[str, tuple[str, str]]) -> dict[str, Any]:
    """Each Lane 3 queue file in `folder`, by its key in the Lane 3 plan. `queue_files` is queue_writer.QUEUE_FILES:
    plan key -> (file name, the key of the file's list)."""
    return {plan_key: read_json(folder / fn, None) for plan_key, (fn, _) in queue_files.items()}


def lane3_counts(batch: str, plan: Any, queues: Mapping[str, Any], queue_files: Mapping[str, tuple[str, str]],
                 entry_key: Callable[[str, Mapping[str, object]], object]) -> dict[str, int]:
    """How many of this batch's Lane 3 entries sit in each queue file (pending or posted).

    Lane 3 rows carry no `batch` field: the queue writer writes the plan's own entries, keyed
    by id, else image_id, else the tweet text (`queue_writer._entry_key`). So a row counts
    when its key is one of the entries in `<batch>-lane3-plan.json`; a row that does carry
    `batch` counts too. The old `batch`-field-only match reported 0 for every Lane 3 queue
    (found on batch nvidia, 2026-11-24). An entry the repurpose graph held back is not in
    the queue, so it is not counted."""
    plan = plan if isinstance(plan, dict) else {}
    out: dict[str, int] = {}
    for plan_key, (fn, listkey) in queue_files.items():
        own = {entry_key(plan_key, e) for e in plan.get(plan_key) or [] if isinstance(e, dict)}
        own.discard(None)
        d = queues[plan_key]
        items = (d.get(listkey) if isinstance(d, dict) else d) or []
        out[fn.replace(".json", "")] = sum(
            1 for x in items if isinstance(x, dict)
            and (x.get("batch") == batch or entry_key(plan_key, x) in own))
    return out
