"""staged_entry.py: says whether a queue entry is as the staging of its short leaves it: pending everywhere, with the length
and the path of the staged file (cut from shorts_graph.py, order D3-1).
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

PLATFORMS = ("yt_shorts", "ig_reels", "x", "tiktok", "facebook", "rumble", "bitchute")


def platforms_fault(id_: str, plats: Mapping[str, Any]) -> str | None:
    """`plats`: the entry's block for each platform. What Mike has posted from is not pending any more."""
    bad = [p for p in PLATFORMS if plats.get(p, {}).get("status") != "pending"]
    return f"{id_}: platform block(s) not pending: {bad}" if bad else None


def entry_length_fault(id_: str, written: Any, d: float | None) -> str | None:
    """`written`: the entry's duration_seconds, as it is in the queue file. `d`: how many seconds the staged file is
    long, None when ffprobe can't read it."""
    if d is None or written is None or abs(d - float(written)) > 0.2:
        return f"{id_}: duration_seconds {written} != staged {d} (±0.2s)"
    return None


def entry_path_fault(id_: str, written: object, want_path: str) -> str | None:
    """`written`: the entry's video_path."""
    if written == want_path:
        return None
    return f"{id_}: video_path {written!r} != {want_path!r}"
