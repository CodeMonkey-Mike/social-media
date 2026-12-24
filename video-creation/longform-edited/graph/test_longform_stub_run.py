"""Pins the shape of the longform graph while longform_graph.py is split into one module per stage (Mike's order D3-1,
roadmap D3): its steps and their order, where a run stops, and how it goes on from its checkpoint file. Projects are
resumed for days, so none of this may change.

It builds the REAL graph and runs it in stub mode (`run.py longform --stub ok|fail`), where each node says "stub" and
does nothing. Stub mode has one gap: a stubbed gate never stops the run, because C.gate answers "stub" before it asks. So
a test of a gate switches the stub off for that one node (`run_one_step_for_real`).

Nothing real runs: a node that starts any program but the stub's own `python -c` child fails the test, and the made-up
project and the checkpoint file are in pytest's temp folder.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_longform_stub_run.py
"""
from __future__ import annotations

import sqlite3
import subprocess
import sys
from collections.abc import Callable, Generator, Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Any

import pytest
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402

STEPS = [
    "init_project", "research", "screenplay", "gate_screenplay", "await_recording",
    "compress", "defumble", "cover_blackout", "desilence_coarse", "gate_spine_review",
    "burst_removal", "desilence_final", "transcribe", "verify_spine", "enhance_handoff", "gate_spine", "enhance_remux",
    "as_recorded", "coverage", "music_plan", "gate_plan", "assets", "verify_assets", "edit_plan",
    "transitions", "reconcile_docs", "lint_docset", "gate_blueprint",
    "card_pauses", "captions", "comp_build", "verify_comp", "mix_audio", "gate_draft",
    "final_render", "verify_final", "definition_of_done", "stage_longform",
]
GATES = ["screenplay", "spine_review", "spine", "plan", "blueprint", "draft"]
CONFIG = {"configurable": {"thread_id": "longform-stub-video"}, "recursion_limit": 150}   # the limit run.py gives
REAL_POPEN = subprocess.Popen


def stub_children_only(cmd: list[str], **kwargs: Any) -> subprocess.Popen[str]:
    """subprocess.Popen, which subprocess.run uses too, for C.stub_cmd's children and nothing else."""
    assert cmd[:2] == [sys.executable, "-c"], f"a stub run started a real program: {cmd}"
    return REAL_POPEN(cmd, **kwargs)


def no_beat(*_args: object, **_kwargs: object) -> None:
    """The dashboard heartbeat of a waiting gate, left out."""


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """The made-up project's folder. It has no SCREENPLAY.md, so an approved screenplay gate finds no handoff line and
    leaves persona.json alone (_record_handoff)."""
    folder = tmp_path / "stub-video"
    folder.mkdir()
    return folder


@pytest.fixture(autouse=True)
def nothing_real(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path) -> Iterator[None]:
    """No real program and no write outside the temp folder. The heartbeat files' paths (C.LANE_PROGRESS and its folder)
    are worked out when `common` is imported, so another C.DATA doesn't move them. But C.write_progress makes the C.DATA
    folder first and gives up when it can't, and nobody can make a folder inside a file."""
    a_file = tmp_path / "a-file"
    a_file.write_text("", encoding="utf-8")
    monkeypatch.setattr(C, "DATA", a_file / "data")
    monkeypatch.setattr(C, "_beat", no_beat)
    monkeypatch.setattr(subprocess, "Popen", stub_children_only)
    yield
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "the run wrote the real dashboard heartbeat"


def first_state(project: Path, stub: str = "ok", until: str = "") -> G.LongformState:
    """The state run.py starts a stub run with."""
    return {"project": project.name, "project_dir": str(project), "scope": "ALL", "stub": stub, "until": until,
            "approve": [], "done": [], "redo": [], "steps": {}, "status": "running", "thread": "longform-stub-video"}


@contextmanager
def graph_on(checkpoints: Path) -> Generator[Any, None, None]:
    """A new graph object on a run's checkpoint file: every run.py invocation makes one."""
    with closing(sqlite3.connect(str(checkpoints), check_same_thread=False)) as conn:
        yield G.build_longform_graph(checkpointer=SqliteSaver(conn))


def run_one_step_for_real(app: Any, command: object) -> dict[str, Any]:
    """Go on with a run for one step only (`command` is a LangGraph Command), so no node after the gate can run without
    its stub."""
    return app.invoke(command, CONFIG, interrupt_after="*")


def stop_at_gate(app: Any, project: Path, gate: str) -> dict[str, Any]:
    """Run the stubs up to the gate, then the gate itself for real."""
    app.invoke(first_state(project), CONFIG, interrupt_before=[f"gate_{gate}"])
    return run_one_step_for_real(app, Command(update={"stub": ""}))


def test_the_order_is_the_one_projects_are_resumed_on() -> None:
    assert G.ORDER == STEPS
    assert len(STEPS) == 38
    assert [n for n in STEPS if n.startswith("gate_")] == [f"gate_{gate}" for gate in GATES]


def test_a_step_is_done_again_when_the_run_names_it(project: Path) -> None:
    redo: Callable[[G.LongformState, str], bool] = getattr(G, "_redo")   # by the name the graph's own code calls it
    state = first_state(project)
    assert not redo(state, "coverage")
    state["redo"] = ["coverage"]
    assert redo(state, "coverage")
    assert not redo(state, "music_plan")


def test_a_stub_run_does_every_step_in_order(project: Path) -> None:
    final = G.build_longform_graph().invoke(first_state(project), CONFIG)
    assert list(final["steps"]) == STEPS
    assert {step["status"] for step in final["steps"].values()} == {"stub"}
    assert final["status"] == "done"
    assert not list(project.iterdir())


def test_a_failed_step_ends_the_run(project: Path) -> None:
    final = G.build_longform_graph().invoke(first_state(project, stub="fail"), CONFIG)
    assert {name: step["status"] for name, step in final["steps"].items()} == {"init_project": "failed"}
    assert final["status"] == "failed"
    assert final["error"].startswith("init_project: init_project.py failed")


@pytest.mark.parametrize("gate", GATES)
def test_until_ends_the_run_after_its_gate(project: Path, gate: str) -> None:
    final = G.build_longform_graph().invoke(first_state(project, until=gate), CONFIG)
    assert list(final["steps"]) == STEPS[:STEPS.index(f"gate_{gate}") + 1]
    assert final["status"] == "running"


@pytest.mark.parametrize("gate", GATES)
def test_a_run_stops_at_a_gate_and_a_new_graph_goes_on_from_its_file(project: Path, tmp_path: Path, gate: str) -> None:
    checkpoints, node = tmp_path / "checkpoints.sqlite", f"gate_{gate}"
    before = STEPS[:STEPS.index(node)]

    with graph_on(checkpoints) as app:
        stopped = stop_at_gate(app, project, gate)
    (question,) = stopped["__interrupt__"]
    assert question.value["gate"] == gate
    assert question.value["resume"].endswith(f'run.py longform --project "stub-video" --resume --approve {gate}')
    assert Path(question.value["review"][-1]).is_relative_to(project)
    assert list(stopped["steps"]) == before
    assert C.gate_done(project, gate) is None

    with graph_on(checkpoints) as app:
        approval = Command(resume={"approve": [gate], "done": []}, update={"approve": [gate]})   # as run.py sends it
        approved = run_one_step_for_real(app, approval)
        assert list(approved["steps"]) == [*before, node]
        assert approved["steps"][node]["status"] == "ran"
        assert C.gate_done(project, gate) is not None
        final = app.invoke(Command(update={"stub": "ok"}), CONFIG)
    assert list(final["steps"]) == STEPS
    assert final["status"] == "done"
