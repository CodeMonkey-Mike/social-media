"""Pins the longform graph's whiteboard lane, which has each whiteboard beat of a video built, judged and rendered, while
longform_graph.py is split into one module per stage (Mike's order D3-1, roadmap D3): when the builder is started and when what
an earlier run left is taken, the two rounds with visual-qa, the render with its check, each problem in its words, the printed
lines, the files left behind, and the order of all that. The brief is pinned in test_whiteboard_brief.py, and the two prompts
in test_whiteboard_prompts.py.

Nothing real runs, and the made-up project and Remotion repo are in pytest's temp folder: whiteboard_samples.py has the
stand-ins. A beat they are told nothing of goes well: three stills, a PASS, a clip of the right length.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_whiteboard_lane.py
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
from whiteboard_samples import (  # noqa: E402
    CHUNKED, PUBLIC, SCENE, Built, Judged, Outside, Process, Rendered, Row, entry, row, run_lane, stand_in, timeless)

BUILD, JUDGE = "whiteboard-builder WB1, 0 still(s) there", "visual-qa WB1, 3 still(s) there"
RENDER = ["render WB1.mp4", "frames of WB1.mp4"]
STILLS = ["WB1-f0.png", "WB1-f30.png", "WB1-f60.png"]
CLIPPED = Judged({"WB1-f30.png": {"verdict": "FAIL", "defects": ["the label is clipped"], "fix": "move it in"}})
CLIPPED_DEFECT = "WB1-f30.png: the label is clipped -> FIX: move it in"
UNUSABLE = Judged(says="I could not open them.", returncode=1)
NO_COMP = "WB1: the builder left no registered comp SampleWB1 (SampleWB1.tsx / Root.tsx)"
STILL_FAIL = "WB1: stills still FAIL visual-qa after one rebuild: "
CLIP_FAILED: Row = {"WB1.mid.png": {"path": "WB1.mid.png", "verdict": "FAIL", "defects": ["empty"], "fix": ""}}


@pytest.fixture(autouse=True)
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    return stand_in(monkeypatch, tmp_path)


def hash_of(scene: str) -> str:
    return hashlib.sha256(scene.encode()).hexdigest()[:16]


def passed(scene: str = SCENE) -> Row:
    """The verdict on three good stills of this scene."""
    return {"comp_sha": hash_of(scene), "pass": True, "defects": [], "assets": [entry(name) for name in STILLS]}


def made_before(outside: Outside, verdict: Row | None = None) -> None:
    """What an earlier run left of WB1: a build with its stills, and visual-qa's verdict on them."""
    outside.leave(Built())
    outside.save_verdict({**(verdict or passed()), "at": "2026-12-01T10:00:00"})


def clip(outside: Outside, wid: str = "WB1") -> Path:
    return outside.project / "assets" / "whiteboard" / f"{wid}.mp4"


def files_in(folder: Path) -> list[str]:
    """Every file under it, the time in a folder's name masked."""
    names = [p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()]
    return sorted(re.sub(r"_old-\d{8}-\d{6}/", "_old-TIME/", name) for name in names)


# ── a beat that goes well ───────────────────────────────────────────────────────────────────────────────────────────
def test_a_new_beat_is_built_judged_and_rendered(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    assert run_lane(outside, row()) == []
    assert outside.asked == [BUILD, JUDGE, *RENDER]
    assert capsys.readouterr().out == (
        "[longform] assets: whiteboard-builder WB1 exit 0\n[longform] assets: visual-qa on WB1's 3 still(s)\n"
        f"[longform] assets: rendering WB1 (SampleWB1, 600 frames) -> {clip(outside)}\nchunk 1 of 1\n")
    qa = "_previews/qa/whiteboard/WB1/"
    assert files_in(outside.project) == sorted([f"{qa}VISUAL-QA.json", *(qa + s for s in STILLS), f"{qa}render.json",
                                                "assets/whiteboard/WB1.brief.md", "assets/whiteboard/WB1.mp4"])
    assert outside.verdict() == passed()
    assert timeless(outside.qa_dir() / "render.json") == {"comp": "SampleWB1", "comp_sha": hash_of(SCENE), "frames": 600,
                                                          "out": str(clip(outside))}


def test_the_command_of_the_render(outside: Outside) -> None:
    run_lane(outside, row())
    assert outside.commands == [[
        sys.executable, "-u", str(CHUNKED), "--comp", "SampleWB1", "--out", str(clip(outside)), "--public-dir", str(PUBLIC),
        "--crf", "18", "--no-audio", "--label", "drawn-video-wb-WB1"]]


def test_a_lane_without_a_beat(outside: Outside) -> None:
    assert run_lane(outside) == []
    assert outside.asked == [] and not list(outside.project.iterdir())


# ── what an earlier run left ────────────────────────────────────────────────────────────────────────────────────────
def test_a_beat_that_passed_before_is_only_rendered(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    made_before(outside)
    kept = (outside.qa_dir() / "VISUAL-QA.json").read_bytes()
    assert run_lane(outside, row()) == []
    assert outside.asked == RENDER
    assert capsys.readouterr().out.startswith("[longform] assets: rendering WB1 (SampleWB1, 600 frames) -> ")
    assert (outside.qa_dir() / "VISUAL-QA.json").read_bytes() == kept


def test_a_scene_that_changed_is_judged_again(outside: Outside) -> None:
    made_before(outside)
    outside.scene().write_text("another scene", encoding="utf-8")
    assert run_lane(outside, row()) == []
    assert outside.asked == [JUDGE, *RENDER]
    assert outside.verdict() == passed("another scene")


@pytest.mark.parametrize("text", ["", "[]", "null", '"PASS"'])
def test_a_verdict_that_cant_be_read_doesnt_count(outside: Outside, text: str) -> None:
    made_before(outside)
    (outside.qa_dir() / "VISUAL-QA.json").write_text(text, encoding="utf-8")
    assert run_lane(outside, row()) == []
    assert outside.asked == [JUDGE, *RENDER]


def test_a_beat_that_failed_before_is_built_again(outside: Outside) -> None:
    made_before(outside, {**passed(), "pass": False, "defects": [CLIPPED_DEFECT]})
    outside.builds = [Built("a better scene", stills=4)]
    assert run_lane(outside, row()) == []
    assert outside.asked == [BUILD, "visual-qa WB1, 4 still(s) there", *RENDER]
    assert outside.verdict()["comp_sha"] == hash_of("a better scene")


@pytest.mark.parametrize("gone", ["scene", "root", "name", "stills"])
def test_a_beat_with_something_gone_is_built_again(outside: Outside, gone: str) -> None:
    made_before(outside)
    if gone == "scene":
        outside.scene().unlink()
    elif gone == "root":
        outside.root.unlink()
    elif gone == "name":
        outside.root.write_text('<Composition id="SampleWB10" /> <Composition id={"SampleWB1"} />', encoding="utf-8")
    else:
        for still in STILLS:
            (outside.qa_dir() / still).unlink()
    assert run_lane(outside, row()) == []
    assert outside.asked == [BUILD, JUDGE, *RENDER]


@pytest.mark.parametrize("name", ['id="SampleWB1"', "id='SampleWB1'", "id={'SampleWB1'}"])
def test_the_ways_a_scene_is_named_in_root(outside: Outside, name: str) -> None:
    made_before(outside)
    outside.root.write_bytes(f"<Composition {name} /> caf\xe9".encode("latin-1"))   # one letter that is no UTF-8
    assert run_lane(outside, row()) == []
    assert outside.asked == RENDER


def test_the_old_stills_are_set_aside_before_a_build(outside: Outside) -> None:
    made_before(outside)
    (outside.qa_dir() / "a-folder.png").mkdir()    # no still
    (outside.qa_dir() / "notes.txt").write_text("not a still", encoding="utf-8")
    outside.scene().unlink()
    assert run_lane(outside, row()) == []
    assert files_in(outside.qa_dir()) == sorted([*STILLS, "VISUAL-QA.json", "notes.txt", "render.json",
                                                 *(f"_old-TIME/{still}" for still in STILLS)])


def test_a_folder_named_like_a_still_is_none(outside: Outside) -> None:
    """It isn't counted, and it stays where it is when the old stills are set aside."""
    made_before(outside)
    folder = outside.qa_dir() / "WB1-f90.png"
    folder.mkdir()
    outside.scene().unlink()
    outside.builds = [Built(stills=2)]
    assert run_lane(outside, row()) == [
        f"WB1: the builder wrote 2 QA still(s) into {outside.qa_dir()} (at least 3 needed)"]
    assert folder.is_dir()


def test_an_answer_of_an_earlier_run_isnt_taken_for_a_new_one(outside: Outside) -> None:
    """That run stopped once visual-qa had said PASS, before the lane made a verdict of it. This time visual-qa gives no answer
    that can be used, and the old one is cleared before it starts."""
    outside.leave(Built())
    (outside.qa_dir() / "VISUAL-QA.new.json").write_text(json.dumps({"assets": passed()["assets"]}), encoding="utf-8")
    outside.verdicts = [UNUSABLE, UNUSABLE]
    assert run_lane(outside, row()) == [STILL_FAIL + "visual-qa returned no usable verdict (rc 1)"]
    assert outside.asked == [JUDGE, JUDGE]
    assert files_in(outside.qa_dir()) == STILLS


# ── a build that is asked for ───────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("why", ["the clip failed the common visual-qa", "--redo"])
def test_a_build_that_is_asked_for(outside: Outside, why: str) -> None:
    """All of the last run is there, and it passed."""
    made_before(outside)
    assert run_lane(outside, row(), redo=why == "--redo", prev={} if why == "--redo" else CLIP_FAILED) == []
    assert outside.asked == [BUILD, JUDGE, *RENDER]


def test_a_redo_builds_a_beat_once(outside: Outside) -> None:
    """The second round has no verdict to go by, so visual-qa looks again at the same stills."""
    outside.verdicts = [UNUSABLE]
    assert run_lane(outside, row(), redo=True) == []
    assert outside.asked == [BUILD, JUDGE, JUDGE, *RENDER]


def test_an_old_verdict_counts_again_in_the_second_round(outside: Outside) -> None:
    """As it is today: the builder left the scene as it was, so the PASS of the last run is found for it."""
    made_before(outside)
    outside.verdicts = [UNUSABLE]
    assert run_lane(outside, row(), redo=True) == []
    assert outside.asked == [BUILD, JUDGE, *RENDER]


# ── a builder that leaves too little ────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("built", [Built(scene=None), Built(registered=False), Built(scene=None, registered=False, stills=0)])
def test_the_builder_leaves_no_comp(outside: Outside, built: Built, capsys: pytest.CaptureFixture[str]) -> None:
    outside.builds = [built._replace(returncode=3)]
    assert run_lane(outside, row()) == [NO_COMP]
    assert outside.asked == [BUILD]
    assert capsys.readouterr().out == "[longform] assets: whiteboard-builder WB1 exit 3\n"


def test_the_builder_leaves_two_stills(outside: Outside) -> None:
    outside.builds = [Built(stills=2)]
    assert run_lane(outside, row()) == [
        f"WB1: the builder wrote 2 QA still(s) into {outside.qa_dir()} (at least 3 needed)"]
    assert outside.asked == [BUILD]


def test_two_stills_are_enough_without_a_build(outside: Outside) -> None:
    """As it is today: they are counted after a build only, so the next run takes what the last one refused."""
    outside.leave(Built(stills=2))
    assert run_lane(outside, row()) == []
    assert outside.asked == ["visual-qa WB1, 2 still(s) there", *RENDER]


# ── stills that fail ────────────────────────────────────────────────────────────────────────────────────────────────
def test_stills_that_fail_are_built_once_more(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    outside.verdicts = [CLIPPED]
    assert run_lane(outside, row()) == []
    assert outside.asked == [BUILD, JUDGE, BUILD, JUDGE, *RENDER]
    assert outside.verdict() == passed()
    assert capsys.readouterr().out.splitlines()[2:4] == ["[longform] assets: whiteboard-builder WB1 exit 0",
                                                         "[longform] assets: visual-qa on WB1's 3 still(s)"]


def test_stills_that_fail_twice(outside: Outside) -> None:
    both = Judged({still: {"verdict": "FAIL", "defects": ["x" * 380]} for still in STILLS[:2]})
    outside.verdicts = [CLIPPED, both]
    defects = [f"{still}: {'x' * 380} -> FIX: " for still in STILLS[:2]]
    assert run_lane(outside, row()) == [STILL_FAIL + " | ".join(defects)[:500]]
    assert outside.asked == [BUILD, JUDGE, BUILD, JUDGE]
    assert outside.verdict() == {
        "comp_sha": hash_of(SCENE), "pass": False, "defects": defects,
        "assets": [*(entry(still, verdict="FAIL", defects=["x" * 380]) for still in STILLS[:2]), entry(STILLS[2])]}
    assert not clip(outside).exists() and not (outside.qa_dir() / "render.json").exists()


def test_the_run_after_stills_that_failed_twice(outside: Outside) -> None:
    outside.verdicts = [CLIPPED, CLIPPED]
    assert run_lane(outside, row()) == [STILL_FAIL + CLIPPED_DEFECT]
    outside.asked.clear()
    assert run_lane(outside, row()) == []
    assert outside.asked == [BUILD, JUDGE, *RENDER]


def test_a_still_visual_qa_never_opened(outside: Outside) -> None:
    outside.verdicts = [CLIPPED, Judged(unseen={"WB1-f0.png", "WB1-f60.png"})]
    never = [f"{still}: never opened by visual-qa" for still in (STILLS[0], STILLS[2])]
    assert run_lane(outside, row()) == [STILL_FAIL + " | ".join(never)]
    assert outside.verdict() == {"comp_sha": hash_of(SCENE), "pass": False, "defects": never, "assets": [entry(STILLS[1])]}


@pytest.mark.parametrize("answer", [UNUSABLE, Judged(says='```json\n{"assets": []}\n```', returncode=1)])
def test_a_verdict_that_cant_be_used_is_asked_for_again(outside: Outside, answer: Judged) -> None:
    """No builder starts for it, and it isn't kept."""
    outside.verdicts = [answer, answer]
    assert run_lane(outside, row()) == [STILL_FAIL + "visual-qa returned no usable verdict (rc 1)"]
    assert outside.asked == [BUILD, JUDGE, JUDGE]
    assert files_in(outside.qa_dir()) == STILLS
    assert run_lane(outside, row()) == []


def test_a_verdict_visual_qa_only_said(outside: Outside) -> None:
    said = '{"assets": [' + ", ".join(f'{{"path": "C:/x/{still}", "verdict": "Pass"}}' for still in STILLS) + "]}"
    outside.verdicts = [Judged(says=f"Here it is:\n```json\n{said}\n```\n", returncode=1)]
    assert run_lane(outside, row()) == []
    assert outside.asked == [BUILD, JUDGE, *RENDER]
    assert outside.verdict()["assets"][0] == {"path": "C:/x/WB1-f0.png", "verdict": "Pass"}
    assert not (outside.qa_dir() / "VISUAL-QA.new.json").exists()


def test_a_scene_that_changes_while_visual_qa_looks(outside: Outside) -> None:
    """Its FAIL was on another scene, so it is judged again as it is, without a build."""
    outside.verdicts = [CLIPPED._replace(meanwhile=lambda: outside.scene().write_text("mended", encoding="utf-8"))]
    assert run_lane(outside, row()) == []
    assert outside.asked == [BUILD, JUDGE, JUDGE, *RENDER]
    assert outside.verdict() == passed("mended")


def test_a_scene_that_goes_while_visual_qa_looks(outside: Outside) -> None:
    """The builder is started for that, and is told what visual-qa has just said all the same."""
    outside.verdicts = [CLIPPED._replace(meanwhile=lambda: outside.scene().unlink())]
    assert run_lane(outside, row()) == []
    assert outside.asked == [BUILD, JUDGE, BUILD, JUDGE, *RENDER]
    assert outside.calls[2].prompt.endswith(f"re-shoot the stills:\n- {CLIPPED_DEFECT}")


# ── the render ──────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("rendered", [Rendered(returncode=3), Rendered(clip=False), Rendered(returncode=3, clip=False)])
def test_a_render_that_fails(outside: Outside, rendered: Rendered) -> None:
    """The clip is left where it is, and isn't measured."""
    outside.renders = [rendered]
    assert run_lane(outside, row()) == [
        f"WB1: chunked-render failed (rc {rendered.returncode}; a re-drive resumes its chunks)"]
    assert outside.asked == [BUILD, JUDGE, RENDER[0]]
    assert clip(outside).exists() == rendered.clip and not (outside.qa_dir() / "render.json").exists()


def test_a_scene_that_changes_during_its_render(outside: Outside, monkeypatch: pytest.MonkeyPatch) -> None:
    """The record of the render has the scene as it is afterwards, and the verdict stays the one on the scene as it was."""
    def popen(cmd: list[str], **options: object) -> Process:
        outside.scene().write_text("mended", encoding="utf-8")
        return outside.popen(cmd, **options)

    monkeypatch.setattr(subprocess, "Popen", popen)
    assert run_lane(outside, row()) == []
    assert outside.asked == [BUILD, JUDGE, *RENDER]
    assert timeless(outside.qa_dir() / "render.json")["comp_sha"] == hash_of("mended")
    assert outside.verdict() == passed()


@pytest.mark.parametrize("frames", ["599\n", "601\n"])
def test_a_clip_one_picture_off(outside: Outside, frames: str) -> None:
    outside.renders = [Rendered(frames)]
    assert run_lane(outside, row()) == []
    assert timeless(outside.qa_dir() / "render.json")["frames"] == int(frames)


@pytest.mark.parametrize(("frames", "got"), [("598\n", "598"), ("602\n", "602"), ("N/A\n", "None"), ("", "None")])
def test_a_clip_of_the_wrong_length_is_moved_away(outside: Outside, frames: str, got: str) -> None:
    outside.renders = [Rendered(frames)]
    assert run_lane(outside, row()) == [
        f"WB1: rendered {got} frames, the window is 600 (SampleWB1's DUR must be round((out - in) * 30))"]
    rejected = outside.project / "_previews" / "qa" / "rejected"
    assert files_in(rejected) == [f"WB1.frames{got}.mp4"] and not clip(outside).exists()
    assert not (outside.qa_dir() / "render.json").exists()


def test_a_second_clip_of_the_same_wrong_length(outside: Outside) -> None:
    """As it is today: it takes the place of the first."""
    rejected = outside.project / "_previews" / "qa" / "rejected" / "WB1.frames598.mp4"
    rejected.parent.mkdir(parents=True)
    rejected.write_text("the first", encoding="utf-8")
    outside.renders = [Rendered("598\n")]
    assert len(run_lane(outside, row())) == 1
    assert rejected.read_text(encoding="utf-8") == "the clip" and not clip(outside).exists()


# ── more than one beat ──────────────────────────────────────────────────────────────────────────────────────────────
def test_a_beat_that_fails_leaves_the_next_one_its_turn(outside: Outside) -> None:
    outside.builds, outside.renders = [Built(scene=None)], [Rendered("900\n"), Rendered("7\n")]
    assert run_lane(outside, row(), row("WB2", 70, 100), row("WB3", 100, 120)) == [
        NO_COMP, "WB3: rendered 7 frames, the window is 600 (SampleWB3's DUR must be round((out - in) * 30))"]
    assert outside.asked == [BUILD, *(line.replace("WB1", wid) for wid in ("WB2", "WB3") for line in (BUILD, JUDGE, *RENDER))]


def test_a_redo_and_a_failed_clip_are_each_beats_own(outside: Outside) -> None:
    """visual-qa failed the clip of WB1, so WB1 is built again. WB2 is as good as it was."""
    made_before(outside)
    outside.leave(Built(), "WB2")
    outside.save_verdict({**passed(), "at": "2026-12-01T10:00:00"}, "WB2")
    outside.renders = [Rendered(), Rendered("900\n")] * 2
    assert run_lane(outside, row(), row("WB2", 70, 100), prev=CLIP_FAILED) == []
    in_wb2 = [line.replace("WB1", "WB2") for line in (BUILD, JUDGE, *RENDER)]
    assert outside.asked == [BUILD, JUDGE, *RENDER, *in_wb2[2:]]
    outside.asked.clear()
    assert run_lane(outside, row(), row("WB2", 70, 100), redo=True) == []
    assert outside.asked == [BUILD, JUDGE, *RENDER, *in_wb2]
