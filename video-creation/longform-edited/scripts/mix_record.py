"""mix_record.py: writes the resolved mix down beside it (mix-audio.json), so that it can be read and run again."""
from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

from mix_types import Bed, ClipMatch, EventSound, TransitionSound
from paused_clock import PausedClock


class MixPaths(NamedTuple):
    video: Path
    vo: Path
    out: Path
    plan: Path


class MixRows(NamedTuple):
    beds: Sequence[Bed]
    sfx: Sequence[EventSound]
    lib_sfx: Sequence[TransitionSound]


class MixLevels(NamedTuple):
    """What was asked of the voice and of the whole mix, and what the mix measures."""
    voice_db: float
    clip_win: Sequence[tuple[float, float]]
    clip_match: Sequence[ClipMatch]
    peak_ceiling: float
    lufs_in: float | None
    lufs_out: float | None
    peak_out: float | None


def rerun_command(proj: Path, video: Path, plan_preview: bool, named_plan: Path | None) -> str:
    flags = (" --plan-preview" if plan_preview else "") + (f" --plan \"{named_plan}\"" if named_plan else "")
    return f"python video-creation/longform-edited/scripts/mix_music.py \"{proj}\" --video \"{video}\"{flags}"


def write_record(side: Path, paths: MixPaths, plan_preview: bool, clock: PausedClock, rows: MixRows, levels: MixLevels, rerun: str) -> None:
    side.write_text(json.dumps({"video": str(paths.video), "vo": str(paths.vo), "out": str(paths.out), "plan": str(paths.plan), "plan_preview": plan_preview,
                                "card_t": clock.cards, "pause_s": clock.card_pause,
                                "pauses": [{"at": p.at, "dur": p.dur, "card": p.card} for p in clock.pauses], "beds": rows.beds,
                                "sfx": rows.sfx, "lib_sfx": rows.lib_sfx, "voice_db": levels.voice_db, "voice_clip_windows": levels.clip_win,
                                "clip_match": levels.clip_match,
                                "peak_ceiling_dbfs": levels.peak_ceiling, "lufs_in": levels.lufs_in, "lufs_out": levels.lufs_out,
                                "peak_out_dbfs": levels.peak_out, "rerun": rerun},
                               indent=2), encoding="utf-8")
