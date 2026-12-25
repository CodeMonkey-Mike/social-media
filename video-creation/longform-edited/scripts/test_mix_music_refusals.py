"""Pins how mix_music.py stops while it is cut into modules (Mike's order D3-1, roadmap D3): its three refusals, on which stream
and with which exit code, and a plan it can't read, which raises. For each: which questions were asked by then, and what is left
on disk. They run `mix_music.main()` on a made-up project with ffprobe and ffmpeg replaced (fake_mix_music.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/scripts/test_mix_music_refusals.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from fake_mix_music import Demo, bed, beat, card, clip, dip

SPINE = "length spine.mp4"
DRAFT = "length demo-draft-v1.mp4"


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    """Two beds, a clip, a drone and a library transition: every kind of question is asked before ffmpeg mixes."""
    demo = Demo(tmp_path, monkeypatch)
    demo.paused(clip(40.0, 5.0))
    demo.plan(bed(0.0, 30.0), bed(30.0, 55.0, source_file="music/two.mp3"))
    demo.log("0:10.0  [DRONE] `low.wav`")
    demo.sound("low.wav", "9.0\n", ("-14.0", "-1.0"))
    demo.transitions({"id": "lib:glitch", "tc": 20.0})
    demo.library([{"id": "glitch", "sfx": "glitch.wav"}])
    demo.a_file(demo.moves / "glitch.wav", "0.9\n")
    demo.outside.windows = {"the rest": "-21.0", "40.000-45.000": "-17.0"}
    return demo


ASKED = [DRAFT, SPINE, "loudness spine.mp4", "loudness low.wav", "loudness glitch.wav", "length one.mp3", "length two.mp3", "length low.wav",
         "length glitch.wav", "rest spine.mp4", "window spine.mp4 40.000-45.000", "mix"]


def left(demo: Demo) -> set[str]:
    """What the run left behind, beside the made-up project itself."""
    return {p.name for p in demo.root.rglob("*") if p.is_file()} - {
        "MUSIC-PLAN.json", "EDIT-PLAN.md", "TRANSITION-PLAN.json", "ALL.g.paused.json", demo.video.name, demo.spine.name}


# ---------------------------------------------------------------- the three refusals


def test_no_paused_sidecar(demo: Demo) -> None:
    (demo.root / "spine" / "ALL.g.paused.json").rename(demo.root / "spine" / "CH2.g.paused.json")
    assert demo.main() == 2
    assert (demo.printed, demo.complained) == ("voice gain: +2.0 dB\n", "FATAL: no paused sidecar in spine/\n")
    assert demo.asked == []


@pytest.mark.parametrize(("length", "asked"), [(None, [DRAFT]), ("59.69\n", [DRAFT, "length other.mp4"]), ("60.31\n", [DRAFT, "length other.mp4"]),
                                               ("", [DRAFT, "length other.mp4"])])
def test_a_voice_that_is_not_there_or_not_as_long(demo: Demo, length: str | None, asked: list[str]) -> None:
    other = demo.root / "other.mp4"
    if length is not None:
        demo.a_file(other, length)
    assert demo.main("--vo", str(other)) == 2
    assert (demo.printed, demo.complained) == ("voice gain: +2.0 dB\n", f"FATAL: --vo {other} missing or not the video's length\n")
    assert demo.asked == asked


def test_ffmpeg_fails(demo: Demo) -> None:
    """The last 1,500 letters of what it said are shown. The filter file is gone, and there is no mix-audio.json."""
    demo.outside.code, demo.outside.error = 1, "early " + "x" * 1499 + "!"
    assert demo.main() == 1
    assert demo.complained == "FATAL: ffmpeg failed\n" + "x" * 1499 + "!\n"
    assert demo.lines[-1].startswith("clip match 40.00-45.00")
    assert demo.asked == ASKED
    assert demo.outside.filter.endswith("[ao]")
    assert left(demo) == set()


@pytest.mark.parametrize("code", [1, -1])
def test_ffmpeg_fails_without_a_word(demo: Demo, code: int) -> None:
    demo.outside.code = code
    assert demo.main() == 1
    assert (demo.complained, demo.asked, left(demo)) == ("FATAL: ffmpeg failed\n\n", ASKED, set())


def test_ffmpeg_fails_with_words_python_cant_decode(demo: Demo) -> None:
    """subprocess gives None for them (ffmpeg names a file with a curly quote in its path). It is a failure all the same, and an
    older mix is not taken for the new one: nothing more is asked, and there is no mix-audio.json."""
    demo.a_file(demo.out, "60.0\n")
    demo.outside.code, demo.outside.error = 1, None
    assert stopped(demo, TypeError) == ASKED
    assert demo.lines[-1].startswith("clip match 40.00-45.00")
    assert left(demo) == {demo.out.name}


def test_a_mix_that_runs(demo: Demo) -> None:
    assert demo.main() == 0
    assert demo.asked == [*ASKED, "loudness spine.mp4", "loudness demo-draft-v1-mix.mp4", "length demo-draft-v1-mix.mp4"]
    assert left(demo) == {demo.out.name, "mix-audio.json"}


# ---------------------------------------------------------------- plans it can't read


def stopped(demo: Demo, wrong: type[BaseException], *options: str) -> list[str]:
    """Run it into the error it raises -> what was asked by then."""
    with pytest.raises(wrong):
        demo.main(*options)
    return demo.asked


def test_no_music_plan(demo: Demo) -> None:
    """The hold does without the plan; the beds don't, and they come after the voice is chosen."""
    (demo.root / "MUSIC-PLAN.json").unlink()
    assert stopped(demo, FileNotFoundError) == [DRAFT, SPINE]


@pytest.mark.parametrize("name", ["MUSIC-PLAN.json", "spine/ALL.g.paused.json", "EDIT-PLAN.md", "TRANSITION-PLAN.json"])
def test_a_file_that_is_not_text(demo: Demo, name: str) -> None:
    """Each file is read in its turn: the sidecar before anything is asked, the plan after the video's length."""
    (demo.root / name).write_bytes(b"\xff\xfe{")
    before = {"MUSIC-PLAN.json": [DRAFT], "spine/ALL.g.paused.json": []}.get(name, [DRAFT, SPINE])
    assert stopped(demo, UnicodeDecodeError) == before
    assert demo.printed == "voice gain: +2.0 dB\n"


@pytest.mark.parametrize(("broken", "wrong"), [
    (bed(30.0, 55.0, remotion_gain_db=None), TypeError), (bed(30.0, 55.0, source_file=None), TypeError), ({"span": [30.0, 55.0]}, TypeError),
    ({"span": [30.0, 55.0], "remotion_gain_db": -20}, KeyError), ({"chapter": "CH2"}, KeyError), (bed(30.0, 55.0, span=[30.0]), IndexError),
    (bed(30.0, 55.0, span=[30.0, "end"]), ValueError), (bed(30.0, 55.0, automation=[{"gain_db": -4}]), KeyError),
    (bed(30.0, 55.0, automation=[dip(1, 2, -4) | {"window": [1, 2, 3]}]), ValueError), (bed(30.0, 55.0, fade_in_sec="slow"), ValueError)])
def test_a_bed_it_cant_read(demo: Demo, broken: dict[str, Any], wrong: type[BaseException]) -> None:
    demo.plan(bed(0.0, 30.0, source_file="music/zero.mp3"), broken)
    assert stopped(demo, wrong) == [DRAFT, SPINE]


@pytest.mark.parametrize(("pause", "wrong"), [({"at": 9.0, "beat": True}, KeyError), ({"dur": 2.0}, KeyError), ({"at": "here"}, ValueError),
                                              (beat(9.0, 2.0) | {"dur": None}, TypeError)])
def test_a_pause_it_cant_read(demo: Demo, pause: dict[str, Any], wrong: type[BaseException]) -> None:
    demo.paused(card(3.0), pause)
    assert stopped(demo, wrong) == []


def test_a_hold_it_cant_read(demo: Demo) -> None:
    """The hold is a number once the voice is chosen, and only for a video that is trimmed."""
    demo.plan(bed(0.0, 55.0), end_card_hold={"hold_until_sec": "later"})
    assert demo.main("--dry-run") == 0
    demo.plan(bed(0.0, 55.0), end_card_hold={"hold_until_sec": "later", "trim": True})
    assert stopped(demo, ValueError) == [DRAFT, SPINE, SPINE]


def test_a_hold_that_is_no_object(demo: Demo) -> None:
    """A --vo that isn't there is refused before the hold is read."""
    demo.plan(bed(0.0, 55.0), end_card_hold=["62.0"])
    other = demo.root / "other.mp4"
    assert demo.main("--vo", str(other)) == 2
    assert demo.asked == [DRAFT]
    demo.a_file(other, "60.0\n")
    assert stopped(demo, AttributeError, "--vo", str(other)) == [DRAFT]


def test_a_loop_region_with_no_length(demo: Demo) -> None:
    """It stops at that bed: its file was measured, the next one's was not."""
    demo.plan(bed(0.0, 30.0, loop_in_sec=4.0, loop_out_sec=4.0), bed(30.0, 55.0, source_file="music/two.mp3"))
    demo.outside.lengths["one.mp3"] = "10.0\n"
    assert stopped(demo, ZeroDivisionError) == ASKED[:6]
    assert demo.lines[-1] == "MIX-PLAN beds=2 sfx=1 lib_sfx=1"
    assert stopped(demo, ZeroDivisionError, "--dry-run") == ASKED[:6]


def test_a_library_transition_with_no_time(demo: Demo) -> None:
    demo.transitions({"id": "lib:glitch"}, {"id": "lib:glitch", "tc": 20.0})
    assert stopped(demo, KeyError) == ASKED[:5]
    assert demo.lines[-1] == "SFX-CHECK tags=1 placed=1 layer_none=0"


def test_an_empty_transition_library(demo: Demo) -> None:
    demo.library({})
    assert stopped(demo, StopIteration) == ASKED[:4]


def test_a_folder_that_is_not_there(demo: Demo) -> None:
    """Only a listening copy makes its folder. The mix finds out when it writes the filter text."""
    assert stopped(demo, FileNotFoundError, "--out", str(demo.root / "no" / "mix.mp4")) == ASKED[:-1]


def test_no_ffmpeg_on_this_computer(demo: Demo) -> None:
    """The filter text stays, for a look."""
    def gone(cmd: list[str], **options: Any) -> object:
        if "-y" in cmd:
            raise FileNotFoundError(cmd[0])
        return demo.outside.run(cmd, **options)
    demo.monkeypatch.setattr("subprocess.run", gone)
    assert stopped(demo, FileNotFoundError) == ASKED[:-1]
    assert left(demo) == {"demo-draft-v1-mix.filtergraph.txt"}
