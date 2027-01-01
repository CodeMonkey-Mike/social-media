"""The looks a theme keeps on record: their cards on the browse page, and the check that their files are there."""
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import effects_gallery as G  # noqa: E402
import effects_looks as L  # noqa: E402

LOOK: dict[str, Any] = {"id": "subway-map", "label": "Subway <map>", "folder": "themes/board/looks/subway map", "what": "tubes on a wall",
                        "pick_it_for": "connected things", "pictures": [{"file": "1-the-map.png", "shows": "The whole map"}]}


def test_a_theme_without_looks_has_no_card_no_heading_no_badge_and_no_report_line():
    for theme in ({}, {"looks": None}, {"looks": []}):
        assert L.look_cards(theme) == []
        assert L.looks_badge(theme) == L.looks_line(theme) == ""


def test_looks_come_first_under_their_heading_and_the_moves_get_one_too():
    cards = L.look_cards({"looks": [LOOK]})
    assert [">Looks<" in cards[0], "connected things" in cards[1], ">Moves<" in cards[2]] == [True, True, True]
    assert "1 look(s)" in L.looks_badge({"looks": [LOOK]})


def test_a_card_says_only_what_the_look_says_and_escapes_it():
    card = L.look_card(LOOK)
    assert "Subway &lt;map&gt;" in card and "Watch out" not in card and "Used in" not in card


def test_a_picture_is_reached_from_the_theme_page():
    page = G.BROWSE / "board-camera" / "gallery.html"
    src = L.look_card(LOOK).split('<img loading="lazy" src="')[1].split('"')[0]
    assert src == "../../themes/board/looks/subway%20map/1-the-map.png"
    assert (page.parent / src.replace("%20", " ")).resolve() == (G.EFFECTS / LOOK["folder"] / "1-the-map.png").resolve()


def test_every_missing_file_is_named_and_a_complete_look_passes(tmp_path: Path):
    themes = {"board": {"looks": [LOOK]}}
    assert [w for f in L.look_fails(themes, tmp_path) for w in ("look.md", "1-the-map.png", "1-the-map.html") if f"missing {w}" in f] == [
        "look.md", "1-the-map.png", "1-the-map.html"]
    folder = tmp_path / LOOK["folder"]
    folder.mkdir(parents=True)
    for name in ("look.md", "1-the-map.png", "1-the-map.html"):
        (folder / name).write_text("x", encoding="utf-8")
    assert L.look_fails(themes, tmp_path) == []


def test_a_look_with_no_pictures_fails(tmp_path: Path):
    (tmp_path / "look.md").write_text("x", encoding="utf-8")
    assert "names no pictures" in L.look_fails({"board": {"looks": [{"id": "a", "folder": "."}]}}, tmp_path)[0]


def test_the_sources_of_every_look_in_the_real_library_are_in_the_repo():
    """Tracked files only: the pictures are git-ignored, so a fresh checkout has the .html and look.md but no .png."""
    lib = json.loads(G.LIB.read_text(encoding="utf-8"))
    themes = {k: v for k, v in lib["themes"].items() if isinstance(v, dict)}
    assert len(L.theme_looks(themes["board-camera-2026"])) >= 4
    assert [f for f in L.look_fails(themes, G.EFFECTS) if ".png in" not in f] == []
