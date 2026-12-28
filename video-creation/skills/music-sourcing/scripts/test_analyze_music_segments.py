"""Pins how analyze-music.py turns a sound's envelope, one digit for every 2 s, into segments while its long functions are split
(Mike's order D3-2, roadmap D3): the runs of one level, the short runs that go into their neighbours, and the kind of each.

Run: python -m pytest -q -p no:cacheprovider video-creation/skills/music-sourcing/scripts/test_analyze_music_segments.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from fake_music_catalog import Music, analyze_music

Row = tuple[int, int, str, str]                              # from and to in seconds, the level, the kind


@pytest.fixture(autouse=True)
def nothing_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    Music(tmp_path, monkeypatch)


def segments(env: str) -> list[Row]:
    return [(*s["t"], s["level"], s["kind"]) for s in analyze_music.segment_runs([int(digit) for digit in env])]


def test_no_envelope() -> None:
    assert segments("") == []


def test_a_segment_key_for_key() -> None:
    assert json.dumps(analyze_music.segment_runs([0, 9])) == (
        '[{"t": [0, 2], "level": "low", "kind": "intro"}, {"t": [2, 4], "level": "high", "kind": "peak"}]')


@pytest.mark.parametrize(("env", "rows"), [
    ("0123", [(0, 8, "low", "breakdown")]), ("456", [(0, 6, "mid", "bed")]), ("789", [(0, 6, "high", "peak")]),
    ("3467", [(0, 2, "low", "intro"), (2, 6, "mid", "build"), (6, 8, "high", "peak")])])
def test_the_three_levels(env: str, rows: list[Row]) -> None:
    assert segments(env) == rows


# ---------------------------------------------------------------- short runs


@pytest.mark.parametrize(("env", "rows"), [
    ("9", [(0, 2, "high", "peak")]),
    ("09", [(0, 2, "low", "intro"), (2, 4, "high", "peak")]),
    ("059", [(0, 2, "low", "intro"), (2, 4, "mid", "build"), (4, 6, "high", "peak")]),
    ("05999", [(0, 2, "low", "intro"), (2, 4, "mid", "build"), (4, 10, "high", "peak")]),
    ("055999", [(0, 6, "mid", "build"), (6, 12, "high", "peak")]),
    ("55595555", [(0, 16, "mid", "bed")]),
    ("55599555", [(0, 6, "mid", "build"), (6, 10, "high", "peak"), (10, 16, "mid", "outro")]),
    ("555599555", [(0, 18, "mid", "bed")]),
    ("555999555", [(0, 6, "mid", "build"), (6, 12, "high", "peak"), (12, 18, "mid", "outro")]),
    ("555599955555", [(0, 8, "mid", "build"), (8, 14, "high", "peak"), (14, 24, "mid", "outro")])])
def test_how_short_is_too_short(env: str, rows: list[Row]) -> None:
    """A third of the sound: one window up to five windows of sound, two from six, and three from nine on, never more."""
    assert segments(env) == rows


@pytest.mark.parametrize(("env", "rows"), [
    ("055555555", [(0, 18, "mid", "bed")]),
    ("009999999", [(0, 18, "high", "peak")]),
    ("059999999", [(0, 18, "high", "peak")]),
    ("055999999", [(0, 6, "low", "intro"), (6, 18, "high", "peak")])])
def test_a_short_first_run(env: str, rows: list[Row]) -> None:
    """It has no run before it to go into, so it goes into the next one, with the short runs it took in itself; with those it
    can be long enough to stay."""
    assert segments(env) == rows


def test_a_short_last_run() -> None:
    assert segments("999999990") == [(0, 18, "high", "peak")]
    assert segments("999999000") == [(0, 12, "high", "peak"), (12, 18, "low", "outro")]


def test_runs_that_meet_again_are_one() -> None:
    """The hit in the middle goes into the first part, which then is the same level as what follows, twice over; also when the
    first run goes into the next, and later in the sound."""
    assert segments("5555955559555") == [(0, 26, "mid", "bed")]
    assert segments("05559555") == [(0, 16, "mid", "bed")]
    assert segments("555595555999") == [(0, 18, "mid", "build"), (18, 24, "high", "peak")]
    assert segments("0005559555") == [(0, 6, "low", "intro"), (6, 20, "mid", "bed")]


# ---------------------------------------------------------------- kinds


@pytest.mark.parametrize(("env", "kinds"), [
    ("999555", "peak outro"), ("999000", "peak outro"), ("555000", "bed outro"),
    ("555999", "build peak"), ("000555", "intro bed"), ("000999", "intro peak"),
    ("999000999", "peak build peak"), ("999000555", "peak build bed"), ("555000555", "bed build bed"),
    ("999555999", "peak build peak"), ("999555000", "peak bed outro"), ("000999555", "intro peak outro"),
    ("000555999000999555", "intro build peak build peak outro")])
def test_the_kind_of_each_segment(env: str, kinds: str) -> None:
    """An outro is a last segment lower than the one before it. A high one is a peak; a middle one builds when a high one
    follows; a low one is the intro when it is first, and builds up to whatever follows it later on."""
    assert " ".join(kind for *_, kind in segments(env)) == kinds
