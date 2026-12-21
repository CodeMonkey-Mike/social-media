"""The effects catalog's music rule: a theme may name beds of the music catalog, and every id it names must exist there."""
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import effects_catalog as C  # noqa: E402


def theme(*ids: Any) -> dict[str, Any]:
    return {"music": {"rule": "calm beds", "tracks": [{"id": i} for i in ids]}}


def test_a_theme_without_music_names_nothing():
    assert C.music_named({}) == []
    assert C.music_named({"music": None}) == []
    assert C.music_named({"music": {"rule": "no tracks listed"}}) == []


def test_named_ids_come_back_in_the_themes_order():
    assert C.music_named(theme("slide", "tiki-time")) == ["slide", "tiki-time"]


def test_a_row_that_is_not_an_object_is_left_out():
    assert C.music_named({"music": {"tracks": ["slide", {"id": "tiki-time"}]}}) == ["tiki-time"]


def test_an_id_the_music_catalog_does_not_hold_fails_and_names_its_theme():
    fails = C.music_fails({"board": theme("slide", "no-such-track")}, {"slide"})
    assert len(fails) == 1
    assert "theme board" in fails[0] and "'no-such-track'" in fails[0]


def test_known_ids_do_not_fail():
    assert C.music_fails({"board": theme("slide"), "quiet": {}}, {"slide"}) == []


def test_with_no_music_catalog_every_named_id_fails(tmp_path: Path, monkeypatch: Any):
    monkeypatch.setattr(C, "MUSIC_INDEX", tmp_path / "missing.json")
    assert C.music_known() == set()
    assert len(C.music_fails({"board": theme("slide")}, C.music_known())) == 1


def test_music_known_reads_the_ids_of_the_catalog(tmp_path: Path, monkeypatch: Any):
    index = tmp_path / "library.json"
    index.write_text(json.dumps({"tracks": [{"id": "slide"}, {"title": "a row with no id"}, "not a row"]}), encoding="utf-8")
    monkeypatch.setattr(C, "MUSIC_INDEX", index)
    assert C.music_known() == {"slide"}


def with_options(*options: dict[str, Any]) -> dict[str, Any]:
    return {"music": {"tracks": [{"id": "tiki-time"}], "options": list(options)}}


CATALOG: dict[str, dict[str, Any]] = {
    "tiki-time": {"id": "tiki-time", "primary_file": "tiki.mp3"},
    "kitsune": {"id": "kitsune", "primary_file": "kitsune_bg_vocals.mp3", "sections": [{"file": "kitsune_instrumental.wav"}]},
    "slow-rise": {"id": "slow-rise", "primary_file": "slow.mp3", "sections": '[{"file": "slow_instrumental.wav"}]'},   # the list kept as JSON text
}


def test_option_ids_are_named_after_the_beds_and_checked_the_same_way():
    theme = with_options({"id": "kitsune", "like": "tiki-time"}, {"id": "no-such-track", "like": "tiki-time"})
    assert C.music_named(theme) == ["tiki-time", "kitsune", "no-such-track"]
    assert len(C.music_fails({"board": theme}, set(CATALOG))) == 1


def test_an_option_must_be_like_one_of_the_themes_own_beds():
    fails = C.option_fails({"board": with_options({"id": "kitsune", "like": "divine-land"})}, CATALOG)
    assert len(fails) == 1 and "'divine-land'" in fails[0] and "theme board" in fails[0]
    assert C.option_fails({"board": with_options({"id": "kitsune", "like": "tiki-time"}, {"id": "slow-rise"})}, CATALOG) == []


def test_a_file_a_row_names_must_be_a_file_of_that_track_in_the_catalog():
    good = with_options({"id": "kitsune", "like": "tiki-time", "file": "kitsune_instrumental.wav"},
                        {"id": "slow-rise", "like": "tiki-time", "file": "slow_instrumental.wav"},
                        {"id": "kitsune", "like": "tiki-time", "file": "kitsune_bg_vocals.mp3"})
    assert C.option_fails({"board": good}, CATALOG) == []
    fails = C.option_fails({"board": with_options({"id": "kitsune", "like": "tiki-time", "file": "another_track.wav"})}, CATALOG)
    assert len(fails) == 1 and "'another_track.wav'" in fails[0]


def test_a_track_files_are_its_first_file_and_its_section_cuts():
    assert C.track_files(CATALOG["kitsune"]) == {"kitsune_bg_vocals.mp3", "kitsune_instrumental.wav"}
    assert C.track_files(CATALOG["slow-rise"]) == {"slow.mp3", "slow_instrumental.wav"}
    assert C.track_files(CATALOG["tiki-time"]) == {"tiki.mp3"}


def test_the_report_prints_a_music_line_only_for_a_theme_with_music(capsys: Any):
    C.print_music({})
    assert capsys.readouterr().out == ""
    C.print_music(theme("slide", "tiki-time"))
    assert capsys.readouterr().out.strip() == "music: slide, tiki-time"


def test_every_music_id_in_the_real_library_is_in_the_real_music_catalog():
    """The two catalogs are tracked files, so this holds on any checkout: no theme names a bed that is not there."""
    lib = C.load(C.LIB)
    themes = {k: v for k, v in lib["themes"].items() if not k.startswith("$")}
    assert C.music_fails(themes, C.music_known()) == []
    assert C.option_fails(themes, C.music_catalog()) == []


def test_the_board_camera_theme_names_six_beds_and_ten_devices_that_exist():
    lib = C.load(C.LIB)
    board = lib["themes"]["board-camera-2026"]
    assert len(C.music_rows(board, "tracks")) == 6
    assert len(C.music_rows(board, "options")) == 10
    assert len(board["devices"]) == 10
    assert all(d in lib["devices"] for d in board["devices"])
