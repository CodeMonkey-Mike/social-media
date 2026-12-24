"""record_score.py: the strategist's score from the gate record (cut from clip_evals.py, order D3-1).

Precision is the share of its clips that Mike kept, recall the share of the good clips that it found. A score only means
something per prompt version and model, so there is one row for each.
"""
from __future__ import annotations

from collections.abc import Collection, Iterable
from typing import Any, NamedTuple, Optional

from clip_evals_types import RecordRow, RecordScore
from clips_on_record import clip_table
from missed_clips import miss_table
from percentages import pct

Clip = dict[str, Any]          # a row of clip_table


class _Group(NamedTuple):
    """The clips that one prompt version and model proposed."""
    prompt_version: Any
    model: Any
    clips: list[Clip]


def _by_strategist(clips: Iterable[Clip]) -> dict[str, _Group]:
    groups: dict[str, _Group] = {}
    for c in clips:
        key = f"{c['prompt_version'] or 'not recorded'} | {c['model'] or 'unknown'}"
        groups.setdefault(key, _Group(c["prompt_version"], c["model"], [])).clips.append(c)
    return groups


def _kept(clips: list[Clip], gate: str) -> list[Clip]:
    return [c for c in clips if c["gates"][gate] == "kept"]


def _batches(clips: list[Clip]) -> set[Any]:
    return {c["batch"] for c in clips}


def _in_batches(clips: list[Clip], batches: Collection[Any]) -> list[Clip]:
    return [c for c in clips if c["batch"] in batches]


def _row(key: str, group: _Group, misses: dict[Any, list[dict[str, Any]]], bad_batches: set[Any]) -> RecordRow:
    judged = [c for c in group.clips if c["batch"] not in bad_batches and "4b" in c["gates"]]
    kept = _kept(judged, "4b")
    second = [c for c in judged if "2nd" in c["gates"]]
    final_kept = _kept(second, "2nd")
    judged_reached = _in_batches(judged, _batches(second))          # of the batches that reached the 2nd gate
    reviewed = sorted(b for b in _batches(group.clips) if b in misses and b not in bad_batches)
    kept_reviewed = len(_in_batches(kept, reviewed))
    n_missed = sum(len(misses[b]) for b in reviewed)
    return {
        "group": key, "prompt_version": group.prompt_version, "model": group.model,
        "batches": len(_batches(judged)), "judged": len(judged), "kept_4b": len(kept),
        "killed_4b": len(judged) - len(kept), "selection_precision": pct(len(kept), len(judged)),
        "killed_2nd": len(second) - len(final_kept), "final_precision": pct(len(final_kept), len(judged_reached)),
        "recall_batches": len(reviewed), "missed": n_missed, "recall": pct(kept_reviewed, kept_reviewed + n_missed)}


def score_record(lines: list[dict[str, Any]], batch: Optional[str] = None) -> RecordScore:
    """Precision and recall straight from the gate record, per prompt version (and model)."""
    clips, misses = clip_table(lines, batch), miss_table(lines, batch)
    unmatched = [c for c in clips.values() if not c["matched"]]
    # a batch whose kills cannot be tied to a proposal has no trustworthy "kept" list either: leave it out whole
    bad_batches = _batches(unmatched)
    groups = _by_strategist(c for c in clips.values() if c["matched"])
    return {"rows": [_row(key, groups[key], misses, bad_batches) for key in sorted(groups)],
            "unmatched": sorted({(c["batch"], c["clip_id"]) for c in unmatched}, key=str),
            "left_out_batches": sorted(bad_batches)}
