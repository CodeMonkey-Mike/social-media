"""kept_transcripts.py: keeps the transcript a strategist read, so an old batch can be replayed (cut from clip_evals.py,
order D3-1).

One folder per batch: the three files of TRANSCRIPT_FILES, and meta.json with what a replay needs beside them. What is
there already is never written again. clip_evals.py passes the folder in (test_clip_evals_record_folder.py says why).
"""
from __future__ import annotations

import re
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any, Optional

from clock_times import clock_to_seconds
from json_on_disk import SCHEMA, write_json_atomic

TRANSCRIPT_FILES = {"chunks": "chunks_90s.txt", "plain": "plain.txt", "words": "words.txt"}


def keep_transcripts(dest: Path, batch: str, sources: dict[str, Optional[Path]], master_seconds: Optional[float],
                     brief: Optional[str], now: Callable[[], str]) -> int:
    """Copies what `dest` does not have yet. Returns how many files that was."""
    copied = _copy_missing(dest, sources)
    meta_path = dest / "meta.json"
    if dest.is_dir() and not meta_path.is_file():
        write_json_atomic(meta_path, _meta(dest, batch, master_seconds, brief, now()))
    return copied


def _copy_missing(dest: Path, sources: dict[str, Optional[Path]]) -> int:
    copied = 0
    for key, name in TRANSCRIPT_FILES.items():
        src = sources.get(key)
        if src and Path(src).is_file() and not (dest / name).is_file():
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest / name)
            copied += 1
    return copied


def _meta(dest: Path, batch: str, master_seconds: Optional[float], brief: Optional[str], at: str) -> dict[str, Any]:
    """What a replay needs to know beside the transcript."""
    return {
        "v": SCHEMA, "batch": batch, "saved_at": at,
        "master_seconds": round(float(master_seconds), 2) if master_seconds else None,
        "last_word_seconds": last_word_seconds(dest / TRANSCRIPT_FILES["words"]),
        "brief": brief if brief and brief != "none" else None}


def last_word_seconds(words_file: Path) -> Optional[float]:
    """The time of the last spoken word, read off the word-timing file ([MM:SS.ss] or [H:MM:SS.ss])."""
    try:
        stamps = re.findall(r"^\[(\d+(?::\d+){1,2}(?:\.\d+)?)\]", words_file.read_text(encoding="utf-8"), re.M)
    except OSError:
        return None
    return clock_to_seconds(stamps[-1]) if stamps else None
