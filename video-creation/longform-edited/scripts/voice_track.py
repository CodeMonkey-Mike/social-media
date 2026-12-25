"""voice_track.py: chooses which audio is the voice of a mix, and how much silence it needs at its end."""
from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

from mix_meter import duration


class Voice(NamedTuple):
    path: Path
    pad: float                       # seconds of video behind its last one; 0.0 = it needs no silence


def _held(track: Path, held_until: Callable[[], object], total: float) -> float:
    """The seconds the video goes on after the voice because it holds its end card."""
    # MUSIC-PLAN `end_card_hold` (Mike's plan-gate ruling, tao-detailed 2026-10-16): the comp holds an end card PAST the spine,
    # so the spine is shorter than the video by that hold; it is still the VO (padded with silence), never the render's late audio
    if track.is_file() and held_until():
        gap = total - duration(track)
        if 0.3 < gap < 15.0:
            return gap
    return 0.0


def choose(named: Path | None, spine: Path, video: Path, held_until: Callable[[], object], total: float) -> Voice | None:
    """The track the command line names, or the project's own spine, when it is as long as the video. None = the named one isn't.
    `held_until` reads the plan's hold_until_sec: asked only when the track is there, so a hold it can't read never hides a missing one."""
    track = named or spine
    pad = _held(track, held_until, total)
    if track.is_file() and abs(duration(track) + pad - total) <= 0.3:
        return Voice(track, pad)
    return None if named else Voice(video, 0.0)             # no matching spine: the video's own audio is the VO
