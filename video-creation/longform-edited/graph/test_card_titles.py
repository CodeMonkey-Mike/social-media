"""card ON titles in AS-RECORDED.md chapter headers (longform_graph.card_titles, used by the card_pauses node).

A `card ON` header whose title can't be read (empty, or not in straight quotes) used to crash card_pauses with an
AttributeError, or drop the card silently when both quotes were curly. Now card_pauses fails and names the chapter.
Everything runs in a temp folder: no ffmpeg, no media, no network.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import longform_graph as G  # noqa: E402

GOOD = '### CH2 - THE DUMP (79.48-265.72) · card ON "WHY EVERYTHING DUMPED" · Bed B\n'
NO_CARD = "### CH1 - THE HOOK (0.00-79.48) · card OFF · Bed A\n"


def _project(tmp: Path, *headers: str) -> Path:
    (tmp / "AS-RECORDED.md").write_text("# AS-RECORDED\n\n" + "\n".join(headers), encoding="utf-8")
    return tmp


def test_straight_quotes_give_the_title(tmp_path: Path) -> None:
    proj = _project(tmp_path, NO_CARD, GOOD)
    assert G.card_titles(proj) == ([(79.48, "WHY EVERYTHING DUMPED")], [])


def test_unreadable_titles_are_listed(tmp_path: Path) -> None:
    proj = _project(tmp_path, GOOD,
                    '### CH3 - THE TRADES (265.72-372.32) · card ON "" · Bed C\n',
                    '### CH4 - THE RISK (372.32-471.06) · card ON "THE RISK” · Bed C\n',
                    "### CH5 - THE PLAN (471.06-590.23) · card ON “THE PLAN” · Bed D\n")
    assert G.card_titles(proj) == ([(79.48, "WHY EVERYTHING DUMPED")], ["CH3", "CH4", "CH5"])


def test_card_pauses_fails_naming_the_chapter(tmp_path: Path) -> None:
    proj = _project(tmp_path, "### CH3 - THE TRADES (265.72-372.32) · card ON \"\" · Bed C\n")
    (proj / "spine").mkdir()
    (proj / "spine" / "ALL.c.desilenced.mp4").write_bytes(b"")
    state: G.LongformState = {"project": "t", "project_dir": str(proj), "until": "", "stub": "", "scope": "ALL"}
    out = G.card_pauses(state)
    assert out.get("status") == "failed"
    assert "CH3" in out.get("error", "") and "straight quotes" in out.get("error", "")


def test_a_missing_spine_is_still_named_first(tmp_path: Path) -> None:
    proj = _project(tmp_path, "### CH3 - THE TRADES (265.72-372.32) · card ON \"\" · Bed C\n")
    state: G.LongformState = {"project": "t", "project_dir": str(proj), "until": "", "stub": "", "scope": "ALL"}
    assert G.card_pauses(state).get("error") == "card_pauses: final spine missing"
