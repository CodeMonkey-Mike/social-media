"""kill_reasons.py: why Mike killed a clip, in his words, as lines of the record (cut from clip_evals.py, order D3-1).

It opens nothing: clip_evals.record_reasons() reads the record, asks reason_lines(), and appends what comes back.
"""
from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any, NamedTuple, Optional

from clip_evals_types import ReasonResult
from json_on_disk import SCHEMA

_REASON_RE = re.compile(r"^\s*(\d+)\s*[:=]\s*(.+?)\s*$", re.S)


def parse_reasons(text: str) -> tuple[list[tuple[int, str]], list[str]]:
    """"2: duplicate of clip 1; 5: weak hook" -> ([(2, "duplicate of clip 1"), (5, "weak hook")], [unreadable items]).
    One item per `;` or line, each written as <clip number>: <reason>."""
    items, bad = [], []
    for raw in re.split(r"[;\n]+", text or ""):
        raw = raw.strip()
        if not raw:
            continue
        m = _REASON_RE.match(raw)
        if m:
            items.append((int(m.group(1)), m.group(2)))
        else:
            bad.append(raw)
    return items, bad


class _OnRecord(NamedTuple):
    """What the record says of one batch's clips."""
    killed: dict[Any, Any]          # clip -> the gate that killed it (the later line's, when two did)
    judged: set[Any]
    given: set[tuple[Any, Any]]     # (clip, reason)


def _on_record(batch: str, old: list[dict[str, Any]]) -> _OnRecord:
    mine = [x for x in old if x.get("batch") == batch]
    killed = {x.get("clip_id"): x.get("gate") for x in mine if x.get("type") == "verdict" and x.get("verdict") == "killed"}
    judged = {x.get("clip_id") for x in mine if x.get("type") == "verdict"}
    return _OnRecord(killed, judged, {(x.get("clip_id"), x.get("reason")) for x in mine if x.get("type") == "reason"})


def _problems(batch: str, items: list[tuple[int, str]], bad: list[str], on: _OnRecord) -> list[str]:
    """What stands against writing these reasons, as it is said to Mike."""
    problems = [f'cannot read "{b}": write each item as <clip number>: <reason>' for b in bad]
    for cid, _ in items:
        if cid not in on.killed:
            problems.append(f"clip {cid} of {batch} is " + ("kept, not killed" if cid in on.judged else "not on record"))
    if not items and not bad:
        problems.append("no reason given")
    return problems


def reason_lines(batch: str, text: str, old: list[dict[str, Any]], at: Optional[str], source: str,
                 now: Callable[[], str]) -> tuple[list[dict[str, Any]], ReasonResult]:
    """The lines to add to the record, which holds `old`, and what to answer. One problem, and there are no lines."""
    on = _on_record(batch, old)
    items, bad = parse_reasons(text)
    problems = _problems(batch, items, bad, on)
    if problems:
        return [], {"recorded": 0, "already": 0, "problems": problems}
    new, already = [], 0
    for cid, why in items:
        if (cid, why) in on.given:
            already += 1
            continue
        on.given.add((cid, why))
        new.append({"v": SCHEMA, "type": "reason", "batch": batch, "clip_id": cid, "gate": on.killed[cid],
                    "reason": why, "at": at or now(), "source": source})
    return new, {"recorded": len(new), "already": already, "problems": []}


def reason_table(lines: list[dict[str, Any]], batch: Optional[str] = None) -> dict[tuple[Any, Any], list[Any]]:
    """{(batch, clip_id): [reason, ...]} in the order they were given."""
    out = {}
    for x in lines:
        if x.get("type") == "reason" and (not batch or x.get("batch") == batch):
            out.setdefault((x["batch"], x.get("clip_id")), []).append(x.get("reason"))
    return out
