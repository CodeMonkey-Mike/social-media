"""A card of the short with a `.live.md` note beside its PNG carries the note; a plain card carries nothing."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import short_cards as S  # noqa: E402


def test_a_plain_card_carries_no_live_note(tmp_path: Path):
    png = tmp_path / "C33-headline-v.png"
    png.write_bytes(b"")
    (tmp_path / "C1-cliff-v.live.md").write_text("another card's note", encoding="utf-8")
    assert S.live_note(png) == {}


def test_a_live_card_carries_its_note_on_one_line(tmp_path: Path):
    png = tmp_path / "C1-cliff-v.png"
    (tmp_path / "C1-cliff-v.live.md").write_text("# C1 is LIVE\n\nMount `<Clock />`,\nnever the PNG.\n", encoding="utf-8")
    assert S.live_note(png) == {"live": "# C1 is LIVE Mount `<Clock />`, never the PNG."}


def test_a_card_on_two_beats_is_built_once_from_its_first_beat():
    hits = [{"id": "C33", "a": 1}, {"id": "C1", "a": 2}, {"id": "C33", "a": 3}]
    assert S.first_of_each(hits) == [{"id": "C33", "a": 1}, {"id": "C1", "a": 2}]
