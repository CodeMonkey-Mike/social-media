"""Pins the scripts cue_script.py refuses while it is cut into modules (Mike's order D3-1, roadmap D3): each refusal's exact
words, the zero machine line, exit code 1, which refusal comes first, and that nothing is written but the pins given on the
command line. It runs `cue_script.main()` on a made-up project (fake_cue_script.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-presentation/skills/script/test_cue_script_refusals.py
"""
from __future__ import annotations

from pathlib import Path

import pytest

from fake_cue_script import CLIPS, NO_CUES, Demo, clip, cover, face, share, show

INSERT = "the script has an `[INSERT]` line: "
UNCLEAN = "SCRIPT.md is not lint-clean (run lint_script.py first): "


@pytest.fixture
def demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Demo:
    demo = Demo(tmp_path, monkeypatch)
    demo.said((1.0, "Here is the first line."), (4.0, "And here comes another one."))
    return demo


def refused(demo: Demo, reason: str, *options: str) -> None:
    """It stops with the reason, exit 1, and no cues, no report and no question asked."""
    assert demo.main(*options) == 1
    assert demo.printed == [f"  FAIL  {reason}", NO_CUES]
    assert not (demo.overlays / "cues.json").exists()
    assert not (demo.overlays / "CUE-REPORT.md").exists()
    assert demo.outside.asked == []


# ---------------------------------------------------------------- the clips


def not_baked(path: Path) -> str:
    return (f"{INSERT}run ../clip-insert/clip_insert.py bake first, then cue the <spine>+clips.mp4 and its words JSON it wrote "
            f"(no {path})")


def test_clips_that_are_not_baked(demo: Demo) -> None:
    """The default inserts.json is the out-dir's; --inserts names another. This refusal comes before the lint."""
    demo.script(share("Here is the first line."), CLIPS, "a line with no tag")
    refused(demo, not_baked(demo.overlays / "inserts.json"))
    refused(demo, not_baked(demo.root / "take 2" / "inserts.json"), "--out-dir", str(demo.root / "take 2"))
    refused(demo, not_baked(demo.root / "my.json"), "--inserts", str(demo.root / "my.json"))
    assert (demo.overlays.exists(), (demo.root / "take 2").exists()) == (False, False)


def test_other_words_than_the_ones_the_clips_moved(demo: Demo) -> None:
    demo.script(share("Here is the first line."), CLIPS)
    moved = str(demo.root / "spine" / "demo+clips.medium-words.json")
    demo.inserts(clip(3.0, 2.0, after=4, line=5), words=moved, spine="also other.mp4")
    refused(demo, f"{INSERT}cue the words JSON clip_insert.py wrote ({moved}), not the original; the splice moved everything after it",
            "--spine", str(demo.spine))


def test_another_spine_than_the_one_with_the_clips(demo: Demo) -> None:
    demo.script(share("Here is the first line."), CLIPS)
    demo.inserts(clip(3.0, 2.0, after=4, line=5), spine="spine/demo+clips.mp4")
    refused(demo, f"{INSERT}cue the spine clip_insert.py wrote (spine/demo+clips.mp4)", "--spine", str(demo.spine))
    assert demo.main() == 0                                  # no --spine: there is nothing to compare


def test_the_clips_files_are_compared_as_paths(demo: Demo) -> None:
    demo.script(share("Here is the first line."), CLIPS)
    roundabout = demo.root / "spine" / ".." / "spine"
    demo.inserts(words=str(roundabout / demo.words_path.name), spine=str(roundabout / demo.spine.name))
    assert demo.main("--spine", str(demo.spine)) == 0


def test_inserts_with_a_key_missing_stop_it(demo: Demo) -> None:
    demo.script(share("Here is the first line."), CLIPS)
    demo.write_json("inserts.json", {"words": "other.json", "spine": "other.mp4"})
    with pytest.raises(KeyError, match="inserts"):
        demo.main()


def test_an_inserts_file_is_not_looked_at_without_an_insert_line(demo: Demo) -> None:
    demo.script(share("Here is the first line."))
    demo.inserts(clip(3.0, 2.0, after=4, line=5))
    assert demo.cues()["inserts"] == []


# ---------------------------------------------------------------- the script


def test_a_script_that_is_not_lint_clean(demo: Demo) -> None:
    """The parser's findings first, then the lines it can't cue, five at most. A `[FACE]` line with no --spine comes after."""
    demo.script(face("Here is the first line."), "And here comes another one.", share("(looks away)"), cover("The card."), share("Then this."))
    no_card = ("line 7: a `[COVER]` line with no `[SHOW]` line under it: the `[SHOW]` line names the card that covers it (`[SHOW]` "
               "<card>: what it shows) and comes before the next `[SCREENSHARE]` line or heading")
    not_a_line = "not a `[SCREENSHARE]` line or a `[COVER]` line with words and a `[SHOW]` card"
    refused(demo, UNCLEAN + "; ".join([no_card, *(f"line {n}: {not_a_line}" for n in (5, 6, 7))]))
    demo.script(*["no tag"] * 7)
    refused(demo, UNCLEAN + "; ".join(f"line {n}: {not_a_line}" for n in range(4, 9)))
    assert not demo.overlays.exists()


def test_a_tag_nobody_knows(demo: Demo) -> None:
    demo.script("`[BROLL]` Here is the first line.")
    refused(demo, UNCLEAN + "line 4: not a `[SCREENSHARE]` line or a `[COVER]` line with words and a `[SHOW]` card")


def test_face_lines_need_the_spine(demo: Demo) -> None:
    """Asked before the words are read."""
    demo.script(share("Here is the first line."), face("And here comes another one."))
    demo.words_path.unlink()
    reason = "the script has `[FACE]` lines: pass --spine, the face scenes are found in its picture"
    refused(demo, reason)
    refused(demo, reason, "--spine", "")


# ---------------------------------------------------------------- nothing to line up


def test_no_words_or_no_lines(demo: Demo) -> None:
    demo.script("`[NOTE]` nothing is spoken here")
    refused(demo, "no spoken lines in the script")
    demo.words([])
    refused(demo, "no words in the transcript")
    demo.script(cover("The card says it all."), show("map"))
    refused(demo, "no words in the transcript", "--spine", str(demo.spine))
    assert not demo.overlays.exists()


def test_the_pins_given_are_kept_all_the_same(demo: Demo) -> None:
    demo.script("`[NOTE]` nothing is spoken here")
    refused(demo, "no spoken lines in the script", "--pin", "4=1.5")
    assert [p.name for p in demo.overlays.iterdir()] == ["cue-pins.json"]
    assert demo.text("cue-pins.json") == '{\n "4": 1.5\n}\n'


@pytest.mark.parametrize("gone", ["script_path", "words_path"])
def test_a_file_that_is_not_there_stops_it(demo: Demo, gone: str) -> None:
    demo.script(share("Here is the first line."))
    getattr(demo, gone).unlink()
    with pytest.raises(FileNotFoundError):
        demo.main()
    assert not demo.overlays.exists()
