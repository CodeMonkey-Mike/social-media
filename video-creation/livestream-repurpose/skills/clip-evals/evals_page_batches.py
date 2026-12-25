"""evals_page_batches.py: the batches of the dashboard's Evals page, each with its clips (cut from clip_evals.py, order
D3-1).

The page opens a batch to show every clip with its verdict at both gates, so a row here holds more than one of
clips_on_record.clip_table(): the gates, the strategist's own words, why a clip was killed, the misses.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from clips_on_record import keep_first
from kill_reasons import reason_table
from missed_clips import miss_table

Row = dict[str, Any]


# ── from the record's verdicts ──────────────────────────────────────────────────────────────────────────────────────
def _new_batch(x: Row) -> Row:
    return {"batch": x["batch"], "prompt_version": None, "model": None, "brief": None,
            "source": x.get("source"), "first_at": x.get("at"), "gates": {}, "clips": {}}


def _new_clip(clip_id: Any) -> Row:
    return {"clip_id": clip_id, "slug": None, "title": None, "variant": None, "seconds": None,
            "segments": None, "verdicts": {}, "matched": True, "notes": None, "why": []}


def _add_to_batch(b: Row, x: Row) -> None:
    keep_first(b, x, ("prompt_version", "model", "brief"))
    if x.get("at") and (not b["first_at"] or x["at"] < b["first_at"]):
        b["first_at"] = x["at"]
    g = b["gates"].setdefault(x.get("gate"), {"at": x.get("at"), "kept": 0, "killed": 0})
    if x.get("verdict") in ("kept", "killed"):
        g[x["verdict"]] += 1


def _add_to_clip(c: Row, x: Row) -> None:
    c["verdicts"][x.get("gate")] = x.get("verdict")
    keep_first(c, x, ("slug", "title", "variant", "seconds", "segments"))
    if x.get("matched") is False:
        c["matched"] = False
    prop = x.get("proposal") or {}
    if prop:
        c["notes"] = prop.get("notes")
        c["why"] = [s.get("why") for s in prop.get("segments") or [] if isinstance(s, dict)]


def _by_batch(lines: list[Row]) -> dict[Any, Row]:
    """{batch: its row}, with `clips` still {clip_id: the clip's row}."""
    batches: dict[Any, Row] = {}
    for x in lines:
        if x.get("type") != "verdict":
            continue
        b = batches.setdefault(x["batch"], _new_batch(x))
        _add_to_batch(b, x)
        _add_to_clip(b["clips"].setdefault(x.get("clip_id"), _new_clip(x.get("clip_id"))), x)
    return batches


# ── from everything else ────────────────────────────────────────────────────────────────────────────────────────────
def _by_number(clips: dict[Any, Row]) -> list[Row]:
    """The clips without a number come last."""
    return sorted(clips.values(), key=lambda c: (c["clip_id"] is None, c["clip_id"]))


def _shown_miss(m: Row) -> Row:
    return {"start": m.get("start"), "end": m.get("end"), "spans": m.get("spans") or [],
            "note": m.get("note"), "gate": m.get("gate")}


def page_batches(lines: list[Row], left_out: set[Any], replays: list[Row],
                 has_transcript: Callable[[Any], bool]) -> list[Row]:
    """A row per batch with a verdict on record, newest first. `left_out` are the batches no score counts."""
    misses, reasons = miss_table(lines), reason_table(lines)
    out_batches: list[Row] = []
    for name, b in _by_batch(lines).items():
        b["clips"] = _by_number(b["clips"])
        for c in b["clips"]:
            c["reasons"] = reasons.get((name, c["clip_id"]), [])
        b["scored"] = name not in left_out
        b["misses_reviewed"] = name in misses
        b["misses"] = [_shown_miss(m) for m in misses.get(name, [])]
        b["transcript_saved"] = has_transcript(name)
        b["replays"] = sum(1 for r in replays if r.get("batch") == name)
        out_batches.append(b)
    out_batches.sort(key=lambda b: str(b["first_at"] or ""), reverse=True)
    return out_batches
