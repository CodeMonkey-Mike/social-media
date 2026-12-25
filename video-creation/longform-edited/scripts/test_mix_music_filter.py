"""Pins the filter text mix_music.py hands to ffmpeg while it is cut into modules (Mike's order D3-1, roadmap D3), piece by
piece: a bed that loops, the duck under a spliced clip, a sound's cut and fades, the voice with its clips matched, and the end
of a video whose end card is held or trimmed. test_mix_music_whole.py pins one whole text. They run `mix_music.main()` on a
made-up project with ffprobe and ffmpeg replaced (fake_mix_music.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/scripts/test_mix_music_filter.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from fake_mix_music import Demo, bed, beat, card, clip

FROM_ZERO = "asetpts=PTS-STARTPTS"
STEREO = "aformat=sample_rates=48000:channel_layouts=stereo"
LIMITER = "aresample=192000,alimiter=limit=0.8414:attack=1:release=50:level=disabled,aresample=48000[ao]"


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    """60 s of video, one bed of 60 s, no pauses."""
    demo = Demo(tmp_path, monkeypatch)
    demo.plan(bed(0.0, 60.0))
    demo.outside.lengths["one.mp3"] = "120.0\n"
    return demo


def parts(demo: Demo) -> list[str]:
    return demo.outside.filter.split(";")


# ---------------------------------------------------------------- a bed that loops


@pytest.mark.parametrize(("length", "end_aligned", "loop", "trim", "resolved"), [
    # the span needs 58 s from file second 2; the region is 8 s
    ("60.0", False, "", "0.000:end=58.000", (0, 0.0, 0.0)), ("59.99", False, "", "0.000:end=58.000", (0, 0.0, 0.0)),
    ("59.98", False, "aloop=loop=1:size=384000:start=96000,", "0.000:end=58.000", (1, 0.0, 7.98)),
    ("59.98", True, "aloop=loop=1:size=384000:start=96000,", "7.980:end=65.980", (1, 7.98, 0.0)),
    ("52.0", True, "aloop=loop=1:size=384000:start=96000,", "0.000:end=58.000", (1, 0.0, 0.0)),
    ("20.0", False, "aloop=loop=5:size=384000:start=96000,", "0.000:end=58.000", (5, 0.0, 0.0)),
    ("19.9", True, "aloop=loop=6:size=384000:start=96000,", "7.900:end=65.900", (6, 7.9, 0.0)),
    ("70.0", True, "", "10.000:end=68.000", (0, 10.0, 0.0)), ("70.0", False, "", "0.000:end=58.000", (0, 0.0, 10.0)),
    ("1.0", False, "aloop=loop=8:size=384000:start=96000,", "0.000:end=58.000", (8, 0.0, 6.0)),
    ("", False, "aloop=loop=8:size=384000:start=96000,", "0.000:end=58.000", (8, 0.0, 6.0))])
def test_a_region_that_loops(demo: Demo, length: str, end_aligned: bool, loop: str, trim: str, resolved: tuple[int, float, float]) -> None:
    """The region is repeated until the file is as long as the span. What is too much comes off the head of a bed that must land on
    its ending, and off the tail of any other."""
    demo.plan(bed(0.0, 58.0, source_in=2.0, loop_in_sec=4.0, loop_out_sec="12", align_end=end_aligned), bed(58.0, 60.0, source_file="end.mp3"))
    demo.outside.lengths["one.mp3"] = f"{length}\n"
    row = demo.mixed()["beds"][0]
    assert row["loop_resolved"] == dict(zip(("loop_in", "loop_out", "extra_passes", "head_trim", "tail_trim"), (4.0, 12.0, *resolved)))
    assert demo.chain(2) == (f"[2:a]atrim=start=2.000,{FROM_ZERO},{STEREO},{loop}atrim=start={trim},{FROM_ZERO},afade=t=out:st=57.750:d=0.250,"
                             "volume='0.100000':eval=frame,adelay=0|0[m2]")


@pytest.mark.parametrize(("more", "loop_in", "loop_out"), [
    ({"loop_point_sec": 4.0, "loop_out_sec": 12}, 4.0, 12.0), ({"loop_in_sec": 5.0, "loop_point_sec": 4.0, "loop_out_sec": 12.0}, 5.0, 12.0),
    ({"loop_in_sec": None, "loop_point_sec": 4.0, "loop_out_sec": 12.0}, None, 12.0), ({"loop_in_sec": 4.0}, None, None),
    ({"loop_in_sec": 4.0, "loop_out_sec": None}, None, None), ({"loop_in_sec": "bar 4", "loop_out_sec": 12.0}, None, 12.0),
    ({"loop_in_sec": 4.0, "loop_out_sec": [12]}, 4.0, None), ({"loop_in_sec": 0, "loop_out_sec": 12.0}, 0.0, 12.0)])
def test_what_counts_as_a_region(demo: Demo, more: dict[str, Any], loop_in: float | None, loop_out: float | None) -> None:
    demo.plan(bed(0.0, 60.0, **more))
    row = demo.mixed()["beds"][0]
    assert (row["loop_in"], row["loop_out"]) == (loop_in, loop_out)
    assert ("loop_resolved" in row) is (loop_in is not None and loop_out is not None)


def test_the_old_loop_starts_the_file_again(demo: Demo) -> None:
    """`cover: loop` with no region: ffmpeg is told to repeat the file, and it is said. A region wins over it."""
    demo.plan(bed(0.0, 30.0, cover="loop"), bed(30.0, 60.0, cover="loop", source_file="two.mp3", loop_in_sec=4.0, loop_out_sec=8.0))
    demo.mixed()
    mix = demo.outside.commands[demo.asked.index("mix")]
    assert mix[mix.index("-stream_loop"):][:6] == ["-stream_loop", "-1", "-i", demo.mixed()["beds"][0]["file"], "-i", demo.mixed()["beds"][1]["file"]]
    assert mix.count("-stream_loop") == 1
    assert demo.warnings == ["WARN bed CH1: cover=loop with no loop_in_sec/loop_out_sec, falling back to a whole-file restart (music.md: loops are "
                             "bar-aligned section repeats; give the region)"]


def test_a_bed_shorter_than_its_fade(demo: Demo) -> None:
    demo.plan(bed(0.0, 0.5, fade_out_sec=2.0), bed(10.0, 60.0, source_file="two.mp3"))
    demo.mixed()
    assert "afade=t=out:st=0.000:d=2.000," in demo.chain(2)


def test_what_a_number_is_rounded_to(demo: Demo) -> None:
    """The times to a thousandth of a second, the delay to a whole millisecond of the rounded start, the gain to six places."""
    demo.plan(bed(0.0, 3.0), bed(4.00051, 20.12349, source_file="two.mp3", source_in=1.23456, remotion_gain_db=-23.4567))
    demo.mixed()
    assert demo.chain(3) == (f"[3:a]atrim=start=1.235:end=57.234,{FROM_ZERO},{STEREO},afade=t=out:st=55.749:d=0.250,volume='0.067168':eval=frame,"
                             "adelay=4001|4001[m3]")


# ---------------------------------------------------------------- the ducks under spliced clips


def ducks(demo: Demo) -> list[list[tuple[Any, ...]]]:
    return [[(a["start"], a["end"], a["rel_db"], a["ramp"], a.get("why")) for a in b["automation"]] for b in demo.mixed()["beds"]]


def test_a_clip_ducks_every_bed_it_plays_over(demo: Demo) -> None:
    """Its window is cut to the bed it falls in, and rounded."""
    demo.paused(clip(20.00049, 4.0))
    demo.plan(bed(0.0, 20.0, fade_out_sec=0.1), bed(20.0, 22.0, source_file="b.mp3", source_in=9.0), bed(22.0, 60.0, source_file="c.mp3"))
    why = "clip insert at source 20.00049 (4.0s)"
    assert ducks(demo) == [[], [(0.0, 4.0, -14.0, 0.3, why)], []]
    demo.plan(bed(0.0, 21.0), bed(17.5, 25.0, source_file="b.mp3"), bed(20.00049, 60.0, source_file="c.mp3", fade_in_sec=1.5))
    assert ducks(demo) == [[(20.0, 24.0, -14.0, 0.3, why)], [(2.5, 6.5, -14.0, 0.3, why)], [(0.0, 1.5, -14.0, 0.3, why)]]


def test_a_bed_that_only_touches_a_clip_is_not_ducked(demo: Demo) -> None:
    """B starts where the first clip is over, and the second clip starts where B stops, at the end of the video."""
    demo.paused(clip(20.0, 4.0), clip(56.0, 3.0))
    demo.plan(bed(0.0, 10.0), bed(20.0, 50.0, source_file="b.mp3"))
    assert [(b["t_start"], b["t_end"], b["automation"]) for b in demo.mixed()["beds"]] == [(0.0, 10.0, []), (24.0, 60.0, [])]
    assert demo.mixed()["voice_clip_windows"] == [[20.0, 24.0], [60.0, 63.0]]


def test_clips_back_to_back_are_one_duck(demo: Demo) -> None:
    """Four clips at one point, then one that starts 0.04 s later, then one 0.06 s after that. The beat and the card are no clips."""
    demo.paused(clip(10.0, 1.25), clip(10.0, 2.0), clip(10.0, 1.5), clip(10.04, 3.0), clip(10.1, 1.0), beat(30.0, 5.0), card(40.0))
    assert ducks(demo) == [[(10.0, 17.79, -14.0, 0.3, "clip insert at source 10.0 (7.8s, 4 clips back to back)"),
                            (17.85, 18.85, -14.0, 0.3, "clip insert at source 10.1 (1.0s)")]]
    assert demo.mixed()["voice_clip_windows"] == [[10.0, 11.25], [11.25, 13.25], [13.25, 14.75], [14.79, 17.79], [17.85, 18.85]]


def test_clips_play_in_the_order_of_the_list(demo: Demo) -> None:
    """At one point the first in the list plays first; a clip at an earlier time comes before both, wherever it is listed."""
    demo.paused(clip(10.0, 1.0), clip(10.0000005, 2.0), clip(5.0, 4.0))
    assert demo.mixed()["voice_clip_windows"] == [[14.0, 15.0], [15.0, 17.0], [5.0, 9.0]]
    demo.paused(clip(10.0000005, 2.0), clip(10.0, 1.0))
    assert demo.mixed()["voice_clip_windows"] == [[10.0, 12.0], [12.0, 13.0]]


def test_a_clip_at_the_time_of_a_beat_is_no_clip(demo: Demo) -> None:
    demo.paused(beat(10.0, 1.0), clip(10.0002, 2.0))
    assert (demo.mixed()["voice_clip_windows"], ducks(demo)) == ([], [[]])


# ---------------------------------------------------------------- the voice


def test_a_splice_without_a_clips_name_keeps_the_voices_gain(demo: Demo) -> None:
    """It ducks the bed, but its window is no window of a clip."""
    demo.paused({"at": 10.0, "dur": 2.0})
    side = demo.mixed()
    assert (side["voice_clip_windows"], len(side["beds"][0]["automation"])) == ([], 1)
    assert parts(demo)[1] == "[1:a]volume='1.25893':eval=frame[vog]"


@pytest.mark.parametrize(("voice", "clip_lufs", "row", "gain", "said"), [
    ("-21.0", "-15.5", (-15.5, -19.0, -3.5), "0.66834", "clip -15.5 LUFS, raised voice -19.0 LUFS -> -3.50 dB"),
    ("-21.0", "-19.0", (-19.0, -19.0, 0.0), "1.00000", "clip -19.0 LUFS, raised voice -19.0 LUFS -> +0.00 dB"),
    ("-21.0", "-28.0", (-28.0, -19.0, 0.0), "1.00000", "clip -28.0 LUFS, raised voice -19.0 LUFS -> +0.00 dB"),
    ("-21.0", None, (None, -19.0, 0.0), "1.00000", "clip None LUFS, raised voice -19.0 LUFS -> +0.00 dB")])
def test_a_clip_is_lowered_to_the_voice_and_never_raised(demo: Demo, voice: str, clip_lufs: str | None, row: tuple[Any, ...], gain: str, said: str) -> None:
    demo.paused(clip(10.0, 2.0))
    demo.outside.windows = {"the rest": voice, "10.000-12.000": clip_lufs}
    assert demo.mixed()["clip_match"] == [dict(zip(("window", "clip_lufs", "target_lufs", "gain_db"), ([10.0, 12.0], *row)))]
    assert f"clip match 10.00-12.00: {said}" in demo.lines
    assert parts(demo)[1] == f"[1:a]volume='if(between(t,10.000,12.000),{gain},1.25893)':eval=frame[vog]"


def test_a_voice_that_cant_be_measured(demo: Demo) -> None:
    """The clips are left as they are, and not measured."""
    demo.paused(clip(10.0, 2.0))
    assert demo.mixed()["clip_match"] == []
    assert [x for x in demo.asked if x.startswith(("rest", "window"))] == ["rest spine.mp4"]
    assert parts(demo)[1] == "[1:a]volume='if(between(t,10.000,12.000),1.00000,1.25893)':eval=frame[vog]"


# ---------------------------------------------------------------- the end of the video


@pytest.mark.parametrize(("video", "hold", "pad"), [
    ("60.31", {"hold_until_sec": 62.0}, "60.310"), ("74.9", {"hold_until_sec": 75.0}, "74.900"), ("60.29", {"hold_until_sec": 62.0}, None),
    ("60.29", {}, None)])
def test_a_held_end_card(demo: Demo, video: str, hold: dict[str, Any], pad: str | None) -> None:
    """The voice is shorter than the video by the hold: silence makes up for it, from 0.3 up to 15 s."""
    demo.plan(bed(0.0, 60.0), end_card_hold=hold)
    demo.outside.lengths[demo.video.name] = f"{video}\n"
    side = demo.mixed()
    assert (side["vo"], side["beds"][0]["t_end"]) == (str(demo.spine), float(video))
    assert parts(demo)[1:] == [*([f"[1:a]apad=whole_dur={pad}[vop]"] if pad else []), f"[{'vop' if pad else '1:a'}]volume='1.25893':eval=frame[vog]",
                               "[vog][m2]amix=inputs=2:normalize=0:duration=first[apre]", f"[apre]{LIMITER}"]
    assert demo.asked.count("length spine.mp4") == (2 if hold else 1)


@pytest.mark.parametrize(("video", "hold"), [("75.0", {"hold_until_sec": 75.0}), ("59.0", {"hold_until_sec": 60.0}), ("60.31", {}), ("60.31", None),
                                             ("60.31", {"hold_until_sec": 0, "trim": True})])
def test_a_voice_that_doesnt_fit_the_video(demo: Demo, video: str, hold: dict[str, Any] | None) -> None:
    """The video's own sound is the voice then, with no silence behind it."""
    demo.plan(bed(0.0, 60.0), end_card_hold=hold)
    demo.outside.lengths[demo.video.name] = f"{video}\n"
    assert demo.mixed()["vo"] == str(demo.video)
    assert parts(demo)[1] == "[1:a]volume='1.25893':eval=frame[vog]"
    assert demo.lines[-3].endswith(" vo=video")


def test_no_spine_in_the_project(demo: Demo) -> None:
    demo.spine.unlink()
    demo.plan(bed(0.0, 60.0), end_card_hold={"hold_until_sec": 62.0})
    assert demo.mixed()["vo"] == str(demo.video)
    assert "length spine.mp4" not in demo.asked


@pytest.mark.parametrize(("hold_until", "t_end"), [(62.0, 63.5), (58.0, 60.0)])
def test_a_trimmed_end_card(demo: Demo, hold_until: float, t_end: float) -> None:
    """The music is placed as if the hold were there, and the mix fades out where the video ends."""
    demo.paused(card(20.0))
    demo.plan(bed(0.0, 60.0), end_card_hold={"hold_until_sec": hold_until, "trim": True})
    assert demo.mixed()["beds"][0]["t_end"] == t_end
    assert parts(demo)[2:] == (["[vog][m2]amix=inputs=2:normalize=0:duration=first[am]", "[am]afade=t=out:st=59.800:d=0.2[apre]"] if t_end > 60
                               else ["[vog][m2]amix=inputs=2:normalize=0:duration=first[apre]"]) + [f"[apre]{LIMITER}"]


def test_a_trimmed_end_card_without_the_limiter(demo: Demo) -> None:
    demo.plan(bed(0.0, 60.0), end_card_hold={"hold_until_sec": 62.0, "trim": True})
    demo.outside.lengths |= {demo.video.name: "0.1\n", demo.spine.name: "0.1\n"}
    demo.mixed("--peak-ceiling", "0")
    assert parts(demo)[2:] == ["[vog][m2]amix=inputs=2:normalize=0:duration=first[am]", "[am]afade=t=out:st=0.000:d=0.2[ao]"]
