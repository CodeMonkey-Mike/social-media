"""clock_times.py: reads the clock times in a text (cut from clip_evals.py, order D3-1).

[H:]MM:SS[.ss] in, seconds on the vertical master out.
"""
from __future__ import annotations

import re
from typing import Optional


def clock_to_seconds(text: str) -> float:
    parts = [float(p) for p in text.split(":")]
    return round(sum(p * 60 ** i for i, p in enumerate(reversed(parts))), 2)


_CLOCK = r"\d{1,3}:\d{2}(?::\d{2})?(?:\.\d+)?"
_SPAN_RE = re.compile(rf"^\s*({_CLOCK})(?:\s*(?:-|to)\s*({_CLOCK}))?\s*")
_NEXT_SPAN_RE = re.compile(r"^\s*(?:,|and|&)\s*")


def lead_spans(raw: str) -> tuple[list[list[Optional[float]]], str]:
    """The times an item starts with, and the note after them:
    "2:44-6:44, 28:04-28:53 the IPO talk" -> ([[164.0, 404.0], [1684.0, 1733.0]], "the IPO talk").
    A single timestamp is [start, None]."""
    spans, rest = [], raw
    while True:
        m = _SPAN_RE.match(rest)
        if not m:
            break
        start = clock_to_seconds(m.group(1))
        end = clock_to_seconds(m.group(2)) if m.group(2) else None
        spans.append([start, end if (end is not None and end > start) else None])
        rest = rest[m.end():]
        nxt = _NEXT_SPAN_RE.match(rest)
        if not nxt or not _SPAN_RE.match(rest[nxt.end():]):
            break                                  # no further time follows: the rest is the note
        rest = rest[nxt.end():]
    return spans, re.sub(r"^\s*[,:]\s*", "", rest).strip()
