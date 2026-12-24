"""Pins what the longform graph's first stage does, from a new project to Mike's recording, while longform_graph.py is
split into one module per stage (Mike's order D3-1, roadmap D3): the commands it runs, what it accepts from disk, what it
says, and what its two stops ask Mike. The agents' prompts are pinned in test_preproduction_prompts.py, and the clips
sheet in test_clips_to_watch.py.

Nothing real runs, and the made-up project is in pytest's temp folder. Four things are replaced:
- `C.spawn_agent`, so no `claude` agent starts;
- `subprocess.Popen`, so no program starts: what C.run_streaming is given arrives there as it is;
- `langgraph.types.interrupt`, which C.gate and C.placeholder stop the run with;
- the module `handoff_rotation`, because the real one's record() writes persona/persona.json.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_preproduction.py
"""
from __future__ import annotations

import io
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402

DOC_REFERENCE = GRAPH.parent / "skills" / "doc-reference"
# Each document's sections alone are too short for a real one. OLD_DATA is a DATA.md from before the clip candidates.
DATA_SECTIONS = "## CHART-SOURCE INDEX\n## Do-not-air numbers\nhttps://a.example/1 http://b.example/2 https://c.example/3\n"
OLD_DATA = DATA_SECTIONS + "a fact with its source\n" * 80
DATA = OLD_DATA + "## 6. Clip candidates\nnone found\n"
SCREENPLAY_SECTIONS = ("# PREP VIDEO SCREENPLAY\n## CHAPTER MAP\n## CH1 THE HOOK\n`[FACE]` I went all in.\n"
                       "`[COVER]` Here is why.\n## MUSIC-MOOD-PLAN\n")
SCREENPLAY = SCREENPLAY_SECTIONS + "`[COVER]` One more line of the script.\n" * 60
LINT_PASS = "SCREENPLAY-LINT PASS faces=7 fails=0 warns=2\n"
LINT_FAIL = "FAIL line 12: a bare tag\nSCREENPLAY-LINT FAIL faces=9 fails=1 warns=0\n"


# ── the stand-ins ───────────────────────────────────────────────────────────────────────────────────────────────────
class FakeAgent:
    """C.spawn_agent: writes the files the agent would write, then answers."""

    def __init__(self) -> None:
        self.names: list[str] = []
        self.writes: dict[Path, str] = {}
        self.answer: tuple[int, str] = (0, "")

    def __call__(self, _state: object, _node: str, agent: str, _prompt: str, _log_name: str) -> tuple[int, str]:
        self.names.append(agent)
        for path, text in self.writes.items():
            path.write_text(text, encoding="utf-8")
        return self.answer


class FakeProgram:
    """subprocess.Popen under C.run_streaming: keeps each command, prints `output` and exits with `returncode`."""

    def __init__(self) -> None:
        self.commands: list[list[str]] = []
        self.output, self.returncode, self.pid = "", 0, 0
        self.stdout = io.StringIO()

    def __call__(self, cmd: list[str], **_options: object) -> FakeProgram:
        self.commands.append(cmd)
        self.stdout = io.StringIO(self.output)
        return self

    def wait(self) -> int:
        return self.returncode


class FakeMike:
    """langgraph.types.interrupt: keeps each question, and gives Mike's answer at once instead of stopping the run."""

    def __init__(self) -> None:
        self.questions: list[dict[str, object]] = []
        self.answer: dict[str, list[str]] = {}

    def __call__(self, question: dict[str, object]) -> dict[str, list[str]]:
        self.questions.append(question)
        return self.answer


class FakeRotation:
    """The module handoff_rotation, as far as the graph uses it. An entry of its list is "<project>|<line>"."""

    def __init__(self) -> None:
        self.line: str | None = None
        self.recent_use: list[str] = []
        self.read: list[str] = []
        self.recorded: list[tuple[str, str]] = []

    def find_handoff(self, text: str) -> str | None:
        self.read.append(text)
        return self.line

    def load(self) -> tuple[dict[str, list[str]], str]:
        return {"recent_use": self.recent_use}, "the raw text"

    def variants(self, persona: dict[str, list[str]]) -> dict[str, list[str]]:
        return persona

    def entry_project(self, entry: str) -> str:
        return entry.split("|")[0]

    def entry_line(self, entry: str) -> str:
        return entry.split("|")[1]

    def record(self, project: str, line: str) -> str:
        self.recorded.append((project, line))
        return f"{project} (today): {line}"

    def as_module(self) -> ModuleType:
        module = ModuleType("handoff_rotation")
        for name, value in {"find_handoff": self.find_handoff, "_load": self.load, "_variants": self.variants,
                            "_entry_project": self.entry_project, "_entry_line": self.entry_line, "norm": str.lower,
                            "record": self.record}.items():
            setattr(module, name, value)
        return module


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "prep-video"
    folder.mkdir()
    return folder


@pytest.fixture
def agent(monkeypatch: pytest.MonkeyPatch) -> FakeAgent:
    fake = FakeAgent()
    monkeypatch.setattr(C, "spawn_agent", fake)
    return fake


@pytest.fixture
def program(monkeypatch: pytest.MonkeyPatch) -> FakeProgram:
    fake = FakeProgram()
    monkeypatch.setattr(subprocess, "Popen", fake)
    return fake


@pytest.fixture
def mike(monkeypatch: pytest.MonkeyPatch) -> FakeMike:
    fake = FakeMike()
    monkeypatch.setattr("langgraph.types.interrupt", fake)
    return fake


@pytest.fixture
def rotation(monkeypatch: pytest.MonkeyPatch) -> FakeRotation:
    fake = FakeRotation()
    monkeypatch.setitem(sys.modules, "handoff_rotation", fake.as_module())
    monkeypatch.setattr(sys, "path", list(sys.path))   # the node puts the module's folder on it
    return fake


@pytest.fixture(autouse=True)
def nothing_real(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path, agent: FakeAgent, program: FakeProgram,
                 mike: FakeMike, rotation: FakeRotation) -> Iterator[None]:
    """Every stand-in is there in every test, and the dashboard heartbeat stays away: C.write_progress gives up when it
    can't make the C.DATA folder, and nobody can make a folder inside a file (as in test_longform_stub_run.py)."""
    def no_beat(*_args: object, **_kwargs: object) -> None:
        """The heartbeat of a waiting gate, left out."""

    a_file = tmp_path / "a-file"
    a_file.write_text("", encoding="utf-8")
    monkeypatch.setattr(C, "DATA", a_file / "data")
    monkeypatch.setattr(C, "_beat", no_beat)
    yield
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "a node wrote the real dashboard heartbeat"


def run_state(project: Path, stub: str = "") -> G.LongformState:
    return {"project": project.name, "project_dir": str(project), "stub": stub, "until": ""}


def step(update: C.NodeUpdate, node: str) -> tuple[str, str]:
    """The node's status and detail, once it is sure the run goes on."""
    assert "status" not in update and "error" not in update
    done = update.get("steps", {})[node]
    return done["status"], done["detail"]


def failure(update: C.NodeUpdate) -> str:
    """What a failed node says."""
    assert update.get("status") == "failed"
    return update.get("error", "")


# ── init_project ────────────────────────────────────────────────────────────────────────────────────────────────────
def make_skeleton(project: Path, *left_out: str) -> None:
    for name in ("raw", "spine", "assets", "_previews"):
        if name not in left_out:
            (project / name).mkdir()
    if "PROJECT-LOG.md" not in left_out:
        (project / "PROJECT-LOG.md").write_text("# log\n", encoding="utf-8")


def init_command(project: Path, *more: str) -> list[str]:
    return [sys.executable, "-u", str(GRAPH.parent / "scripts" / "init_project.py"), "--project", str(project), *more]


def test_init_project_runs_its_script(project: Path, program: FakeProgram) -> None:
    make_skeleton(project)
    assert step(G.init_project(run_state(project)), "init_project") == ("ran", "prep-video: folder + PROJECT-LOG ready")
    assert program.commands == [init_command(project)]


def test_init_project_passes_on_what_it_was_given(project: Path, program: FakeProgram) -> None:
    state = run_state(project)
    state.update(title="A title", constraints="", brief="the brief\nin two lines")
    G.init_project(state)
    state.update(constraints="no charts")
    G.init_project(state)
    assert program.commands == [
        init_command(project, "--brief", "the brief\nin two lines", "--title", "A title"),
        init_command(project, "--brief", "the brief\nin two lines", "--constraints", "no charts", "--title", "A title")]


def test_init_project_fails_with_its_script(project: Path, program: FakeProgram) -> None:
    program.returncode, program.output = 3, "no such brief\n"
    assert failure(G.init_project(run_state(project))) == "init_project: init_project.py failed\nno such brief\n"


@pytest.mark.parametrize(("left_out", "missing"), [
    (("spine", "_previews", "PROJECT-LOG.md"), "['spine', '_previews']"), (("PROJECT-LOG.md",), "PROJECT-LOG.md")])
def test_init_project_checks_the_skeleton(project: Path, left_out: tuple[str, ...], missing: str) -> None:
    make_skeleton(project, *left_out)
    assert failure(G.init_project(run_state(project))) == f"init_project: skeleton incomplete: missing {missing}"


def test_init_project_as_a_stub(project: Path, program: FakeProgram) -> None:
    assert step(G.init_project(run_state(project, "ok")), "init_project") == ("stub", "")
    assert program.commands == [C.stub_cmd("init_project", "ok", ["INIT ok stub"])]


# ── research ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_research_keeps_an_acceptable_data_md(project: Path, agent: FakeAgent) -> None:
    (project / "DATA.md").write_text(OLD_DATA, encoding="utf-8")
    assert step(G.research(run_state(project)), "research") == ("skipped", "DATA.md present")
    assert agent.names == []


@pytest.mark.parametrize(("on_disk", "redo"), [(None, []), (DATA_SECTIONS, []), (DATA, ["research"])])
def test_research_sends_the_agent(project: Path, agent: FakeAgent, on_disk: str | None, redo: list[str]) -> None:
    if on_disk is not None:
        (project / "DATA.md").write_text(on_disk, encoding="utf-8")
    agent.writes = {project / "DATA.md": DATA}
    state = run_state(project)
    state["redo"] = redo
    assert step(G.research(state), "research") == ("ran", "DATA.md written (3 source links)")
    assert agent.names == ["data-researcher"]


def test_research_refuses_a_fresh_file_without_clip_candidates(project: Path, agent: FakeAgent) -> None:
    agent.writes, agent.answer = {project / "DATA.md": OLD_DATA}, (1, "DATA-OK")
    assert failure(G.research(run_state(project))) == (
        "research: DATA.md not acceptable (no /clip candidates/); agent rc 1\nDATA-OK")


def test_research_names_everything_a_poor_file_lacks(project: Path, agent: FakeAgent) -> None:
    agent.writes = {project / "DATA.md": "## Clip candidates\n"}
    assert failure(G.research(run_state(project))) == (
        "research: DATA.md not acceptable (too short (<1500 bytes), no /chart-source index/, no /do-?not-?air/, "
        "no /https?:///); agent rc 0")


def test_research_as_a_stub(project: Path, agent: FakeAgent) -> None:
    assert step(G.research(run_state(project, "ok")), "research") == ("stub", "")
    agent.answer = (1, "STUB agent")
    assert failure(G.research(run_state(project, "fail"))) == "research: stub agent failure\nSTUB agent"


# ── screenplay ──────────────────────────────────────────────────────────────────────────────────────────────────────
def lint_command(project: Path, *more: str) -> list[str]:
    return [sys.executable, "-u", str(DOC_REFERENCE / "lint_screenplay.py"), str(project / "SCREENPLAY.md"), "--fix", *more]


def test_lint_screenplay_passes_the_face_limit_on(project: Path, program: FakeProgram) -> None:
    state = run_state(project)
    G.lint_screenplay(state, "screenplay", project / "SCREENPLAY.md")
    state["face_max"] = 0
    G.lint_screenplay(state, "screenplay", project / "SCREENPLAY.md")
    assert program.commands == [lint_command(project), lint_command(project, "--face-max", "0")]


@pytest.mark.parametrize(("returncode", "output", "ok", "faces"), [
    (0, LINT_PASS, True, 7), (1, LINT_PASS, False, 7), (1, LINT_FAIL, False, 9), (0, LINT_FAIL, False, 9),
    (0, "a crash, and no verdict\n", False, -1)])
def test_lint_screenplay_reads_the_verdict(project: Path, program: FakeProgram, returncode: int, output: str, ok: bool,
                                           faces: int) -> None:
    program.returncode, program.output = returncode, output
    assert G.lint_screenplay(run_state(project), "screenplay", project / "SCREENPLAY.md") == (ok, faces, output)


def test_screenplay_keeps_a_file_that_passes_the_lint(project: Path, agent: FakeAgent, program: FakeProgram) -> None:
    (project / "SCREENPLAY.md").write_text(SCREENPLAY, encoding="utf-8")
    program.output = LINT_PASS
    assert step(G.screenplay(run_state(project)), "screenplay") == (
        "skipped", "SCREENPLAY.md present, lint PASS (7 FACE beat(s))")
    assert program.commands == [lint_command(project)]
    assert agent.names == []


def test_screenplay_stops_on_a_file_that_fails_the_lint(project: Path, agent: FakeAgent, program: FakeProgram) -> None:
    (project / "SCREENPLAY.md").write_text(SCREENPLAY, encoding="utf-8")
    program.returncode, program.output = 1, LINT_FAIL
    assert failure(G.screenplay(run_state(project))) == (
        f"screenplay: SCREENPLAY.md on disk fails the Convention-5 format lint\n{LINT_FAIL}")
    assert agent.names == []


@pytest.mark.parametrize(("on_disk", "redo"), [(None, []), (SCREENPLAY_SECTIONS, []), (SCREENPLAY, ["screenplay"])])
def test_screenplay_sends_the_agent(project: Path, agent: FakeAgent, program: FakeProgram, on_disk: str | None,
                                    redo: list[str]) -> None:
    if on_disk is not None:
        (project / "SCREENPLAY.md").write_text(on_disk, encoding="utf-8")
    agent.writes, program.output = {project / "SCREENPLAY.md": SCREENPLAY}, LINT_PASS
    state = run_state(project)
    state["redo"] = redo
    assert step(G.screenplay(state), "screenplay") == ("ran", "SCREENPLAY.md written, lint PASS (7 FACE beat(s))")
    assert agent.names == ["screenplay-strategist"]
    assert program.commands == [lint_command(project)]


@pytest.mark.parametrize(("chatter", "document"), [
    ("# My notes\nHere it is.\n", SCREENPLAY),                                     # from the heading that says SCREENPLAY
    ("Here it is.\n", SCREENPLAY.replace("# PREP VIDEO SCREENPLAY", "# PREP VIDEO")),   # else from the first heading
])
def test_screenplay_saves_what_the_agent_only_said(project: Path, agent: FakeAgent, program: FakeProgram, chatter: str,
                                                   document: str) -> None:
    agent.answer, program.output = (0, chatter + document), LINT_PASS
    agent.writes = {project / "SCREENPLAY.md": "# a start, under the 2000 bytes of a real one\n" * 20}
    assert step(G.screenplay(run_state(project)), "screenplay")[0] == "ran"
    assert (project / "SCREENPLAY.md").read_text(encoding="utf-8") == document


def test_screenplay_never_saves_a_short_answer(project: Path, agent: FakeAgent) -> None:
    agent.answer = (1, "# PREP VIDEO SCREENPLAY\n" + "a line\n" * 200)
    assert failure(G.screenplay(run_state(project))).startswith("screenplay: SCREENPLAY.md not acceptable (missing); agent rc 1\n")
    assert not (project / "SCREENPLAY.md").exists()


def test_screenplay_names_every_missing_section(project: Path, agent: FakeAgent, program: FakeProgram) -> None:
    agent.writes = {project / "SCREENPLAY.md": "# PREP VIDEO SCREENPLAY\n" + "words\n" * 400}
    assert failure(G.screenplay(run_state(project))) == (
        r"screenplay: SCREENPLAY.md not acceptable (no /chapter map/, no /\[FACE\]/, no /\[COVER\]/, "
        r"no /MUSIC-MOOD-PLAN/, no /^#+.*\bCH\s*1\b/); agent rc 0")
    assert program.commands == []


def test_screenplay_fails_a_new_file_on_the_lint(project: Path, agent: FakeAgent, program: FakeProgram) -> None:
    agent.writes = {project / "SCREENPLAY.md": SCREENPLAY}
    program.returncode, program.output = 1, LINT_FAIL
    assert failure(G.screenplay(run_state(project))) == (
        "screenplay: SCREENPLAY.md failed the Convention-5 format lint (see the FAIL lines above; fix the file, then --redo "
        f"screenplay or resume)\n{LINT_FAIL}")


def test_screenplay_as_a_stub(project: Path, agent: FakeAgent, program: FakeProgram) -> None:
    assert step(G.screenplay(run_state(project, "ok")), "screenplay") == ("stub", "")
    agent.answer = (1, "STUB agent")
    assert failure(G.screenplay(run_state(project, "fail"))) == "screenplay: stub agent failure\nSTUB agent"
    assert program.commands == []


# ── gate_screenplay ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_gate_shows_mike_the_three_documents(project: Path, mike: FakeMike, rotation: FakeRotation) -> None:
    failure(G.gate_screenplay(run_state(project)))   # Mike's answer approves nothing
    documents = [str(project / name) for name in ("PROJECT-LOG.md", "DATA.md", "SCREENPLAY.md")]
    assert mike.questions == [{
        "gate": "screenplay", "project": "prep-video", "what": "the concept brief, DATA.md and SCREENPLAY.md",
        "review": documents,
        "resume": 'python video-creation/longform-edited/graph/run.py longform --project "prep-video" --resume --approve screenplay'}]
    (project / "SCREENPLAY.md").write_text(
        SCREENPLAY + "## CLIP-INSERTS\n| CLIP-1 | a guest | https://a.example/1 | PROPOSED |\n", encoding="utf-8")
    G.gate_screenplay(run_state(project))
    assert mike.questions[1]["review"] == [*documents, str(project / "CLIPS-TO-WATCH.md")]
    assert rotation.read == []


def test_an_approved_gate_records_the_handoff_line(project: Path, mike: FakeMike, rotation: FakeRotation,
                                                   capsys: pytest.CaptureFixture[str]) -> None:
    (project / "SCREENPLAY.md").write_text(SCREENPLAY, encoding="utf-8")
    mike.answer, rotation.line = {"approve": ["screenplay"]}, "So, let's go."
    rotation.recent_use = ["other-video|So, let's go.", "prep-video|So, let's go."]
    assert step(G.gate_screenplay(run_state(project)), "gate_screenplay") == ("ran", "approved on resume")
    assert rotation.read == [SCREENPLAY]
    assert rotation.recorded == [("prep-video", "So, let's go.")]
    assert sys.path[0] == str(DOC_REFERENCE)
    assert capsys.readouterr().out.endswith("[longform] handoff rotation: recorded prep-video (today): So, let's go.\n")


@pytest.mark.parametrize(("recent_use", "recorded"), [
    ([], 1), (["prep-video|So, let's dive in."], 1), (["prep-video|SO, LET'S GO."], 0)])
def test_a_gate_approved_before_records_a_new_line_only(project: Path, rotation: FakeRotation, recent_use: list[str],
                                                        recorded: int) -> None:
    (project / "SCREENPLAY.md").write_text(SCREENPLAY, encoding="utf-8")
    C.mark_gate(project, "screenplay")
    rotation.line, rotation.recent_use = "So, let's go.", recent_use
    assert step(G.gate_screenplay(run_state(project)), "gate_screenplay")[0] == "skipped"
    assert rotation.recorded == [("prep-video", "So, let's go.")] * recorded


def test_no_handoff_line_records_nothing(project: Path, rotation: FakeRotation, capsys: pytest.CaptureFixture[str]) -> None:
    C.mark_gate(project, "screenplay")
    rotation.line = "So, let's go."
    G.gate_screenplay(run_state(project))   # there is no SCREENPLAY.md to look in
    (project / "SCREENPLAY.md").write_text(SCREENPLAY, encoding="utf-8")
    rotation.line = None
    G.gate_screenplay(run_state(project))
    assert rotation.read == [SCREENPLAY]
    assert rotation.recorded == []
    assert "handoff rotation" not in capsys.readouterr().out


def test_a_broken_handoff_record_never_fails_the_gate(project: Path, rotation: FakeRotation,
                                                      capsys: pytest.CaptureFixture[str]) -> None:
    (project / "SCREENPLAY.md").write_text(SCREENPLAY, encoding="utf-8")
    C.mark_gate(project, "screenplay")
    rotation.line, rotation.recent_use = "So, let's go.", ["prep-video"]   # an entry without its "|<line>"
    assert step(G.gate_screenplay(run_state(project)), "gate_screenplay")[0] == "skipped"
    assert rotation.recorded == []
    assert capsys.readouterr().out.endswith("[longform] handoff rotation: not recorded (list index out of range)\n")


def test_a_stubbed_gate_records_nothing(project: Path, mike: FakeMike, rotation: FakeRotation) -> None:
    (project / "SCREENPLAY.md").write_text(SCREENPLAY, encoding="utf-8")
    C.mark_gate(project, "screenplay")
    assert step(G.gate_screenplay(run_state(project, "ok")), "gate_screenplay") == ("stub", "")
    assert mike.questions == []
    assert rotation.read == []


# ── await_recording ─────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("scope", "take"), [(None, "ALL.mkv"), ("CH1-CH3", "CH1-CH3.mkv")])
def test_the_run_waits_for_the_recording(project: Path, mike: FakeMike, scope: str | None, take: str) -> None:
    state = run_state(project)
    if scope is not None:
        state["scope"] = scope
    failure(G.await_recording(state))   # Mike's answer says nothing is done
    assert mike.questions == [{
        "placeholder": "await_recording", "project": "prep-video", "artifact": "a master in raw/",
        "how": f"Record the take(s) off SCREENPLAY.md into `{project / 'raw'}` (the OBS master, named `{take}` for a single "
               "take, or by chapter range; several takes are joined in name order into one proxy by the compress node). Never "
               "edit or delete a master.",
        "resume": 'python video-creation/longform-edited/graph/run.py longform --project "prep-video" --resume --done await_recording'}]


def test_a_master_in_raw_ends_the_wait(project: Path, mike: FakeMike) -> None:
    (project / "raw").mkdir()
    (project / "raw" / "notes.txt").write_text("not a take", encoding="utf-8")
    failure(G.await_recording(run_state(project)))
    (project / "raw" / "2026-12-24 10-00-00.mkv").write_bytes(b"")
    assert step(G.await_recording(run_state(project)), "await_recording") == ("ran", "artifact present: a master in raw/")
    assert len(mike.questions) == 1
