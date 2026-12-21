"""spotlight_types.py: the shapes the spotlight tools in this folder build and pass around (order D1-8, ticket T1,
2026-12-21).

Types only: importing this module runs nothing but definitions. spot_common.py and cue_scenes.py import it for real;
they are run as scripts from this folder (or imported by one that put this folder on sys.path first), so this module is
found the same way they are.
"""
from typing import NotRequired, TypedDict


class Timeline(TypedDict):
    """spot_common.timeline(): the middle window of a spotlight deliverable, from the resolved spec (spot_common.py's
    docstring explains the paused timeline). head and tail are EDIT seconds; pauses are (at, dur) on the EDIT timeline."""
    fps: float
    head: float
    tail: float
    pauses: list[tuple[float, float]]
    pause_total: float
    tail_paused: float
    middle_frames: int


# One transcript word as cue_scenes.load_words keeps it: (normalized text, start s, end s, the word as written).
SpotWord = tuple[str, float, float, str]

# One row of cue_scenes.py's printed report: (label, EDIT time or None when nothing matched, score, matched text, cue).
ReportRow = tuple[str, float | None, float, str, str]


class Pause(TypedDict):
    """One planned chapter pause (cue_scenes.plan_pauses; the resolved spec's timeline.pauses). t_paused, the pause's
    time on the paused timeline, is added once every pause is planned."""
    scene: str
    planned: float
    at: float
    dur: float
    note: str
    t_paused: NotRequired[float]
