"""clips_on_record.py: the record's verdicts folded to one row per clip (cut from clip_evals.py, order D3-1).

The record has a line for each gate that judged a clip, and only the clip's first line carries everything about it. Every
score, the `list` table and the Evals page start from the clips.
"""
from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Optional


def keep_first(row: dict[str, Any], line: dict[str, Any], fields: Iterable[str]) -> None:
    """Fills the row's fields that are still empty from the line: the first value that says something stays."""
    for f in fields:
        if line.get(f) and not row[f]:
            row[f] = line[f]


def clip_table(lines: list[dict[str, Any]], batch: Optional[str] = None) -> dict[tuple[Any, Any], dict[str, Any]]:
    """The record folded to one row per clip: {(batch, clip_id): {gates: {"4b": "kept", ...}, segments, ...}}."""
    clips = {}
    for x in lines:
        if x.get("type") != "verdict" or (batch and x.get("batch") != batch):
            continue
        c = clips.setdefault((x["batch"], x.get("clip_id")), {
            "batch": x["batch"], "clip_id": x.get("clip_id"), "slug": None, "title": None, "segments": None,
            "prompt_version": None, "model": None, "gates": {}, "matched": True})
        c["gates"][x.get("gate")] = x.get("verdict")
        keep_first(c, x, ("slug", "title", "segments", "prompt_version", "model"))
        if x.get("matched") is False:
            c["matched"] = False
    return clips
