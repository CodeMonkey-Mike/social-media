"""Pins the last three nodes before the longform graph's build, while longform_graph.py is split into one module per stage
(Mike's order D3-1, roadmap D3): reconcile_docs, lint_docset and gate_blueprint. Their commands in order, how each answer is
read, what they print, each sentence they halt a video with, and the documents Mike is shown.

Nothing real runs, and the made-up project is in pytest's temp folder: blueprint_samples.py has the stand-ins.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_blueprint_gate.py
"""
from __future__ import annotations

import sys
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from blueprint_samples import (  # noqa: E402
    BLUEPRINT, LINT_TRANSITIONS, SAYS, SPINE, TRACK, Outside, files, halted, no_heartbeat, put, put_plan, stand_in, step)
from test_music_plan_node import run_state  # noqa: E402

RECONCILED = ("ran", "9 transition pick(s) fanned into the event log, cross-check PASS, both lints PASS")
IN_ORDER = [f"length of {SPINE}", "reconcile_docs.py", "lint_edit_plan.py", "lint_transitions.py"]
DISAGREES = "blueprint set does not reconcile (see FAIL lines above; fix the named rows by hand, then re-drive)"
NODES: dict[str, Callable[[G.LongformState], C.NodeUpdate]] = {
    "reconcile_docs": G.reconcile_docs, "lint_docset": G.lint_docset, "gate_blueprint": G.gate_blueprint}


@pytest.fixture
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path)
    assert no_heartbeat(), "a node wrote the real dashboard heartbeat"


def commands(project: Path, duration: tuple[str, ...] = ("--duration", "70.042")) -> list[list[str]]:
    """The three of reconcile_docs, in order."""
    return [[sys.executable, "-u", str(script), str(project), *more] for script, more in (
        (BLUEPRINT / "reconcile_docs.py", ("--apply",)), (BLUEPRINT / "lint_edit_plan.py", duration), (LINT_TRANSITIONS, ()))]


@pytest.mark.parametrize("stub", ["ok", "fail"])
@pytest.mark.parametrize("node", NODES)
def test_a_stub_reads_nothing(tmp_path: Path, outside: Outside, node: str, stub: str) -> None:
    state: G.LongformState = {"project": "no-video", "project_dir": str(tmp_path / "no-video"), "stub": stub, "until": ""}
    assert step(NODES[node](state), node) == ("stub", "")
    assert outside.asked == outside.questions == []


# ── reconcile_docs ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_documents_agree(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    before = files(outside.project)
    assert step(G.reconcile_docs(run_state(outside.project)), "reconcile_docs") == RECONCILED
    assert outside.asked == IN_ORDER
    assert outside.commands == commands(outside.project)
    assert files(outside.project) == before   # what changes the two documents is the script
    scripts = "".join(SAYS[name][1] for name in IN_ORDER[1:])
    assert capsys.readouterr().out == f"{scripts}[longform] reconcile_docs: ran — {RECONCILED[1]}\n"


@pytest.mark.parametrize("answer", [
    (1, "FAIL  12.40 has no row\nRECONCILE FAIL resolved=8 placeholders_left=1 fails=1\n"),
    (0, "RECONCILE FAIL resolved=8 placeholders_left=1 fails=1\n"), (1, SAYS["reconcile_docs.py"][1]), (0, "nothing to say\n"),
    (0, ""), (0, "  RECONCILE PASS resolved=9 placeholders_left=0 fails=0\n"), (0, "RECONCILE PASS\n"), (2, "usage\n")])
def test_the_documents_disagree(outside: Outside, answer: tuple[int, str]) -> None:
    """A script that prints no result line halts the video with the same words. Neither lint runs."""
    outside.says["reconcile_docs.py"] = answer
    said = f"\n{answer[1]}" if answer[1] else ""
    assert halted(G.reconcile_docs(run_state(outside.project)), "reconcile_docs") == DISAGREES + said
    assert outside.asked == IN_ORDER[:2]


@pytest.mark.parametrize("answer", [
    (1, "  FAIL  an em dash\nEDIT-PLAN-LINT FAIL events=42 say=17 fails=1 warns=0\n"),
    (0, "EDIT-PLAN-LINT FAIL events=42 say=17 fails=1 warns=0\n"), (1, SAYS["lint_edit_plan.py"][1]), (0, "Traceback\n")])
def test_the_edit_plan_fails_its_lint_afterwards(outside: Outside, answer: tuple[int, str]) -> None:
    outside.says["lint_edit_plan.py"] = answer
    assert halted(G.reconcile_docs(run_state(outside.project)), "reconcile_docs") == (
        f"EDIT-PLAN.md / CUE-SHEET.md fail lint_edit_plan.py after the fan-in\n{answer[1]}")
    assert outside.asked == IN_ORDER[:3]


@pytest.mark.parametrize("output", [
    "TRANSITIONS-LINT FAIL rows=12 fails=1 warns=0\n", SAYS["lint_transitions.py"][1], "Traceback\n"])
def test_the_transitions_fail_their_lint_afterwards(outside: Outside, output: str) -> None:
    """As it is today: here its exit code decides alone. The transitions node reads the result line too."""
    outside.says["lint_transitions.py"] = (1, output)
    assert halted(G.reconcile_docs(run_state(outside.project)), "reconcile_docs") == (
        f"TRANSITIONS.md fails lint_transitions.py after the fan-in\n{output}")
    outside.says["lint_transitions.py"] = (0, output)
    assert step(G.reconcile_docs(run_state(outside.project)), "reconcile_docs") == RECONCILED


def test_the_picks_are_counted_by_the_first_result_line(outside: Outside) -> None:
    lines = [f"RECONCILE PASS resolved={n} placeholders_left=0 fails=0" for n in (31, 2)]
    outside.says["reconcile_docs.py"] = (0, "\n".join(["fixed 12.40", *lines]))
    assert step(G.reconcile_docs(run_state(outside.project)), "reconcile_docs")[1].startswith("31 transition pick(s) fanned")


@pytest.mark.parametrize("length", [None, "", "0.0\n"])
def test_the_lint_is_told_the_length_when_there_is_one(outside: Outside, length: str | None) -> None:
    """A video without a spine is not halted here."""
    if length is None:
        (outside.project / SPINE).unlink()
    else:
        outside.length = length
    assert step(G.reconcile_docs(run_state(outside.project)), "reconcile_docs") == RECONCILED
    assert outside.asked == IN_ORDER[length is None:]
    assert outside.commands == commands(outside.project, duration=())


def test_the_scope_of_the_run(outside: Outside) -> None:
    """It names the spine, and no script is told of it."""
    put(outside.project, "spine/CH1.d.desilenced.mp4")
    assert step(G.reconcile_docs(run_state(outside.project, scope="CH1")), "reconcile_docs") == RECONCILED
    assert outside.asked == ["length of spine/CH1.d.desilenced.mp4", *IN_ORDER[1:]]
    assert outside.commands == commands(outside.project)


# ── lint_docset ─────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_whole_document_set_passes(outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    detail = "docset PASS (7 warning(s) to review)"
    assert step(G.lint_docset(run_state(outside.project)), "lint_docset") == ("ran", detail)
    lint = TRACK / "skills" / "doc-reference" / "lint_docset.py"
    assert outside.commands == [[sys.executable, "-u", str(lint), str(outside.project), "--stage", "build"]]
    assert outside.asked == ["lint_docset.py"]
    assert capsys.readouterr().out == f"{SAYS['lint_docset.py'][1]}[longform] lint_docset: ran — {detail}\n"


@pytest.mark.parametrize("answer", [
    (1, "FAIL DATA.md\nDOCSET-LINT FAIL stage=build fails=1 warns=0\n"), (0, "DOCSET-LINT FAIL stage=build fails=1 warns=0\n"),
    (1, SAYS["lint_docset.py"][1]), (0, "Traceback\n")])
def test_the_document_set_fails(outside: Outside, answer: tuple[int, str]) -> None:
    outside.says["lint_docset.py"] = answer
    assert halted(G.lint_docset(run_state(outside.project)), "lint_docset") == (
        f"document set fails the pre-build gate (see FAIL lines above)\n{answer[1]}")


# ── gate_blueprint ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_gate_shows_mike_the_blueprint(outside: Outside) -> None:
    """It lists the three documents, there or not."""
    assert step(G.gate_blueprint(run_state(outside.project)), "gate_blueprint") == ("ran", "approved on resume")
    assert outside.questions == [{
        "gate": "blueprint", "project": "blueprint-video", "what": "the pre-build blueprint: EDIT-PLAN, CUE-SHEET, TRANSITIONS",
        "review": [str(outside.project / name) for name in ("EDIT-PLAN.md", "CUE-SHEET.md", "TRANSITIONS.md")],
        "resume": 'python video-creation/longform-edited/graph/run.py longform --project "blueprint-video" --resume '
                  '--approve blueprint'}]
    assert C.gate_done(outside.project, "blueprint") is not None
    assert not (outside.project / "CLIPS-TO-WATCH.md").exists()


def test_the_gate_lists_the_clips_sheet_last(outside: Outside) -> None:
    put_plan(outside.project, {"clip_inserts": [{"id": "CLIP-1", "source": "https://youtu.be/abc", "start": "1:02"}]})
    G.gate_blueprint(run_state(outside.project))
    names = ("EDIT-PLAN.md", "CUE-SHEET.md", "TRANSITIONS.md", "CLIPS-TO-WATCH.md")
    assert outside.questions[0]["review"] == [str(outside.project / name) for name in names]
    assert "https://youtu.be/abc?t=62" in (outside.project / "CLIPS-TO-WATCH.md").read_text(encoding="utf-8")


def test_an_approved_gate_asks_nothing(outside: Outside) -> None:
    state = run_state(outside.project)
    state["approve"] = ["blueprint"]
    assert step(G.gate_blueprint(state), "gate_blueprint") == ("ran", "approved via flag")
    assert step(G.gate_blueprint(run_state(outside.project)), "gate_blueprint")[0] == "skipped"
    assert outside.questions == []


def test_a_gate_mike_doesnt_approve(outside: Outside) -> None:
    outside.mike = {"approve": ["plan"]}
    assert halted(G.gate_blueprint(run_state(outside.project)), "gate_blueprint") == "resumed without --approve blueprint"
    assert C.gate_done(outside.project, "blueprint") is None
