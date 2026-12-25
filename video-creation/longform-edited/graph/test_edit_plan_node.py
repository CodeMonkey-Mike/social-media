"""Pins what the longform graph's edit_plan node does around its agent, while longform_graph.py is split into one module per
stage (Mike's order D3-1, roadmap D3): when it sends the edit-plan-author and when it takes the two documents on the disk, the
two scripts before the author, what counts as a document, the lint after it, what it prints, and each sentence it halts a video
with. The prompt is pinned in test_edit_plan_prompt.py.

Nothing real runs, and the made-up project is in pytest's temp folder: blueprint_samples.py has the stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_edit_plan_node.py
"""
from __future__ import annotations

import sys
from collections.abc import Iterator, Mapping
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from blueprint_samples import (  # noqa: E402
    BLUEPRINT, SAYS, SHORTEST, SPINE, TRACK, Outside, files, halted, no_heartbeat, put, stand_in, step)
from test_music_plan_node import run_state  # noqa: E402

DOCUMENTS = ("EDIT-PLAN.md", "CUE-SHEET.md")
WRITTEN = ("ran", "EDIT-PLAN.md (42 events) + CUE-SHEET.md written, lint PASS (3 warning(s))")
MEASURED = f"length of {SPINE}"
WITH_THE_AUTHOR = [MEASURED, "list_face_joins.py", "gen_editplan.py", "edit-plan-author", "lint_edit_plan.py"]
FAILS_ITS_LINT = ("EDIT-PLAN.md / CUE-SHEET.md fail lint_edit_plan.py (see FAIL lines above; fix and re-drive, --redo edit_plan "
                  "re-runs the author)")


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path)
    assert no_heartbeat(), "the node wrote the real dashboard heartbeat"


def commands(project: Path, scope: str = "ALL", duration: tuple[str, ...] = ("--duration", "70.042")) -> list[list[str]]:
    """The node's three, in order."""
    before = [[sys.executable, "-u", str(script), str(project), "--scope", scope]
              for script in (TRACK / "scripts" / "list_face_joins.py", BLUEPRINT / "gen_editplan.py")]
    return [*before, [sys.executable, "-u", str(BLUEPRINT / "lint_edit_plan.py"), str(project), *duration]]


# ── when the author is sent ─────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("stub", ["ok", "fail"])
def test_a_stub_reads_nothing(tmp_path: Path, outside: Outside, stub: str) -> None:
    update = G.edit_plan({"project": "no-video", "project_dir": str(tmp_path / "no-video"), "stub": stub, "until": ""})
    assert step(update, "edit_plan") == ("stub", "")
    assert outside.asked == []


def test_the_author_writes_the_two_documents(outside: Outside) -> None:
    assert step(G.edit_plan(run_state(outside.project)), "edit_plan") == WRITTEN
    assert outside.asked == WITH_THE_AUTHOR
    assert outside.commands == commands(outside.project)
    assert files(outside.project) == {SPINE: "", **dict.fromkeys(DOCUMENTS, SHORTEST)}   # the node itself writes nothing


def test_documents_on_the_disk_need_no_author(outside: Outside) -> None:
    """The spine is measured all the same, no script runs before the lint, and nobody asks how long a document is."""
    for document in DOCUMENTS:
        put(outside.project, document, "short")
    before = files(outside.project)
    state = run_state(outside.project, "transitions")   # another node's --redo
    assert step(G.edit_plan(state), "edit_plan") == WRITTEN
    assert outside.asked == [MEASURED, "lint_edit_plan.py"]
    assert outside.commands == commands(outside.project)[2:]
    assert files(outside.project) == before


@pytest.mark.parametrize("there", DOCUMENTS)
def test_one_document_alone_is_not_enough(outside: Outside, there: str) -> None:
    put(outside.project, there, SHORTEST + " of before")
    assert step(G.edit_plan(run_state(outside.project)), "edit_plan") == WRITTEN
    assert outside.asked == WITH_THE_AUTHOR


def test_redo_sends_the_author(outside: Outside) -> None:
    for document in DOCUMENTS:
        put(outside.project, document, "an old one")
    assert step(G.edit_plan(run_state(outside.project, "edit_plan")), "edit_plan") == WRITTEN
    assert outside.asked == WITH_THE_AUTHOR


def test_the_scope_of_the_run(outside: Outside) -> None:
    put(outside.project, "spine/CH1-CH3.e.enhanced.mp4")
    assert step(G.edit_plan(run_state(outside.project, scope="CH1-CH3")), "edit_plan") == WRITTEN
    assert outside.asked == ["length of spine/CH1-CH3.e.enhanced.mp4", *WITH_THE_AUTHOR[1:]]
    assert outside.commands == commands(outside.project, "CH1-CH3")


def test_a_run_without_a_scope(outside: Outside) -> None:
    assert step(G.edit_plan({"project": "blueprint-video", "project_dir": str(outside.project), "stub": "", "until": ""}),
                "edit_plan") == WRITTEN
    assert outside.commands == commands(outside.project)


# ── the two scripts before the author ───────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("script", "asked", "why"), [
    ("list_face_joins.py", WITH_THE_AUTHOR[:2], "list_face_joins.py failed to write spine/jumpcuts-final.json"),
    ("gen_editplan.py", WITH_THE_AUTHOR[:3], "gen_editplan.py failed to seed the event log")])
def test_a_script_before_the_author_fails(outside: Outside, script: str, asked: list[str], why: str) -> None:
    outside.says[script] = (2, "FATAL: no word JSON\n")
    assert halted(G.edit_plan(run_state(outside.project)), "edit_plan") == f"{why}\nFATAL: no word JSON\n"
    assert outside.asked == asked


# ── what the author leaves ──────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("writes", "missing"), [
    ({}, "EDIT-PLAN.md"), ({"EDIT-PLAN.md": SHORTEST}, "CUE-SHEET.md"), ({"CUE-SHEET.md": SHORTEST}, "EDIT-PLAN.md"),
    ({"EDIT-PLAN.md": SHORTEST[1:], "CUE-SHEET.md": SHORTEST}, "EDIT-PLAN.md"),
    ({"EDIT-PLAN.md": SHORTEST, "CUE-SHEET.md": SHORTEST[1:]}, "CUE-SHEET.md"),
    ({"EDIT-PLAN.md": "", "CUE-SHEET.md": ""}, "EDIT-PLAN.md")])
def test_a_document_the_author_left_out_or_cut_short(outside: Outside, writes: Mapping[str, str], missing: str) -> None:
    outside.agent_writes, outside.agent_answer = dict(writes), (3, "I could not do it")
    assert halted(G.edit_plan(run_state(outside.project)), "edit_plan") == (
        f"edit-plan-author did not write {missing} (rc 3)\nI could not do it")
    assert outside.asked == WITH_THE_AUTHOR[:-1]


def test_a_document_is_measured_in_bytes(outside: Outside) -> None:
    outside.agent_writes["CUE-SHEET.md"] = "→" * 500   # three bytes each
    assert step(G.edit_plan(run_state(outside.project)), "edit_plan") == WRITTEN


def test_the_authors_exit_code_doesnt_count(outside: Outside) -> None:
    outside.agent_answer = (1, "API Error")
    assert step(G.edit_plan(run_state(outside.project)), "edit_plan") == WRITTEN


def test_a_redo_with_an_author_that_writes_nothing_goes_on_with_the_old_ones(outside: Outside) -> None:
    """As it is today: the node can't tell an old document from a new one, but for one that is too short."""
    outside.agent_writes, outside.agent_answer = {}, (1, "")
    for document in DOCUMENTS:
        put(outside.project, document, SHORTEST)
    assert step(G.edit_plan(run_state(outside.project, "edit_plan")), "edit_plan") == WRITTEN
    put(outside.project, "CUE-SHEET.md", "short")
    assert halted(G.edit_plan(run_state(outside.project, "edit_plan")), "edit_plan") == (
        "edit-plan-author did not write CUE-SHEET.md (rc 1)")


# ── the lint of the two documents ───────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("answer", [
    (1, "  FAIL  no SAY row\nEDIT-PLAN-LINT FAIL events=42 say=0 fails=1 warns=0\n"),
    (0, "EDIT-PLAN-LINT FAIL events=42 say=0 fails=1 warns=0\n"), (1, SAYS["lint_edit_plan.py"][1]), (0, "nothing to say\n"),
    (0, ""), (0, "  EDIT-PLAN-LINT PASS events=42 say=17 fails=0 warns=3\n"), (0, "EDIT-PLAN-LINT PASS\n")])
def test_documents_that_fail_their_lint(outside: Outside, answer: tuple[int, str]) -> None:
    """A lint that prints no result line fails them too."""
    outside.says["lint_edit_plan.py"] = answer
    said = f"\n{answer[1]}" if answer[1] else ""
    assert halted(G.edit_plan(run_state(outside.project)), "edit_plan") == FAILS_ITS_LINT + said


def test_the_first_result_line_counts(outside: Outside) -> None:
    lines = [f"EDIT-PLAN-LINT PASS events={n} say=1 fails=0 warns={n * 2}" for n in (7, 8)]
    outside.says["lint_edit_plan.py"] = (0, "\n".join(["WARN one", *lines]))
    assert step(G.edit_plan(run_state(outside.project)), "edit_plan") == (
        "ran", "EDIT-PLAN.md (7 events) + CUE-SHEET.md written, lint PASS (14 warning(s))")


@pytest.mark.parametrize(("length", "duration"), [
    ("70.0\n", ("--duration", "70.000")), ("0.0004\n", ("--duration", "0.000")), ("0.000000\n", ()), ("N/A\n", ()), ("", ())])
def test_the_lint_is_told_the_length_when_there_is_one(outside: Outside, length: str, duration: tuple[str, ...]) -> None:
    outside.length = length
    assert step(G.edit_plan(run_state(outside.project)), "edit_plan") == WRITTEN
    assert outside.commands == commands(outside.project, duration=duration)


def test_a_video_without_its_final_spine(outside: Outside) -> None:
    (outside.project / SPINE).unlink()
    assert step(G.edit_plan(run_state(outside.project)), "edit_plan") == WRITTEN
    assert outside.asked == WITH_THE_AUTHOR[1:]
    assert outside.commands == commands(outside.project, duration=())


# ── what is printed ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_what_the_node_prints(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    """What the scripts say as they say it, then the step."""
    G.edit_plan(run_state(outside.project))
    scripts = "".join(SAYS[name][1] for name in ("list_face_joins.py", "gen_editplan.py", "lint_edit_plan.py"))
    assert capsys.readouterr().out == f"{scripts}[longform] edit_plan: ran — {WRITTEN[1]}\n"


def test_what_the_node_prints_when_it_halts(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    outside.says["gen_editplan.py"] = (1, "FATAL\n")
    G.edit_plan(run_state(outside.project))
    why = "gen_editplan.py failed to seed the event log"
    assert capsys.readouterr().out == (SAYS["list_face_joins.py"][1] + f"FATAL\n[longform] edit_plan: FAILED — {why}\n"
                                       f"[longform] edit_plan: failed — {why}\n")


def test_the_steps_before_stay(outside: Outside) -> None:
    state = run_state(outside.project)
    state["steps"] = {"verify_assets": {"status": "ran", "detail": "", "at": "2026-12-24T08:00:00"}}
    assert list(G.edit_plan(state).get("steps", {})) == ["verify_assets", "edit_plan"]
    assert C.STAGE_OF["edit_plan"] == 3
