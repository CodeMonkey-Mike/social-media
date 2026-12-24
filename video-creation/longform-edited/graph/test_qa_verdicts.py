"""Pins what the longform graph makes of visual-qa's verdicts, while longform_graph.py is split into one module per stage (Mike's
order D3-1, roadmap D3): which file a verdict is about, which asset that file belongs to, the list of things to fix that a
builder gets, letter for letter, and where a rejected file goes. The vertical cut and the short use the same functions.

test_asset_qa_retry.py proves the same parts at work in the short's own node. The files here are made up, in pytest's temp folder.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_qa_verdicts.py
"""
from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402

FIRST = ("\nYour EARLIER build of these ids FAILED visual-qa. The failing files were moved aside; rebuild them with these defects "
         "fixed (this is the whole point of the rebuild):\n")


# ── which file, which asset ─────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("path", "stem"), [
    ("C:/video/_previews/qa/assets/BR-1-fog.mid.png", "BR-1-fog"), ("assets/img/IMG-3-desk.png", "IMG-3-desk"),
    (Path("assets") / "charts" / "A1-mid.png", "A1-mid"), ("IMG-3.jpg", "IMG-3"), ("BR-1.mp4", "BR-1"),
    ("BR-1.v2.mid.png", "BR-1.v2"), ("BR-1.mid.png.mp4", "BR-1.mid.png"), ("BR-1.MID.PNG", "BR-1.MID"), ("BR-1.mid.jpg", "BR-1.mid"),
    ("BR-1", "BR-1"), (".mid.png", ""), ("", ""), (None, "None")])
def test_the_stem_a_verdict_names(path: object, stem: str) -> None:
    assert G.qa_stem(path) == stem


@pytest.mark.parametrize(("stem", "ident", "names"), [
    ("IMG-3", "IMG-3", True), ("IMG-3-desk", "IMG-3", True), ("IMG-3_desk", "IMG-3", True), ("IMG-30", "IMG-3", False),
    ("IMG-3 desk", "IMG-3", False), ("img-3", "IMG-3", False), ("IMG-3", "IMG-3-desk", False), ("", "", True), ("-a", "", True)])
def test_a_stem_names_an_id(stem: str, ident: str, names: bool) -> None:
    assert G.qa_names_id(stem, ident) is names


# ── what a builder has to fix ───────────────────────────────────────────────────────────────────────────────────────
def test_the_fix_list() -> None:
    """By asset first, then by the order of the verdicts."""
    before = {"IMG-1-desk.png": {"verdict": "FAIL", "defects": ["a gold logo", "text"], "fix": "make it cyan"},
              "BR-1-fog.mid.png": {"verdict": "fail", "defects": ["a watermark"], "fix": "another clip"},
              "BR-1-rain.mid.png": {"verdict": "PASS", "defects": ["none"], "fix": ""},
              "BR-1-snow.mid.png": {}, "BR-10-sun.mid.png": {"verdict": "FAIL"}, "IMG-2.png": {"verdict": "Pass"}}
    assert G.qa_feedback(before, [{"id": "BR-1"}, {"id": "IMG-2"}, {"id": "IMG-1"}]) == FIRST + (
        "- BR-1-fog: a watermark -> FIX: another clip\n"
        "- BR-1-snow:  -> FIX: \n"
        "- IMG-1-desk: a gold logo; text -> FIX: make it cyan")


@pytest.mark.parametrize("ids", [[], ["IMG-2"], ["BR-9"]])
def test_nothing_to_fix_is_no_text(ids: list[str]) -> None:
    before = {"IMG-2.png": {"verdict": "PASS"}, "IMG-1.png": {"verdict": "FAIL"}}
    assert G.qa_feedback(before, [{"id": ident} for ident in ids]) == ""
    assert G.qa_feedback({}, [{"id": "IMG-1"}]) == ""


def test_a_long_verdict_is_cut() -> None:
    """The defects at 500 letters once they are joined, the fix at 400."""
    text = G.qa_feedback({"R1.png": {"verdict": "FAIL", "defects": ["a" * 300, "b" * 300], "fix": "c" * 401}}, [{"id": "R1"}])
    assert text == f"{FIRST}- R1: {'a' * 300}; {'b' * 198} -> FIX: {'c' * 400}"


def test_null_defects_and_a_null_fix() -> None:
    text = G.qa_feedback({"R1.png": {"verdict": None, "defects": None, "fix": None}}, [{"id": "R1"}])
    assert text == f"{FIRST}- R1:  -> FIX: None"


# ── a rejected file is moved aside ──────────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def aside(tmp_path: Path) -> Path:
    """The folder they go to. It isn't there yet."""
    return tmp_path / "_previews" / "qa" / "rejected"


def fail(*names: str) -> list[dict[str, object]]:
    return [{"path": f"C:/made-up/{name}", "verdict": "FAIL"} for name in names]


def make(folder: Path, *names: str) -> list[Path]:
    """Files with their own name in them."""
    folder.mkdir(exist_ok=True)
    for name in names:
        (folder / name).write_text(name, encoding="utf-8")
    return [folder / name for name in names]


def as_shown(files: Sequence[Path]) -> list[tuple[Path | None, Path]]:
    """Each file with what visual-qa was shown of it: a clip by the picture from its middle, a picture itself."""
    return [(f, Path("qa") / f"{f.stem}.mid.png" if f.suffix == ".mp4" else f) for f in files]


def test_what_visual_qa_rejected_is_moved(tmp_path: Path, aside: Path) -> None:
    """In the files' order. A picture that passed stays, and so does a clip whose verdict names the clip itself."""
    clip, kept, picture, by_its_own_name = make(tmp_path / "assets", "BR-2.mp4", "IMG-5.png", "IMG-4.png", "BR-3.mp4")
    fails = fail("IMG-4.png", "BR-2.mid.png", "BR-3.mp4", "R9.png")
    assert G.reject_qa_fails(fails, as_shown([clip, kept, picture, by_its_own_name]), aside) == ["BR-2.mp4", "IMG-4.png"]
    assert (clip.exists(), picture.exists(), kept.is_file(), by_its_own_name.is_file()) == (False, False, True, True)
    assert {p.name: p.read_text(encoding="utf-8") for p in aside.iterdir()} == {"BR-2.mp4": "BR-2.mp4", "IMG-4.png": "IMG-4.png"}


def test_the_same_name_again_and_again(tmp_path: Path, aside: Path) -> None:
    for _ in range(3):
        files = make(tmp_path / "assets", "BR-2-fog.v2.mp4")
        assert G.reject_qa_fails(fail("BR-2-fog.v2.mid.png"), as_shown(files), aside) == ["BR-2-fog.v2.mp4"]
    assert sorted(p.name for p in aside.iterdir()) == ["BR-2-fog.v2.mp4", "BR-2-fog.v2.try2.mp4", "BR-2-fog.v2.try3.mp4"]


def test_the_number_of_a_try_is_the_first_free_one(tmp_path: Path, aside: Path) -> None:
    aside.mkdir(parents=True)
    make(aside, "IMG-4.png", "IMG-4.try3.png")
    G.reject_qa_fails(fail("IMG-4.png"), as_shown(make(tmp_path / "assets", "IMG-4.png")), aside)
    assert sorted(p.name for p in aside.iterdir()) == ["IMG-4.png", "IMG-4.try2.png", "IMG-4.try3.png"]


@pytest.mark.parametrize("fails", [[], [{}], [{"path": None}], fail("IMG-9.png")])
def test_nothing_to_move_makes_no_folder(tmp_path: Path, aside: Path, fails: list[dict[str, object]]) -> None:
    files = make(tmp_path / "assets", "IMG-4.png")
    assert G.reject_qa_fails(fails, as_shown(files), aside) == []
    assert files[0].is_file() and not aside.exists()


def test_a_file_that_is_gone_already(tmp_path: Path, aside: Path) -> None:
    """And a slot that never had one, which is what the short may hand over."""
    gone, there = tmp_path / "IMG-4.png", make(tmp_path / "assets", "IMG-5.png")[0]
    files = [(gone, gone), (None, Path("IMG-5.png")), (there, there)]
    assert G.reject_qa_fails(fail("IMG-4.png", "IMG-5.png"), files, aside) == ["IMG-5.png"]
