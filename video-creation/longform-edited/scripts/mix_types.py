"""mix_types.py: the rows the music mix is resolved to, as mix-audio.json holds them. A row's keys stand in the order they are
added, and the file shows them in that order. Types only."""
from __future__ import annotations

from typing import Any, NotRequired, TypedDict


class Window(TypedDict):
    """A stretch of a bed that is louder or quieter, in seconds from the bed's start."""
    start: float
    end: float
    rel_db: float
    ramp: float
    why: NotRequired[str]            # only on a duck the mixer adds itself


class LoopResolved(TypedDict):
    loop_in: float
    loop_out: float
    extra_passes: int
    head_trim: float
    tail_trim: float


class Bed(TypedDict):
    """One physical placement of a music file, its times on the paused spine."""
    chapter: Any                     # as the plan writes it
    file: str
    t_start: float
    t_end: float
    source_in: float
    fade_in: float
    fade_out: float
    gain_db: float
    loop: bool
    loop_in: float | None
    loop_out: float | None
    align_end: bool
    automation: list[Window]
    loop_resolved: NotRequired[LoopResolved]   # once bed_chain has laid the loop


class EventSound(TypedDict):
    """A sound row of the event log."""
    kind: str
    file: str
    t: float
    source_t: float
    gain_db: float
    placed: str
    play: NotRequired[list[float]]             # [from, to], seconds of the file
    fade_in: NotRequired[float]
    fade_out: NotRequired[float]


class TransitionSound(TypedDict):
    """The own sound of a library transition."""
    id: str
    file: str
    t: float
    gain_db: float


class ClipMatch(TypedDict):
    """What was measured in one clip's window of the voice, and by how much it is lowered."""
    window: list[float]
    clip_lufs: float | None
    target_lufs: float
    gain_db: float
