"""insert_ducks.py: lowers the beds under the voices of spliced clips."""
from __future__ import annotations

from typing import NamedTuple

from mix_types import Bed
from paused_clock import Insert

# CLIP INSERTS duck the bed automatically (2026-10-08, every-job R17): a spliced clip's voice sits in the VO track over
# a baked pause, so every bed that overlaps the insert's paused-time window dips INSERT_DUCK_DB with a short ramp.
# SEVERAL inserts at ONE splice point (a montage, plan-to-make-millions 2026-11-24: four news clips back to back at
# 9.815) play in the sidecar's order (the baker's sort is stable), so each begins where the one before it ends. The old
# `at + pauses before at` put all four on the first clip's start: four ducks stacked on 3.6 s, none under the other 9 s.
# Back-to-back windows are MERGED into one duck, so the bed never swells back up at a cut between two clips.
INSERT_DUCK_DB, INSERT_RAMP = -14.0, 0.3


class Duck(NamedTuple):
    start: float
    end: float
    at: float                        # the source second of its first clip
    dur: float                       # its clips' lengths together
    n_clips: int


def merged(inserts: list[Insert]) -> list[Duck]:
    ducks: list[Duck] = []
    for ps, pe, at, dur, _ in inserts:
        if ducks and ps - ducks[-1].end < 0.05:
            ducks[-1] = ducks[-1]._replace(end=pe, dur=ducks[-1].dur + dur, n_clips=ducks[-1].n_clips + 1)
        else:
            ducks.append(Duck(ps, pe, at, dur, 1))
    return ducks


def duck_beds(beds: list[Bed], inserts: list[Insert]) -> None:
    """Add a dip to every bed that plays while a clip does."""
    for ps, pe, at, dur, n_clips in merged(inserts):
        for bed in beds:
            if bed["t_start"] < pe and bed["t_end"] > ps:
                bed["automation"].append({"start": round(max(0.0, ps - bed["t_start"]), 3), "end": round(min(bed["t_end"], pe) - bed["t_start"], 3),
                                          "rel_db": INSERT_DUCK_DB, "ramp": INSERT_RAMP,
                                          "why": f"clip insert at source {at} ({dur:.1f}s" + (f", {n_clips} clips back to back)" if n_clips > 1 else ")")})
