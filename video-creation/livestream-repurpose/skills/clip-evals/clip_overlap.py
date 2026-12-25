"""clip_overlap.py: how much of two clips is the same (cut from clip_evals.py, order D3-1).

A clip may be several segments from different places of the stream. They are [start, end] in seconds on the vertical
master. A new pick is matched to a judged clip here, by the seconds they share.
"""
from __future__ import annotations

from typing import Any, Optional

MATCH_MIN = 0.5          # a new pick is "the same clip" when it shares >= 50% of the shorter clip's seconds


def segs_of(clip: Optional[dict[str, Any]]) -> list[list[float]]:
    """A clip's segments as [[start, end], ...] seconds on the vertical master."""
    out = []
    for s in (clip or {}).get("segments") or []:
        try:
            a, b = (float(s["start"]), float(s["end"])) if isinstance(s, dict) else (float(s[0]), float(s[1]))
        except (KeyError, TypeError, ValueError, IndexError):
            continue
        if b > a:
            out.append([round(a, 2), round(b, 2)])
    return out


def _merge(segs: list[list[float]]) -> list[list[float]]:
    out = []
    for a, b in sorted(segs):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def seconds(segs: list[list[float]]) -> float:
    return round(sum(b - a for a, b in _merge(segs)), 2)


def overlap(x: list[list[float]], y: list[list[float]]) -> float:
    """Seconds two clips have in common (each clip may be several segments)."""
    x, y = _merge(x), _merge(y)
    i = j = 0
    total = 0.0
    while i < len(x) and j < len(y):
        lo, hi = max(x[i][0], y[j][0]), min(x[i][1], y[j][1])
        if hi > lo:
            total += hi - lo
        if x[i][1] < y[j][1]:
            i += 1
        else:
            j += 1
    return total


def match_score(x: list[list[float]], y: list[list[float]]) -> tuple[float, float]:
    """(share of the SHORTER clip that is common, intersection over union)."""
    inter, dx, dy = overlap(x, y), seconds(x), seconds(y)
    if not inter or not dx or not dy:
        return 0.0, 0.0
    return inter / min(dx, dy), inter / (dx + dy - inter)


def best_match(pick_segs: list[list[float]], judged: list[dict[str, Any]]) -> Optional[dict[str, Any]]:
    """The judged clip a new pick corresponds to, or None. A candidate must share >= MATCH_MIN of the shorter
    clip; among candidates the highest intersection-over-union wins, which tells a long clip from the short
    impact clip cut out of it."""
    best, best_key = None, (0.0, 0.0)
    for c in judged:
        if not c.get("segments"):
            continue
        share, iou = match_score(pick_segs, c["segments"])
        if share >= MATCH_MIN and (iou, share) > best_key:
            best, best_key = c, (iou, share)
    return best
