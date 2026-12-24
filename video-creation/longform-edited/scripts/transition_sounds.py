"""transition_sounds.py: lays the library transitions' own sounds under their transitions. A `row` is a transition of
TRANSITION-PLAN.json."""
from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from mix_meter import lufs_and_peak
from mix_timing import lib_sfx_start
from mix_types import TransitionSound
from paused_clock import PausedClock
from sound_files import find_transition_sfx

CARD_TURN = 0.37                     # seconds, when the plan gives no card's


def card_turn(rows: Sequence[Any]) -> float:
    """How long a title card takes to turn, by the plan's last card row that has a length."""
    turn = CARD_TURN
    for r in rows:
        if str(r.get("role")) == "card" and r.get("duration_s"):
            turn = float(r["duration_s"])
    return turn


class PeakGain:
    """The gain that puts a sound's PEAK at `peak_db`: the library's sounds are mastered quietly. Each file is measured once."""

    def __init__(self, peak_db: float) -> None:
        self.peak_db = peak_db
        self.peaks: dict[str, float | None] = {}

    def __call__(self, path: Path) -> float:
        if str(path) not in self.peaks:
            self.peaks[str(path)] = lufs_and_peak(path)[1]
        peak = self.peaks[str(path)]
        return round(self.peak_db - peak, 1) if peak is not None else -9.0


def gain_of_each(fixed_db: float | None, peak_db: float) -> Callable[[Path], float]:
    """How a transition's sound gets its gain: a fixed one when there is one, else by its measured peak."""
    return PeakGain(peak_db) if fixed_db is None else lambda _path: fixed_db


def transition_sounds(rows: Sequence[Any], library: dict[str, dict[str, Any]], proj: Path, clock: PausedClock,
                      gain_of: Callable[[Path], float]) -> list[TransitionSound]:
    """The sound of every `lib:` row whose library entry has one, in the order of the plan."""
    lib_sfx: list[TransitionSound] = []
    for r in rows:
        tid = str(r.get("id", ""))
        entry = (library.get(tid[4:]) or {}) if tid.startswith("lib:") else {}
        rel = entry.get("sfx") or (entry.get("params") or {}).get("sfx")
        if not rel:
            continue
        p = find_transition_sfx(proj, rel)
        if not p:
            print(f"  warn  library sfx missing on disk: {rel}")
            continue
        # a per-row trim from the TRANSITION-PLAN (`sfx_rel_db`, Mike's draft note: reset 2026-10-30, the melt SFX too loud)
        g = round(gain_of(p) + float(r.get("sfx_rel_db") or 0.0), 1)
        lib_sfx.append({"id": tid, "file": str(p), "t": lib_sfx_start(r, clock.sh(float(r["tc"]))), "gain_db": g})
    return lib_sfx
