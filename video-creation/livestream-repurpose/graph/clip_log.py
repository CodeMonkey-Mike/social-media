"""clip_log.py: checks the list of clips a Lane 2 script leaves on disk beside them (`_cut_results.json`,
`tighten_log.json`, `filler_log.json`), one entry for each clip it made (cut from shorts_graph.py, order D3-1).
"""
from __future__ import annotations

from typing import Any


def log_fault(name: str, log: object, planned: int, clips: str = "planned clips") -> str | None:
    """What is wrong with the list as a whole, None when it has an entry for each of the `planned` clips. `log`: what
    the file `name` holds, None when it can't be read. `clips`: what the error calls them."""
    if isinstance(log, list) and len(log) == planned:
        return None
    entries = len(log) if isinstance(log, list) else "no"
    return f"{name} missing or has {entries} entries for {planned} {clips}"


def slugs_in(log: Any) -> set[object]:
    """The clips a list has an entry for. `log`: one log_fault found nothing wrong with."""
    return {entry.get("slug") for entry in log}
