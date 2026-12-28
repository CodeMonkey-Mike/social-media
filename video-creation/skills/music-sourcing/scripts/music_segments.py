"""music_segments.py: a sound's envelope read as segments, for analyze-music.py (order D3-2, ticket T17, 2026-12-28).

The envelope is one digit, 0-9, for every ENV_WIN_SEC seconds of sound, as analyze-music.py measures it. `segment_runs` merges
it into runs of one level and names what each does in the track: the `segments` of an analysis block.
"""
from typing import Any

from music_sourcing_types import Segment

ENV_WIN_SEC = 2

LEVEL_RANK = {"low": 0, "mid": 1, "high": 2}

Run = list[Any]                                            # [level, start_win, end_win)

# what a segment does, by its own level and the next one's (None: nothing comes after it)
KIND_BEFORE: dict[str, dict[str | None, str]] = {
    "low": {"mid": "build", "high": "build", None: "breakdown"},
    "mid": {"low": "bed", "high": "build", None: "bed"},
    "high": {"low": "peak", "mid": "peak", None: "peak"},
}


def level_of(digit: int) -> str:
    return "low" if digit <= 3 else ("mid" if digit <= 6 else "high")


def level_runs(digits: list[int]) -> list[Run]:
    """The envelope as runs of one level."""
    runs: list[Run] = []
    for i, d in enumerate(digits):
        lv = level_of(d)
        if runs and runs[-1][0] == lv:
            runs[-1][2] = i + 1
        else:
            runs.append([lv, i, i + 1])
    return runs


def absorb_short_runs(runs: list[Run], min_run: int) -> list[Run]:
    """The runs without those under min_run windows: a neighbor takes them in."""
    merged: list[Run] = []
    for r in runs:                                         # absorb short runs into the previous
        if merged and (r[2] - r[1]) < min_run:
            merged[-1][2] = r[2]
        else:
            merged.append(r)
    if len(merged) >= 2 and (merged[0][2] - merged[0][1]) < min_run:
        merged[1][1] = merged[0][1]                        # short FIRST run folds forward
        merged.pop(0)
    return merged


def join_same_level(merged: list[Run]) -> list[Run]:
    dedup: list[Run] = []                                  # re-merge same-level neighbors
    for r in merged:
        if dedup and dedup[-1][0] == r[0]:
            dedup[-1][2] = r[2]
        else:
            dedup.append(r)
    return dedup


def kind_of(lv: str, before: str | None, after: str | None) -> str:
    """What a segment does, by its level and those of the segments before and after it (None: there is none)."""
    if after is None and before is not None and LEVEL_RANK[lv] < LEVEL_RANK[before]:
        return "outro"                                     # only a distinct final drop-off
    if lv == "low" and before is None and after is not None:
        return "intro"
    return KIND_BEFORE[lv][after]


def segment_runs(digits: list[int]) -> list[Segment]:
    n = len(digits)
    if n == 0:
        return []
    min_run = min(3, max(1, n // 3))
    runs = join_same_level(absorb_short_runs(level_runs(digits), min_run))
    levels = [lv for lv, _, _ in runs]
    return [{"t": [a * ENV_WIN_SEC, b * ENV_WIN_SEC], "level": lv, "kind": kind_of(lv, before, after)}
            for (lv, a, b), before, after in zip(runs, [None, *levels], [*levels[1:], None])]
