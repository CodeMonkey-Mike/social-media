"""The thumbnail concepts catalog and its browse page: the tracked catalog is clean, and a broken row is caught."""
import copy
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import concepts_gallery as G  # noqa: E402

LIB: dict[str, Any] = G.load_library()


def broken(change: dict[str, Any], cid: str = "quantum-12-lightning") -> list[str]:
    """The problems of the real catalog after one concept row is changed."""
    lib = copy.deepcopy(LIB)
    lib["concepts"][cid].update(change)
    return G.problems(lib)


def test_the_tracked_catalog_has_no_problems():
    assert G.problems(LIB) == []


def test_every_set_has_concepts_and_the_quantum_set_has_its_twelve():
    for sid in LIB["sets"]:
        assert G.set_concepts(sid, LIB["concepts"]), sid
    numbers = [row["n"] for _, row in G.set_concepts("quantum-2026-12", LIB["concepts"])]
    assert numbers == list(range(1, 13))


def test_a_dash_in_the_words_is_caught():
    assert any("dash" in line for line in broken({"words": ["THE QUANTUM COMPUTER \u2014 BITCOIN THREAT"]}))
    assert any("dash" in line for line in broken({"tag": "DETAILED \u2013 EXPLANATION"}))


def test_an_unknown_mode_status_or_set_is_caught():
    assert any("mode" in line for line in broken({"mode": "sepia"}))
    assert any("status" in line for line in broken({"status": "maybe"}))
    assert any("not in `sets`" in line for line in broken({"set": "no-such-set"}))


def test_a_row_without_a_required_field_is_caught():
    lib = copy.deepcopy(LIB)
    del lib["concepts"]["quantum-06-neon-whiteboard"]["use_for"]
    assert G.problems(lib) == ["quantum-06-neon-whiteboard: no `use_for`"]


def test_the_winner_of_a_set_must_be_the_one_row_marked_winner():
    assert any("winner" in line for line in broken({"status": "example"}))
    assert any("winner" in line for line in broken({"status": "winner"}, "quantum-06-neon-whiteboard"))


def test_two_concepts_of_a_set_cannot_share_a_number():
    assert any("share a number" in line for line in broken({"n": 6}))


def test_a_link_reaches_the_picture_from_the_browse_folder_with_spaces_escaped():
    assert G.file_url("quantum-2026-12/concept-12-lightning.jpg") == "../quantum-2026-12/concept-12-lightning.jpg"
    assert G.file_url("a set/take 1.png") == "../a%20set/take%201.png"
    rel = G.file_url(LIB["concepts"]["quantum-12-lightning"]["file"])
    assert (G.PAGE.parent / rel).resolve() == (G.LIBRARY / "quantum-2026-12" / "concept-12-lightning.jpg").resolve()


def test_the_page_has_a_card_for_every_concept_and_shows_each_twice_at_phone_size():
    out = G.page(LIB)
    for cid, row in LIB["concepts"].items():
        assert f'id="{cid}"' in out
        assert out.count(G.file_url(row["file"])) >= 4, cid      # the card's link and picture, then the two phone strips
    assert out.count('class="card winner"') == 1


def test_text_from_the_catalog_is_escaped_on_the_page():
    row = dict(LIB["concepts"]["quantum-12-lightning"], name="<b>bold</b>", notes='he said "yes" & left')
    card = G.concept_card("x", row)
    assert "<b>bold</b>" not in card and "&lt;b&gt;bold&lt;/b&gt;" in card
    assert "&quot;yes&quot; &amp; left" in card


def test_missing_pictures_are_listed_not_failed(tmp_path: Path):
    listed = G.missing_files(LIB, tmp_path)
    assert any(line.startswith("quantum-12-lightning: quantum-2026-12/concept-12-lightning.jpg") for line in listed)
    assert G.problems(LIB) == []

def test_a_card_never_shows_the_same_badge_twice():
    for cid, row in LIB["concepts"].items():
        texts = G.badges(row).split("</span>")[:-1]
        labels = [t.split(">")[-1] for t in texts]
        assert len(labels) == len(set(labels)), (cid, labels)
