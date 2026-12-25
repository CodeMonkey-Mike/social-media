"""missed_clips.py: the clips Mike says the strategist should have found, as lines of the record (cut from
clip_evals.py, order D3-1).

It opens nothing: clip_evals.record_missed() reads the record, asks missed_lines(), and appends what comes back.
"""
from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from typing import Any, Optional

from clip_evals_types import MissItem
from clock_times import lead_spans
from json_on_disk import SCHEMA


def spans_of(line: Mapping[str, Any]) -> list[list[Any]]:
    """The stretches of a "missed" line. Lines written before 2026-11-16 carry only start / end."""
    if line.get("spans") is not None:
        return [list(sp) for sp in line["spans"]]
    return [[line["start"], line.get("end")]] if line.get("start") is not None else []


def parse_missed(text: str) -> list[MissItem]:
    """"12:30-14:10 the ETF rant; 45:00 kaspa hashrate" -> one item per `;` or line. An item may start with one time,
    one range, or SEVERAL separated by commas when the topic comes back more than once
    ("2:44-6:44, 28:04-28:53 the IPO talk" is ONE miss with two stretches). Times are optional; they are the
    vertical master's, as printed in the 90 s chunk transcript. "none" means the review found nothing missing,
    which is what lets recall be 100% instead of unknown."""
    if (text or "").strip().lower() in ("none", "no", "nothing", "0"):
        return [{"none": True, "start": None, "end": None, "spans": [], "note": None}]
    items: list[MissItem] = []
    for raw in re.split(r"[;\n]+", text or ""):
        raw = raw.strip()
        if not raw:
            continue
        spans, note = lead_spans(raw)
        first = spans[0] if spans else [None, None]
        items.append({"none": False, "start": first[0], "end": first[1], "spans": spans, "note": note or None})
    return items


def _key(batch: Optional[str], x: Mapping[str, Any]) -> tuple[Optional[str], bool, tuple[tuple[Any, ...], ...], Any]:
    return (batch, bool(x.get("none")), tuple(tuple(sp) for sp in spans_of(x)), x.get("note"))


def missed_lines(batch: str, text: str, old: list[dict[str, Any]], gate: Optional[str], at: Optional[str], source: str,
                 now: Callable[[], str]) -> list[dict[str, Any]]:
    """The lines to add to the record, which holds `old`: an item with the same stretches and note is there already."""
    have = {_key(x.get("batch"), x) for x in old if x.get("type") == "missed"}
    new = []
    for item in parse_missed(text):
        k = _key(batch, item)
        if k in have:
            continue
        have.add(k)
        new.append({"v": SCHEMA, "type": "missed", "batch": batch, "gate": gate, "at": at or now(),
                    **item, "source": source})
    return new


def miss_table(lines: list[dict[str, Any]], batch: Optional[str] = None) -> dict[Any, list[dict[str, Any]]]:
    """{batch: [miss, ...]}. A batch is in here only when a miss review was recorded (the list may be empty).
    Lines of one batch with the SAME note are ONE miss with several stretches, so a topic that keeps coming back
    is counted once in recall and can be found by a replay at any of its stretches."""
    out, by_note = {}, {}
    for x in lines:
        if x.get("type") != "missed" or (batch and x.get("batch") != batch):
            continue
        items = out.setdefault(x["batch"], [])
        if x.get("none"):
            continue
        note = x.get("note")
        item: Optional[dict[str, Any]] = by_note.get((x["batch"], note)) if note else None
        if item is None:
            item = {"note": note, "gate": x.get("gate"), "at": x.get("at"), "start": x.get("start"),
                    "end": x.get("end"), "spans": []}
            items.append(item)
            if note:
                by_note[(x["batch"], note)] = item
        for sp in spans_of(x):
            if sp not in item["spans"]:
                item["spans"].append(sp)
    return out
