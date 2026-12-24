"""Pins what the longform graph's music_plan node does around its agent, and gate_plan after it, while longform_graph.py is
split into one module per stage (Mike's order D3-1, roadmap D3): what it looks at first, when it sends the agent and when it
takes the MUSIC-PLAN.json on the disk, its two commands, a video without music, each sentence it halts a video with, and the
order of all that.

The prompt is pinned in test_music_prompt.py, and what the node says of a bad plan in test_music_plan_check.py; both use the
stand-ins below.

Nothing real runs, and the made-up project is in pytest's temp folder. `Outside` stands for everything outside the node:
- `C.spawn_agent`, so no `claude` agent starts;
- `subprocess.run`, which the node uses for ffprobe only: every film and music file here has a made-up length;
- `subprocess.Popen`, so neither the variety check nor the document lint starts: what C.run_streaming is given arrives there;
- `Path.is_file`, for the made-up music files, the music catalog and the ledger tool only;
- `langgraph.types.interrupt`, which C.gate stops the run with.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_music_plan_node.py
"""
from __future__ import annotations

import io
import json
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from cover_plan_samples import GONE, Changes, changed  # noqa: E402
from music_plan_samples import DURATION, HEADERS, LENGTHS, SPINE, Plan, clean, make_project, silent  # noqa: E402

CATALOG = C.REPO_ROOT / "video-creation" / "assets" / "music" / "library.json"
LEDGER = C.REPO_ROOT / "video-creation" / "skills" / "usage-ledger" / "usage_ledger.py"
DOCSET = C.REPO_ROOT / "video-creation" / "longform-edited" / "skills" / "doc-reference" / "lint_docset.py"
VARIED = "USAGE-LINT PASS what=music fails=0 warns=1\n"
COMPLETE = "DOCSET-LINT PASS stage=plan fails=0 warns=2\n"

STRATEGIST = "music-placement-strategist for music_plan, log agent-music-music-video.log"
MEASURED = [f"length of {SPINE}", "length of one.mp3", "length of two.mp3", "length of three.wav"]
WITH_MUSIC = "MUSIC-PLAN.json ok (3 beds over 3 chapters), variety PASS (0 fails, 1 warns), plan-stage docset PASS"
WITHOUT_MUSIC = ("MUSIC-PLAN.json = NO MUSIC (Mike's ruling is on record), no bed over 3 chapters, no ledger entry, "
                 "plan-stage docset PASS")
NO_RULING = ("music_plan: MUSIC-PLAN.json says no_music but neither PROJECT-LOG.md nor CONSTRAINTS.md records Mike's no-music "
             "ruling: record it there, or re-run with --redo music_plan to get beds")
REPEATS = ("music_plan: MUSIC-PLAN.json repeats the previous video's music (see the USAGE FAIL lines above): pick other tracks "
           "(--redo music_plan re-runs the strategist), or record Mike's waiver as `usage_waivers` in the plan")
INCOMPLETE = "music_plan: plan-stage document set incomplete (see FAIL lines above)"
MIKES_RULING = "Mike, 2026-12-01: No background music in this one.\n"


# ── the stand-ins ───────────────────────────────────────────────────────────────────────────────────────────────────
class AgentCall(NamedTuple):
    """What a node hands to C.spawn_agent, but for the state."""
    node: str
    agent: str
    prompt: str
    log_name: str


class Process:
    """What subprocess.Popen gives C.run_streaming: a program that printed `output` and ended with `returncode`."""

    def __init__(self, returncode: int, output: str) -> None:
        self.returncode, self.stdout, self.pid = returncode, io.StringIO(output), 0

    def wait(self) -> int:
        return self.returncode


class Outside:
    """Everything outside the node, made up: what it was asked, in order, and what it answers."""

    def __init__(self, project: Path) -> None:
        self.project = project
        self.asked: list[str] = []
        self.probed: list[Path] = []
        self.calls: list[AgentCall] = []
        self.commands: list[list[str]] = []
        self.questions: list[dict[str, object]] = []
        self.agent_writes: str | None = None         # MUSIC-PLAN.json, by the agent's own hand
        self.agent_answer: tuple[int, str] = (0, "")
        self.lengths: dict[Path, float | None] = {project / SPINE: DURATION, **LENGTHS}
        self.there: dict[Path, bool] = {path: True for path in (CATALOG, LEDGER, *LENGTHS)}
        self.says: dict[str, tuple[int, str]] = {"usage_ledger.py": (0, VARIED), "lint_docset.py": (0, COMPLETE)}

    def spawn_agent(self, _state: object, node: str, agent: str, prompt: str, log_name: str) -> tuple[int, str]:
        self.asked.append(f"{agent} for {node}, log {log_name}")
        self.calls.append(AgentCall(node, agent, prompt, log_name))
        if self.agent_writes is not None:
            (self.project / "MUSIC-PLAN.json").write_text(self.agent_writes, encoding="utf-8")
        return self.agent_answer

    def run(self, cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        """ffprobe. It knows a file by its whole path, and gives no answer for one that is not in `lengths`."""
        path = Path(cmd[-1])
        self.probed.append(path)
        inside = path.is_relative_to(self.project)
        what = "length" if cmd[0] == "ffprobe" and cmd[4] == "format=duration" else " ".join(cmd[:-1])
        self.asked.append(f"{what} of {path.relative_to(self.project).as_posix() if inside else path.name}")
        length = self.lengths.get(path)
        return subprocess.CompletedProcess(cmd, 0 if length else 1, f"{length:.6f}\n" if length else "", "")

    def popen(self, cmd: list[str], **_options: object) -> Process:
        name = Path(cmd[2]).name
        self.asked.append(name)
        self.commands.append(cmd)
        return Process(*self.says[name])

    def interrupt(self, question: dict[str, object]) -> dict[str, list[str]]:
        """Keeps the question, and approves at once instead of stopping the run."""
        self.questions.append(question)
        return {"approve": ["plan"]}


def stand_in(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path) -> Outside:
    """Puts every stand-in in its place, and stops the dashboard heartbeat: C.write_progress gives up when it can't make the
    C.DATA folder, and nobody can make a folder inside a file (as in test_longform_stub_run.py)."""
    really_is_file = Path.is_file

    def is_file(path: Path) -> bool:
        there = fake.there.get(path)
        return really_is_file(path) if there is None else there

    a_file = tmp_path / "a-file"
    a_file.write_text("", encoding="utf-8")
    fake = Outside(project)
    monkeypatch.setattr(C, "DATA", a_file / "data")
    monkeypatch.setattr(C, "spawn_agent", fake.spawn_agent)
    monkeypatch.setattr(subprocess, "run", fake.run)
    monkeypatch.setattr(subprocess, "Popen", fake.popen)
    monkeypatch.setattr(Path, "is_file", is_file)
    monkeypatch.setattr("langgraph.types.interrupt", fake.interrupt)
    return fake


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return make_project(tmp_path / "music-video")


@pytest.fixture(autouse=True)
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path) -> Iterator[Outside]:
    yield stand_in(monkeypatch, tmp_path, project)
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "the node wrote the real dashboard heartbeat"


def run_state(project: Path, *redo: str, scope: str = "ALL") -> G.LongformState:
    return {"project": project.name, "project_dir": str(project), "scope": scope, "stub": "", "until": "", "redo": list(redo)}


def on_disk(project: Path, plan: object) -> str:
    """Puts the plan on the disk, in one line, and gives the text."""
    text = json.dumps(plan)
    (project / "MUSIC-PLAN.json").write_text(text, encoding="utf-8")
    return text


def ran(update: C.NodeUpdate) -> str:
    """The step's detail, of a node that went well."""
    assert "status" not in update and "error" not in update
    step = update.get("steps", {})["music_plan"]
    assert step["status"] == "ran"
    return step["detail"]


def halted(update: C.NodeUpdate) -> str:
    """The error, of a node that halted the video. Its step says the same, without what the agent or the program printed."""
    error = str(update.get("error"))
    step = update.get("steps", {})["music_plan"]
    assert (update.get("status"), step["status"]) == ("failed", "failed")
    assert error.startswith(f"music_plan: {step['detail']}")
    return error


def variety_command(project: Path) -> list[str]:
    return [sys.executable, "-u", str(LEDGER), "check", "--project", str(project), "--what", "music"]


def docset_command(project: Path) -> list[str]:
    return [sys.executable, "-u", str(DOCSET), str(project), "--stage", "plan"]


# ── before the agent ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("stub", ["ok", "fail"])
def test_a_stub_reads_nothing(tmp_path: Path, outside: Outside, stub: str) -> None:
    update = G.music_plan({"project": "no-video", "project_dir": str(tmp_path / "no-video"), "stub": stub, "until": ""})
    assert "error" not in update and update.get("steps", {})["music_plan"]["status"] == "stub"
    assert outside.asked == []


@pytest.mark.parametrize(("gone", "scope"), [(SPINE, "ALL"), (None, "CH1")])
def test_a_video_without_its_final_spine(project: Path, outside: Outside, gone: str | None, scope: str) -> None:
    """The spine of another scope doesn't count."""
    if gone:
        (project / gone).unlink()
    assert halted(G.music_plan(run_state(project, scope=scope))) == "music_plan: final spine missing"
    assert outside.asked == []


@pytest.mark.parametrize("as_recorded", [None, "", "## CH1 - THE HOOK (0.00-40.00)\n### CH2 - THE DUMP\n"])
def test_a_video_whose_chapters_cant_be_read(project: Path, outside: Outside, as_recorded: str | None) -> None:
    """It is said before a missing catalog, and after the spine is measured."""
    outside.there[CATALOG] = False
    (project / "AS-RECORDED.md").unlink()
    if as_recorded is not None:
        (project / "AS-RECORDED.md").write_text(as_recorded, encoding="utf-8")
    assert halted(G.music_plan(run_state(project))) == (
        "music_plan: no `### CHn - TITLE (tIn-tOut)` chapter headers in AS-RECORDED.md")
    assert outside.asked == [f"length of {SPINE}"]


def test_a_missing_music_catalog(project: Path, outside: Outside) -> None:
    on_disk(project, clean())
    outside.there[CATALOG] = False
    assert halted(G.music_plan(run_state(project))) == f"music_plan: music catalog missing: {CATALOG}"
    assert outside.asked == [f"length of {SPINE}"]


# ── the agent and the plan ──────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("writes", "answer", "said"), [
    (None, (1, "I could not"), "(rc 1)\nI could not"), (None, (0, ""), "(rc 0)"), ("{}", (0, "Done."), "(rc 0)\nDone."),
    ('{"beds": []}', (0, ""), "(rc 0)"), ("not JSON", (0, '```json\n{"bed": 1}\n```'), '(rc 0)\n```json\n{"bed": 1}\n```')])
def test_the_agent_leaves_no_usable_plan(project: Path, outside: Outside, writes: str | None, answer: tuple[int, str],
                                         said: str) -> None:
    outside.agent_writes, outside.agent_answer = writes, answer
    assert halted(G.music_plan(run_state(project))) == (
        f"music_plan: music-placement-strategist returned no usable MUSIC-PLAN.json {said}")
    assert outside.asked == [f"length of {SPINE}", STRATEGIST]


def test_a_plan_the_agent_only_said_is_put_on_the_disk(project: Path, outside: Outside) -> None:
    outside.agent_answer = (1, f"The plan:\n```json\n{json.dumps(clean())}\n```\n")   # its exit code doesn't count
    assert ran(G.music_plan(run_state(project))) == WITH_MUSIC
    assert json.loads((project / "MUSIC-PLAN.json").read_text(encoding="utf-8")) == clean()


def test_a_plan_without_music_that_the_agent_wrote_is_taken_on_the_next_run_only(project: Path, outside: Outside) -> None:
    """As it is today: the run that sent the agent wants beds in the plan. The plan stays on the disk, and the next run,
    which sends no agent, takes it."""
    (project / "PROJECT-LOG.md").write_text(MIKES_RULING, encoding="utf-8")
    outside.agent_writes = json.dumps(silent())
    assert halted(G.music_plan(run_state(project))) == (
        "music_plan: music-placement-strategist returned no usable MUSIC-PLAN.json (rc 0)")
    assert ran(G.music_plan(run_state(project))) == WITHOUT_MUSIC
    assert len(outside.calls) == 1


@pytest.mark.parametrize(("text", "why"), [
    (b"", "Expecting value: line 1 column 1 (char 0)"),
    (b"\xff{}", "'utf-8' codec can't decode byte 0xff in position 0: invalid start byte")])
def test_a_plan_on_the_disk_that_is_no_json(project: Path, outside: Outside, text: bytes, why: str) -> None:
    """The agent isn't sent for it: the plan is fixed by hand, or done again with --redo."""
    (project / "MUSIC-PLAN.json").write_bytes(text)
    assert halted(G.music_plan(run_state(project))) == f"music_plan: MUSIC-PLAN.json invalid JSON: {why}"
    assert outside.asked == [f"length of {SPINE}"]


@pytest.mark.parametrize(("plan", "kind"), [([], "list"), (None, "NoneType"), ("beds", "str"), (7, "int")])
def test_a_plan_that_is_no_json_object_crashes_the_node(project: Path, plan: object, kind: str) -> None:
    """As it is today."""
    on_disk(project, plan)
    with pytest.raises(AttributeError, match=f"^'{kind}' object has no attribute 'get'$"):
        G.music_plan(run_state(project))


def test_a_plan_the_agent_wrote_is_judged_too(project: Path, outside: Outside) -> None:
    """The check comes before the two commands."""
    outside.agent_writes = json.dumps(changed(clean(), {"beds/0/cover": "fade"}))
    assert halted(G.music_plan(run_state(project))) == (
        "music_plan: MUSIC-PLAN.json failed verification: CH1 bed cover must be loop|oneshot|section, got 'fade' (fix "
        "MUSIC-PLAN.json and re-drive; --redo music_plan re-runs the strategist instead)")
    assert outside.asked == [f"length of {SPINE}", STRATEGIST]


def test_a_plan_on_the_disk_needs_no_agent(project: Path, outside: Outside) -> None:
    text = on_disk(project, clean())
    assert ran(G.music_plan(run_state(project, "coverage"))) == WITH_MUSIC    # another node's --redo
    assert outside.asked == [*MEASURED, "usage_ledger.py", "lint_docset.py"]
    assert outside.commands == [variety_command(project), docset_command(project)]
    assert (project / "MUSIC-PLAN.json").read_text(encoding="utf-8") == text


def test_redo_sends_the_agent(project: Path, outside: Outside) -> None:
    on_disk(project, silent())
    outside.agent_writes = json.dumps(clean())
    assert ran(G.music_plan(run_state(project, "music_plan"))) == WITH_MUSIC
    assert outside.asked == [MEASURED[0], STRATEGIST, *MEASURED[1:], "usage_ledger.py", "lint_docset.py"]


def test_redo_with_an_agent_that_fails_goes_on_with_the_old_plan(project: Path, outside: Outside) -> None:
    """As it is today: the old plan is still on the disk, and the node can't tell it from a new one."""
    on_disk(project, clean())
    outside.agent_answer = (1, "API Error")
    assert ran(G.music_plan(run_state(project, "music_plan"))) == WITH_MUSIC
    assert len(outside.calls) == 1


def test_the_beds_and_the_chapters_are_counted_apart(project: Path) -> None:
    (project / "AS-RECORDED.md").write_text(HEADERS.splitlines()[0], encoding="utf-8")
    on_disk(project, clean())
    assert ran(G.music_plan(run_state(project))).startswith("MUSIC-PLAN.json ok (3 beds over 1 chapters), ")


# ── the variety check ───────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("answer", [
    (1, "USAGE-LINT FAIL what=music fails=1 warns=0\n"), (0, "USAGE-LINT FAIL what=music fails=1 warns=0\n"), (1, VARIED),
    (0, "nothing to say\n"), (0, ""), (0, f"  {VARIED}"), (0, "USAGE-LINT PASS\n")])
def test_a_plan_that_repeats_the_video_before(project: Path, outside: Outside, answer: tuple[int, str]) -> None:
    """A check that prints no verdict halts the video with the same words."""
    on_disk(project, clean())
    outside.says["usage_ledger.py"] = answer
    assert halted(G.music_plan(run_state(project))) == REPEATS
    assert outside.commands == [variety_command(project)]


def test_the_verdict_is_found_among_other_lines(project: Path, outside: Outside) -> None:
    on_disk(project, clean())
    lines = ("WARN one", "USAGE-LINT PASS what=music fails=0 warns=12", "USAGE-LINT FAIL what=x fails=1 warns=1")
    outside.says["usage_ledger.py"] = (0, "\n".join(lines))
    assert ran(G.music_plan(run_state(project))) == WITH_MUSIC.replace("1 warns", "12 warns")


def test_without_the_ledger_tool_the_variety_is_not_checked(project: Path, outside: Outside) -> None:
    on_disk(project, clean())
    outside.there[LEDGER] = False
    assert ran(G.music_plan(run_state(project))) == WITH_MUSIC.replace(
        "variety PASS (0 fails, 1 warns)", "usage ledger tool missing (variety not checked)")
    assert outside.commands == [docset_command(project)]


# ── the document lint ───────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("plan", [clean(), silent()])
@pytest.mark.parametrize(("returncode", "output"), [
    (1, "FAIL DATA.md\nDOCSET-LINT FAIL stage=plan fails=1 warns=0\n"), (0, "DOCSET-LINT FAIL stage=plan fails=1 warns=0\n"),
    (1, COMPLETE), (0, "Traceback\n")])
def test_an_incomplete_document_set(project: Path, outside: Outside, plan: Plan, returncode: int, output: str) -> None:
    (project / "PROJECT-LOG.md").write_text(MIKES_RULING, encoding="utf-8")
    on_disk(project, plan)
    outside.says["lint_docset.py"] = (returncode, output)
    assert halted(G.music_plan(run_state(project))) == f"{INCOMPLETE}\n{output}"


# ── a video without music ───────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("ruling", [MIKES_RULING, "no music", "NO  BED", "There is no\nmusic.", "no-one said it, but: no music!"])
def test_no_music_with_mikes_ruling_on_record(project: Path, outside: Outside, ruling: str) -> None:
    """No file is measured, and the variety isn't checked."""
    on_disk(project, silent())
    (project / "PROJECT-LOG.md").write_text(ruling, encoding="utf-8")
    assert ran(G.music_plan(run_state(project))) == WITHOUT_MUSIC
    assert outside.asked == [f"length of {SPINE}", "lint_docset.py"]
    assert outside.commands == [docset_command(project)]


@pytest.mark.parametrize("log", [None, "", "The music is loud.", "no musical chairs", "no soft music", "casino music"])
def test_no_music_without_a_ruling(project: Path, outside: Outside, log: str | None) -> None:
    on_disk(project, silent())
    if log is not None:
        (project / "PROJECT-LOG.md").write_text(log, encoding="utf-8")
    assert halted(G.music_plan(run_state(project))) == NO_RULING
    assert outside.commands == []


def test_a_ruling_in_the_constraints_file_is_not_seen(project: Path) -> None:
    """As it is today, against what the halt says: `common.DOCS` names no CONSTRAINTS.md, so the node never opens it."""
    on_disk(project, silent())
    (project / "CONSTRAINTS.md").write_text(MIKES_RULING, encoding="utf-8")
    assert halted(G.music_plan(run_state(project))) == NO_RULING


def test_a_project_log_with_a_byte_that_is_no_utf8(project: Path) -> None:
    on_disk(project, silent())
    (project / "PROJECT-LOG.md").write_bytes(b"caf\xe9: no music\n")
    assert ran(G.music_plan(run_state(project))) == WITHOUT_MUSIC


@pytest.mark.parametrize(("changes", "said"), [
    ({"no_music": False}, "beds is empty"), ({"no_music": 1}, "beds is empty"), ({"no_music": "true"}, "beds is empty"),
    ({"no_music": GONE, "beds": GONE}, "missing key beds")])
def test_only_a_true_no_music_counts(project: Path, changes: Changes, said: str) -> None:
    on_disk(project, changed(silent(), changes))
    (project / "PROJECT-LOG.md").write_text(MIKES_RULING, encoding="utf-8")
    assert f"failed verification: {said} (fix" in halted(G.music_plan(run_state(project)))


# ── gate_plan ───────────────────────────────────────────────────────────────────────────────────────────────────────
def gate_step(update: C.NodeUpdate) -> tuple[str, str]:
    assert "status" not in update and "error" not in update
    step = update.get("steps", {})["gate_plan"]
    return step["status"], step["detail"]


def test_the_gate_shows_mike_the_plan(project: Path, outside: Outside) -> None:
    """It lists the three documents, there or not."""
    assert gate_step(G.gate_plan(run_state(project))) == ("ran", "approved on resume")
    assert outside.questions == [{
        "gate": "plan", "project": "music-video", "what": "the cover plan, the music plan and the BROLL-PLAN worklists",
        "review": [str(project / name) for name in ("COVER-PLAN.json", "MUSIC-PLAN.json", "BROLL-PLAN.md")],
        "resume": 'python video-creation/longform-edited/graph/run.py longform --project "music-video" --resume --approve plan'}]
    assert C.gate_done(project, "plan") is not None and not (project / "CLIPS-TO-WATCH.md").exists()


def test_the_gate_lists_the_clips_sheet_last(project: Path, outside: Outside) -> None:
    clip = {"id": "CLIP-1", "who": "a judge", "source": "https://youtu.be/abc", "start": "1:02", "end": "1:09"}
    (project / "COVER-PLAN.json").write_text(json.dumps({"clip_inserts": [clip]}), encoding="utf-8")
    G.gate_plan(run_state(project))
    names = ("COVER-PLAN.json", "MUSIC-PLAN.json", "BROLL-PLAN.md", "CLIPS-TO-WATCH.md")
    assert outside.questions[0]["review"] == [str(project / name) for name in names]
    assert "https://youtu.be/abc?t=62" in (project / "CLIPS-TO-WATCH.md").read_text(encoding="utf-8")


def test_an_approved_gate_asks_nothing(project: Path, outside: Outside) -> None:
    state = run_state(project)
    state["approve"] = ["plan"]
    assert gate_step(G.gate_plan(state)) == ("ran", "approved via flag")
    assert gate_step(G.gate_plan(run_state(project)))[0] == "skipped"
    assert outside.questions == []


# ── the lint_docset node, which runs the same lint before the build ─────────────────────────────────────────────────
def test_the_whole_document_set_is_linted_before_the_build(project: Path, outside: Outside) -> None:
    outside.says["lint_docset.py"] = (0, "WARN DATA.md\nDOCSET-LINT PASS stage=build fails=0 warns=7\n")
    step = G.lint_docset(run_state(project)).get("steps", {})["lint_docset"]
    assert (step["status"], step["detail"]) == ("ran", "docset PASS (7 warning(s) to review)")
    assert outside.commands == [[*docset_command(project)[:-1], "build"]]
    outside.says["lint_docset.py"] = (1, "FAIL DATA.md\n")
    assert G.lint_docset(run_state(project)).get("error") == (
        "lint_docset: document set fails the pre-build gate (see FAIL lines above)\nFAIL DATA.md\n")
