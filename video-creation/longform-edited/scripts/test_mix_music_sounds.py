"""Pins how mix_music.py reads the sound rows of the event log while it is cut into modules (Mike's order D3-1, roadmap D3):
how the log falls into blocks, how a row names its file, when its sound starts, how loud and how long it is, and what is said
about a row that is not mixed. They run `mix_music.main()` on a made-up project with ffprobe and ffmpeg replaced
(fake_mix_music.py) and read the sounds of mix-audio.json.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/scripts/test_mix_music_sounds.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from fake_mix_music import Demo, beat, card, clip


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    """A card at 20 (1.5 s), a beat at 30 (2 s), a clip at 40 (5 s), and a few sounds."""
    demo = Demo(tmp_path, monkeypatch)
    demo.paused(card(20.0), beat(30.0, 2.0), clip(40.0, 5.0))
    demo.plan()
    for rel in ("hit.wav", "Boom 2.wav", "Impacts/deep.mp3", "kinetic-text/punch-1.wav", "both.mp3", "both.wav", "down-slow-3.wav"):
        demo.sound(rel)
    return demo


def rows(demo: Demo, *lines: str) -> list[dict[str, Any]]:
    demo.log(*lines)
    return demo.mixed()["sfx"]


def heard(demo: Demo, *lines: str) -> list[tuple[str, str, float]]:
    """Every sound that is mixed: its kind, its file's name, its second."""
    return [(r["kind"], Path(r["file"]).name, r["t"]) for r in rows(demo, *lines)]


# ---------------------------------------------------------------- the blocks of the log


@pytest.mark.parametrize(("line", "t"), [
    ("0:03.5 [IMPACT] `hit.wav`", 3.5), ("1:05.0\t[IMPACT] `hit.wav`", 73.5), ("12:00.1  [IMPACT] `hit.wav`", 728.6), ("0:61.5 [IMPACT] `hit.wav`", 70.0),
    ("0:03  [IMPACT] `hit.wav`", None), ("0:03.55 [IMPACT] `hit.wav`", None), ("0:3.5 [IMPACT] `hit.wav`", None), (" 0:03.5 [IMPACT] `hit.wav`", None),
    ("- 0:03.5 [IMPACT] `hit.wav`", None), ("[IMPACT] `hit.wav`", None)])
def test_what_starts_a_block(demo: Demo, line: str, t: float | None) -> None:
    """Minutes, two digits of seconds, one decimal, at the very start of the line."""
    assert heard(demo, line) == ([] if t is None else [("IMPACT", "hit.wav", t)])


def test_what_goes_on_in_a_block(demo: Demo) -> None:
    """Indented lines join it with a space, a name broken at its hyphen without one. A line that is neither is left out, and the
    block goes on after it; an indented line before the first block belongs to nothing."""
    assert heard(demo, "        [IMPACT] `hit.wav`", "0:03.0  [DOWNSHIFTER] down", "  (sounds/down-slow-", "", "## A HEADING [IMPACT] `hit.wav`", "      3.wav,",
                 " tense) play 0-", "   2", "0:09.0  [IMPACT] Boom", "   2.wav") == [("DOWNSHIFTER", "down-slow-3.wav", 3.0), ("IMPACT", "Boom 2.wav", 9.0)]
    assert demo.mixed()["sfx"][0]["play"] == [0.0, 2.0]


def test_the_rows_go_by_their_second(demo: Demo) -> None:
    """Two at the same second stay in the order of the log."""
    assert heard(demo, "0:09.0 [WHOOSH] `hit.wav`", "0:03.0 [WHOOSH] `hit.wav` [IMPACT] `both.wav` file start 9 [TEXTURE] `hit.wav` starts at 0:02.25") == [
        ("TEXTURE", "hit.wav", 2.25), ("WHOOSH", "hit.wav", 3.0), ("WHOOSH", "hit.wav", 9.0), ("IMPACT", "both.wav", 9.0)]


def test_every_kind_of_tag(demo: Demo) -> None:
    kinds = ["IMPACT", "RISER", "BRAAM", "ACCENT", "DOWNSHIFTER", "WHOOSH", "TEXTURE", "DRONE"]
    assert [k for k, _, _ in heard(demo, *[f"0:0{i}.0  [{k}] `hit.wav`" for i, k in enumerate(kinds)])] == kinds
    assert heard(demo, "0:01.0  [RISER→IMPACT] `hit.wav` [WHOOSH->IMPACT] `both.wav` [ACCENTS] `hit.wav` [BROLL] `hit.wav` [impact] `hit.wav`") == [
        ("RISER", "hit.wav", 1.0), ("WHOOSH", "both.wav", 1.0)]


def test_a_tag_with_no_bracket_behind_it_ends_a_row_and_is_no_row(demo: Demo) -> None:
    assert heard(demo, "0:01.0  [RISER] then [IMPACT, twice] `hit.wav`") == []
    assert demo.lines[1:3] == ["  warn  [RISER] row at 1.0s names no SFX file and no catalog id, NOT mixed: then",
                               "SFX-CHECK tags=1 placed=0 layer_none=0  WARN 1 SFX row(s) NOT mixed (see the warn lines above)"]


# ---------------------------------------------------------------- the file a row names


@pytest.mark.parametrize(("body", "file"), [
    ("`hit.wav`", "hit.wav"), ("`Impacts/deep.mp3` (deep, epic)", "deep.mp3"), ("Boom 2 (Boom 2.wav, epic)", "Boom 2.wav"), ("Boom 2 (Boom 2.wav)", "Boom 2.wav"),
    ("hit.wav then (a/Boom 2.wav, epic)", "Boom 2.wav"), ("the label: `x/y/deep.mp3`", "deep.mp3"), ("a label (no path) hit.wav", None), ("hit.wav deep.mp3", "hit.wav"),
    ("Boom 2 ( Boom 2.wav , epic)", "Boom 2.wav"), ("a (hit.wav; epic)", "hit.wav"),
    ("hit", "hit.wav"), ("  deep (Impacts, epic)", "deep.mp3"), ("kt:hit (kinetic-text)", "hit.wav"), ("both", "both.wav"), ("punch-1-2023 (kinetic-text)", "punch-1.wav"),
    ("kt:punch-1-2023", "punch-1.wav"), ("`hit`", None), ("k2:hit", None), ("", None), ("hits", None)])
def test_how_a_row_names_its_file(demo: Demo, body: str, file: str | None) -> None:
    """A path in brackets, else the first path, else an id of the sound library (its .wav before its .mp3)."""
    assert [name for _, name, _ in heard(demo, f"0:03.0  [ACCENT] {body}")] == ([file] if file else [])


def test_a_row_that_names_nothing(demo: Demo) -> None:
    """Every row that is not mixed is said, the first 60 letters of it; `layer: none` is a row that wants no sound."""
    demo.log("0:03.0  [ACCENT] a soft tick that nobody has picked a file for yet, perhaps later", "0:04.0  [WHOOSH] `gone.wav`", "0:05.0  [IMPACT] `hit.wav`",
             "0:06.0  [TEXTURE]  layer:  none, the bed is enough", "0:07.0 [RISER→IMPACT] layer: none")
    demo.mixed()
    assert demo.lines[1:4] == [
        "  warn  [ACCENT] row at 3.0s names no SFX file and no catalog id, NOT mixed: a soft tick that nobody has picked a file for yet, perhaps l",
        "  warn  SFX file not found in assets/sfx: gone.wav",
        "SFX-CHECK tags=5 placed=1 layer_none=2  WARN 2 SFX row(s) NOT mixed (see the warn lines above)"]


def test_only_a_row_that_begins_with_it_has_no_layer(demo: Demo) -> None:
    assert heard(demo, "0:03.0  [IMPACT] `hit.wav` layer: none") == [("IMPACT", "hit.wav", 3.0)]
    assert demo.lines[1] == "SFX-CHECK tags=1 placed=1 layer_none=0"


def test_the_sounds_a_source_folder_keeps_are_not_for_the_mix(demo: Demo) -> None:
    demo.sound("accents/_source/raw.wav")
    demo.sound("accents/_source/hit2.wav")
    demo.sound("zz/hit2.wav")
    assert [r["file"] for r in rows(demo, "0:03.0  [ACCENT] `raw.wav` [ACCENT] raw [ACCENT] `hit2.wav`")] == [str(demo.sounds / "zz" / "hit2.wav")]
    assert len(demo.warnings) == 3


# ---------------------------------------------------------------- when it starts


@pytest.mark.parametrize(("line", "t", "source_t", "how"), [
    ("0:25.0  [IMPACT] `hit.wav`", 26.5, 25.0, "row time"),
    ("0:25.0  [IMPACT] `hit.wav` file start 0:24.75", 26.25, 24.75, "file start"),
    ("0:25.0  [IMPACT] `hit.wav` FILE START 24.756", 26.256, 24.756, "file start"),
    ("0:25.0  [IMPACT] `hit.wav` starts at 1:02", 1.0, 1.0, "file start"),
    ("0:20.1  [CARD] TWO [IMPACT] `hit.wav`", 20.37, 20.1, "card landing"),
    ("0:19.7  [CARD] TWO [WHOOSH] `hit.wav`", 20.37, 19.7, "card landing"),
    ("0:20.4  [CARD] TWO [IMPACT] `hit.wav`", 21.9, 20.4, "row time"),
    ("0:20.1  [CARD] TWO [IMPACT] `hit.wav` file start 20.0", 21.5, 20.0, "file start"),
    ("0:20.1  [IMPACT] `hit.wav`", 21.6, 20.1, "row time"),
    ("0:30.3  [BRAAM] `hit.wav` spine pause", 31.5, 30.3, "beat pause start"),
    ("0:30.3  [BRAAM] `hit.wav` spine pause, file start 3.0", 31.5, 3.0, "beat pause start"),
    ("0:30.3  [BRAAM] `hit.wav`", 33.8, 30.3, "row time"),
    ("0:30.4  [BRAAM] `hit.wav` spine pause", 33.9, 30.4, "row time"),
    ("0:30.3  [IMPACT] `hit.wav` spine pause", 33.8, 30.3, "row time"),
    ("0:20.1  [CARD] TWO [BRAAM] `hit.wav` spine pause", 20.37, 20.1, "card landing"),
    ("0:30.1  [RISER] `hit.wav` in-pause +0.1 s", 31.6, 30.1, "beat pause +0.10s"),
    ("0:25.0  [RISER] `hit.wav` In-Pause + 1.255 s at 30.2", 32.755, 25.0, "beat pause +1.25s"),
    ("0:20.1  [CARD] TWO [ACCENT] `hit.wav` in-pause +1s file start 9", 21.0, 9.0, "beat pause +1.00s"),
    ("0:30.1  [BRAAM] `hit.wav` spine pause in-pause +0.5 s at 20", 20.5, 30.1, "beat pause +0.50s")])
def test_when_a_sound_starts(demo: Demo, line: str, t: float, source_t: float, how: str) -> None:
    """The row's time or its file's, past the pauses before it; a card's landing; the first frame of a beat; or inside a pause."""
    row = rows(demo, line)[0]
    assert (row["t"], row["source_t"], row["placed"]) == (t, source_t, how)


def test_the_first_beat_or_card_near_enough(demo: Demo) -> None:
    """Beats are looked at before cards, each in the order of the sidecar."""
    demo.paused(card(10.0), beat(10.3, 1.0), beat(10.2, 1.0))
    assert [r["t"] for r in rows(demo, "0:10.1 [BRAAM] `hit.wav` spine pause", "0:10.1 [ACCENT] `hit.wav` in-pause +0 s")] == [12.8, 12.8]


def test_a_pause_a_millionth_of_a_second_before_the_beat_is_not_before_it(demo: Demo) -> None:
    demo.paused(card(9.0), {"at": 29.9999995, "dur": 5.0}, beat(30.0, 1.0))
    assert [r["t"] for r in rows(demo, "0:30.0 [BRAAM] `hit.wav` spine pause", "0:30.0 [ACCENT] `hit.wav` in-pause +0 s")] == [31.5, 31.5]


@pytest.mark.parametrize(("line", "said"), [
    ("0:25.0  [RISER] `hit.wav` in-pause +0.1 s", "  warn  [RISER] row at 25.0s says in-pause but no beat pause sits at 25.00, NOT mixed"),
    ("0:30.0  [WHOOSH] `hit.wav` in-pause +0.1 s at 40.0", "  warn  [WHOOSH] row at 30.0s says in-pause but no beat pause sits at 40.00, NOT mixed")])
def test_a_place_inside_a_pause_that_isnt_there(demo: Demo, line: str, said: str) -> None:
    assert rows(demo, line) == []
    assert demo.lines[1:3] == [said, "SFX-CHECK tags=1 placed=0 layer_none=0  WARN 1 SFX row(s) NOT mixed (see the warn lines above)"]


@pytest.mark.parametrize(("moves", "t"), [
    ([], 20.37), ([{"role": "card", "duration_s": 0.5}, {"role": "cut", "duration_s": 0.9}], 20.5),
    ([{"role": "card", "duration_s": 0.5}, {"role": "card", "duration_s": "0.6"}, {"role": "card"}, {"role": "card", "duration_s": 0}], 20.6)])
def test_where_a_card_lands(demo: Demo, moves: list[dict[str, Any]], t: float) -> None:
    """When its turn is over: the length of the last card row that has one, else 0.37 s."""
    demo.transitions(*moves)
    assert rows(demo, "0:20.0  [CARD] TWO [IMPACT] `hit.wav`")[0]["t"] == t


# ---------------------------------------------------------------- how loud, and which part of the file


@pytest.mark.parametrize(("line", "row"), [
    ("[ACCENT] `hit.wav` MIX GAIN -24 dB", {"gain_db": -24.0}), ("[ACCENT] `hit.wav` MIX GAIN 1.5 dB", {"gain_db": 1.5}), ("[ACCENT] `hit.wav` MIX GAIN -24", {}),
    ("[ACCENT] `hit.wav` mix gain -24 dB", {}), ("[ACCENT] `hit.wav` play 0.5 - 2.25", {"play": [0.5, 2.25]}), ("[ACCENT] `hit.wav` play 0-1", {"play": [0.0, 1.0]}),
    ("[RISER] `hit.wav` CUT ON it, measured peak 0.8 s", {"play": [0.0, 0.8500000000000001]}), ("[RISER] `hit.wav` measured peak 0.8 s", {}), ("[RISER] `hit.wav` CUT ON it", {}),
    ("[IMPACT] `hit.wav` CUT ON it, measured peak 0.8 s", {}), ("[RISER] `hit.wav` CUT ON it, measured peak 0.8 s, play 0-0.5", {"play": [0.0, 0.5]}),
    ("[RISER] `hit.wav` 0.5s fade-in 2 s fade-out", {"fade_in": 0.5, "fade_out": 2.0}), ("[RISER] `hit.wav` 1.25 s fade-out", {"fade_out": 1.25}),
    ("[ACCENT] `hit.wav` play 0-1 0.2 s fade-in MIX GAIN -9 dB", {"gain_db": -9.0, "play": [0.0, 1.0], "fade_in": 0.2})])
def test_what_a_row_says_of_its_sound(demo: Demo, line: str, row: dict[str, Any]) -> None:
    kind = line[1:line.index("]")]
    plain = {"kind": kind, "file": str(demo.sounds / "hit.wav"), "t": 3.0, "source_t": 3.0, "gain_db": -6.0, "placed": "row time"}
    assert rows(demo, f"0:03.0  {line}") == [plain | row]
    assert list(demo.mixed()["sfx"][0]) == list(plain | row)


@pytest.mark.parametrize(("voice", "drone", "gain"), [("-20.0", "-14.0", -37.0), ("-20.26", "-14.0", -37.3), ("-20.0", None, -30.0), (None, "-14.0", -30.0)])
def test_a_drone_is_seated_by_measuring(demo: Demo, voice: str | None, drone: str | None, gain: float) -> None:
    """31 dB under the voice, whatever the row or the option says; -30 when one of the two can't be measured."""
    demo.outside.loud |= {"spine.mp4": (voice, None), "hit.wav": (drone, None)}
    demo.log("0:03.0  [DRONE] `hit.wav` MIX GAIN -9 dB")
    assert demo.mixed("--sfx-db", "-1")["sfx"][0]["gain_db"] == gain


def test_the_voice_is_measured_once_for_all_drones(demo: Demo) -> None:
    lines = ["0:03.0  [DRONE] `hit.wav`", "0:04.0  [DRONE] `both.wav`", "0:05.0  [DRONE] `hit.wav`"]
    rows(demo, *lines)
    before_the_mix = demo.asked[2:demo.asked.index("length hit.wav")]
    assert before_the_mix == ["loudness spine.mp4", "loudness hit.wav", "loudness both.wav", "loudness hit.wav"]
    demo.outside.loud["spine.mp4"] = (None, None)            # it is asked again as long as it gave nothing
    rows(demo, *lines)
    assert demo.asked[2:8] == ["loudness spine.mp4", "loudness hit.wav", "loudness spine.mp4", "loudness both.wav", "loudness spine.mp4", "loudness hit.wav"]


@pytest.mark.parametrize(("line", "length", "trim"), [
    ("[IMPACT] `hit.wav`", "1.8", ""), ("[IMPACT] `hit.wav`", "1.81", "atrim=end=1.80,afade=t=out:st=1.30:d=0.5,"), ("[ACCENT] `hit.wav`", "9", "atrim=end=1.80,afade=t=out:st=1.30:d=0.5,"),
    ("[RISER] `hit.wav`", "9", ""), ("[BRAAM] `hit.wav`", "9", ""), ("[DRONE] `hit.wav`", "9", ""), ("[DOWNSHIFTER] `hit.wav`", "9", ""), ("[WHOOSH] `hit.wav`", "9", ""),
    ("[TEXTURE] `hit.wav`", "9", ""), ("[IMPACT] `hit.wav` 0.2 s fade-in", "9", "atrim=end=1.80,afade=t=out:st=1.30:d=0.5,afade=t=in:st=0:d=0.200,"),
    ("[RISER] `hit.wav` 0.2 s fade-in 3 s fade-out", "9", "afade=t=in:st=0:d=0.200,"),
    ("[IMPACT] `hit.wav` play 1-4", "9", "atrim=start=1.000:end=4.000,asetpts=PTS-STARTPTS,afade=t=out:st=2.950:d=0.050,"),
    ("[IMPACT] `hit.wav` play 1-4 0.5 s fade-out", "3", "atrim=start=1.000:end=3.000,asetpts=PTS-STARTPTS,afade=t=out:st=1.500:d=0.500,"),
    ("[IMPACT] `hit.wav` play 1-4 9 s fade-out", "3", "atrim=start=1.000:end=3.000,asetpts=PTS-STARTPTS,afade=t=out:st=0.000:d=2.000,"),
    ("[IMPACT] `hit.wav` play 1-4", "", "atrim=start=1.000:end=1.050,asetpts=PTS-STARTPTS,afade=t=out:st=0.000:d=0.050,")])
def test_which_part_of_a_file_is_heard(demo: Demo, line: str, length: str, trim: str) -> None:
    """Only the tail of a hit is cut at 1.8 s, never a build; the part a row names is cut out, no longer than the file."""
    demo.outside.lengths["hit.wav"] = f"{length}\n"
    demo.outside.loud["hit.wav"] = ("-45.0", None)            # so a drone is as loud as the others
    demo.log(f"0:03.0  {line}")
    demo.mixed()
    assert demo.chain(2) == f"[2:a]{trim}aformat=sample_rates=48000:channel_layouts=stereo,volume=0.5012,adelay=3000|3000[s2]"
