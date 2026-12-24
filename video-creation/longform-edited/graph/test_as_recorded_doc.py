"""Pins the longform graph's as_recorded node while longform_graph.py is split into one module per stage (Mike's order D3-1,
roadmap D3): the prompt of the agent that writes AS-RECORDED.md, letter for letter, the command of its format lint, how the
lint's answer is read, and the check of the window kinds in a video with both kinds of face scene (FACE MODE = mixed).

The prompt below is what longform_graph.py made before the split. A path inside the project is written «SCREENPLAY.md», and
a {name} is filled by its test. A prompt that changes on purpose changes here in the same commit.

Nothing real runs, and the made-up project is in pytest's temp folder. Three things are replaced:
- `C.spawn_agent`, so no `claude` agent starts;
- `subprocess.Popen`, so the lint doesn't start: what C.run_streaming is given arrives there as it is;
- `subprocess.run`, which the node uses for ffprobe only: a film here is an empty file with a made-up length.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_as_recorded_doc.py
"""
from __future__ import annotations

import io
import json
import re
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

PROMPT = """\
Author AS-RECORDED.md for the longform-edited project `spoken-video` (folder `«.»`).
FINAL spine: `«spine/{scope}.d.desilenced.mp4»` ({length}s). Word-time JSON (cue source, never edit): `«spine/{scope}.d.desilenced.medium-words.json»`. Transcriber breakdown + flags: `«spine/{scope}.d.desilenced.segments.txt»`. Screenplay: `«SCREENPLAY.md»`. Rulings + decisions: `«PROJECT-LOG.md»`. Guards: `«DATA.md»`.
SHAPE: copy video-creation/longform-edited/skills/doc-reference/AS-RECORDED.reference.md exactly; format owner video-creation/longform-edited/screenplay.md § AS-RECORDED. Measure the FACE windows from the picture (blackdetect), list the timecode chain from spine/, quote the words as SPOKEN, mark every beat row KEPT / CHANGED / AD-LIB / DROPPED, put the Whisper mishears in their own section, and carry the flags.
{mixed}Write EXACTLY this file: `«AS-RECORDED.md»`. The graph runs lint_as_recorded.py on it and halts on a format failure. No em dashes. Finish by printing: AS-RECORDED-OK path=«AS-RECORDED.md»"""

# in PROMPT when the video has both kinds of face scene
MIXED = """\
FACE MODE = MIXED (Mike, 2026-11-09; longform-edited.md house rule #1c): the picture has TWO kinds of visible window, both non-black, so blackdetect finds both: 👤 `[FACE]` beats (the full camera) and 🖥️ `[SCREENSHARE]` beats (Mike's screen-share layout: webcam bottom-right, CTA box top-right). List EVERY visible window in `## FACE windows` and name its kind in the scripted-beat cell: `CH2 Beat 3 [FACE]` or `CH2 Beat 4 [SCREENSHARE]`, exactly ONE kind per row. Where a FACE beat and a SCREENSHARE beat run back to back with no black between them, blackdetect returns ONE window: split it into two rows at the OBS scene-switch frame (find the frame from the picture, where the webcam layout appears or leaves). The graph reads the kinds with scripts/window_kinds.py and checks them, IN ORDER, against the cover-blackout map `{scope}.b.blackout.mp4.cover.json` in spine/ (it tagged each window from the screenplay); a count or order mismatch halts the node. Run `python video-creation/longform-edited/scripts/window_kinds.py "«.»"` before you finish: it must print WINDOW-KINDS PASS.
"""

SPINE, WORDS, DOC = "spine/ALL.d.desilenced.mp4", "spine/ALL.d.desilenced.medium-words.json", "AS-RECORDED.md"
COVER_MAP = "spine/ALL.b.blackout.mp4.cover.json"
PASSED = "AS-RECORDED-LINT PASS faces=6 fails=0 file=AS-RECORDED.md\n"
FAILED = "FAIL  no beat verdicts\nAS-RECORDED-LINT FAIL faces=2 fails=1 file=AS-RECORDED.md\n"
LONG_ENOUGH = "w" * 1501   # bytes: a shorter AS-RECORDED.md is written again


# ── the stand-ins ───────────────────────────────────────────────────────────────────────────────────────────────────
class AgentCall(NamedTuple):
    """What a node hands to C.spawn_agent, but for the state."""
    node: str
    agent: str
    prompt: str
    log_name: str


class FakeAgent:
    """C.spawn_agent: keeps each call, writes AS-RECORDED.md when it has one, then answers."""

    def __init__(self, project: Path) -> None:
        self.project = project
        self.calls: list[AgentCall] = []
        self.writes: str | None = "# As recorded\n"
        self.answer: tuple[int, str] = (0, "")

    def __call__(self, _state: object, node: str, agent: str, prompt: str, log_name: str) -> tuple[int, str]:
        self.calls.append(AgentCall(node, agent, prompt, log_name))
        if self.writes is not None:
            (self.project / DOC).write_text(self.writes, encoding="utf-8")
        return self.answer


class FakeLint:
    """subprocess.Popen under C.run_streaming: keeps each command, prints `output` and exits with `returncode`."""

    def __init__(self) -> None:
        self.commands: list[list[str]] = []
        self.output, self.returncode, self.pid = PASSED, 0, 0
        self.stdout = io.StringIO()

    def __call__(self, cmd: list[str], **_options: object) -> FakeLint:
        self.commands.append(cmd)
        self.stdout = io.StringIO(self.output)
        return self

    def wait(self) -> int:
        return self.returncode


class FakeFilms:
    """subprocess.run, for ffprobe: knows the length of each film, and keeps each question."""

    def __init__(self, project: Path) -> None:
        self.project = project
        self.lengths = {SPINE: "70.041667"}
        self.asked: list[str] = []

    def __call__(self, cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        entries, name = cmd[4], Path(cmd[-1]).relative_to(self.project).as_posix()
        assert cmd[0] == "ffprobe" and entries == "format=duration"
        self.asked.append(name)
        return subprocess.CompletedProcess(cmd, 0, self.lengths.get(name, ""), "")


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A project with a final spine and its words."""
    folder = tmp_path / "spoken-video"
    (folder / "spine").mkdir(parents=True)
    write(folder, SPINE)
    write(folder, WORDS)
    return folder


@pytest.fixture
def agent(monkeypatch: pytest.MonkeyPatch, project: Path) -> FakeAgent:
    fake = FakeAgent(project)
    monkeypatch.setattr(C, "spawn_agent", fake)
    return fake


@pytest.fixture
def lint(monkeypatch: pytest.MonkeyPatch) -> FakeLint:
    fake = FakeLint()
    monkeypatch.setattr(subprocess, "Popen", fake)
    return fake


@pytest.fixture
def films(monkeypatch: pytest.MonkeyPatch, project: Path) -> FakeFilms:
    fake = FakeFilms(project)
    monkeypatch.setattr(subprocess, "run", fake)
    return fake


@pytest.fixture(autouse=True)
def nothing_real(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path, agent: FakeAgent, lint: FakeLint,
                 films: FakeFilms) -> Iterator[None]:
    """Every stand-in is there in every test, and the dashboard heartbeat stays away: C.write_progress gives up when it
    can't make the C.DATA folder, and nobody can make a folder inside a file (as in test_longform_stub_run.py)."""
    a_file = tmp_path / "a-file"
    a_file.write_text("", encoding="utf-8")
    monkeypatch.setattr(C, "DATA", a_file / "data")
    yield
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "a node wrote the real dashboard heartbeat"


def write(project: Path, name: str, words: str = "") -> None:
    (project / name).write_text(words, encoding="utf-8")


def run_state(project: Path, stub: str = "") -> G.LongformState:
    return {"project": project.name, "project_dir": str(project), "stub": stub, "until": ""}


def step(update: C.NodeUpdate) -> tuple[str, str]:
    """The node's status and detail, once it is sure the run goes on."""
    assert "status" not in update and "error" not in update
    done = update.get("steps", {})["as_recorded"]
    return done["status"], done["detail"]


def failure(update: C.NodeUpdate) -> str:
    """What the failed node says."""
    assert update.get("status") == "failed"
    return update.get("error", "")


# ── the prompt ──────────────────────────────────────────────────────────────────────────────────────────────────────
def call(project: Path, scope: str = "ALL", length: str = "70.04", mixed: str = "") -> AgentCall:
    """The call with the prompt for this video, each «path» in it made a path of the project."""
    text = PROMPT.format(scope=scope, length=length, mixed=mixed.format(scope=scope))
    prompt = re.sub("«(.+?)»", lambda path: str(project / path[1]), text)
    return AgentCall("as_recorded", "as-recorded-author", prompt, "agent-as_recorded-spoken-video.log")


@pytest.mark.parametrize(("face_mode", "clause"), [(None, ""), ("gated", ""), ("screenshare", ""), ("mixed", MIXED)])
def test_the_authors_prompt(project: Path, agent: FakeAgent, face_mode: str | None, clause: str) -> None:
    if face_mode is not None:
        C.set_setting(project, "face_mode", face_mode)
    G.as_recorded(run_state(project))
    assert agent.calls == [call(project, mixed=clause)]


def test_the_authors_prompt_for_some_chapters(project: Path, agent: FakeAgent, films: FakeFilms) -> None:
    for end in (".mp4", ".medium-words.json"):   # and ffprobe can't tell the length of this one
        write(project, f"spine/CH1-CH3.d.desilenced{end}")
    C.set_setting(project, "face_mode", "mixed")
    state = run_state(project)
    state["scope"] = "CH1-CH3"
    G.as_recorded(state)
    assert agent.calls == [call(project, scope="CH1-CH3", length="0.00", mixed=MIXED)]


# ── when the agent is sent, and what it leaves ──────────────────────────────────────────────────────────────────────
def test_the_agent_writes_the_document(project: Path, agent: FakeAgent, lint: FakeLint, films: FakeFilms) -> None:
    agent.answer = (1, "a bad ending")   # only the file on disk counts
    assert step(G.as_recorded(run_state(project))) == ("ran", "AS-RECORDED.md written, lint PASS (6 FACE windows)")
    assert len(agent.calls) == len(lint.commands) == 1
    assert films.asked == [SPINE, SPINE]   # for the prompt, then for the lint


def test_a_good_document_is_kept_until_it_is_told_to_redo_it(project: Path, agent: FakeAgent, films: FakeFilms) -> None:
    write(project, DOC, LONG_ENOUGH)
    state = run_state(project)
    state["redo"] = ["coverage"]
    assert step(G.as_recorded(state)) == ("skipped", "AS-RECORDED.md present, lint PASS (6 FACE windows)")
    assert agent.calls == [] and films.asked == [SPINE]
    state["redo"] = ["as_recorded"]
    assert step(G.as_recorded(state))[0] == "ran"
    assert len(agent.calls) == 1


def test_a_document_that_is_too_small_is_written_again(project: Path, agent: FakeAgent) -> None:
    write(project, DOC, LONG_ENOUGH[1:])
    assert step(G.as_recorded(run_state(project)))[0] == "ran"
    assert len(agent.calls) == 1


def test_a_document_on_disk_that_fails_its_lint(project: Path, agent: FakeAgent, lint: FakeLint) -> None:
    write(project, DOC, LONG_ENOUGH)
    lint.returncode, lint.output = 1, FAILED
    assert failure(G.as_recorded(run_state(project))) == (
        f"as_recorded: AS-RECORDED.md on disk fails its format lint\n{FAILED}")
    assert agent.calls == []


def test_a_new_document_that_fails_its_lint(project: Path, agent: FakeAgent, lint: FakeLint) -> None:
    agent.answer = (0, "ALL DONE")
    lint.returncode, lint.output = 1, FAILED
    assert failure(G.as_recorded(run_state(project))) == (
        "as_recorded: AS-RECORDED.md failed its format lint (see FAIL lines above; fix, then --redo as_recorded or resume)\n"
        + FAILED)


def test_an_agent_that_writes_nothing(project: Path, agent: FakeAgent, lint: FakeLint) -> None:
    agent.writes, agent.answer = None, (3, "I could not do it")
    assert failure(G.as_recorded(run_state(project))) == (
        f"as_recorded: as-recorded-author did not write {project / DOC} (rc 3)\nI could not do it")
    assert lint.commands == []


def test_an_older_document_stands_in_for_an_agent_that_writes_nothing(project: Path, agent: FakeAgent) -> None:
    write(project, DOC, "a short one")
    agent.writes, agent.answer = None, (3, "I could not do it")
    assert step(G.as_recorded(run_state(project))) == ("ran", "AS-RECORDED.md written, lint PASS (6 FACE windows)")


@pytest.mark.parametrize("missing", [SPINE, WORDS])
def test_the_spine_and_its_words_must_be_there(project: Path, agent: FakeAgent, films: FakeFilms, missing: str) -> None:
    write(project, DOC, LONG_ENOUGH)
    write(project, "spine/ALL.c.desilenced.medium-words.json")   # the words of an older spine
    (project / missing).unlink()
    assert failure(G.as_recorded(run_state(project))) == (
        "as_recorded: final spine / word JSON missing (verify_spine should have halted)")
    assert agent.calls == films.asked == []


def test_a_stub_never_looks_at_the_disk(project: Path, agent: FakeAgent, lint: FakeLint, films: FakeFilms) -> None:
    (project / SPINE).unlink()
    for kind in ("ok", "fail"):
        assert step(G.as_recorded(run_state(project, kind))) == ("stub", "")
    assert agent.calls == lint.commands == films.asked == []


# ── the lint ────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("length", "face_max", "face_mode", "options"), [
    ("70.041667", None, None, ["--duration", "70.042"]), ("", None, "gated", []), ("0.0", None, "screenshare", []),
    ("70.041667", 6, None, ["--duration", "70.042", "--face-max", "6"]), ("", 0, None, ["--face-max", "0"]),
    ("70.041667", 6, "mixed", ["--duration", "70.042", "--face-max", "6", "--face-mode", "mixed"]),
    ("", None, "mixed", ["--face-mode", "mixed"])])
@pytest.mark.parametrize("on_disk", [False, True])
def test_the_lint_command(project: Path, lint: FakeLint, films: FakeFilms, on_disk: bool, length: str, face_max: int | None,
                          face_mode: str | None, options: list[str]) -> None:
    if on_disk:
        write(project, DOC, LONG_ENOUGH)
    if face_mode is not None:
        C.set_setting(project, "face_mode", face_mode)
    films.lengths[SPINE] = length
    state = run_state(project)
    state["face_max"] = face_max
    assert step(G.as_recorded(state))[0] == ("skipped" if on_disk else "ran")
    tool = GRAPH.parent / "skills" / "doc-reference" / "lint_as_recorded.py"
    assert lint.commands == [[sys.executable, "-u", str(tool), str(project / DOC), *options]]


@pytest.mark.parametrize(("returncode", "output", "faces"), [
    (0, PASSED, 6), (0, f"WARN  a long line\n{PASSED}the end\n", 6),
    (0, "AS-RECORDED-LINT PASS faces=3 fails=0\nAS-RECORDED-LINT FAIL faces=2 fails=1\n", 3),   # the first line counts
    (1, PASSED, None), (0, FAILED, None), (0, f"  {PASSED}", None), (0, "AS-RECORDED-LINT PASS faces=6\n", None), (0, "", None)])
def test_how_the_lints_answer_is_read(project: Path, lint: FakeLint, returncode: int, output: str, faces: int | None) -> None:
    write(project, DOC, LONG_ENOUGH)
    lint.returncode, lint.output = returncode, output
    update = G.as_recorded(run_state(project))
    if faces is not None:
        assert step(update) == ("skipped", f"AS-RECORDED.md present, lint PASS ({faces} FACE windows)")
    else:
        assert failure(update) == "as_recorded: AS-RECORDED.md on disk fails its format lint" + (f"\n{output}" if output else "")


# ── FACE MODE = mixed: the kinds of the windows ─────────────────────────────────────────────────────────────────────
TWO_WINDOWS = """\
## FACE windows
| # | window | beat | seconds |
| 1 | 0.00 - 4.25 | CH1 Beat 1 [FACE] | 4.25 |
| 2 | 30.10 - 34.50 | CH2 Beat 4 [SCREENSHARE] | 4.40 |
"""
SEEN = "[longform] visible windows: F1 0.00-4.25 face, F2 30.10-34.50 screenshare\n"
ONE_WINDOW = json.dumps([{"start": 0, "kind": "face"}])
OTHER_KINDS = json.dumps([{"start": 0, "kind": "face"}, {"start": 41, "kind": "face"}])
DISAGREE = ("FAIL  window kinds (FACE MODE = mixed): AS-RECORDED FACE window 2 (30.10-34.50s) is screenshare, the cover-blackout "
            "map's window 2 is face (same order on both spines): fix the wrong one\n")


@pytest.fixture
def two_windows(project: Path, agent: FakeAgent) -> None:
    """A video with both kinds of face scene, and an agent that lists one of each."""
    C.set_setting(project, "face_mode", "mixed")
    agent.writes = TWO_WINDOWS


@pytest.mark.parametrize("cover_map", [None, json.dumps([{"start": 0, "kind": "face"}, {"start": 41, "kind": "screenshare"}])])
def test_the_windows_are_listed(project: Path, two_windows: None, capsys: pytest.CaptureFixture[str],
                                cover_map: str | None) -> None:
    if cover_map is not None:
        write(project, COVER_MAP, cover_map)
    assert step(G.as_recorded(run_state(project))) == ("ran", "AS-RECORDED.md written, lint PASS (6 FACE windows)")
    assert f"{PASSED}{SEEN}" in capsys.readouterr().out


def test_window_kinds_that_do_not_match(project: Path, two_windows: None, capsys: pytest.CaptureFixture[str]) -> None:
    write(project, COVER_MAP, OTHER_KINDS)
    assert failure(G.as_recorded(run_state(project))) == (
        "as_recorded: AS-RECORDED.md failed its format lint (see FAIL lines above; fix, then --redo as_recorded or resume)\n"
        f"{PASSED}\n{DISAGREE}")
    printed = capsys.readouterr().out
    assert f"{PASSED}{DISAGREE}" in printed and SEEN not in printed


def test_window_kinds_that_do_not_match_in_a_document_on_disk(project: Path, two_windows: None, agent: FakeAgent) -> None:
    write(project, DOC, TWO_WINDOWS + LONG_ENOUGH)
    write(project, COVER_MAP, ONE_WINDOW)
    said = failure(G.as_recorded(run_state(project)))
    assert said.startswith(
        f"as_recorded: AS-RECORDED.md on disk fails its format lint\n{PASSED}\nFAIL  window kinds (FACE MODE = mixed): the "
        "cover-blackout map ALL.b.blackout.mp4.cover.json tags 1 visible window(s) (face) but AS-RECORDED.md lists 2 (")
    assert agent.calls == []


def test_the_cover_map_of_the_runs_own_scope_counts(project: Path, two_windows: None) -> None:
    for end in (".mp4", ".medium-words.json"):
        write(project, f"spine/CH2.d.desilenced{end}")
    write(project, COVER_MAP.replace("ALL", "CH2"), OTHER_KINDS)
    assert step(G.as_recorded(run_state(project)))[0] == "ran"   # the scope is ALL when the run names none
    state = run_state(project)
    state["scope"] = "CH2"
    assert DISAGREE in failure(G.as_recorded(state))


@pytest.mark.parametrize(("face_mode", "returncode", "output"), [
    ("mixed", 1, FAILED), ("gated", 0, PASSED), ("screenshare", 0, PASSED)])
def test_the_kinds_are_read_only_after_a_good_lint_of_a_mixed_video(project: Path, two_windows: None, lint: FakeLint,
                                                                    capsys: pytest.CaptureFixture[str], face_mode: str,
                                                                    returncode: int, output: str) -> None:
    C.set_setting(project, "face_mode", face_mode)
    write(project, COVER_MAP, OTHER_KINDS)
    lint.returncode, lint.output = returncode, output
    assert G.as_recorded(run_state(project)).get("status") == ("failed" if returncode else None)
    printed = capsys.readouterr().out
    assert "visible windows" not in printed and "window kinds" not in printed
