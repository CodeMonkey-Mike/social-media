"""Pins what analyze-music.py measures in one sound while its long functions are split (Mike's order D3-2, roadmap D3): the two
programs it asks, the loudness, the envelope, the drum hits, how the sound opens and how it ends. The sounds are made here with
numpy, and ffprobe and ffmpeg are replaced (fake_music_catalog.py). Every number is one the script rounds itself, so each is
compared exactly.

Run: python -m pytest -q -p no:cacheprovider video-creation/skills/music-sourcing/scripts/test_analyze_music_sound.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pytest

from fake_music_catalog import HERE, REAL_LIBRARY, REAL_ROOT, SR, Music, analyze_music, channels_command, hits, levels, samples_command, steps


@pytest.fixture
def music(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Music:
    return Music(tmp_path, monkeypatch)


def analysis(music: Music, samples: Any) -> dict[str, Any]:
    return analyze_music.analyze_file(music.sound("Song/song.wav", samples))


def test_the_catalog_it_works_on() -> None:
    assert (REAL_ROOT.name, REAL_ROOT) == ("video-creation", HERE.parents[2])
    assert REAL_LIBRARY == HERE.parents[2] / "assets" / "music" / "library.json"


# ---------------------------------------------------------------- the two programs


def test_the_programs_it_asks(music: Music) -> None:
    """ffprobe for the channel count as text, then ffmpeg for the samples as bytes; a program that fails stops the file."""
    path = music.sound("Song/song.wav", levels((-6.0, 1.0)))
    samples = analyze_music.decode_audio(path)
    assert music.outside.commands == [channels_command(path), samples_command(path)]
    assert music.outside.options == [{"capture_output": True, "check": True, "text": True}, {"capture_output": True, "check": True}]
    assert (samples.shape, samples.dtype.name) == ((SR, 1), "float32")


@pytest.mark.parametrize(("printed", "channels"), [("2\n", 2), ("1\n", 1), ("3", 3), ("", 1), ("\n", 1), ("0\n", 1)])
def test_the_channel_count(music: Music, printed: str, channels: int) -> None:
    """A sound ffprobe says nothing about has one channel."""
    path = music.sound("Song/song.wav", np.arange(6, dtype=np.float32), channels=printed)
    assert analyze_music.decode_audio(path).tolist() == np.arange(6).reshape(-1, channels).tolist()


def test_samples_that_fill_no_whole_frame_go(music: Music) -> None:
    path = music.sound("Song/song.wav", np.arange(8, dtype=np.float32), channels="3\n")
    assert analyze_music.decode_audio(path).tolist() == [[0.0, 1.0, 2.0], [3.0, 4.0, 5.0]]


# ---------------------------------------------------------------- the whole block


def test_a_whole_analysis(music: Music) -> None:
    measured = analysis(music, hits(steps("1114999972"), 15))
    assert measured == {
        "duration_sec": 20, "mean_db": -11.2, "max_db": -7.5, "aggression": 46, "env": "1114999972", "env_win_sec": 2,
        "segments": [{"t": [0, 8], "level": "low", "kind": "intro"}, {"t": [8, 20], "level": "high", "kind": "peak"}],
        "opening": "build", "ending": "epic_hit"}
    assert list(measured) == ["duration_sec", "mean_db", "max_db", "aggression", "env", "env_win_sec", "segments", "opening", "ending"]


@pytest.mark.parametrize(("seconds", "duration"), [(0.4, 0), (2.4, 2), (2.6, 3)])
def test_the_length_is_in_whole_seconds(music: Music, seconds: float, duration: int) -> None:
    assert analysis(music, levels((-20.0, seconds)))["duration_sec"] == duration


# ---------------------------------------------------------------- the loudness


def test_the_loudness_of_two_channels(music: Music) -> None:
    """The mean power over both channels, never a mix of the two: one silent channel costs 3 dB, two that would cancel out cost
    nothing. The peak is the loudest sample of either."""
    left = levels((-10.0, 2.0))
    loudness = {name: (a["mean_db"], a["max_db"], a["env"]) for name, a in {
        "alone": analysis(music, left), "one silent": analysis(music, np.stack([left, left * 0], axis=1)),
        "opposite": analysis(music, np.stack([left, -left], axis=1))}.items()}
    assert loudness == {"alone": (-10.0, -10.0, "8"), "one silent": (-13.0, -10.0, "7"), "opposite": (-10.0, -10.0, "8")}


@pytest.mark.parametrize(("db", "tenths"), [(-12.34, -12.3), (-12.36, -12.4)])
def test_the_loudness_is_in_tenths(music: Music, db: float, tenths: float) -> None:
    measured = analysis(music, levels((db, 2.0)))
    assert (measured["mean_db"], measured["max_db"]) == (tenths, tenths)


def test_silence(music: Music) -> None:
    silence = analysis(music, np.zeros(4 * SR, dtype=np.float32))
    assert (silence["mean_db"], silence["max_db"], silence["aggression"], silence["env"]) == (-120.0, -240.0, 0, "00")


def test_the_digits_of_the_envelope(music: Music) -> None:
    """Each stands for 3 dB, from -36 dB up; nothing is under 0 or over 9."""
    assert analysis(music, steps("0123456789"))["env"] == "0123456789"
    edges = levels((-60.0, 2.0), (-33.1, 2.0), (-32.9, 2.0), (-9.1, 2.0), (-8.9, 2.0), (0.0, 2.0))
    assert analysis(music, edges)["env"] == "001899"


@pytest.mark.parametrize(("extra", "env"), [(SR // 2 - 1, "9"), (SR // 2, "99")])
def test_the_end_of_a_sound_counts_from_half_a_second(music: Music, extra: int, env: str) -> None:
    assert analysis(music, levels((-7.5, 2 + extra / SR)))["env"] == env


# ---------------------------------------------------------------- the drum hits


@pytest.mark.parametrize(("db", "seconds", "count", "aggression"), [
    (-7.5, 9.0, 0, 35), (-8.5, 9.0, 0, 34), (-19.0, 9.0, 0, 18), (-29.0, 9.0, 0, 2), (-31.0, 9.0, 0, 0),
    (-7.5, 9.0, 9, 57), (-31.0, 9.0, 9, 22), (-7.5, 9.0, 26, 98), (-7.5, 9.0, 27, 100), (-7.5, 9.0, 36, 100)])
def test_how_aggressive_a_sound_is(music: Music, db: float, seconds: float, count: int, aggression: int) -> None:
    """35 points for the loudness, from -30 to -8 dB, and 65 for the hits, from none to three a second."""
    assert analysis(music, hits(levels((db, seconds)), count))["aggression"] == aggression


def test_the_hits_of_two_channels(music: Music) -> None:
    """One hit in both is one hit, and one that only the left channel has counts as much."""
    calm = levels((-7.5, 9.0))
    struck = hits(calm, 9)
    both, left = (analysis(music, np.stack([struck, other], axis=1)) for other in (struck, calm))
    assert (both["aggression"], left["aggression"], left["duration_sec"]) == (57, 57, 9)


@pytest.mark.parametrize(("times", "aggression"), [(1.4, 19), (1.5, 43)])
def test_a_hit_is_a_jump_of_a_quarter(music: Music, times: float, aggression: int) -> None:
    """A buzz that grows to 1.5 times its strength, eight times over, is eight hits; one that grows to 1.4 times is none."""
    buzz = np.ones(512 * 20, dtype=np.float32)
    buzz[::2] *= -1
    growing = np.concatenate([buzz * 0.1, buzz * 0.1 * times] * 8).astype(np.float32)
    assert analysis(music, growing)["aggression"] == aggression


@pytest.mark.parametrize(("frames", "aggression"), [(4, 57), (5, 78)])
def test_two_hits_close_together_count_once(music: Music, frames: int, aggression: int) -> None:
    """Sixteen hits, each so many frames of 512 samples after the last: five apart they all count, four apart every other one."""
    sound = levels((-7.5, 8.0))
    for k in range(16):
        start = 4096 + 512 * frames * k
        sound[start:start + 200:2] *= -1
    assert analysis(music, sound)["aggression"] == aggression


@pytest.mark.parametrize(("strength", "aggression"), [(0.06, 35), (0.08, 68)])
def test_a_faint_hit_is_none(music: Music, strength: float, aggression: int) -> None:
    """Sixteen hits, 18 dB or more under the sound they are in, or louder than that."""
    loud = levels((-7.5, 8.0))
    assert analysis(music, loud + strength * hits(loud, 16))["aggression"] == aggression


@pytest.mark.parametrize(("frames", "aggression"), [(5, 0), (6, 65)])
def test_a_sound_too_short_for_hits(music: Music, frames: int, aggression: int) -> None:
    """Under four frames of 1024 samples, each 512 on from the last, no hit is looked for."""
    sound = np.full(512 * frames + 1, 0.001, dtype=np.float32)
    sound[1600:1800:2] *= -1
    assert analysis(music, sound)["aggression"] == aggression


# ---------------------------------------------------------------- how it opens


@pytest.mark.parametrize(("sound", "aggression", "opening"), [
    (hits(levels((-7.5, 13.0)), 15), 60, "cold_hot"), (hits(levels((-7.5, 9.0)), 10), 59, "steady"),
    (hits(steps("7999"), 16), 78, "cold_hot"), (hits(steps("6999"), 16), 77, "steady"),
    (hits(levels((-7.5, 8.0)), 4), 46, "steady"), (hits(levels((-7.5, 13.0)), 6), 45, "ambient"),
    (levels((-7.5, 0.99)), 35, "steady"), (levels((-7.5, 1.0)), 35, "ambient")])
def test_a_sound_that_is_there_at_once(music: Music, sound: Any, aggression: int, opening: str) -> None:
    """At full level and aggressive (60) from the first two seconds, or calm (45), or neither; under a second it is steady."""
    measured = analysis(music, sound)
    assert (measured["aggression"], measured["opening"]) == (aggression, opening)


@pytest.mark.parametrize(("sound", "opening"), [
    (levels((-20.0, 8.0), (-13.83, 8.0)), "build"), (levels((-20.0, 8.0), (-14.08, 8.0)), "ambient"),
    (steps("11119999"), "build"), (steps("19999999"), "ambient"), (levels((-20.0, 7.0), (-7.5, 3.0)), "ambient")])
def test_a_sound_that_builds(music: Music, sound: Any, opening: str) -> None:
    """Its first 8 s are 4 dB or more under the whole: 4.1 dB in the first sound, 3.9 dB in the second. The last one is loud from
    the eighth second on, so its first 7 s would be low enough."""
    assert analysis(music, sound)["opening"] == opening


# ---------------------------------------------------------------- how it ends


@pytest.mark.parametrize(("env", "ending"), [
    ("99", "resolve"), ("999", "hard_stop"), ("557", "hard_stop"), ("556", "resolve"),
    ("59555", "resolve"), ("55955", "epic_hit"), ("55595", "epic_hit"),
    ("591111", "epic_hit"), ("591112", "fade"), ("5911111", "resolve"), ("5965211", "fade"),
    ("666543", "fade"), ("666544", "resolve"), ("665653", "fade"), ("664653", "resolve"), ("633333", "resolve")])
def test_how_a_sound_ends(music: Music, env: str, ending: str) -> None:
    """On its loudest (7 and up), on a hit that rings out for two windows, or for four down to almost nothing (1), or by going
    down over its last five windows, three digits at least and never two up."""
    measured = analysis(music, steps(env))
    assert (measured["env"], measured["ending"]) == (env, ending)
