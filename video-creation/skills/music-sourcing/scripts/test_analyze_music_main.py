"""Pins what analyze-music.py does with its options while its long functions are split (Mike's order D3-2, roadmap D3): which
tracks it measures, what goes wrong without stopping it, how it ends, and the catalog it writes, byte for byte. The catalog and
the sounds are made up and ffprobe, ffmpeg and the clock are replaced (fake_music_catalog.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/skills/music-sourcing/scripts/test_analyze_music_main.py
"""
from __future__ import annotations

import _winapi
import hashlib
import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from importlib.machinery import SourceFileLoader
from pathlib import Path
from typing import Any

import pytest

from fake_music_catalog import Music, analyze_music, channels_command, levels, steps

USAGE = "usage: analyze-music.py <track-id> [--dry-run] | --all [--force] [--dry-run] | --file <path> [...]"
NOTE = analyze_music.ANALYSIS_NOTE
DRY = "(dry-run: library.json NOT written)"


@pytest.fixture
def music(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Music:
    return Music(tmp_path, monkeypatch)


def done(track: dict[str, Any]) -> dict[str, Any]:
    return {**track, "analysis_complete": True}


def tried(music: Music) -> list[str]:
    """The tracks the run began with, in order."""
    return [line.removeprefix("== ") for line in music.lines if line.startswith("== ")]


def four_songs(music: Music) -> None:
    """a, b, c and d, of which b was measured before."""
    music.catalog(music.song("a"), done(music.song("b")), music.song("c"), music.song("d"))


def test_run_by_its_path(music: Music) -> None:
    """It finds the catalog from where it stands, and the text of a wrong use is how it ends."""
    music.catalog(done({"id": "a"}))
    assert music.by_path("--all") == 0
    assert music.printed == f"wrote {music.library}\n"
    assert music.written() == {"$analysis_note": NOTE, "tracks": [done({"id": "a"})]}
    assert (music.by_path(), music.printed) == (USAGE, "")


# ---------------------------------------------------------------- --file


def test_the_analysis_of_any_file(music: Music, tmp_path: Path) -> None:
    """Printed as JSON by the file's name, and nothing is written: there isn't even a catalog here."""
    path = music.sound("beds/h\u00e9.wav", levels((-20.0, 0.4)))
    assert music.main("--file", str(path)) == 0
    assert music.printed == """{
 "h\\u00e9.wav": {
  "duration_sec": 0,
  "mean_db": -20.0,
  "max_db": -20.0,
  "aggression": 16,
  "env": "",
  "env_win_sec": 2,
  "segments": [],
  "opening": "steady",
  "ending": "resolve"
 }
}
"""
    assert not music.library.exists()


def test_the_analyses_of_several_files(music: Music) -> None:
    """In the order they were given, wherever --file and the other options stand; two of one name are one."""
    a, b, other_a = (music.sound(f"{rel}.wav", steps(env)) for rel, env in (("one/a", "5"), ("one/b", "55"), ("two/a", "555")))
    assert music.main(str(b), "--file", str(a), "--limit", "1", "--dry-run", "--all") == 0
    assert list(json.loads(music.printed)) == ["b.wav", "a.wav"]
    assert music.main("--file", str(a), str(b), str(other_a)) == 0
    assert [(name, found["duration_sec"]) for name, found in json.loads(music.printed).items()] == [("a.wav", 6), ("b.wav", 4)]


@pytest.mark.parametrize("argv", [("--file",), ("--file", "--all"), ("--limit", "2", "--file")])
def test_no_file_given(music: Music, argv: tuple[str, ...]) -> None:
    assert music.main(*argv) == "usage: analyze-music.py --file <path> [...]"
    assert (music.printed, music.outside.commands) == ("", [])


def test_a_file_that_is_not_there(music: Music) -> None:
    """Nothing is printed for the files before it either."""
    path = music.sound("beds/a.wav", steps("5"))
    assert music.main("--file", str(path), str(path.parent)) == f"not a file: {path.parent}"
    assert (music.printed, len(music.outside.commands)) == ("", 2)


# ---------------------------------------------------------------- which tracks


@pytest.mark.parametrize("argv", [(), ("--dry-run",), ("--force",), ("--limit", "2")])
def test_no_track_given(music: Music, argv: tuple[str, ...]) -> None:
    assert music.main(*argv) == USAGE
    assert music.printed == ""


def test_a_track_that_is_not_in_the_catalog(music: Music) -> None:
    four_songs(music)
    before = music.library.read_bytes()
    assert music.main("x", "y") == f"no track with id ['x', 'y'] in {music.library}"
    assert (music.printed, music.library.read_bytes()) == ("", before)


def test_an_empty_catalog(music: Music) -> None:
    music.catalog()
    assert music.main("--all") == f"no track with id [] in {music.library}"


def test_tracks_by_their_id(music: Music) -> None:
    """In the catalog's order, also one that was measured before; an id that isn't there goes unsaid beside one that is."""
    four_songs(music)
    assert music.main("c", "x", "b") == 0
    assert music.lines == [
        "== b", "  measuring b.wav ...", "    b.wav: 2s mean -19.5 dB aggr 17 open ambient end resolve env 5", "  roles: []",
        "== c", "  measuring c.wav ...", "    c.wav: 2s mean -19.5 dB aggr 17 open ambient end resolve env 5", "  roles: []",
        f"wrote {music.library}"]
    assert ["analysis" in track for track in music.tracks().values()] == [False, True, True, False]


@pytest.mark.parametrize(("argv", "ids"), [
    (("--all",), "acd"), (("--all", "b"), "acd"), (("--all", "--force"), "abcd"), (("--force", "a"), "a"),
    (("--all", "--limit", "2"), "ac"), (("--limit", "2", "--all"), "ac"), (("--all", "--force", "--limit", "2"), "ab"), (("--all", "--limit", "9"), "acd"),
    (("--limit", "1", "c", "d"), "c"), (("--all", "--limit", "0"), ""), (("--all", "--limit", "-1"), "")])
def test_the_tracks_it_measures(music: Music, argv: tuple[str, ...], ids: str) -> None:
    """--all leaves out what was measured before, and that doesn't count for --limit; --force measures it too. The catalog is
    written at the end, also after nothing was measured."""
    four_songs(music)
    assert music.main(*argv) == 0
    assert "".join(tried(music)) == ids
    assert "".join(name for name, track in music.tracks().items() if "analysis" in track) == ids
    assert music.lines[-1] == f"wrote {music.library}"


@pytest.mark.parametrize(("argv", "error", "words"), [
    (("--all", "--limit"), IndexError, "list index out of range"),
    (("--all", "--limit", "two"), ValueError, "invalid literal for int.. with base 10: 'two'"),
    (("--limit", "--file"), ValueError, "invalid literal for int.. with base 10: '--file'")])
def test_a_limit_that_is_no_number(music: Music, argv: tuple[str, ...], error: type[Exception], words: str) -> None:
    """It fails before anything else is looked at."""
    with pytest.raises(error, match=f"^{words}$"):
        music.main(*argv)
    assert music.printed == ""


# ---------------------------------------------------------------- a track that fails


def test_a_track_that_fails_does_not_stop_the_others(music: Music) -> None:
    """It counts for --limit, and the run still ends with 0."""
    music.catalog({"id": "none"}, music.song("a"), music.song("b"), music.song("c"))
    broken = music.broken("a/a.wav")
    assert music.main("--all", "--limit", "3") == 0
    assert music.lines == [
        "== none", "  !! FAILED none: entry has no folder / primary_file / file keys",
        "== a", "  measuring a.wav ...", f"  !! FAILED a: {subprocess.CalledProcessError(1, channels_command(broken))}",
        "== b", "  measuring b.wav ...", "    b.wav: 2s mean -19.5 dB aggr 17 open ambient end resolve env 5", "  roles: []",
        f"wrote {music.library}", "FAILED tracks (2): none, a -- fix and re-run, they stay unanalyzed"]
    assert [track.get("analysis_complete") for track in music.tracks().values()] == [None, None, True, None]


def test_what_was_done_before_a_track_failed_is_written(music: Music) -> None:
    music.broken("Pack/a.wav")
    music.catalog({"id": "a", "file": "Pack/a.wav", "energy_measured": 1})
    assert music.main("a") == 0
    entry = music.tracks()["a"]
    assert entry == {"id": "a", "file": "Pack/a.wav", "energy_measured": 1, "folder": "assets/music/Pack", "primary_file": "a.wav"}
    assert list(entry) == ["id", "file", "energy_measured", "folder", "primary_file"]


def test_a_track_with_no_id_stops_the_run(music: Music) -> None:
    """Its name is asked for before the failures are caught, so nothing is written, not even the track before it."""
    music.catalog(music.song("a"), {"title": "no id"})
    before = music.library.read_bytes()
    with pytest.raises(KeyError, match="^'id'$"):
        music.main("--all")
    assert (tried(music), music.library.read_bytes()) == (["a"], before)


def test_a_folder_that_is_gone_is_no_failure(music: Music) -> None:
    music.catalog({"id": "a", "folder": "assets/music/gone", "primary_file": "a.wav"})
    assert music.main("--all") == 0
    assert music.lines == ["== a", f"  !! folder missing: {music.root / 'assets/music/gone'}", f"wrote {music.library}"]


def test_a_dry_run(music: Music) -> None:
    """It measures and prints the same, writes nothing, and doesn't sum up what failed."""
    music.catalog({"id": "none"}, music.song("b"))
    before = music.library.read_bytes()
    assert music.main("--all", "--dry-run") == 0
    assert music.lines == [
        "== none", "  !! FAILED none: entry has no folder / primary_file / file keys",
        "== b", "  measuring b.wav ...", "    b.wav: 2s mean -19.5 dB aggr 17 open ambient end resolve env 5", "  roles: []", DRY]
    assert music.library.read_bytes() == before


# ---------------------------------------------------------------- the catalog it writes


def test_the_catalog_byte_for_byte(music: Music) -> None:
    """UTF-8 as it is, one space for each level, LF, and no line end after the last bracket."""
    music.catalog(done({"id": "a", "title": "H\u00e9 \U0001f525"}), **{"$doc": "a catalog", "$schema_note": "how"})
    assert music.main("--all") == 0
    assert music.printed == f"wrote {music.library}\n"
    assert music.library.read_bytes().decode("utf-8") == """{
 "$doc": "a catalog",
 "$schema_note": "how",
 "$analysis_note": "THE NOTE",
 "tracks": [
  {
   "id": "a",
   "title": "H\u00e9 \U0001f525",
   "analysis_complete": true
  }
 ]
}""".replace("THE NOTE", NOTE)


def test_the_note_letter_for_letter() -> None:
    """The note that explains the analyses to whoever opens the catalog, as it was before the split."""
    assert (NOTE[:44], len(NOTE)) == ("analysis blocks are MACHINE-WRITTEN by skill", 1202)
    assert hashlib.sha256(NOTE.encode("utf-8")).hexdigest() == "2a75d0d159413a0866d8ca0691902bf792457685fcbf76514f95724472d081e9"


@pytest.mark.parametrize(("before", "after"), [
    ({"$doc": "d", "$schema_note": "s", "x": 1}, ["$doc", "$schema_note", "$analysis_note", "x", "tracks"]),
    ({"$doc": "d", "x": 1}, ["$analysis_note", "$doc", "x", "tracks"]),
    ({"$doc": "d", "$analysis_note": "old", "x": 1, "$schema_note": "s"}, ["$doc", "$analysis_note", "x", "$schema_note", "tracks"]),
    ({"$schema_note": "s", "x": 1, "$analysis_note": "old"}, ["$schema_note", "x", "$analysis_note", "tracks"]),
    ({"x": 1, "$analysis_note": ""}, ["x", "$analysis_note", "tracks"])])
def test_where_the_note_goes(music: Music, before: dict[str, Any], after: list[str]) -> None:
    """After $schema_note, or first when there is none; a note that is there already is written anew where it stands."""
    music.catalog(done({"id": "a"}), **before)
    assert music.main("--all") == 0
    written = music.written()
    assert list(written) == after
    assert written == {**before, "$analysis_note": NOTE, "tracks": [done({"id": "a"})]}


@pytest.mark.parametrize(("before", "after"), [
    ({"$schema_note": "s", "x": 1, "$analysis_note": None}, [("$schema_note", "s"), ("$analysis_note", None), ("x", 1)]),
    ({"$analysis_note": None, "$schema_note": "s"}, [("$analysis_note", NOTE), ("$schema_note", "s")]),
    ({"$analysis_note": None, "x": 1}, [("$analysis_note", None), ("x", 1)])])
def test_a_note_of_null(music: Music, before: dict[str, Any], after: list[tuple[str, Any]]) -> None:
    """It is only written anew when $schema_note comes after it."""
    music.catalog(done({"id": "a"}), **before)
    assert music.main("--all") == 0
    assert list(music.written().items())[:-1] == after


# ---------------------------------------------------------------- the files a test may change


@pytest.fixture
def elsewhere(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A catalog and a module outside the test's folder. A test names it before `music`: after that they can't be laid there."""
    path = tmp_path_factory.mktemp("elsewhere") / "library.json"
    path.write_text(json.dumps({"tracks": [done({"id": "a"})]}), encoding="utf-8")
    path.with_name("late.py").write_text("LATE = 1\n", encoding="utf-8")
    return path


def seen(path: Path) -> dict[str, tuple[bytes, int]]:
    """What is in its folder."""
    return {file.name: (file.read_bytes(), file.stat().st_mtime_ns) for file in path.parent.iterdir()}


def instead_of_ffprobe(monkeypatch: pytest.MonkeyPatch, change: Callable[[], object]) -> None:
    """What the script does when it asks how many channels a sound has."""
    def run(cmd: list[str], **options: object) -> object:
        return change()
    monkeypatch.setattr(subprocess, "run", run)


# Each changes the first file, or could; the second is one of the test's own.
WAYS: dict[str, Callable[[Path, Path], object]] = {
    "write_bytes": lambda there, own: there.write_bytes(b"new"),
    "open, to write": lambda there, own: open(there, "wb").close(),
    "open, to add": lambda there, own: os.close(os.open(there, os.O_WRONLY | os.O_APPEND)),
    "open, to change": lambda there, own: open(there, "r+b").close(),
    "open, to make": lambda there, own: os.close(os.open(there.with_name("new.json"), os.O_CREAT)),
    "open, to empty": lambda there, own: os.close(os.open(there, os.O_TRUNC)),
    "open, and gone when closed": lambda there, own: os.close(os.open(there, getattr(os, "O_TEMPORARY", os.O_RDWR))),
    "a path that begins in the test's folder": lambda there, own: Path(own.parent, os.path.relpath(there, own.parent)).write_bytes(b"new"),
    "a link in the test's folder": lambda there, own: (
        _winapi.CreateJunction(str(there.parent), str(own.with_name("link"))), Path(own.with_name("link"), there.name).write_bytes(b"new")),
    "a path in bytes": lambda there, own: open(os.fsencode(there), "wb").close(),
    "replace": lambda there, own: own.replace(there),
    "rename": lambda there, own: there.rename(own.with_name("taken.json")),
    "unlink": lambda there, own: there.unlink(),
    "truncate": lambda there, own: os.truncate(there, 0),
    "copy": lambda there, own: shutil.copy(own, there),
    "copy2": lambda there, own: shutil.copy2(own, there),
    "a second name": lambda there, own: os.link(there, own.with_name("second.json")),
    "chmod": lambda there, own: there.chmod(0o444),
    "utime": lambda there, own: os.utime(there, (1, 1))}


@pytest.mark.parametrize("way", WAYS)
def test_a_run_changes_no_file_outside_the_folder_of_its_test(elsewhere: Path, music: Music, monkeypatch: pytest.MonkeyPatch, way: str) -> None:
    """It ends there and then, though the script catches what goes wrong in a track."""
    before = seen(elsewhere)
    music.catalog(music.song("a"))
    instead_of_ffprobe(monkeypatch, lambda: WAYS[way](elsewhere, music.library))
    with pytest.raises(pytest.fail.Exception, match="^it could change a file outside the test's folder: "):
        music.main("--all")
    assert (music.lines, seen(elsewhere)) == (["== a", "  measuring a.wav ..."], before)


def test_a_catalog_outside_the_folder_of_the_test(elsewhere: Path, music: Music, monkeypatch: pytest.MonkeyPatch) -> None:
    """The script's own write to it."""
    before = seen(elsewhere)
    monkeypatch.setattr(analyze_music, "LIBRARY", elsewhere)
    with pytest.raises(pytest.fail.Exception, match="^it could change a file outside the test's folder: open"):
        music.main("--all")
    assert seen(elsewhere) == before


def test_a_function_called_on_its_own_changes_no_file_outside_either(elsewhere: Path, music: Music, monkeypatch: pytest.MonkeyPatch) -> None:
    before = seen(elsewhere)
    instead_of_ffprobe(monkeypatch, lambda: elsewhere.write_bytes(b"new"))
    with pytest.raises(pytest.fail.Exception, match="^it could change a file outside the test's folder: open"):
        analyze_music.analyze_file(music.library.parent / "a.wav")
    assert seen(elsewhere) == before


def test_what_is_only_read_may_be_anywhere(elsewhere: Path, music: Music) -> None:
    """Also a module that is imported in the middle of a run: Python doesn't lay its cache beside it then."""
    before = seen(elsewhere)
    shutil.copy2(elsewhere, music.library)
    assert SourceFileLoader("late", str(elsewhere.with_name("late.py"))).get_code("late")
    assert (music.library.read_bytes(), seen(elsewhere)) == (elsewhere.read_bytes(), before)


@pytest.mark.parametrize("event", ["_winapi.CreateProcess", "os.exec", "os.spawn", "os.startfile", "os.system", "subprocess.Popen"])
@pytest.mark.usefixtures("music")
def test_no_program_starts(event: str) -> None:
    """One could change any file. Python tells of it by this name, just before."""
    with pytest.raises(pytest.fail.Exception, match=f"^it could change a file outside the test's folder: {event}"):
        sys.audit(event, "ffprobe", ["ffprobe"])
