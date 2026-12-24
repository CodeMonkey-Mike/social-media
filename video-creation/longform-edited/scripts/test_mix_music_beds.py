"""Pins where mix_music.py starts and stops every bed while it is cut into modules (Mike's order D3-1, roadmap D3): the cards a
bed breathes at, the fades, the place in the file, a bed that goes on without a card, and its automation. They run
`mix_music.main()` on a made-up project with ffprobe and ffmpeg replaced (fake_mix_music.py) and read the beds of mix-audio.json.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/scripts/test_mix_music_beds.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from fake_mix_music import REPO, Demo, bed, beat, card, clip, dip


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    """60 s of video with one card, at source second 20: 20.0 to 21.5 is its pause."""
    demo = Demo(tmp_path, monkeypatch)
    demo.paused(card(20.0))
    return demo


def times(demo: Demo) -> list[tuple[Any, ...]]:
    """Every bed: its chapter, from, to, where in its file, fade in, fade out."""
    return [(b["chapter"], b["t_start"], b["t_end"], b["source_in"], b["fade_in"], b["fade_out"]) for b in demo.mixed()["beds"]]


# ---------------------------------------------------------------- from where to where


def test_the_beds_go_by_their_start(demo: Demo) -> None:
    """Out of order in the plan; only the last of them runs to the end of the video, the others stop at their own end."""
    demo.plan(bed(30.0, 40.0, chapter="C"), bed(0.0, 10.0, chapter="A"), bed(12.0, 25.0, chapter="B", source_file="b.mp3"))
    assert times(demo) == [("A", 0.0, 10.0, 0.0, 0.0, 0.25), ("B", 12.0, 26.5, 0.0, 0.0, 0.25), ("C", 31.5, 60.0, 0.0, 0.0, 0.25)]


@pytest.mark.parametrize(("start", "t_start"), [(20.0, 20.9), (20.34, 21.24), (19.66, 19.06), (20.36, 21.26), (19.64, 19.04)])
def test_a_bed_that_starts_at_a_card(demo: Demo, start: float, t_start: float) -> None:
    """It fades in so that it is full on the first word after the card, and a first bed only fades in at a card (within 0.35 s)."""
    demo.plan(bed(0.0, 10.0, chapter="A"), bed(start, 50.0, chapter="B", fade_in_sec=0.6, source_in=5.0))
    assert times(demo)[1] == ("B", t_start, 60.0, 4.4, 0.6, 0.25)
    demo.plan(bed(start, 50.0, chapter="B", fade_in_sec=0.6, source_in=30.0))
    at_a_card = abs(start - 20.0) < 0.35
    assert times(demo)[0] == (("B", t_start, 60.0, 29.4, 0.6, 0.25) if at_a_card else ("B", 0.0, 60.0, round(29.4 - t_start, 3), 0.6, 0.25))


def test_a_first_bed_at_the_start_has_nothing_to_fade_in_from(demo: Demo) -> None:
    demo.plan(bed(0.0, 50.0, fade_in_sec=0.6, source_in=5.0))
    assert times(demo) == [("CH1", 0.0, 60.0, 5.0, 0.0, 0.25)]
    demo.plan(bed(0.2, 50.0, fade_in_sec=0.6, source_in=5.0))
    assert times(demo) == [("CH1", 0.0, 60.0, 4.8, 0.6, 0.25)]


@pytest.mark.parametrize(("source_in", "expected"), [(5.0, 4.4), (0.6, 0.0), (0.1, 0.0), (None, 0.0), (7.00049, 6.4)])
def test_the_place_in_the_file_moves_back_by_the_fade(demo: Demo, source_in: float | None, expected: float) -> None:
    demo.plan(bed(0.0, 10.0), bed(12.0, 50.0, source_file="b.mp3", fade_in_sec=0.6, source_in=source_in))
    assert times(demo)[1] == ("CH1", 11.4, 60.0, expected, 0.6, 0.25)


@pytest.mark.parametrize(("end", "given", "t_end", "fade_out"), [
    (20.0, None, 20.4, 0.4), (20.34, None, 20.4, 0.4), (19.66, None, 20.4, 0.4), (20.36, None, 21.86, 0.25), (19.64, None, 19.64, 0.25),
    (20.0, 1.25, 21.25, 1.25), (20.0, 0, 20.4, 0.4), (15.0, 1.25, 15.0, 1.25), (15.0, 0, 15.0, 0.25)])
def test_a_bed_that_ends(demo: Demo, end: float, given: float | None, t_end: float, fade_out: float) -> None:
    """At a card it fades out over the start of the card's pause; anywhere else it is out by its own end."""
    demo.plan(bed(0.0, end, chapter="A", fade_out_sec=given), bed(40.0, 50.0, chapter="B"))
    assert times(demo)[0] == ("A", 0.0, t_end, 0.0, 0.0, fade_out)


def test_the_last_bed_ends_at_a_card_too(demo: Demo) -> None:
    demo.plan(bed(0.0, 20.0))
    assert times(demo) == [("CH1", 0.0, 20.4, 0.0, 0.0, 0.4)]


def test_nothing_plays_past_the_video(demo: Demo) -> None:
    demo.paused(card(59.9))
    demo.plan(bed(0.0, 59.9, chapter="A"), bed(30.0, 90.0, chapter="B"), bed(40.0, 90.0, chapter="C"))
    assert [t[2] for t in times(demo)] == [60.0, 60.0, 60.0]


def test_a_time_after_a_pause(demo: Demo) -> None:
    """A pause at exactly that second counts, a thousandth later it doesn't. Pauses with no length are as long as the plan's."""
    demo.paused(card(10.0), beat(12.0, 0.5), clip(15.0, 4.25), pause_s=2.0)
    demo.plan(*[bed(t, t + 0.5, chapter=str(t), source_file=f"{t}.mp3") for t in (9.0, 9.999, 11.999, 12.0, 15.0)], bed(30.0, 40.0))
    assert [t[:3] for t in times(demo)[:5]] == [("9.0", 0.0, 9.5), ("9.999", 9.999, 12.499), ("11.999", 13.999, 14.999), ("12.0", 14.5, 15.0),
                                                ("15.0", 21.75, 22.25)]


@pytest.mark.parametrize(("at", "t_start"), [(20.0000005, 22.0), (20.00001, 20.0)])
def test_a_millionth_of_a_second_is_no_difference(demo: Demo, at: float, t_start: float) -> None:
    demo.paused(beat(at, 2.0))
    demo.plan(bed(0.0, 10.0), bed(20.0, 50.0, source_file="b.mp3"))
    assert times(demo)[1][1] == t_start


@pytest.mark.parametrize(("pause_s", "length"), [(None, 1.0), (0, 1.0), (2.5, 2.5)])
def test_the_length_of_a_pause_without_one(demo: Demo, pause_s: float | None, length: float) -> None:
    demo.plan(bed(0.0, 50.0))
    demo.paused(card(20.0), card(30.0, dur=0), card(40.0, dur=0.75), pause_s=pause_s)
    side = demo.mixed()
    assert (side["pause_s"], [p["dur"] for p in side["pauses"]]) == (length, [length, length, 0.75])


def test_no_pauses_in_the_sidecar(demo: Demo) -> None:
    demo.plan(bed(0.0, 50.0))
    demo.write_json("spine/ALL.g.paused.json", {"pauses": None})
    side = demo.mixed()
    assert (side["pauses"], side["card_t"], side["pause_s"]) == ([], [], 1.0)


def test_a_file_named_whole_is_left_as_it_is_written(demo: Demo) -> None:
    whole = f"{demo.root}/music/../a.mp3"
    demo.plan(bed(0.0, 10.0, source_file=whole), bed(10.0, 50.0, source_file="music/../b.mp3"))
    assert [b["file"] for b in demo.mixed()["beds"]] == [whole, str(REPO / "b.mp3")]


@pytest.mark.parametrize(("cover", "loop"), [("loop", True), ("LOOP", True), ("section", False), (None, False)])
def test_a_bed_that_loops(demo: Demo, cover: str | None, loop: bool) -> None:
    demo.plan(bed(0.0, 50.0, cover=cover))
    assert demo.mixed()["beds"][0]["loop"] is loop


@pytest.mark.parametrize(("more", "end_aligned"), [({}, False), ({"align_end": True}, True), ({"align": "END"}, True), ({"align": "start"}, False)])
def test_a_bed_that_ends_on_its_own_ending(demo: Demo, more: dict[str, Any], end_aligned: bool) -> None:
    """The last bed always does."""
    demo.plan(bed(0.0, 10.0, **more), bed(12.0, 50.0, source_file="b.mp3"))
    assert [b["align_end"] for b in demo.mixed()["beds"]] == [end_aligned, True]


# ---------------------------------------------------------------- a bed that goes on without a card


@pytest.mark.parametrize(("source_in", "merged"), [(7.0, True), (7.14, True), (6.86, True), (7.16, False), (6.84, False), (None, False)])
def test_a_row_that_goes_on_in_the_same_file(demo: Demo, source_in: float | None, merged: bool) -> None:
    """Less than 0.15 s off, it is the same bed."""
    demo.plan(bed(0.0, 5.0, chapter="A", source_in=2.0, fade_out_sec=0.9), bed(5.0, 9.0, chapter="B", source_in=source_in, fade_out_sec=0.7),
              bed(12.0, 50.0, chapter="C", source_file="c.mp3"))
    assert [t[:3] for t in times(demo)] == [*([("A+B", 0.0, 9.0)] if merged else [("A", 0.0, 5.0), ("B", 5.0, 9.0)]), ("C", 12.0, 60.0)]
    assert demo.mixed()["beds"][0]["fade_out"] == (0.7 if merged else 0.9)


def test_what_makes_it_a_new_bed_all_the_same(demo: Demo) -> None:
    """Another file, or a card where they meet."""
    demo.plan(bed(0.0, 5.0, chapter="A"), bed(5.0, 20.0, chapter="B", source_file="b.mp3", source_in=5.0),
              bed(20.0, 50.0, chapter="C", source_file="b.mp3", source_in=20.0))
    assert [t[0] for t in times(demo)] == ["A", "B", "C"]


def test_each_row_is_held_against_the_row_before_it(demo: Demo) -> None:
    """B is 0.1 s off A and C is 0.1 s off B: all one bed, though C is 0.2 s off A. The last row takes the bed to the video's end,
    and does not make it end on the file's own ending."""
    demo.plan(bed(0.0, 5.0, chapter="A", source_in=1.0), bed(5.0, 9.0, chapter="B", source_in=6.1), bed(9.0, 12.0, chapter="C", source_in=10.2))
    assert times(demo) == [("A+B+C", 0.0, 60.0, 1.0, 0.0, 0.25)]
    assert demo.mixed()["beds"][0]["align_end"] is False


@pytest.mark.parametrize(("gain", "step"), [(-20.0, None), (-20.04, None), (-19.96, None), (-19.94, 0.06), (-26.0, -6.0)])
def test_a_row_that_goes_on_at_another_level(demo: Demo, gain: float, step: float | None) -> None:
    """A step in the automation, to one second past its end, counted from the bed's rounded start."""
    demo.plan(bed(0.0, 3.0), bed(4.0014, 12.0, source_file="b.mp3", source_in=1.0), bed(12.0, 21.0, source_file="b.mp3", source_in=9.0, remotion_gain_db=gain),
              bed(30.0, 50.0))
    row = demo.mixed()["beds"][1]
    assert (row["gain_db"], row["t_start"]) == (-20.0, 4.001)
    assert row["automation"] == ([] if step is None else [{"start": 12.0 - 4.001, "end": 22.5 - 4.001 + 1.0, "rel_db": gain + 20.0, "ramp": 0.5}])
    assert step is None or round(gain + 20.0, 2) == step


# ---------------------------------------------------------------- the automation


@pytest.mark.parametrize(("row", "rel_db"), [
    (dip(5, 6, -4.2), -4.2), (dip(5, 6, -14.9), -14.9), (dip(5, 6, -15.0), 5.0), (dip(5, 6, -34.5), -14.5), (dip(5, 6, -34.5, relative=True), -34.5),
    (dip(5, 6, -34.5, relative=False), -14.5), (dip(5, 6, 2.0), 2.0)])
def test_a_level_that_is_a_dip_or_a_seat(demo: Demo, row: dict[str, Any], rel_db: float) -> None:
    demo.plan(bed(0.0, 10.0, automation=[row]), bed(12.0, 50.0, source_file="b.mp3"))
    assert demo.mixed()["beds"][0]["automation"] == [{"start": 5.0, "end": 6.0, "rel_db": rel_db, "ramp": 0.2}]


def test_when_a_window_starts(demo: Demo) -> None:
    """From the bed's own start, before it is rounded, and past the pauses in between."""
    demo.plan(bed(0.0, 3.0), bed(4.0004, 50.0, source_file="b.mp3", automation=[dip(5.0, 25.0, -4), dip(6.0, 7.0, -4, ramp_sec=1.5), dip(6.0, 7.0, -4, ramp_sec=0)]))
    assert demo.mixed()["beds"][1]["automation"] == [
        {"start": 5.0 - 4.0004, "end": 26.5 - 4.0004, "rel_db": -4.0, "ramp": 0.2}, {"start": 6.0 - 4.0004, "end": 7.0 - 4.0004, "rel_db": -4.0, "ramp": 1.5},
        {"start": 6.0 - 4.0004, "end": 7.0 - 4.0004, "rel_db": -4.0, "ramp": 0.2}]
    assert "clip((t-1.000)/0.200,0,1)*clip((22.500-t)/0.200,0,1)" in demo.chain(3)


def test_the_automation_of_a_row_that_goes_on(demo: Demo) -> None:
    """Counted from the bed's rounded start, and against the row's own level, after the step to it."""
    demo.plan(bed(0.0, 3.0), bed(4.0014, 12.0, source_file="b.mp3", source_in=1.0, automation=[dip(5.0, 6.0, -4)]),
              bed(12.0, 50.0, source_file="b.mp3", source_in=9.0, remotion_gain_db=-26.0,
                  automation=[dip(13.0, 14.0, -36.0, ramp_sec=0.4), dip(15.0, 16.0, -16.0, relative=True), dip(22.0, 23.0, -3.0)]))
    rows = demo.mixed()["beds"][1]["automation"]
    assert [(r["start"], r["end"], r["rel_db"], r["ramp"]) for r in rows] == [
        (5.0 - 4.0014, 6.0 - 4.0014, -4.0, 0.2), (12.0 - 4.001, 51.5 - 4.001 + 1.0, -6.0, 0.5), (13.0 - 4.001, 14.0 - 4.001, -10.0, 0.4),
        (15.0 - 4.001, 16.0 - 4.001, -16.0, 0.2), (23.5 - 4.001, 24.5 - 4.001, -3.0, 0.2)]


def test_a_ramp_is_never_under_a_twentieth_of_a_second(demo: Demo) -> None:
    demo.plan(bed(0.0, 50.0, automation=[dip(5.0, 6.0, -6.0, ramp_sec=0.01)]))
    demo.mixed()
    assert "volume='0.100000*(1+(0.501187-1)*clip((t-5.000)/0.050,0,1)*clip((6.000-t)/0.050,0,1))':eval=frame," in demo.chain(2)
