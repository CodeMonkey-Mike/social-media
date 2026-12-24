"""Pins what the longform graph's assets node does around its builders, while longform_graph.py is split into one module per stage
(Mike's order D3-1, roadmap D3): what it stops at before them, a file they didn't make, the frames of the clips, visual-qa's look
at all of it with the PASSes that carry over, the VISUAL-QA.json it keeps, the files that failed, and each sentence it halts a
video with. Who is sent is pinned in test_asset_dispatch.py, and the prompts in test_asset_prompts.py.

Nothing real runs, and the made-up project is in pytest's temp folder: asset_factory_samples.py has the stand-ins. An agent they
are told nothing of does its work well.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_assets_node.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import longform_graph as G  # noqa: E402
from asset_factory_samples import (  # noqa: E402
    LENGTH, NAME, Frame, Judged, Outside, halted, ran, run_assets, saved, stand_in)
from asset_folders import ASSET_FOLDERS  # noqa: E402
from asset_samples import FILES, Plan, full_plan, verdict  # noqa: E402

THREE: Plan = {"envato_list": [{"n": 1}], "receipts": [{"id": "R1"}, {"id": "R2"}]}   # one clip and two pictures
RE_DRIVE = " (read graph/data/agent-assets-<builder>-<project>.log; a re-drive dispatches only the missing ids)"
MOVED = (" (moved {} failing file(s) to _previews/qa/rejected/: a re-drive rebuilds ONLY those, with these defects as "
         "feedback)")


@pytest.fixture(autouse=True)
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    return stand_in(monkeypatch, tmp_path)


def files_in(folder: Path) -> list[str]:
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file())


def fail(name: str, *defects: str) -> dict[str, object]:
    return {**verdict(name, "FAIL"), "defects": list(defects)}


# ── before the builders ─────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("stub", ["ok", "fail"])
def test_a_stub_reads_nothing(tmp_path: Path, outside: Outside, stub: str) -> None:
    update = G.assets({"project": "no-video", "project_dir": str(tmp_path / "no-video"), "stub": stub, "until": ""})
    assert "error" not in update and update.get("steps", {})["assets"]["status"] == "stub"
    assert not (tmp_path / "no-video").exists() and outside.specs == []


def test_a_project_without_a_plan(outside: Outside) -> None:
    assert halted(run_assets(outside)) == "assets: COVER-PLAN.json missing"
    assert not list(outside.project.iterdir())


def test_a_plan_that_asks_for_nothing(outside: Outside) -> None:
    """No folder is made for it."""
    outside.make({"envato_list": [], "cover_beats": [{"cover_type": "envato-video"}]})
    assert halted(run_assets(outside)) == "assets: the cover plan commits to no renderable assets"
    assert files_in(outside.project) == ["COVER-PLAN.json"] and not (outside.project / "assets").exists()


def test_a_folder_for_every_kind(outside: Outside) -> None:
    """They are there when the builders start."""
    folders: list[str] = []
    outside.while_building = lambda: folders.extend(sorted(p.name for p in (outside.project / "assets").iterdir()))
    outside.make(THREE)
    ran(run_assets(outside))
    assert folders == sorted([*ASSET_FOLDERS.values(), "slide-sources"])


@pytest.mark.parametrize(("text", "error"), [
    ("", json.JSONDecodeError), ("[]", AttributeError), ('{"receipts": [1]}', AttributeError),
    ('{"whiteboards": [{"tIn": "soon"}]}', ValueError)])
def test_a_malformed_plan(outside: Outside, text: str, error: type[Exception]) -> None:
    (outside.project / "COVER-PLAN.json").write_text(text, encoding="utf-8")
    with pytest.raises(error):
        run_assets(outside)
    assert files_in(outside.project) == ["COVER-PLAN.json"]


# ── files the builders didn't make ──────────────────────────────────────────────────────────────────────────────────
def test_a_file_that_is_still_missing(outside: Outside) -> None:
    """The builders in the plan's order, each once. visual-qa isn't asked, though other files are there."""
    outside.leaves = {ident: [] for ident in ("BR-10", "CLIP-1", "R2", "A1", "title-card-ch3", "WB1")}
    outside.make(full_plan())
    assert halted(run_assets(outside)) == (
        "assets: assets still missing after the builders ran: envato-sourcer: BR-10; receipt-capturer: R2, CLIP-1; "
        "chart-builder: A1; whiteboard-builder: WB1; slide-builder: title-card-ch3" + RE_DRIVE)
    assert outside.judged == [] and outside.commands == [] and not outside.verdicts.exists()


def test_a_file_of_another_type_or_name_is_none(outside: Outside) -> None:
    outside.leaves = {"BR-1": ["BR-1.png"], "R1": ["R10.png", "r1.png.txt"]}
    outside.make(THREE)
    assert "ran: envato-sourcer: BR-1; receipt-capturer: R1 (read" in halted(run_assets(outside))


@pytest.mark.parametrize(("problems", "told"), [
    ([], ""), (["WB1: no clip", "WB2: no pen"], " | whiteboard lane: WB1: no clip | WB2: no pen"),
    (["x" * 600, "y" * 600], f" | whiteboard lane: {'x' * 600} | {'y' * 97}")])
def test_the_lanes_problems_with_a_missing_file(outside: Outside, problems: list[str], told: str) -> None:
    """They are told whichever file is missing, 700 characters of them."""
    outside.leaves, outside.lane_problems = {"R1": []}, problems
    outside.make({**THREE, "whiteboards": full_plan()["whiteboards"]})
    assert halted(run_assets(outside)) == (
        "assets: assets still missing after the builders ran: receipt-capturer: R1" + told + RE_DRIVE)


def test_the_run_after_a_missing_file(outside: Outside) -> None:
    """Only that one is built, and every file goes to visual-qa, for the first time."""
    outside.leaves = {"R1": []}
    outside.make(THREE)
    halted(run_assets(outside))
    outside.leaves = {}
    assert ran(run_assets(outside)) == "3 asset id(s) built (1 builder(s) dispatched), visual-qa PASS on 3 file(s)"
    assert outside.names_shown() == ["BR-1.mid.png", "R1.png", "R2.png"]


# ── the frames of the clips ─────────────────────────────────────────────────────────────────────────────────────────
def test_the_two_commands_for_a_frame(outside: Outside) -> None:
    outside.lengths = {"BR-1.mp4": "12.3456\n"}
    outside.make(THREE)
    ran(run_assets(outside))
    clip = str(outside.project / "assets" / "vid" / "BR-1.mp4")
    assert outside.commands == [[*LENGTH, clip], ["ffmpeg", "-y", "-v", "error", "-ss", "6.173", "-i", clip, "-frames:v", "1",
                                                  str(outside.frame("BR-1"))]]


def test_a_clip_without_a_length(outside: Outside) -> None:
    """Its first picture is taken."""
    outside.lengths = {"BR-1.mp4": "N/A\n"}
    outside.make(THREE)
    ran(run_assets(outside))
    assert outside.commands[1][4:6] == ["-ss", "0.000"]


def test_every_clip_has_its_frame_made_on_every_run(outside: Outside) -> None:
    """In the plan's order, the ones that passed too, each before the next."""
    outside.make(full_plan(), FILES, [verdict(name) for name in FILES])
    ran(run_assets(outside))
    clips = ["BR-1.mp4", "BR-10-fog.mov", "IMG-1-desk-slowmo.mp4", "R1-scroll.webm", "CLIP-1-judge.mp4", "WB1.mp4"]
    asked = [Path(cmd[-1]).name if cmd[0] == "ffprobe" else Path(cmd[-1]).name.replace(".mid.png", " is taken")
             for cmd in outside.commands]
    assert asked == [said for clip in clips for said in (clip, f"{Path(clip).stem} is taken")]
    assert files_in(outside.project / "_previews") == sorted(f"qa/assets/{Path(clip).stem}.mid.png" for clip in clips)


@pytest.mark.parametrize("frame", [Frame(returncode=1), Frame(leaves=False), Frame(1, leaves=False)])
def test_a_clip_no_frame_can_be_made_of(outside: Outside, frame: Frame) -> None:
    """visual-qa is shown the clip itself, and an earlier PASS counts only under the clip's own name."""
    outside.frames = {"BR-1.mp4": frame}
    outside.make(THREE, ["vid/BR-1.mp4", "receipts/R1.png", "receipts/R2.png"], [
        verdict(name) for name in ("vid/BR-1.mp4", "receipts/R1.png", "receipts/R2.png")])
    ran(run_assets(outside))
    assert outside.shown() == [str(outside.project / "assets" / "vid" / "BR-1.mp4")]
    outside.judged.clear()
    ran(run_assets(outside))
    assert outside.judged == []


# ── visual-qa's look, and the verdicts that are kept ────────────────────────────────────────────────────────────────
def test_the_verdicts_that_are_kept(outside: Outside) -> None:
    """The last ones carried over in the plan's order, then the new ones. The file to the letter."""
    folder = outside.project.as_posix()
    outside.leaves = {"R2": ["R2-é.png"]}
    outside.make(THREE, ["vid/BR-1.mp4", "receipts/R1.png"], [
        verdict("receipts/R1.png"), {"path": "old/R9.png", "verdict": "FAIL"}, {**verdict("vid/BR-1.mp4", "pass"), "note": 7}])
    assert ran(run_assets(outside)) == "3 asset id(s) built (1 builder(s) dispatched), visual-qa PASS on 3 file(s)"
    text = """{
  "assets": [
    {
      "path": "_previews/qa/assets/BR-1.mid.png",
      "verdict": "pass",
      "note": 7
    },
    {
      "path": "C:/made-up/assets/receipts/R1.png",
      "verdict": "PASS"
    },
    {
      "path": "«/assets/receipts/R2-é.png",
      "verdict": "PASS",
      "defects": [],
      "fix": ""
    }
  ],
  "summary": {
    "checked": 3,
    "passed": 3,
    "failed": 0,
    "carried_over": 2,
    "fresh": 1
  },
  "must_fix": []
}"""
    kept = outside.verdicts.read_bytes().decode("utf-8").replace("\\\\", "/")
    assert kept == text.replace("«", folder).replace("\n", os.linesep)
    assert files_in(outside.project) == sorted([
        "COVER-PLAN.json", "assets/VISUAL-QA.json", "assets/vid/BR-1.mp4", "assets/receipts/R1.png", "assets/receipts/R2-é.png",
        "_previews/qa/assets/BR-1.mid.png"])


def test_only_files_without_a_pass_are_shown(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    """In the plan's order, and what is printed of them."""
    outside.make(full_plan(), FILES, [verdict(name) for name in FILES if not name.startswith(("vid/BR-10", "charts/A1-m"))]
                 + [fail("receipts/R1.png")])
    ran(run_assets(outside))
    assert outside.names_shown() == ["BR-10-fog.mid.png", "R1.png", "A1-mid.png"]
    assert "[longform] assets: visual-qa on 3 file(s) (12 prior PASS carried over)\n" in capsys.readouterr().out
    assert saved(outside.verdicts)["summary"] == {"checked": 15, "passed": 15, "failed": 0, "carried_over": 12, "fresh": 3}


def test_an_entry_nobody_asked_for(outside: Outside) -> None:
    """A newer look counts over the PASS that carried over, in its place. One on a file that isn't there halts nothing."""
    outside.make(THREE, ["vid/BR-1.mp4", "receipts/R1.png"], [verdict("receipts/R1.png"), verdict("vid/BR-1.mp4")])
    outside.verdict = Judged(more=[verdict("receipts/R1.png", "pass"), fail("receipts/R9.png", "gone")])
    assert ran(run_assets(outside)) == "3 asset id(s) built (1 builder(s) dispatched), visual-qa PASS on 4 file(s)"
    kept = saved(outside.verdicts)
    assert [(Path(a["path"]).name, a["verdict"]) for a in kept["assets"]] == [
        ("BR-1.mid.png", "PASS"), ("R1.png", "pass"), ("R2.png", "PASS"), ("R9.png", "FAIL")]
    assert kept["summary"] == {"checked": 4, "passed": 3, "failed": 1, "carried_over": 2, "fresh": 3}
    assert kept["must_fix"] == ["C:/made-up/assets/receipts/R9.png"]


def test_a_fail_nobody_asked_for(outside: Outside) -> None:
    """On a file of this round that had passed: it halts the video."""
    outside.make(THREE, ["vid/BR-1.mp4", "receipts/R1.png"], [verdict("receipts/R1.png"), verdict("vid/BR-1.mp4")])
    outside.verdict = Judged(more=[fail("receipts/R1.png", "cut off")])
    assert halted(run_assets(outside)) == "assets: visual-qa FAILED 1 asset(s): R1.png: cut off" + MOVED.format(1)


def test_a_file_visual_qa_says_nothing_of(outside: Outside) -> None:
    """As it is today: it stops nothing here (verify_assets does), and the next run shows it again."""
    outside.make(THREE)
    outside.verdict = Judged(unseen={"R1.png"})
    assert ran(run_assets(outside)).endswith("visual-qa PASS on 2 file(s)")
    outside.verdict = Judged()
    assert ran(run_assets(outside)).endswith("visual-qa PASS on 3 file(s)")
    assert outside.names_shown() == ["R1.png"]


def test_a_file_of_two_ids(outside: Outside) -> None:
    """As it is today: its frame is made twice, its line stands twice, and its PASS is carried twice."""
    plan: Plan = {"envato_list": [{"n": 1}, {"n": "1-b"}], "receipts": [{"id": "R1"}]}
    outside.make(plan, ["vid/BR-1-b.mp4"])
    assert ran(run_assets(outside)).endswith("visual-qa PASS on 2 file(s)")
    assert outside.names_shown() == ["BR-1-b.mid.png", "BR-1-b.mid.png", "R1.png"] and len(outside.commands) == 4
    (outside.project / "assets" / "receipts" / "R1.png").rename(outside.project / "assets" / "receipts" / "R1-b.png")
    ran(run_assets(outside))
    assert saved(outside.verdicts)["summary"] == {"checked": 2, "passed": 2, "failed": 0, "carried_over": 2, "fresh": 1}


def test_a_file_built_again_under_the_name_of_a_pass(outside: Outside) -> None:
    """As it is today: the PASS of the old file counts for the new one, and visual-qa isn't shown it."""
    outside.make(THREE, ["vid/BR-1.mp4", "receipts/R2.png"], [
        verdict(name) for name in ("vid/BR-1.mp4", "receipts/R1.png", "receipts/R2.png")])
    assert ran(run_assets(outside)) == "3 asset id(s) built (1 builder(s) dispatched), visual-qa PASS on 3 file(s)"
    assert outside.judged == []


# ── an answer that can't be used ────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("says", ["I could not open them.", '```json\n{"assets": []}\n```', '{"verdict": "PASS"}'])
def test_no_usable_answer(outside: Outside, says: str) -> None:
    """The old verdicts stay as they were."""
    outside.make(THREE, ["receipts/R1.png"], [verdict("receipts/R1.png")])
    before = outside.verdicts.read_bytes()
    outside.verdict = Judged(says="." * 1500 + says, returncode=4)
    assert halted(run_assets(outside)) == (
        "assets: visual-qa returned no usable verdict JSON (rc 4)\n" + ("." * 1500 + says)[-1500:])
    assert outside.verdicts.read_bytes() == before and files_in(outside.project / "assets") == [
        "VISUAL-QA.json", "receipts/R1.png", "receipts/R2.png", "vid/BR-1.mp4"]


def test_an_answer_visual_qa_only_said(outside: Outside) -> None:
    said = json.dumps({"assets": [verdict(name) for name in ("vid/BR-1.mp4", "receipts/R1.png", "receipts/R2.png")]})
    outside.make(THREE)
    outside.verdict = Judged(says=f"Here it is:\n```json\n{said}\n```\n", returncode=1)
    assert ran(run_assets(outside)).endswith("visual-qa PASS on 3 file(s)")
    assert files_in(outside.project / "assets") == ["VISUAL-QA.json", "receipts/R1.png", "receipts/R2.png", "vid/BR-1.mp4"]


def test_an_old_answer_is_no_answer(outside: Outside) -> None:
    """What a run that was stopped had left: the stand-in is not started before it is gone."""
    outside.make(THREE)
    old = outside.project / "assets" / "VISUAL-QA.new.json"
    old.parent.mkdir()
    old.write_text(json.dumps({"assets": [verdict("receipts/R1.png")]}), encoding="utf-8")
    outside.verdict = Judged(says="Nothing.")
    assert "no usable verdict JSON (rc 0)\nNothing." in halted(run_assets(outside))
    assert not old.exists()


@pytest.mark.parametrize(("entry", "error"), [("R1.png", AttributeError), ({"path": None}, TypeError), ({"path": 7}, TypeError)])
def test_a_malformed_entry(outside: Outside, entry: object, error: type[Exception]) -> None:
    """The answer stays there, and no verdict is kept."""
    outside.make(THREE)
    outside.verdict = Judged(more=[entry])
    with pytest.raises(error):
        run_assets(outside)
    assert (outside.project / "assets" / "VISUAL-QA.new.json").is_file() and not outside.verdicts.exists()


# ── files that fail ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_clip_and_a_picture_that_fail(outside: Outside) -> None:
    """The clip is judged by its frame. Both are moved aside, and the next run builds only them."""
    outside.make(THREE)
    outside.verdict = Judged({"BR-1.mid.png": {"verdict": "FAIL", "defects": ["a watermark", "x" * 140]},
                              "R2.png": {"verdict": None, "defects": None}})
    assert halted(run_assets(outside)) == (
        f"assets: visual-qa FAILED 2 asset(s): BR-1.mid.png: a watermark, {'x' * 127}; R2.png: " + MOVED.format(2))
    assert files_in(outside.project / "_previews" / "qa" / "rejected") == ["BR-1.mp4", "R2.png"]
    assert files_in(outside.project / "assets") == ["VISUAL-QA.json", "receipts/R1.png"]
    assert saved(outside.verdicts)["must_fix"] == [str(outside.frame("BR-1")), str(outside.project / "assets/receipts/R2.png")]
    outside.verdict = Judged()
    outside.specs.clear()
    assert ran(run_assets(outside)) == "3 asset id(s) built (2 builder(s) dispatched), visual-qa PASS on 3 file(s)"
    assert [spec.builder for spec in outside.specs] == ["envato-sourcer", "receipt-capturer"]
    assert outside.names_shown() == ["BR-1.mid.png", "R2.png"]


def test_eight_fails_are_told_and_all_are_counted(outside: Outside) -> None:
    ids = [f"R{number}" for number in range(1, 11)]
    outside.make({"receipts": [{"id": ident} for ident in ids]})
    outside.verdict = Judged({f"{ident}.png": {"verdict": "FAIL", "defects": [f"{ident} is dark"]} for ident in ids})
    told = "; ".join(f"{ident}.png: {ident} is dark" for ident in ids[:8])
    assert halted(run_assets(outside)) == f"assets: visual-qa FAILED 10 asset(s): {told}" + MOVED.format(10)
    assert len(files_in(outside.project / "_previews" / "qa" / "rejected")) == 10


def test_a_second_reject_of_the_same_name(outside: Outside) -> None:
    outside.make(THREE)
    outside.verdict = Judged({"R1.png": {"verdict": "FAIL"}})
    for _ in range(2):
        halted(run_assets(outside))
    assert files_in(outside.project / "_previews" / "qa" / "rejected") == ["R1.png", "R1.try2.png"]


def test_the_verdict_on_the_disk_counts_when_nothing_is_judged(outside: Outside) -> None:
    """As it is today: the last entry of a name carries over, and then the first one, a FAIL, halts the video."""
    names = ("vid/BR-1.mp4", "receipts/R1.png", "receipts/R2.png")
    outside.make(THREE, names, [fail("receipts/R1.png", "old"), *map(verdict, names)])
    before = outside.verdicts.read_bytes()
    assert halted(run_assets(outside)) == "assets: visual-qa FAILED 1 asset(s): R1.png: old" + MOVED.format(1)
    assert outside.judged == [] and outside.verdicts.read_bytes() == before


def test_a_fail_whose_defects_are_no_words(outside: Outside) -> None:
    """The node crashes on its message, after the file was moved."""
    outside.make(THREE)
    outside.verdict = Judged({"R1.png": {"verdict": "FAIL", "defects": [1]}})
    with pytest.raises(TypeError):
        run_assets(outside)
    assert files_in(outside.project / "_previews" / "qa" / "rejected") == ["R1.png"]


def test_the_name_of_the_project_is_in_the_logs(outside: Outside) -> None:
    outside.make(THREE)
    ran(run_assets(outside))
    assert [call.log_name for call in outside.judged] == [f"agent-assets-visual-qa-{NAME}.log"]
    assert (outside.judged[0].node, outside.judged[0].agent) == ("assets", "visual-qa")
