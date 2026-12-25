"""gate_verdicts.py: decides which verdict lines a gate adds to the record (cut from clip_evals.py, order D3-1).

It opens nothing: clip_evals.record_gate() reads the record, asks gate_lines(), and appends what comes back.
"""
from __future__ import annotations

from collections.abc import Iterator
from typing import Any, Optional

from clip_overlap import seconds, segs_of
from json_on_disk import SCHEMA


def verdict_line(batch: str, gate: str, clip: dict[str, Any], verdict: str, at: Optional[str], meta: dict[str, Any],
                 with_proposal: bool, source: str) -> dict[str, Any]:
    segs = segs_of(clip)
    line = {
        "v": SCHEMA, "type": "verdict", "batch": batch, "clip_id": clip.get("clip_id"),
        "slug": clip.get("slug"), "gate": gate, "verdict": verdict, "at": at,
        "segments": segs or None, "seconds": seconds(segs) if segs else None,
        "prompt_version": meta.get("prompt_version"), "model": meta.get("model"), "source": source,
    }
    if not segs:
        line["matched"] = False          # a kill with no proposal to tie it to: kept as a fact, left out of scores
    if with_proposal and segs:
        line.update({"title": clip.get("title"), "variant": clip.get("variant"), "brief": meta.get("brief"),
                     "prompt_parts": meta.get("prompt_parts"), "proposal": clip})
    return line


def _judged(plan: dict[str, Any], gate: str, at: Optional[str]) -> Iterator[tuple[dict[str, Any], str, Optional[str]]]:
    """Each clip this gate judged, with the verdict and its time: the kept ones first, then the kills."""
    for clip in plan.get("clips") or []:
        yield clip, "kept", at
    for row in plan.get("deleted_at_gate") or []:
        if row.get("gate") == gate:
            yield (row.get("clip") or {"clip_id": row.get("clip_id"), "slug": row.get("slug")}, "killed",
                   row.get("at") or at)


def gate_lines(batch: str, gate: str, plan: dict[str, Any], old: list[dict[str, Any]], at: Optional[str],
               source: str) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """The lines to add to the record, which holds `old`, and what became of the clips, counted. `missed` stays 0:
    clip_evals.record_gate() fills it in."""
    have = {(x.get("batch"), x.get("clip_id"), x.get("gate")) for x in old if x.get("type") == "verdict"}
    has_proposal = {(x.get("batch"), x.get("clip_id")) for x in old if x.get("proposal")}
    meta = plan.get("eval") or {}
    new, counts = [], {"kept": 0, "killed": 0, "already": 0, "missed": 0}
    for clip, verdict, when in _judged(plan, gate, at):
        key = (batch, clip.get("clip_id"), gate)
        if key in have:
            counts["already"] += 1
            continue
        have.add(key)
        new.append(verdict_line(batch, gate, clip, verdict, when, meta,
                                (batch, clip.get("clip_id")) not in has_proposal, source))
        counts[verdict] += 1
    return new, counts
