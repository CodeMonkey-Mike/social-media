"""broll_worklist.py: looks after a short's image worklist on disk, broll-images.json (cut from batch_graph.py, order
D3-1).

The plan step writes it, a fix agent rewrites prompts in it, and gen_batch.py makes every image in it that isn't there.
So an image is made again by moving the old one aside, and a worklist an agent broke is put back from the last good
list. clip_build.py passes in the paths.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any

from intake_graph import read_json, write_json_atomic

Item = dict[str, Any]   # one image to make (parsed JSON): `file` (its path), `prompt`, `beat`, sometimes `ref`


# ── the list ────────────────────────────────────────────────────────────────────────────────────────────────────────
def broll_items(worklist: Path) -> list[Item] | None:
    """The clip's image worklist, or None when it is missing or malformed. An EMPTY list is valid from the
    plan step only (an exempt clip needs no images); in a fix round it is a broken file (option B, Mike 2026-12-22)."""
    d = read_json(worklist, None)
    if not isinstance(d, list):
        return None
    for it in d:
        if not (isinstance(it, dict) and str(it.get("prompt") or "").strip()
                and Path(str(it.get("file") or "")).is_absolute()
                and str(it["file"]).lower().endswith(".png")):
            return None
    return d


def usable_items(worklist: Path, last: list[Item] | None) -> list[Item]:
    """The worklist on disk; if it is missing, malformed or emptied (a fix agent may), the last good one, else []."""
    on_disk = broll_items(worklist)
    return (last or []) if on_disk is None or (not on_disk and last) else on_disk


def restore_worklist(worklist: Path, items: list[Item], rejected: Path, rnd: int) -> bool:
    """gen_batch.py reads the worklist FILE: a missing, malformed or emptied one (a fix agent may break it) goes aside
    like a failed image, and the list this round goes on with is written back. Any other valid file is kept. True when
    it was written back."""
    if (on_disk := broll_items(worklist)) is None or (not on_disk and items):
        move_aside([str(worklist)], rejected, rnd)
        write_json_atomic(worklist, items)
        return True
    return False


# ── the images it names ─────────────────────────────────────────────────────────────────────────────────────────────
def broll_made(items: list[Item]) -> list[str]:
    return [it["file"] for it in items if Path(it["file"]).is_file()]


def broll_missing(items: list[Item]) -> list[str]:
    return [it["file"] for it in items if not Path(it["file"]).is_file()]


def failed_files(report_text: str, items: list[Item]) -> list[str]:
    """The worklist `file` paths visual-qa FAILED (`FAIL: <file name> | <defect> | <fix>`)."""
    names = {m.strip() for m in re.findall(r"^\W*FAIL:\s*([^|\n]+?)\s*\|", report_text or "", flags=re.M)}
    return [it["file"] for it in items if Path(it["file"]).name in names]


def move_aside(files: list[str], rejected: Path, rnd: int) -> None:
    """Move failed images into `rejected`, <clip>/_qa/rejected/ (never deleted, never overwritten), so the
    generator, which only makes MISSING files, regenerates exactly these."""
    rejected.mkdir(parents=True, exist_ok=True)
    for f in files:
        src = Path(f)
        if not src.is_file():
            continue                                        # already aside (a resumed fix round)
        k, dst = rnd, rejected / f"{src.stem}.rejected-{rnd}{src.suffix}"
        while dst.exists():
            k += 1
            dst = rejected / f"{src.stem}.rejected-{k}{src.suffix}"
        shutil.move(str(src), str(dst))
