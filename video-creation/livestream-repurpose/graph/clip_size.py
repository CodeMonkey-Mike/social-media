"""clip_size.py: checks that a clip has the picture size of the master it was made from (cut from shorts_graph.py, order
D3-1). One that hasn't was made from the wrong file, and ships stretched.
"""
from __future__ import annotations

from pathlib import Path

from intake_graph import ffprobe_geometry


def clip_size(clip: Path) -> str:
    """Its "WxH" by ffprobe, "?" when ffprobe can't read it."""
    geo = ffprobe_geometry(clip)
    return f"{geo[0]}x{geo[1]}" if geo else "?"


def size_fault(slug: str, size: str, master: str | None, made: str) -> str | None:
    """What is wrong when the clip's size isn't the `master`'s. `made`: what was done to it (cut, tightened)."""
    if size == master:
        return None
    return f"{slug}: geometry {size} != master {master} — {made} from the wrong file?"
