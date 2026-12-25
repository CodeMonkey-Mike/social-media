"""staged_copy.py: says whether the copy of a short that is staged for posting is its render as it is now (cut from
shorts_graph.py, order D3-1).
"""
from __future__ import annotations

import hashlib
from pathlib import Path


def copy_fault(slug: str, render: Path, staged: Path) -> str | None:
    """What is wrong with the copy `staged`. Both files are read once it is there, the render first."""
    if not staged.is_file():
        return f"{slug}: staged copy missing: {staged}"
    return _md5_fault(slug, render, _md5(render), _md5(staged))


def _md5_fault(slug: str, render: Path, m1: str | None, m2: str | None) -> str | None:
    """`m1`: the render's md5, `m2`: the copy's. None: the file can't be read."""
    if m1 is None:
        return f"{slug}: render unreadable: {render}"
    if m1 != m2:
        return (f"{slug}: staged md5 {m2} != render md5 {m1} — the render "
                "changed after staging (post-QA re-render?); re-copy and "
                "re-run")
    return None


def _md5(path: Path) -> str | None:
    try:
        h = hashlib.md5()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except Exception:
        return None
