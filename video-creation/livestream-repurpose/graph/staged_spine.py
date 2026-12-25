"""staged_spine.py: says what is wrong with the copy of a clip's final spine that is staged for its render (cut from
shorts_graph.py, order D3-1).
"""
from __future__ import annotations

from pathlib import Path


def source_fault(slug: str, src: str) -> str | None:
    """`src`: the name of the file the copy was made from."""
    if src == f"{slug}-final.mp4":
        return None
    return (f"{slug}: staged from {src}, expected "
            f"{slug}-final.mp4 (stale spine selection)")


def staged_length_fault(slug: str, staged: Path, d: float | None, fd: float | None) -> str | None:
    """`d`: how many seconds the copy is long, `fd`: the final spine. None: ffprobe can't read it."""
    if d is None:
        return f"staged spine missing/unreadable: {staged}"
    if fd is None or abs(d - fd) > 0.25:
        return f"{slug}: staged {d:.2f}s != final spine {fd}s (±0.25s)"
    return None
