"""Tests for mix_timing.py (used by mix_music.py): where a library transition's sound starts.

The sound belongs to the engine's window, so it starts where the window starts. Most windows are centred on the cut.
A cut INTO a live face may be placed so its window ENDS on the cut (kitchen, 2026-12-20: Mike saw his face freeze for
half a second under the glitch); its TRANSITION-PLAN row then says `ends_on_cut` and the sound moves with the picture.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/scripts/test_mix_timing.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mix_timing as mm  # noqa: E402


def test_a_window_centred_on_the_cut_starts_half_its_length_earlier() -> None:
    assert mm.lib_sfx_start({"id": "lib:blocks-max-3", "duration_s": 0.96}, 7.033) == 6.553


def test_a_window_that_ends_on_the_cut_starts_a_whole_length_earlier() -> None:
    assert mm.lib_sfx_start({"id": "lib:spin-twirl-short-cw", "duration_s": 0.4, "ends_on_cut": True}, 7.033) == 6.633


def test_it_never_starts_before_the_video() -> None:
    assert mm.lib_sfx_start({"duration_s": 0.96}, 0.2) == 0.0


def test_a_row_without_a_length_counts_as_half_a_second() -> None:
    assert mm.lib_sfx_start({}, 10.0) == 9.75
