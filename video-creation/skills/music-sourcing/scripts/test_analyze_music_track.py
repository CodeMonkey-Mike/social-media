"""Pins what analyze-music.py does with one track of the catalog while its long functions are split (Mike's order D3-2, roadmap
D3): which files of its folder it measures, what it writes into the entry and what it prints. The folder is made up and ffprobe,
ffmpeg and the clock are replaced (fake_music_catalog.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/skills/music-sourcing/scripts/test_analyze_music_track.py
"""
from __future__ import annotations

import copy
import subprocess
from pathlib import Path
from typing import Any

import pytest

from fake_music_catalog import Music, analyze_music, channels_command, hits, levels, samples_command, steps

FOLDER = "assets/music/Song"


@pytest.fixture
def music(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Music:
    return Music(tmp_path, monkeypatch)


def track(**more: Any) -> dict[str, Any]:
    """An entry whose files are in assets/music/Song."""
    return {"id": "song", "folder": FOLDER, "primary_file": "Song.wav", **more}


def sounds(music: Music, *names: str) -> None:
    """Files of the folder Song, each 2 s in the middle of the scale."""
    for name in names:
        music.sound(f"Song/{name}", steps("5"))


def section_names(entry: dict[str, Any]) -> list[str]:
    return [section["file"] for section in entry["sections"]]


def analysis(music: Music, name: str) -> dict[str, Any]:
    return analyze_music.analyze_file(music.library.parent / "Song" / name)


# ---------------------------------------------------------------- a whole track


def test_a_whole_track(music: Music) -> None:
    whole = music.sound("Song/Song_instrumental.wav", hits(steps("9999"), 24))
    verse = music.sound("Song/Song_background_vocals_verse_1.mp3", steps("259"))
    entry = track(primary_file=whole.name, title="Song")
    assert music.measure(entry) == [
        "  measuring Song_background_vocals_verse_1.mp3 ...",
        "  measuring Song_instrumental.wav ...",
        "    Song_instrumental.wav: 8s mean -7.5 dB aggr 100 open cold_hot end hard_stop env 9999",
        "    Song_background_vocals_verse_1.mp3: 6s mean -12.0 dB aggr 29 open ambient end hard_stop env 259",
        "  roles: ['epic_outro', 'hype_peak', 'intro_hype']"]
    assert music.outside.commands == [channels_command(verse), samples_command(verse), channels_command(whole), samples_command(whole)]
    assert entry == {
        "id": "song", "folder": FOLDER, "primary_file": whole.name, "title": "Song", "analysis": analysis(music, whole.name),
        "sections": [{"file": verse.name, "mix": "bg_vocals", "role": "verse", "len_sec": 6, "analysis": analysis(music, verse.name)}],
        "roles": ["epic_outro", "hype_peak", "intro_hype"], "analysis_complete": True, "analyzed_at": "2026-07-22T14:36:09Z"}
    assert list(entry)[4:] == ["analysis", "sections", "roles", "analysis_complete", "analyzed_at"]
    assert list(entry["sections"][0]) == ["file", "mix", "role", "len_sec", "analysis"]


def test_each_file_is_named_before_it_is_measured(music: Music, monkeypatch: pytest.MonkeyPatch) -> None:
    """On the screen, not only printed: a long track says what it is busy with."""
    sounds(music, "Song.wav", "Song_a.wav")
    shown: list[str] = []

    def run(cmd: list[str], **options: Any) -> subprocess.CompletedProcess[Any]:
        shown.append(music.screen.shown)
        return music.outside.run(cmd, **options)

    monkeypatch.setattr(subprocess, "run", run)
    music.measure(track())
    first = "  measuring Song.wav ...\n"
    both = first + "  measuring Song_a.wav ...\n"
    assert shown == [first, first, both, both]


def test_a_dry_run_changes_the_entry_too(music: Music) -> None:
    """Only `main` keeps a dry run out of the catalog: here it changes nothing."""
    sounds(music, "Song.wav", "Song_verse_1.wav")
    wet, dry = track(energy_measured={}), track(energy_measured={})
    assert music.measure(wet, dry=False) == music.measure(dry, dry=True)
    assert wet == dry != track(energy_measured={})


def test_measuring_a_track_again(music: Music) -> None:
    """What the script wrote is written anew where it stood; what Mike wrote stays."""
    sounds(music, "Song.wav", "Song_verse_1.wav")
    entry = track()
    music.measure(entry)
    old = {"roles": ["old"], "sections": [{"file": "gone.wav"}], "analyzed_at": "then", "roles_pinned": ["tension"], "analysis": {}}
    again = {**old, **track()}
    music.measure(again)
    assert again == {**entry, "roles_pinned": ["tension"]}
    assert list(again)[:5] == list(old)


# ---------------------------------------------------------------- where its files are


@pytest.mark.parametrize(("entry", "folder", "primary"), [
    ({"file": "Song/Song.wav"}, FOLDER, "Song.wav"),
    ({"file": "Song/Song.wav", "primary_file": "Song_b.wav"}, FOLDER, "Song_b.wav"),
    ({"file": "Pack/Song/Song.wav", "folder": ""}, "assets/music/Pack/Song", "Song.wav")])
def test_an_old_entry_gets_a_folder(music: Music, entry: dict[str, Any], folder: str, primary: str) -> None:
    sounds(music, "Song.wav", "Song_b.wav")
    music.sound("Pack/Song/Song.wav", steps("5"))
    lines = music.measure(entry)
    assert lines[0] == "  (normalized legacy entry -> folder + primary_file)"
    assert (entry["folder"], entry["primary_file"]) == (folder, primary)
    assert entry["analysis_complete"] is True


def test_an_entry_with_a_folder_is_no_old_entry(music: Music) -> None:
    sounds(music, "Song.wav")
    entry = track(file="Other/Other.wav")
    assert music.measure(entry)[0] == "  measuring Song.wav ..."
    assert (entry["folder"], entry["primary_file"]) == (FOLDER, "Song.wav")


@pytest.mark.parametrize("entry", [{}, {"file": None}, {"file": "Song.wav"}, {"folder": "", "primary_file": "Song.wav"}])
def test_an_entry_with_no_folder(music: Music, entry: dict[str, Any]) -> None:
    before = copy.deepcopy(entry)
    with pytest.raises(RuntimeError, match=r"^entry has no folder / primary_file / file keys$"):
        music.measure(entry)
    assert (entry, music.printed) == (before, "")


def test_a_folder_that_is_not_there(music: Music) -> None:
    entry = track(energy_measured={})
    assert music.measure(entry) == [f"  !! folder missing: {music.root / FOLDER}"]
    assert entry == track(energy_measured={})


def test_a_folder_without_sounds(music: Music) -> None:
    """Only the sounds of the folder itself count, never one in a folder in it."""
    folder = music.library.parent / "Song"
    sounds(music, "stems/drums.wav")
    (folder / "waves.wav").mkdir()
    (folder / "notes.txt").write_text("notes", encoding="utf-8")
    entry = track(energy_measured={})
    assert music.measure(entry) == [f"  !! no audio files in {folder}"]
    assert entry == track(energy_measured={})


def test_the_files_it_measures(music: Music) -> None:
    """The .wav and .mp3 files, however that is written, in the order of the alphabet."""
    sounds(music, "d.wav", "b.MP3", "c.WAV", "a.mp3", "e.flac", "Song.wav")
    entry = track()
    lines = music.measure(entry)
    assert [line for line in lines if "measuring" in line] == [f"  measuring {n} ..." for n in ("a.mp3", "b.MP3", "c.WAV", "d.wav", "Song.wav")]
    assert section_names(entry) == ["a.mp3", "b.MP3", "c.WAV", "d.wav"]
    assert [line.split(":")[0] for line in lines[5:]] == ["    Song.wav", "    a.mp3", "    b.MP3", "    c.WAV", "    d.wav", "  roles"]


# ---------------------------------------------------------------- a primary file that is not there


def test_a_primary_file_that_is_gone(music: Music) -> None:
    """The track stays incomplete, with the analysis it had, and that one still gives it its roles."""
    music.sound("Song/Song_bridge_1.wav", steps("5"))
    old = {"aggression": 90, "opening": "ambient", "ending": "fade"}
    entry = track(analysis=old)
    assert music.measure(entry) == [
        "  measuring Song_bridge_1.wav ...",
        "  !! primary_file Song.wav not found on disk; skipping track-level analysis",
        "    Song_bridge_1.wav: 2s mean -19.5 dB aggr 17 open ambient end resolve env 5",
        "  roles: ['hype_peak']"]
    assert entry == track(analysis=old, roles=["hype_peak"], sections=[
        {"file": "Song_bridge_1.wav", "mix": None, "role": "bridge", "len_sec": 2, "analysis": analysis(music, "Song_bridge_1.wav")}])


def test_no_primary_file_named(music: Music) -> None:
    sounds(music, "Song_instrumental.wav")
    entry = {"folder": FOLDER}
    assert music.measure(entry)[1] == "  !! primary_file None not found on disk; skipping track-level analysis"
    assert list(entry) == ["folder", "sections", "roles"]


def test_a_primary_file_of_null_fails_at_the_roles(music: Music) -> None:
    """By then the sections are written and energy_measured is gone."""
    sounds(music, "Song_instrumental.wav")
    entry = track(primary_file=None, energy_measured={})
    with pytest.raises(AttributeError, match="^'NoneType' object has no attribute 'lower'$"):
        music.measure(entry)
    assert list(entry) == ["id", "folder", "primary_file", "sections"]


def test_sections_of_null_fail_at_the_roles(music: Music) -> None:
    """In a track of one file: the analysis is written, and the track stays incomplete."""
    sounds(music, "Song.wav")
    entry = track(sections=None, energy_measured={})
    with pytest.raises(TypeError, match="^'NoneType' object is not iterable$"):
        music.measure(entry)
    assert list(entry) == ["id", "folder", "primary_file", "sections", "analysis"]


# ---------------------------------------------------------------- the sections


@pytest.mark.parametrize(("primary", "files", "sections"), [
    ("Song.wav", ["Song.wav", "Song.mp3"], []),
    ("Song.mp3", ["Song.wav", "Song.mp3"], []),
    ("Song.wav", ["Song.wav", "a.wav", "a.mp3", "b.mp3"], ["a.wav", "b.mp3"]),
    ("Song.wav", ["Song.wav", "a.WAV", "a.mp3", "a.b.mp3"], ["a.b.mp3", "a.WAV"]),
    ("Song.wav", ["Song.mp3", "a.mp3"], ["a.mp3"]),
    ("Songs", ["Song.wav", "Song.mp3", "Songs.wav"], ["Songs.wav"]),
    ("Song.wav", ["Song.wav", "Song.b.wav", "Song.b.mp3"], ["Song.b.wav"]),
    ("Song.b.wav", ["Song.b.wav", "Song.mp3"], ["Song.mp3"]),
    (None, ["Song.wav", "Song.mp3"], ["Song.wav"])])
def test_the_same_take_twice(music: Music, primary: str | None, files: list[str], sections: list[str]) -> None:
    """An mp3 beside a wav of the same name is no section, and neither is a file with the primary file's name and another
    extension. A name goes up to its last dot: Song.b is not Song. A primary file written without an extension loses its last
    letter for that: `Songs` keeps Song.wav out."""
    sounds(music, *files)
    entry: dict[str, Any] = {"folder": FOLDER} if primary is None else track(primary_file=primary)
    lines = music.measure(entry)
    assert [section["file"] for section in entry.get("sections", [])] == sections
    assert [line for line in lines if "measuring" in line] == [f"  measuring {name} ..." for name in sorted(files, key=str.lower)]
    assert [line.split(":")[0].strip() for line in lines if " mean " in line] == ([primary] if primary in files else []) + sections


@pytest.mark.parametrize(("name", "role"), [
    ("Song_intro_1.wav", "intro"), ("Song_VERSE_1.wav", "verse"), ("chorus_1.wav", "chorus"), ("Song_bridge_1.wav", "bridge"),
    ("Song_full_1.wav", "full"), ("Song_chorus.wav", None), ("prechorus_1.wav", None),
    ("Song_verse_intro_1.wav", "intro"), ("Song_chorus_verse_1.wav", "verse"), ("Song_bridge_chorus_1.wav", "chorus"),
    ("Song_full_bridge_1.wav", "bridge")])
def test_the_role_of_a_section_is_in_its_name(music: Music, name: str, role: str | None) -> None:
    """A name with two of them goes by intro, verse, chorus, bridge, full, in that order."""
    music.sound("Song/Song.wav", levels((-20.0, 9.0)))
    sounds(music, name)
    entry = track()
    music.measure(entry)
    assert [(s["file"], s["role"]) for s in entry["sections"]] == [(name, role)]


@pytest.mark.parametrize(("name", "mix"), [
    ("Song_Instrumental_b.wav", "instrumental"), ("Song_BACKGROUND_VOCALS_b.wav", "bg_vocals"),
    ("Song_background_vocals_instrumental_b.wav", "bg_vocals"), ("Song_vocals_b.wav", None)])
def test_the_mix_of_a_section_is_in_its_name(music: Music, name: str, mix: str | None) -> None:
    sounds(music, "Song.wav", name)
    entry = track()
    music.measure(entry)
    assert [(s["file"], s["mix"]) for s in entry["sections"]] == [(name, mix)]


@pytest.mark.parametrize(("primary", "section", "role"), [(8.0, 12.0, "full"), (8.0, 4.0, "full"), (8.0, 13.0, None), (8.0, 3.0, None), (0.4, 0.4, None)])
def test_a_section_as_long_as_the_track(music: Music, primary: float, section: float, role: str | None) -> None:
    """Within 4 s it is the full track; a track of no whole second has no such section."""
    music.sound("Song/Song.wav", levels((-20.0, primary)))
    music.sound("Song/Song_b.wav", levels((-20.0, section)))
    entry = track()
    music.measure(entry)
    assert entry["sections"][0]["role"] == role


def test_a_section_of_a_track_whose_primary_file_is_gone(music: Music) -> None:
    """There is no length to hold it against, so only its name can give it a role."""
    sounds(music, "Song_b.wav")
    entry = track()
    music.measure(entry)
    assert [(s["file"], s["role"]) for s in entry["sections"]] == [("Song_b.wav", None)]


def test_a_track_of_one_file_keeps_its_old_sections(music: Music) -> None:
    sounds(music, "Song.wav")
    old = [{"file": "gone.wav", "mix": "instrumental", "analysis": {"aggression": 10, "opening": "ambient", "ending": "fade"}}, "Song_a.wav"]
    entry = track(sections=copy.deepcopy(old))
    lines = music.measure(entry)
    assert (entry["sections"], entry["roles"]) == (old, ["explainer_bed"])
    assert lines[1:] == ["    Song.wav: 2s mean -19.5 dB aggr 17 open ambient end resolve env 5", "  roles: ['explainer_bed']"]


@pytest.mark.parametrize(("listed", "missing"), [
    (["Song_a.wav", "Song.wav"], None), ([], None), (None, None), ("Song_x.wav", None),
    (["Song_x.wav", "Song_a.wav", "Song_a.mp3", "Song_y.wav"], "['Song_x.wav', 'Song_a.mp3', 'Song_y.wav']"),
    ([{"file": "Song_x.wav"}, "Song_y.wav"], None)])
def test_sections_that_are_not_on_disk(music: Music, listed: object, missing: str | None) -> None:
    """Said only of an old list of names. An mp3 left out for its wav counts as not there."""
    sounds(music, "Song.wav", "Song_a.wav", "Song_a.mp3")
    entry = track(sections=listed)
    said = [] if missing is None else [f"  !! sections listed in catalog but not on disk top-level: {missing}"]
    assert music.measure(entry)[3:-3] == said
    assert section_names(entry) == ["Song_a.wav"]


def test_an_old_list_that_changes_half_way_fails(music: Music) -> None:
    """Names first and a section block after them: it stops where it looks for what is gone, with the new sections written."""
    sounds(music, "Song.wav", "Song_a.wav")
    entry = track(sections=["Song_a.wav", {"file": "Song_x.wav"}])
    with pytest.raises(TypeError, match="^unhashable type: 'dict'$"):
        music.measure(entry)
    assert section_names(entry) == ["Song_a.wav"]
    assert list(entry) == ["id", "folder", "primary_file", "sections", "analysis"]


def test_the_old_energy_block_goes(music: Music) -> None:
    sounds(music, "Song.wav")
    entry = track(energy_measured=None, sections=["Song_x.wav"])
    assert music.measure(entry)[1:3] == ["  !! sections listed in catalog but not on disk top-level: ['Song_x.wav']",
                                         "  (removing superseded hand-made energy_measured block)"]
    assert "energy_measured" not in entry
