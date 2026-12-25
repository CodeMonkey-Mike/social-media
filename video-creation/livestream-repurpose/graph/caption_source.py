"""caption_source.py: says what is wrong with a clip's caption source, the whisper-words.json its captions are made from
(cut from shorts_graph.py, order D3-1).
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

Segments = Iterable[Mapping[str, Any]]      # Whisper's: each with its `words`, and each of those with its `end`


def file_fault(slug: str, words: Path, spine: Path) -> str | None:
    """Of the file `words` beside the final `spine` it was written down from, which must be there."""
    if not words.is_file():
        return f"{slug}: whisper-words.json missing"
    if words.stat().st_mtime < spine.stat().st_mtime:
        return (f"{slug}: whisper-words.json is OLDER than the -final spine "
                "(transcribed off a stale spine?)")
    return None


def text_fault(slug: str, spoken: object) -> str | None:
    """Of what the file holds. `spoken`: its JSON, None when it can't be read."""
    if not isinstance(spoken, dict):
        return f"{slug}: whisper-words.json unparseable"
    if word_count(segments_in(spoken)) == 0:
        return f"{slug}: whisper-words.json has no words"
    return None


def end_fault(slug: str, last_end: float, d: float) -> str | None:
    """Of where the last word ends, in a spine that is `d` seconds long."""
    if last_end > d + 2.0:
        return (f"{slug}: last word at {last_end:.1f}s but the spine is "
                f"{d:.1f}s — transcribed the wrong file?")
    return None


def segments_in(spoken: Any) -> Segments:
    """`spoken`: what a file holds that is an object."""
    return spoken.get("segments", [])


def word_count(segments: Segments) -> int:
    return sum(len(s.get("words", [])) for s in segments)


def last_word_end(segments: Segments) -> float:
    return max((w.get("end", 0) for s in segments for w in s.get("words", [])), default=0)
