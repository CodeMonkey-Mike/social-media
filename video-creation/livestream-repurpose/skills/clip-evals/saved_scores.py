"""saved_scores.py: decides whether a score is new to the saved ones (cut from clip_evals.py, order D3-1).

It opens nothing: clip_evals.save_score() reads the saved scores, asks score_lines(), and appends what comes back.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from clip_evals_types import RecordRow
from json_on_disk import SCHEMA


def score_lines(record: list[RecordRow], replays: list[dict[str, Any]], old: list[dict[str, Any]],
                now: Callable[[], str]) -> list[dict[str, Any]]:
    """The line to add to the saved scores, `old`: none when this score is identical to the last one."""
    body: dict[str, Any] = {"record": record, "replays": [{k: v for k, v in g.items()} for g in replays]}
    if old and {k: old[-1].get(k) for k in body} == body:
        return []
    return [{"v": SCHEMA, "at": now(), **body}]
