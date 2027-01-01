"""Tests for the `[FACE CIRCLE]` tag of a SCRIPT.md (Mike, 2027-01-01): a cover line with his webcam face in a circle over it. The
parser, the lint, and the times cue_script.py gives the circle.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/script/test_face_circle.py
"""
from __future__ import annotations

from pathlib import Path

import pytest

import lint_script
import script_common as SC
from fake_cue_script import CLIPS, Demo, clip, cover, names, share, show

A, B, C = names("a", 8), names("b", 8), names("c", 8)        # 8 words each: 3.1 s


def circle(text: str) -> str:
    return f"`[FACE CIRCLE]` {text}"


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    return Demo(tmp_path, monkeypatch)


# ---------------------------------------------------------------- the parser and the lint


SCRIPT = """# demo
| project | demo |
| channel | AI Engineering Simplified |
| silence | 800 ms |
| enhance speech | on |
## CARDS
| the-map | {kind} | the map | | |
## CH1 - THE DEMO
🖥️ `[SCREENSHARE]` This is how the map works on the site.
{tag} The chef plans the work and the cooks write the code.
🎬 `[SHOW]` the-map: the kitchen
"""
TAGGED = "🔵 `[FACE CIRCLE]`"


def linted(tag: str = TAGGED, kind: str = "whiteboard") -> tuple[list[str], list[str]]:
    fails, warns, *_ = lint_script.lint(SCRIPT.format(tag=tag, kind=kind), None, False)
    return fails, warns


def test_a_circle_line_is_read_as_a_cover_with_his_face() -> None:
    parsed = SC.parse(SCRIPT.format(tag=TAGGED, kind="whiteboard"))
    share_line, line = parsed["lines"]
    assert (line["tag"], line["card"], line.get("face_circle")) == ("COVER", "the-map", True)
    assert "face_circle" not in share_line
    assert parsed["problems"] == [] and SC.face_scenes(parsed["lines"]) == []


def test_a_circle_over_a_clip_lints_clean() -> None:
    assert linted() == ([], [])


@pytest.mark.parametrize("tag", ["`[FACE CIRCLE]`", "🔵 [FACE CIRCLE]", "👤 `[FACE CIRCLE]`"])
def test_the_tag_needs_its_own_emoji_and_code_ticks(tag: str) -> None:
    assert len(linted(tag)[0]) == 1


@pytest.mark.parametrize("kind", ["card", "chart-still", "animated-chart"])
def test_a_circle_nothing_would_draw_is_a_warning(kind: str) -> None:
    fails, warns = linted(kind=kind)
    assert fails == [] and len(warns) == 1 and "only a `whiteboard` clip's builder draws the circle" in warns[0]


# ---------------------------------------------------------------- when the circle is up


def test_the_circle_is_up_for_his_words_and_the_cover_runs_on(demo: Demo) -> None:
    demo.script(cover(A), circle(B), cover(C), show("map"))
    demo.said((10.0, A), (20.0, B), (30.0, C))
    cues = demo.cues()
    assert cues["face_circles"] == [{"tIn": 20.0, "tOut": 23.1, "lines": [5]}]
    assert [run["lines"] for run in cues["runs"]] == [[4, 5, 6]] and cues["problems"] == []
    assert demo.section("5d") == ["- 0:20.00 to 0:23.10 (3.10 s), script line(s) 5"]


def test_lines_back_to_back_share_one_circle(demo: Demo) -> None:
    demo.script(circle(A), circle(B), show("map"), share(C))
    demo.said((10.0, A), (20.0, B), (30.0, C))
    assert demo.cues()["face_circles"] == [{"tIn": 10.0, "tOut": 23.1, "lines": [4, 5]}]


def test_a_line_between_them_makes_two_circles(demo: Demo) -> None:
    demo.script(circle(A), cover(B), circle(C), show("map"))
    demo.said((10.0, A), (20.0, B), (30.0, C))
    assert [c["lines"] for c in demo.cues()["face_circles"]] == [[4], [6]]


def test_clips_between_them_make_two_circles(demo: Demo) -> None:
    demo.script(circle(A), show("map"), CLIPS, circle(B), show("map"))
    demo.said((10.0, A), (30.0, B))
    demo.inserts(clip(14.0, 10.0, after=4, line=6))
    cues = demo.cues("--inserts", str(demo.overlays / "inserts.json"))
    assert [c["lines"] for c in cues["face_circles"]] == [[4], [7]]


def test_a_circle_line_he_did_not_say_has_no_circle_and_fails_like_a_cover(demo: Demo) -> None:
    demo.script(cover(A), circle(B), show("map"))
    demo.said((10.0, A))
    cues = demo.cues()
    assert cues["face_circles"] == [] and len(cues["problems"]) == 1


def test_a_script_without_circles_has_none(demo: Demo) -> None:
    demo.script(cover(A), show("map"))
    demo.said((10.0, A))
    cues = demo.cues()
    assert cues["face_circles"] == [] and "face_circle" not in cues["lines"][0]
    assert "## 5d." not in demo.text("CUE-REPORT.md")
