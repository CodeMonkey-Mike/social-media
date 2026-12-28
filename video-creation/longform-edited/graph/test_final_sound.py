"""What the verify nodes refuse, and how a mix node ends when its mix can't be brought to YouTube's level."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

import final_sound as F


@pytest.mark.parametrize(("lufs", "peak", "faults"), [(-14.0, -1.5, 0), (-22.7, -7.8, 1), (-14.0, 0.0, 1), (-5.0, 0.3, 2), (None, None, 1)])
def test_what_a_finished_video_is_refused_for(lufs: float | None, peak: float | None, faults: int):
    assert len(F.sound_faults(lufs, peak)) == faults


@pytest.mark.parametrize("fault", [None, "loudness -22.7 LUFS"])
def test_a_mix_that_stays_quiet_fails_its_node(monkeypatch: pytest.MonkeyPatch, fault: str | None):
    said: list[Any] = []

    def answer(_: Path) -> str | None:
        return fault

    def step(*args: Any) -> list[Any]:
        said.append(args[1:])
        return []

    def fail(*args: Any) -> dict[str, Any]:
        said.append(args[1:])
        return {"status": "failed"}
    monkeypatch.setattr(F, "level_for_youtube", answer)
    monkeypatch.setattr(F.C, "record_step", step)
    monkeypatch.setattr(F.C, "fail_node", fail)
    F.leveled({}, "mix_audio", Path("mix.mp4"), "mixed")
    assert said == [("mix_audio", fault) if fault else ("mix_audio", "ran", "mixed")]
