"""blueprint_samples.py: stands in for everything outside the longform graph's blueprint nodes, for their tests.

`Outside` has the edit-plan-author, the scripts the nodes run, ffprobe, and Mike at his gate. Each does what a test tells it to, on
a made-up project in pytest's temp folder. Only tests import this module: no graph does.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import common as C
import pytest
from test_music_plan_node import AgentCall, Process

NAME = "blueprint-video"
SPINE = "spine/ALL.d.desilenced.mp4"
LENGTH = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1"]
TRACK = C.REPO_ROOT / "video-creation" / "longform-edited"
BLUEPRINT = TRACK / "skills" / "edit-plan-and-cue-sheet"
LINT_TRANSITIONS = TRACK / "skills" / "comp-build" / "lint_transitions.py"

SHORTEST = "x" * 1500   # the shortest document the author may leave
SAYS = {                # {a script: its exit code, what it prints}, when all goes well
    "list_face_joins.py": (0, "FACE-JOINS ok joins=11 face_windows=4\n"),
    "gen_editplan.py": (0, "EDITPLAN-SEED events=40 say=17 covers=12 hits=2 inserts=0\nPROGRESS 100%\n"),
    "lint_edit_plan.py": (0, "  warn  a long hold\nEDIT-PLAN-LINT PASS events=42 say=17 fails=0 warns=3\n"),
    "reconcile_docs.py": (0, "RECONCILE PASS resolved=9 placeholders_left=0 fails=0\n"),
    "lint_transitions.py": (0, "TRANSITIONS-LINT PASS rows=12 fails=0 warns=0\n"),
    "lint_docset.py": (0, "DOCSET-LINT PASS stage=build fails=0 warns=7\n")}


class Outside:
    """The agent, the programs and Mike: what each was asked, in order, and what it does."""

    def __init__(self, project: Path) -> None:
        self.project = project
        self.asked: list[str] = []
        self.calls: list[AgentCall] = []
        self.commands: list[list[str]] = []
        self.questions: list[dict[str, object]] = []
        self.length = "70.041667\n"                                  # what ffprobe says of every film
        self.says = dict(SAYS)
        self.agent_writes = {"EDIT-PLAN.md": SHORTEST, "CUE-SHEET.md": SHORTEST}
        self.agent_answer: tuple[int, str] = (0, "")
        self.mike: dict[str, list[str]] = {"approve": ["blueprint"]}

    def spawn_agent(self, _state: object, node: str, agent: str, prompt: str, log_name: str) -> tuple[int, str]:
        self.asked.append(agent)
        self.calls.append(AgentCall(node, agent, prompt, log_name))
        for name, text in self.agent_writes.items():
            put(self.project, name, text)
        return self.agent_answer

    def run(self, cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        """ffprobe."""
        assert cmd[:-1] == LENGTH
        self.asked.append(f"length of {Path(cmd[-1]).relative_to(self.project).as_posix()}")
        return subprocess.CompletedProcess(cmd, 0, self.length, "")

    def popen(self, cmd: list[str], **_options: object) -> Process:
        name = Path(cmd[2]).name
        self.asked.append(name)
        self.commands.append(cmd)
        return Process(*self.says[name])

    def interrupt(self, question: dict[str, object]) -> dict[str, list[str]]:
        """Keeps the gate's question, and answers it at once instead of stopping the run."""
        self.questions.append(question)
        return self.mike


def stand_in(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    """Makes the project, puts every stand-in in its place, and stops the dashboard heartbeat: C.write_progress gives up when it
    can't make the C.DATA folder, and nobody can make a folder inside a file (as in test_longform_stub_run.py)."""
    fake = Outside(tmp_path / NAME)
    put(fake.project, SPINE)
    a_file = tmp_path / "a-file"
    a_file.write_text("", encoding="utf-8")
    monkeypatch.setattr(C, "DATA", a_file / "data")
    monkeypatch.setattr(C, "spawn_agent", fake.spawn_agent)
    monkeypatch.setattr(subprocess, "run", fake.run)
    monkeypatch.setattr(subprocess, "Popen", fake.popen)
    monkeypatch.setattr("langgraph.types.interrupt", fake.interrupt)
    return fake


def no_heartbeat() -> bool:
    """Whether the node left the real dashboard alone."""
    return not (C.LANE_PROGRESS_DIR / f"{NAME}.json").exists()


# ── the project's files ─────────────────────────────────────────────────────────────────────────────────────────────
def put(project: Path, name: str, text: str = "") -> None:
    path = project / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def put_plan(project: Path, plan: object) -> None:
    put(project, "COVER-PLAN.json", json.dumps(plan))


def files(project: Path) -> dict[str, str]:
    """Every file of the project and what is in it."""
    return {p.relative_to(project).as_posix(): p.read_text(encoding="utf-8") for p in project.rglob("*") if p.is_file()}


# ── what a node gives back ──────────────────────────────────────────────────────────────────────────────────────────
def step(update: C.NodeUpdate, node: str) -> tuple[str, str]:
    """The node's status and detail, once it is sure the run goes on."""
    assert "status" not in update and "error" not in update
    done = update.get("steps", {})[node]
    return done["status"], done["detail"]


def halted(update: C.NodeUpdate, node: str) -> str:
    """What a node that halted the video says, without its own name. Its step says the same, but for what a program printed."""
    error, said = str(update.get("error")), update.get("steps", {})[node]
    assert (update.get("status"), said["status"]) == ("failed", "failed")
    assert error.startswith(f"{node}: {said['detail']}")
    return error.removeprefix(f"{node}: ")
