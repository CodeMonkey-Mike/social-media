"""Pins what analyze-music.py says a track can be used for, from the analyses of its files, while its long functions are split
(Mike's order D3-2, roadmap D3).

Run: python -m pytest -q -p no:cacheprovider video-creation/skills/music-sourcing/scripts/test_analyze_music_roles.py
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from fake_music_catalog import Music, analyze_music


@pytest.fixture(autouse=True)
def nothing_real(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    Music(tmp_path, monkeypatch)


def measured(aggression: int = 50, opening: str = "steady", ending: str = "resolve", last: str | None = "high") -> dict[str, Any]:
    """An analysis, as far as the roles go by it; `last` is the level of its last segment, None = it has none."""
    levels = [] if last is None else ["mid", last]
    return {"aggression": aggression, "opening": opening, "ending": ending, "segments": [{"level": level} for level in levels]}


def of_primary(analysis: dict[str, Any] | None, name: str = "Song.wav") -> list[str]:
    return analyze_music.derive_roles({"primary_file": name, "analysis": analysis, "sections": []})


def of_section(analysis: dict[str, Any] | None, mix: str | None = None, name: str = "Song_verse.wav") -> list[str]:
    """The roles of a track with one section, whose primary file is instrumental and was never measured."""
    return analyze_music.derive_roles({"primary_file": "Song_instrumental.wav", "sections": [{"file": name, "mix": mix, "analysis": analysis}]})


@pytest.mark.parametrize(("aggression", "opening", "roles"), [
    (60, "steady", ["hype_peak", "intro_hype"]), (60, "cold_hot", ["hype_peak", "intro_hype"]), (100, "build", ["hype_peak", "intro_hype"]),
    (60, "ambient", ["hype_peak"]), (59, "cold_hot", [])])
def test_a_loud_and_punchy_file(aggression: int, opening: str, roles: list[str]) -> None:
    assert of_primary(measured(aggression, opening)) == roles
    assert of_section(measured(aggression, opening)) == roles


@pytest.mark.parametrize(("aggression", "name", "roles"), [
    (45, "Song_Instrumental_2_28.wav", ["explainer_bed"]), (0, "Song_instrumental.wav", ["explainer_bed"]), (46, "Song_instrumental.wav", []),
    (45, "Song.wav", []), (45, "Song_background_vocals_instrumental.wav", [])])
def test_a_calm_primary_file_goes_by_its_name(aggression: int, name: str, roles: list[str]) -> None:
    assert of_primary(measured(aggression), name) == roles


@pytest.mark.parametrize(("aggression", "mix", "name", "roles"), [
    (45, "instrumental", "Song_verse.wav", ["explainer_bed"]), (46, "instrumental", "Song_verse.wav", []),
    (45, None, "Song_instrumental.wav", []), (45, "bg_vocals", "Song_instrumental.wav", [])])
def test_a_calm_section_goes_by_its_mix(aggression: int, mix: str | None, name: str, roles: list[str]) -> None:
    assert of_section(measured(aggression), mix, name) == roles


@pytest.mark.parametrize(("ending", "last", "primary", "section"), [
    ("epic_hit", "high", True, True), ("hard_stop", "high", True, False), ("fade", "high", False, False), ("resolve", "high", False, False),
    ("epic_hit", "mid", False, False), ("hard_stop", "low", False, False), ("epic_hit", None, False, False)])
def test_a_big_ending(ending: str, last: str | None, primary: bool, section: bool) -> None:
    """A section that stops at its loudest was cut there; only the whole track can end that way."""
    roles = {True: ["epic_outro"], False: []}
    assert of_primary(measured(ending=ending, last=last)) == roles[primary]
    assert of_section(measured(ending=ending, last=last)) == roles[section]


def test_an_analysis_with_no_segments_in_it() -> None:
    assert of_primary({"aggression": 70, "opening": "steady", "ending": "epic_hit"}) == ["hype_peak", "intro_hype"]
    assert of_primary({"aggression": 70, "opening": "ambient", "ending": "epic_hit", "segments": None}) == ["hype_peak"]


def test_what_was_not_measured_has_no_roles() -> None:
    """A track with nothing in it, a primary file or a section without an analysis, and the sections of an old entry, which are
    only names."""
    assert analyze_music.derive_roles({}) == []
    assert of_primary(None) == [] == of_primary({})
    assert of_section(None, "instrumental") == []
    assert analyze_music.derive_roles({"sections": ["Song_instrumental.wav", {"file": "Song_verse.wav"}]}) == []


def test_a_section_with_no_file_fails() -> None:
    with pytest.raises(KeyError, match="^'file'$"):
        analyze_music.derive_roles({"sections": [{"mix": "instrumental"}]})


def test_the_roles_of_every_file_together() -> None:
    """In the order of the alphabet, each once. The script's set gives them from Z to A here (`Backwards`)."""
    track = {"primary_file": "Song_instrumental.wav", "analysis": measured(ending="hard_stop"), "sections": [
        "an old name", {"file": "a.wav", "mix": "instrumental", "analysis": measured(20)},
        {"file": "b.wav", "mix": "instrumental", "analysis": measured(90)}, {"file": "c.wav", "mix": None, "analysis": measured(90)}]}
    assert analyze_music.derive_roles(track) == ["epic_outro", "explainer_bed", "hype_peak", "intro_hype"]
