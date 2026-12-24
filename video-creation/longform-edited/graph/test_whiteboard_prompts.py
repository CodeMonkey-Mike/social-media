"""Pins, letter for letter, the two prompts of the longform graph's whiteboard lane, while longform_graph.py is split into one
module per stage (Mike's order D3-1, roadmap D3): the whiteboard-builder's, with what it is told of an earlier build that
failed, and visual-qa's on the builder's stills. The brief they name is pinned in test_whiteboard_brief.py, and the lane around
them in test_whiteboard_lane.py.

The texts below are what longform_graph.py made before the split. A path inside the project is written «DATA.md», and a {name}
is filled by `filled`. A prompt that changes on purpose changes here in the same commit.

Nothing real runs, and the made-up project is in pytest's temp folder: whiteboard_samples.py has the stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_whiteboard_prompts.py
"""
from __future__ import annotations

import re
import sys
from collections.abc import Mapping
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
from whiteboard_samples import PUBLIC, AgentCall, Judged, Outside, Row, row, run_lane, stand_in  # noqa: E402

BUILDER = """\
Build whiteboard beat {wid} for the longform-edited project `drawn-video` (folder `«.»`), exactly per `video-creation/skills/whiteboard-beat/whiteboard-beat.md` and your agent definition (read both first).
Brief (the window, the scene, the numbers allowed, the do-not-draw, the words with their times): `«assets/whiteboard/{wid}.brief.md»`. Word timings (the FINAL spine's Whisper words JSON, the cue source): `{words}`; the beat is {window} s on that spine (local 0 = {start}). Fact source: `«DATA.md»`.
Comp id EXACTLY `Sample{wid}`: write `{beats}/Sample{wid}.tsx` (export the component, FPS = 30, DUR = {frames}) and register it in `{root}` as `<Composition id="Sample{wid}" ... width={1920} height={1080} />`. Pen `{pen}`, canvas 1920x1080 (the full frame).
QA stills: at least 6 frames (`npx remotion still`, bundle / work dirs on C: (%TEMP%), NEVER D:, public dir `{public}`, NEVER the shared assets folder) written into `«_previews/qa/whiteboard/{wid}»` as `{wid}-f<frame>.png`, never into assets/. Write your CUES table (local s, spine s, the word, what draws) to `«assets/whiteboard/{wid}.cues.md»` (the edit-plan author hangs the draw-on SFX on it).
Do NOT render the clip (the graph renders it through chunked-render once visual-qa clears your stills). Other whiteboard beats of this video may already exist in {beats}/: reuse their kit objects, never edit their scene files. Never touch the spine, the transcript or a project document. Return the report your agent definition specifies."""

VISUAL_QA = """\
Visual QA of whiteboard beat {wid} for the longform-edited project `drawn-video` (folder `«.»`): STILLS from its Remotion scene `Sample{wid}`, BEFORE the clip is rendered. The contract is `video-creation/skills/whiteboard-beat/whiteboard-beat.md` (its Lessons section lists the defects a builder stops seeing) and `video-creation/whiteboard/whiteboard.md`. Pen `{pen}` (paper-pastel = paper + pencil-pastel strokes; neon-ink = black + gold glow), canvas 1920x1080, the brief `«assets/whiteboard/{wid}.brief.md»`. Open EVERY still and check: every label fully inside the canvas with margin; nothing overlapping; two words never read as one (word gaps); decimals legible; the ONLY numbers on screen are {numbers} (from DATA.md); no em dash; each object reads as what it is; draw order sane (no shadow or label before its object); the pen correct. Stills (the beat draws on, so early frames are partly drawn by design):
{stills}
Return your JSON verdict ({"assets": [{"path", "verdict": "PASS|FAIL", "defects": [], "fix": ""}]}) AND save it to EXACTLY `«_previews/qa/whiteboard/{wid}/VISUAL-QA.new.json»` with Bash (a quoted heredoc). Every still listed must appear with PASS or FAIL."""

THE_CLIP_FAILED = """
Your EARLIER build of these ids FAILED visual-qa. The failing files were moved aside; rebuild them with these defects fixed (this is the whole point of the rebuild):
- WB1: the label is cut off; two words read as one -> FIX: move it in"""

THE_STILLS_FAILED = """
Your previous build of this beat FAILED visual-qa on its stills; fix exactly these and re-shoot the stills:
"""


@pytest.fixture(autouse=True)
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    return stand_in(monkeypatch, tmp_path)


def filled(outside: Outside, text: str, values: Mapping[str, str]) -> str:
    """A prompt of this file with its values and its paths."""
    for name, value in values.items():
        text = text.replace(f"{{{name}}}", value)
    return re.sub("«(.+?)»", lambda path: str(outside.project / path[1]), text)


def to_the_builder(outside: Outside, told: str = "", wid: str = "WB1", **values: str) -> AgentCall:
    known = {"wid": wid, "words": "None", "window": "50.000-70.000", "start": "50.000", "frames": "600", "pen": "paper-pastel",
             "beats": outside.beats.as_posix(), "root": outside.root.as_posix(), "public": PUBLIC.as_posix()}
    return AgentCall("assets", "whiteboard-builder", filled(outside, BUILDER, {**known, **values}) + told,
                     f"agent-assets-whiteboard-{wid}-drawn-video.log")


def to_visual_qa(outside: Outside, wid: str = "WB1", frames: tuple[int, ...] = (0, 30, 60), **values: str) -> AgentCall:
    stills = "\n".join(f"- `«_previews/qa/whiteboard/{wid}/{wid}-f{n}.png»`" for n in frames)
    known = {"stills": stills, "wid": wid, "pen": "paper-pastel", "numbers": "none"}
    return AgentCall("assets", "visual-qa", filled(outside, VISUAL_QA, {**known, **values}),
                     f"agent-assets-wb-qa-{wid}-drawn-video.log")


# ── a first build ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_two_prompts_of_a_beat(outside: Outside) -> None:
    assert run_lane(outside, row()) == []
    assert outside.calls == [to_the_builder(outside), to_visual_qa(outside)]


def test_the_values_of_the_beat(outside: Outside) -> None:
    """Its words are named by their path, there or not."""
    words = outside.project / "spine" / "ALL.d.desilenced.medium-words.json"
    beat: Row = row("WB12", "12.3456", 28, pen="neon-ink", numbers=[21, "19%"])
    run_lane(outside, beat, words=words)
    assert outside.calls == [
        to_the_builder(outside, wid="WB12", words=str(words), window="12.346-28.000", start="12.346", frames="470",
                       pen="neon-ink"),
        to_visual_qa(outside, wid="WB12", pen="neon-ink", numbers="21, 19%")]


def test_each_beat_has_its_own(outside: Outside) -> None:
    run_lane(outside, row(), row("WB2", 70, 100.0))
    assert outside.calls == [
        to_the_builder(outside), to_visual_qa(outside),
        to_the_builder(outside, wid="WB2", window="70.000-100.000", start="70.000", frames="900"), to_visual_qa(outside, wid="WB2")]


# ── what the builder is told of an earlier build ────────────────────────────────────────────────────────────────────
def failed_clip() -> Row:
    """visual-qa's verdicts of the last run on the video's assets: this beat's clip failed, and another's."""
    return {"WB1.mid.png": {"path": "qa/WB1.mid.png", "verdict": "FAIL", "fix": "move it in",
                            "defects": ["the label is cut off", "two words read as one"]},
            "WB10.mid.png": {"path": "qa/WB10.mid.png", "verdict": "FAIL", "defects": ["empty"]}}


def test_the_clip_failed_the_common_visual_qa(outside: Outside) -> None:
    run_lane(outside, row(), prev=failed_clip())
    assert outside.calls == [to_the_builder(outside, THE_CLIP_FAILED), to_visual_qa(outside)]


def test_the_stills_failed(outside: Outside) -> None:
    """Every defect of every still, each in one line, the long ones cut. What the clip failed on is not said again."""
    outside.verdicts = [Judged({"WB1-f0.png": {"verdict": "FAIL", "defects": ["x" * 399, "yy"], "fix": "z" * 301},
                                "WB1-f30.png": {"verdict": None, "defects": None}, "WB1-f60.png": {"verdict": "pass"}})]
    run_lane(outside, row(), prev=failed_clip())
    told = f"- WB1-f0.png: {'x' * 399}; -> FIX: {'z' * 300}\n- WB1-f30.png:  -> FIX: "
    assert outside.calls == [to_the_builder(outside, THE_CLIP_FAILED), to_visual_qa(outside),
                             to_the_builder(outside, THE_STILLS_FAILED + told), to_visual_qa(outside)]


@pytest.mark.parametrize(("defects", "told"), [(["one", "two"], "- one\n- two"), ([], ""), (None, "")])
def test_the_stills_failed_in_an_earlier_run(outside: Outside, defects: list[str] | None, told: str) -> None:
    run_lane(outside, row())
    outside.save_verdict({**outside.verdict(), "pass": False, "defects": defects})
    outside.calls.clear()
    run_lane(outside, row())
    assert outside.calls == [to_the_builder(outside, THE_STILLS_FAILED + told), to_visual_qa(outside)]


def test_a_redo_tells_it_nothing(outside: Outside) -> None:
    run_lane(outside, row())
    outside.save_verdict({**outside.verdict(), "pass": False, "defects": ["one"]})
    outside.calls.clear()
    run_lane(outside, row(), redo=True)
    assert outside.calls == [to_the_builder(outside), to_visual_qa(outside)]
