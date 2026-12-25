"""Pins how mix_music.py lays the library transitions' own sounds while it is cut into modules (Mike's order D3-1, roadmap D3):
which rows of TRANSITION-PLAN.json have one, where its file is, its gain and its start. They run `mix_music.main()` on a made-up
project with ffprobe and ffmpeg replaced (fake_mix_music.py) and read `lib_sfx` of mix-audio.json.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/scripts/test_mix_music_transitions.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from fake_mix_music import Demo, card


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    """A card at 20 (1.5 s), and a library of one transition whose sound peaks at -20 dB."""
    demo = Demo(tmp_path, monkeypatch)
    demo.paused(card(20.0))
    demo.plan()
    demo.library([{"id": "glitch", "sfx": "glitch.wav"}])
    demo.a_file(demo.moves / "glitch.wav", "0.9\n")
    demo.outside.loud["glitch.wav"] = ("-30.0", "-20.0")
    return demo


def laid(demo: Demo, *moves: dict[str, Any]) -> list[dict[str, Any]]:
    demo.transitions(*moves)
    return demo.mixed()["lib_sfx"]


# ---------------------------------------------------------------- which rows


def test_only_the_librarys_own_transitions(demo: Demo) -> None:
    """In the order of the plan, not of their times. What the library doesn't have, or has with no sound, is passed over."""
    demo.library([{"id": "glitch", "sfx": "glitch.wav"}, {"id": "quiet"}, {"id": "still", "params": {}}, {"id": "none", "params": None}, "a heading"])
    assert [(r["id"], r["t"]) for r in laid(
        demo, {"id": "lib:glitch", "tc": 30.0}, {"id": "rmn:slide", "tc": 1.0}, {"tc": 2.0}, {"id": "lib:quiet", "tc": 3.0}, {"id": "lib:still", "tc": 4.0},
        {"id": "lib:none", "tc": 5.0}, {"id": "lib:unknown", "tc": 6.0}, {"id": "glitch", "tc": 7.0}, {"id": "lib:glitch", "tc": "10"})] == [
            ("lib:glitch", 31.25), ("lib:glitch", 9.75)]
    assert demo.warnings == []


@pytest.mark.parametrize("library", [
    [{"id": "glitch", "sfx": "glitch.wav"}], {"rows": [{"id": "glitch", "sfx": "glitch.wav"}], "transitions": [{"id": "glitch"}]},
    {"rows": [], "transitions": [{"id": "glitch", "sfx": "glitch.wav"}]}, {"glitches": [{"id": "glitch", "sfx": "glitch.wav"}], "melts": []},
    [{"id": "glitch"}, {"id": "glitch", "params": {"sfx": "glitch.wav"}}], [{"id": "glitch", "sfx": "", "params": {"sfx": "glitch.wav"}}],
    [{"id": "glitch", "sfx": "glitch.wav", "params": {"sfx": "other.wav"}}]])
def test_how_a_library_is_written(demo: Demo, library: object) -> None:
    demo.library(library)
    assert laid(demo, {"id": "lib:glitch", "tc": 10.0}) == [{"id": "lib:glitch", "file": str(demo.moves / "glitch.wav"), "t": 9.75, "gain_db": 7.0}]


@pytest.mark.parametrize("gone", ["TRANSITION-PLAN.json", "library.json"])
def test_no_plan_or_no_library(demo: Demo, gone: str) -> None:
    demo.transitions({"id": "lib:glitch", "tc": 10.0})
    (demo.moves / gone if gone == "library.json" else demo.root / gone).unlink()
    assert demo.mixed()["lib_sfx"] == []


def test_a_plan_with_no_transitions(demo: Demo) -> None:
    demo.write_json("TRANSITION-PLAN.json", {"transitions": None})
    assert demo.mixed()["lib_sfx"] == []


# ---------------------------------------------------------------- where its file is


def test_where_a_sound_is_looked_for(demo: Demo) -> None:
    """In the project first, then in the transition library, then in the assets folder."""
    demo.library([{"id": "glitch", "sfx": "sfx/glitch.wav"}])
    spots = [demo.root / "assets" / "sfx" / "glitch.wav", demo.moves / "sfx" / "glitch.wav", demo.moves.parent / "sfx" / "glitch.wav"]
    for spot in reversed(spots):
        demo.a_file(spot, "0.9\n")
        assert [r["file"] for r in laid(demo, {"id": "lib:glitch", "tc": 10.0})] == [str(spot)]


def test_a_sound_that_isnt_on_this_computer(demo: Demo) -> None:
    demo.library([{"id": "glitch", "sfx": "gone/glitch.wav"}])
    assert laid(demo, {"id": "lib:glitch", "tc": 10.0}) == []
    assert demo.lines[1:4] == ["SFX-CHECK tags=0 placed=0 layer_none=0", "  warn  library sfx missing on disk: gone/glitch.wav", "MIX-PLAN beds=0 sfx=0 lib_sfx=0"]


# ---------------------------------------------------------------- how loud, and when


@pytest.mark.parametrize(("peak", "row", "gain"), [
    ("-20.0", {}, 7.0), ("-17.26", {}, 4.3), ("-9.5", {}, -3.5), (None, {}, -9.0), ("-20.0", {"sfx_rel_db": -2.55}, 4.5), ("-20.0", {"sfx_rel_db": "3"}, 10.0),
    ("-20.0", {"sfx_rel_db": None}, 7.0), (None, {"sfx_rel_db": 1.5}, -7.5)])
def test_the_gain_of_a_transition(demo: Demo, peak: str | None, row: dict[str, Any], gain: float) -> None:
    """So that its peak lands at -13 dB, and then the row's own trim; -9 dB when its peak can't be measured."""
    demo.outside.loud["glitch.wav"] = ("-30.0", peak)
    assert laid(demo, {"id": "lib:glitch", "tc": 10.0, **row})[0]["gain_db"] == gain


def test_the_trim_goes_over_a_fixed_gain_too(demo: Demo) -> None:
    demo.transitions({"id": "lib:glitch", "tc": 10.0, "sfx_rel_db": -2})
    assert demo.mixed("--lib-sfx-db", "-8.44")["lib_sfx"][0]["gain_db"] == -10.4


def test_each_file_is_measured_once(demo: Demo) -> None:
    """Also one that gave nothing."""
    demo.library([{"id": "glitch", "sfx": "glitch.wav"}, {"id": "melt", "sfx": "melt.wav"}, {"id": "same", "sfx": "glitch.wav"}])
    demo.a_file(demo.moves / "melt.wav", "0.9\n")
    laid(demo, *[{"id": f"lib:{name}", "tc": 10.0} for name in ("glitch", "melt", "same", "melt", "glitch")])
    assert demo.asked[2:4] == ["loudness glitch.wav", "loudness melt.wav"]
    assert demo.asked[4] == "length glitch.wav"


@pytest.mark.parametrize(("row", "t"), [
    ({"tc": 10.0}, 9.75), ({"tc": 10.0, "duration_s": 0.96}, 9.52), ({"tc": 10.0, "duration_s": 0.4, "ends_on_cut": True}, 9.6), ({"tc": 20.0}, 21.25),
    ({"tc": 19.99}, 19.74), ({"tc": 0.1}, 0.0)])
def test_when_a_transition_sounds(demo: Demo, row: dict[str, Any], t: float) -> None:
    """From the start of its window, past the pauses before the cut."""
    assert laid(demo, {"id": "lib:glitch", **row})[0]["t"] == t


def test_the_tail_of_a_transition_is_cut_like_a_hits(demo: Demo) -> None:
    demo.outside.lengths["glitch.wav"] = "2.0\n"
    laid(demo, {"id": "lib:glitch", "tc": 10.0})
    assert demo.chain(2) == ("[2:a]atrim=end=1.80,afade=t=out:st=1.30:d=0.5,aformat=sample_rates=48000:channel_layouts=stereo,volume=2.2387,"
                             "adelay=9750|9750[s2]")
