"""The browse dashboard's music card: the beds a theme names, each played from the music catalog's own file."""
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import effects_gallery as G  # noqa: E402

ROW: dict[str, Any] = {"id": "tiki-time", "title": "Tiki Time", "artist": "Dresden, The Flamingo", "bpm": 113, "key": "C minor",
                       "folder": "assets/music/Tiki Time", "primary_file": "Dresden_The_Flamingo_Tiki_Time_instrumental_3_26.mp3"}
TRACK: dict[str, Any] = {"id": "tiki-time", "role": "Chapter 2", "seat": "23 under", "why": "a sparse lounge vamp", "play_from_sec": 1.08}


def test_a_theme_without_music_has_no_tracks_no_card_and_no_badge():
    for theme in ({}, {"music": None}, {"music": {"rule": "none listed"}}):
        assert G.theme_tracks(theme) == []
        assert G.music_cards(theme, {}) == []
        assert G.music_badge(theme) == ""


def test_the_file_is_reached_from_the_theme_page_with_spaces_escaped_and_a_start_second():
    url = G.music_file_url(ROW, 1.08)
    assert url == "../../../../assets/music/Tiki%20Time/Dresden_The_Flamingo_Tiki_Time_instrumental_3_26.mp3#t=1.08"


def test_a_bed_that_starts_at_zero_gets_no_start_fragment():
    assert "#t=" not in G.music_file_url(ROW, 0)


def test_the_url_points_at_the_catalog_file_from_a_theme_page():
    """browse/<slug>/gallery.html is four folders under video-creation/, where the catalog's `folder` starts."""
    page = G.BROWSE / "board-camera" / "gallery.html"
    rel = G.music_file_url(ROW, 0).replace("%20", " ")
    assert (page.parent / rel).resolve() == (G.VC / "assets" / "music" / "Tiki Time" / ROW["primary_file"]).resolve()


CATALOG: dict[str, dict[str, Any]] = {"tiki-time": ROW, "lounge-lover": {"id": "lounge-lover", "title": "Lounge Lover", "artist": "Dresden, The Flamingo",
                                                                           "bpm": 80, "folder": "assets/music/Lounge Lover", "primary_file": "a.wav"}}
OPTION: dict[str, Any] = {"id": "lounge-lover", "like": "tiki-time", "why": "the same lounge world", "caution": "the punchiest file", "file": "b.wav"}


def test_a_player_carries_the_audio_the_catalog_facts_and_what_the_bed_did():
    html = G.music_player(TRACK, CATALOG)
    assert '<audio controls preload="none" src="../../../../assets/music/Tiki%20Time/' in html
    for text in ("Tiki Time", "Dresden, The Flamingo", "113 bpm", "C minor", "Chapter 2", "23 under", "a sparse lounge vamp"):
        assert text in html


def test_an_id_the_catalog_does_not_hold_is_said_on_the_page_not_hidden():
    html = G.music_player({"id": "no-such-track"}, CATALOG)
    assert "no-such-track" in html and "not in the music catalog" in html and "<audio" not in html


def test_text_from_the_library_is_escaped():
    html = G.music_player({"id": "tiki-time", "why": "<b>loud</b> & proud"}, CATALOG)
    assert "&lt;b&gt;loud&lt;/b&gt; &amp; proud" in html


def test_an_option_says_which_bed_it_is_like_carries_its_caution_and_plays_the_file_it_names():
    html = G.music_player(OPTION, CATALOG)
    assert "like Tiki Time" in html and "the same lounge world" in html and "the punchiest file" in html
    assert 'src="../../../../assets/music/Lounge%20Lover/b.wav"' in html          # `file`, not the catalog's first file


def test_a_theme_gets_two_cards_the_beds_it_used_then_the_options():
    theme = {"music": {"rule": "calm beds", "options_rule": "picked on fit, not by ear", "tracks": [TRACK], "options": [OPTION]}}
    cards = G.music_cards(theme, CATALOG)
    assert len(cards) == 2
    assert "Music for this look" in cards[0] and "calm beds" in cards[0] and "lounge-lover" not in cards[0]
    assert "Other beds that fit" in cards[1] and "picked on fit, not by ear" in cards[1] and "not used in the source video" in cards[1]
    assert G.theme_tracks(theme, "options") == [OPTION]
    assert G.music_badge(theme) == '<span class="badge mus">1 music bed(s) + 1 option(s)</span>'


def test_options_alone_make_no_badge_and_a_theme_with_beds_only_has_one_card():
    assert G.music_badge({"music": {"options": [OPTION]}}) == ""
    assert len(G.music_cards({"music": {"rule": "calm beds", "tracks": [TRACK]}}, CATALOG)) == 1


def test_the_card_holds_one_player_for_each_bed_and_the_themes_rule():
    theme = {"music": {"rule": "calm beds, 23 dB under the voice", "tracks": [TRACK, {"id": "no-such-track"}]}}
    cards = G.music_cards(theme, {"tiki-time": ROW})
    assert len(cards) == 1
    assert cards[0].count("<audio") == 1 and "not in the music catalog" in cards[0]
    assert "calm beds, 23 dB under the voice" in cards[0] and "2 bed(s)" in cards[0]
    assert G.music_badge(theme) == '<span class="badge mus">2 music bed(s)</span>'


def test_the_catalog_is_read_by_id(tmp_path: Path, monkeypatch: Any):
    index = tmp_path / "library.json"
    index.write_text(json.dumps({"tracks": [ROW, {"title": "no id"}]}), encoding="utf-8")
    monkeypatch.setattr(G, "MUSIC", index)
    assert list(G.music_catalog()) == ["tiki-time"]
    monkeypatch.setattr(G, "MUSIC", tmp_path / "missing.json")
    assert G.music_catalog() == {}


def test_every_bed_of_the_real_library_has_a_file_name_in_the_real_music_catalog():
    """Tracked files only: each bed a theme names resolves to a catalog row with a folder and a file to play."""
    lib = json.loads(G.LIB.read_text(encoding="utf-8"))
    catalog = G.music_catalog()
    for tid, theme in lib["themes"].items():
        rows = G.theme_tracks(theme) + G.theme_tracks(theme, "options") if isinstance(theme, dict) else []
        for track in rows:
            row = catalog.get(str(track.get("id")))
            assert row is not None, f"{tid}: {track.get('id')}"
            assert row.get("folder") and row.get("primary_file"), f"{tid}: {track.get('id')}"


def test_grouped_devices_come_under_their_heading_after_the_others():
    devices: dict[str, dict[str, Any]] = {"a": {}, "chart-1": {"group": "Charts"}, "b": {}, "chart-2": {"group": "Charts"}}
    assert G.by_group(["chart-1", "a", "missing", "chart-2", "b"], devices) == [("", ["a", "b"]), ("Charts", ["chart-1", "chart-2"])]


def test_a_theme_without_groups_has_no_heading():
    assert G.by_group(["a", "b"], {"a": {}, "b": {}}) == [("", ["a", "b"])]
