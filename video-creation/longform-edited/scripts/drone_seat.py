"""drone_seat.py: measures how loud a drone has to be: a bed under the bed."""
from __future__ import annotations

from pathlib import Path

from mix_meter import lufs_and_peak


class DroneSeat:
    """The seat under one voice. The voice is measured at the first drone, and again at the next one while it gave nothing."""

    def __init__(self, voice: Path) -> None:
        self.voice = voice
        self.vo_lufs: float | None = None

    def gain_db(self, path: Path) -> float:
        # a bed under the bed: seat it 8 dB under the music seat (-23 under the VO), by measurement
        if self.vo_lufs is None:
            self.vo_lufs, _ = lufs_and_peak(self.voice)
        fl, _ = lufs_and_peak(path)
        return -30.0 if self.vo_lufs is None or fl is None else round(self.vo_lufs - 23.0 - 8.0 - fl, 1)
