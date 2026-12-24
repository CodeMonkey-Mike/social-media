"""Pins what the longform graph's spine stage does, from the raw takes to the checked final spine, while longform_graph.py
is split into one module per stage (Mike's order D3-1, roadmap D3): the takes it compresses and the command for it, what
each step accepts, what it says, and what it asks ffprobe. The agents' prompts are pinned in test_spine_prompts.py. Each
reason to refuse a spine file, and the last step, verify_spine, are pinned in test_spine_check.py.

Nothing real runs, and the made-up project is in pytest's temp folder. Four things are replaced:
- `C.spawn_agent`, so no `claude` agent starts;
- `subprocess.Popen`, so no program starts: what C.run_streaming is given arrives there as it is;
- `subprocess.run`, which the stage uses for ffprobe only: a film here is an empty file with a made-up length;
- `langgraph.types.interrupt`, which C.gate stops the run with.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_spine_prep.py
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

Files = dict[str, float | str]   # by path in the project: a film of so many seconds, or a text file's words


# ── the stand-ins ───────────────────────────────────────────────────────────────────────────────────────────────────
class FakeDisk:
    """The made-up project's files, with the length of each film, and the ffprobe that knows them."""

    def __init__(self, project: Path) -> None:
        self.project = project
        self.lengths: dict[Path, float] = {}
        self.asked: list[str] = []

    def write(self, files: Files) -> None:
        for name, what in files.items():
            path = self.project / name
            if isinstance(what, str):
                path.write_text(what, encoding="utf-8")
            else:
                path.write_bytes(b"")
                self.lengths[path] = what

    def ffprobe(self, cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        """subprocess.run: keeps each question. Every film has 30 frames a second, and its two streams end together."""
        entries, path = cmd[4], Path(cmd[-1])
        assert cmd == ["ffprobe", "-v", "error", "-show_entries", entries, "-of", "default=noprint_wrappers=1:nokey=1",
                       str(path)]
        self.asked.append(f"{entries} {path.relative_to(self.project).as_posix()}")
        if path not in self.lengths:
            return subprocess.CompletedProcess(cmd, 1, "", "Invalid data found when processing input")
        length = f"{self.lengths[path]:.6f}\n"
        answers = {"format=duration": length, "stream=r_frame_rate": "30/1\n0/0\n",
                   "stream=start_time,duration": f"0.000000\n{length}" * 2}
        return subprocess.CompletedProcess(cmd, 0, answers[entries], "")


class FakeAgent:
    """C.spawn_agent: leaves the files the agent would leave, then answers."""

    def __init__(self, disk: FakeDisk) -> None:
        self.disk = disk
        self.names: list[str] = []
        self.leaves: Files = {}
        self.answer: tuple[int, str] = (0, "")

    def __call__(self, _state: object, _node: str, agent: str, _prompt: str, _log_name: str) -> tuple[int, str]:
        self.names.append(agent)
        self.disk.write(self.leaves)
        return self.answer


class FakeProgram:
    """subprocess.Popen under C.run_streaming: keeps each command, leaves its files, prints `output` and exits with
    `returncode`."""

    def __init__(self, disk: FakeDisk) -> None:
        self.disk = disk
        self.commands: list[list[str]] = []
        self.leaves: Files = {}
        self.output, self.returncode, self.pid = "", 0, 0
        self.stdout = io.StringIO()

    def __call__(self, cmd: list[str], **_options: object) -> FakeProgram:
        self.commands.append(cmd)
        self.disk.write(self.leaves)
        self.stdout = io.StringIO(self.output)
        return self

    def wait(self) -> int:
        return self.returncode


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "spine-video"
    (folder / "raw").mkdir(parents=True)
    (folder / "spine").mkdir()
    return folder


@pytest.fixture
def disk(monkeypatch: pytest.MonkeyPatch, project: Path) -> FakeDisk:
    fake = FakeDisk(project)
    monkeypatch.setattr(subprocess, "run", fake.ffprobe)
    return fake


@pytest.fixture
def agent(monkeypatch: pytest.MonkeyPatch, disk: FakeDisk) -> FakeAgent:
    fake = FakeAgent(disk)
    monkeypatch.setattr(C, "spawn_agent", fake)
    return fake


@pytest.fixture
def program(monkeypatch: pytest.MonkeyPatch, disk: FakeDisk) -> FakeProgram:
    fake = FakeProgram(disk)
    monkeypatch.setattr(subprocess, "Popen", fake)
    return fake


@pytest.fixture(autouse=True)
def nothing_real(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path, agent: FakeAgent,
                 program: FakeProgram) -> Iterator[None]:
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


# ── compress ────────────────────────────────────────────────────────────────────────────────────────────────────────
PROXY, TAKES = "spine/ALL.lowbps.mp4", "spine/ALL.lowbps.takes.json"
THREE_RAW: Files = {"raw/take10.mkv": 30.0, "raw/take2.mkv": 60.0, "raw/Take3.MOV": 10.0}
THREE_LISTED = json.dumps({"takes": [{"file": "take2.mkv", "start": 0}, {"file": "Take3.MOV", "start": 60},
                                     {"file": "take10.mkv", "start": 70}]})


def low_bps_command(project: Path, scope: str, *takes: str) -> list[str]:
    return [sys.executable, "-u", str(GRAPH.parent / "scripts" / "to_low_bps.py"), *[str(project / "raw" / t) for t in takes],
            "--out", str(project / "spine" / f"{scope}.lowbps.mp4")]


@pytest.mark.parametrize(("scope", "raw", "takes"), [
    ("ALL", ["ALL.mkv", "a-test.mkv"], ["ALL.mkv"]),                              # the take named like the scope
    ("CH1-CH3", ["CH4-CH9.mkv", "CH1-CH3.mp4"], ["CH1-CH3.mp4"]),
    ("ALL", ["ALL.mp4", "ALL.mkv"], ["ALL.mkv"]),
    ("CH1", ["2026-12-24 10-00-00.mkv", "notes.txt"], ["2026-12-24 10-00-00.mkv"]),   # the only take
    ("ALL", ["take10.mkv", "take2.mkv", "Take3.MOV"], ["take2.mkv", "Take3.MOV", "take10.mkv"]),   # every take
])
def test_compress_picks_its_takes(project: Path, disk: FakeDisk, program: FakeProgram, scope: str, raw: list[str],
                                  takes: list[str]) -> None:
    disk.write({f"raw/{name}": 10.0 for name in raw})
    program.leaves = {f"spine/{scope}.lowbps.mp4": 10.0 * len(takes), f"spine/{scope}.lowbps.takes.json": THREE_LISTED}
    state = run_state(project)
    state["scope"] = scope
    assert step(G.compress(state), "compress")[0] == "ran"
    assert program.commands == [low_bps_command(project, scope, *takes)]


@pytest.mark.parametrize(("scope", "raw"), [("CH1", ["take1.mkv", "take2.mkv"]), ("ALL", []), ("ALL", ["notes.txt"])])
def test_compress_never_guesses_a_take(project: Path, disk: FakeDisk, program: FakeProgram, scope: str, raw: list[str]) -> None:
    disk.write({f"raw/{name}": 10.0 for name in raw})
    state = run_state(project)
    state["scope"] = scope
    assert failure(G.compress(state)) == (
        f"compress: could not pick the raw take in raw/ (name it {scope}.mkv per comp-build.md 13a)")
    assert program.commands == []


def test_compress_says_what_it_made_of_one_take(project: Path, disk: FakeDisk, program: FakeProgram) -> None:
    disk.write({"raw/ALL.mkv": 100.0})
    program.leaves = {PROXY: 100.04}
    assert step(G.compress(run_state(project)), "compress") == ("ran", "ALL.lowbps.mp4 (100.0s)")
    assert disk.asked == ["format=duration raw/ALL.mkv", f"format=duration {PROXY}"]


def test_compress_says_what_it_made_of_three_takes(project: Path, disk: FakeDisk, program: FakeProgram) -> None:
    disk.write(THREE_RAW)
    program.leaves = {PROXY: 100.0, TAKES: THREE_LISTED}
    assert step(G.compress(run_state(project)), "compress") == (
        "ran", "ALL.lowbps.mp4 (100.0s) = 3 takes joined in name order: take2.mkv, Take3.MOV, take10.mkv")
    assert disk.asked == ["format=duration raw/take2.mkv", "format=duration raw/Take3.MOV",
                          "format=duration raw/take10.mkv", f"format=duration {PROXY}"]


def test_compress_keeps_a_proxy_until_it_is_told_to_redo_it(project: Path, disk: FakeDisk, program: FakeProgram) -> None:
    disk.write({PROXY: 5.0})   # there is no raw take either: a proxy on disk is not looked at
    state = run_state(project)
    state["redo"] = ["defumble"]
    assert step(G.compress(state), "compress") == ("skipped", "ALL.lowbps.mp4 present")
    assert program.commands == disk.asked == []
    disk.write({"raw/ALL.mkv": 5.0})
    state["redo"] = ["compress"]
    assert step(G.compress(state), "compress") == ("ran", "ALL.lowbps.mp4 (5.0s)")
    assert program.commands == [low_bps_command(project, "ALL", "ALL.mkv")]


def test_compress_fails_with_its_script(project: Path, disk: FakeDisk, program: FakeProgram) -> None:
    disk.write({"raw/ALL.mkv": 100.0})
    program.returncode, program.output = 1, "no NVENC\n"
    program.leaves = {PROXY: 100.0}
    assert failure(G.compress(run_state(project))) == "compress: to_low_bps.py failed\nno NVENC\n"


def test_compress_fails_when_no_proxy_is_written(project: Path, disk: FakeDisk, program: FakeProgram) -> None:
    disk.write({"raw/ALL.mkv": 100.0})
    program.output = "done\n"
    assert failure(G.compress(run_state(project))) == f"compress: {project / PROXY} not written"


@pytest.mark.parametrize(("raw", "proxy", "why"), [
    ({"raw/ALL.mkv": 100.0}, 101.0, None),
    ({"raw/ALL.mkv": 100.0}, 98.99, "proxy duration 98.99s != master 100.00s"),
    ({"raw/ALL.mkv": 100.0}, 101.01, "proxy duration 101.01s != master 100.00s"),
    (THREE_RAW, 97.0, None),   # a second for each take
    (THREE_RAW, 96.99, "proxy duration 96.99s != master 100.00s (3 takes joined)"),
])
def test_compress_checks_the_length_of_the_proxy(project: Path, disk: FakeDisk, program: FakeProgram, raw: Files,
                                                 proxy: float, why: str | None) -> None:
    disk.write(raw)
    program.leaves = {PROXY: proxy, TAKES: THREE_LISTED}
    update = G.compress(run_state(project))
    if why is None:
        assert step(update, "compress")[0] == "ran"
    else:
        assert failure(update) == f"compress: {why}"


def test_compress_passes_a_length_that_ffprobe_cannot_tell(project: Path, disk: FakeDisk, program: FakeProgram) -> None:
    disk.write(THREE_RAW)
    del disk.lengths[project / "raw/Take3.MOV"]
    program.leaves = {PROXY: 5.0, TAKES: THREE_LISTED}
    assert step(G.compress(run_state(project)), "compress")[0] == "ran"
    assert len(disk.asked) == 4   # the takes after the one it can't tell are asked about too
    disk.write(THREE_RAW)
    program.leaves = {PROXY: "no film", TAKES: THREE_LISTED}
    del disk.lengths[project / PROXY]
    state = run_state(project)
    state["redo"] = ["compress"]
    assert step(G.compress(state), "compress")[1].startswith("ALL.lowbps.mp4 (0.0s) = 3 takes")


@pytest.mark.parametrize("listed", [
    None, "no JSON", '{"takes": []}', '{"takes": [{"file": "take2.mkv", "start": 0}, {"file": "take10.mkv", "start": 60}]}',
    THREE_LISTED.replace('"start": 70', '"begin": 70')])
def test_compress_wants_every_joined_take_listed(project: Path, disk: FakeDisk, program: FakeProgram,
                                                 listed: str | None) -> None:
    disk.write(THREE_RAW)
    program.leaves = {PROXY: 100.0}
    if listed is not None:
        program.leaves[TAKES] = listed
    assert failure(G.compress(run_state(project))) == "compress: ALL.lowbps.takes.json does not list the 3 joined takes"
    program.leaves[PROXY] = 50.0   # and the length is the reason that is shown first
    state = run_state(project)
    state["redo"] = ["compress"]
    assert failure(G.compress(state)) == "compress: proxy duration 50.00s != master 100.00s (3 takes joined)"


def test_compress_as_a_stub(project: Path, disk: FakeDisk, program: FakeProgram) -> None:
    disk.write({PROXY: 5.0})   # a stub never looks at the disk
    assert step(G.compress(run_state(project, "ok")), "compress") == ("stub", "")
    program.returncode, program.output = 3, "FATAL: stub failure\n"
    assert failure(G.compress(run_state(project, "fail"))) == "compress: to_low_bps.py failed\nFATAL: stub failure\n"
    assert program.commands == [C.stub_cmd("compress", kind, ["to_low_bps stub"]) for kind in ("ok", "fail")]
    assert disk.asked == []


# ── the steps an agent does ─────────────────────────────────────────────────────────────────────────────────────────
A, B, COARSE = "spine/ALL.a.defumbled.mp4", "spine/ALL.b.blackout.mp4", "spine/ALL.c.desilenced.mp4"
CLEANED, TIGHT, TIGHTER = "spine/ALL.d.cleaned.mp4", "spine/ALL.d.desilenced.mp4", "spine/ALL.e.desilenced.mp4"
WORDS = "spine/ALL.d.desilenced.medium-words.json"
PAINTS = "80.00s != input 90.00s (blackout paints, never cuts)"


class Step(NamedTuple):
    """One agent's step on a run that goes well."""
    name: str
    agent: str
    before: Files         # on disk already; its last film is the step's input
    result: str           # what the agent makes
    made: float | str
    beside: str | None    # the file the agent leaves next to it
    bad: float | str      # a result that is refused, and why
    why: str

    @property
    def leaves(self) -> Files:
        return {self.result: self.made} | ({} if self.beside is None else {self.beside: "{}"})

    @property
    def asked(self) -> list[str]:
        """What the check of a good result asks ffprobe, in its order. A words file is no film."""
        if isinstance(self.made, str):
            return []
        return [f"format=duration {self.result}", f"stream=r_frame_rate {self.result}",
                f"stream=start_time,duration {self.result}", f"format=duration {list(self.before)[-1]}"]


STEPS = [
    Step("defumble", "defumbler", {PROXY: 100.0}, A, 90.0, None, 100.0, "100.0s is not shorter than its input 100.0s"),
    Step("cover_blackout", "cover-blackout", {A: 90.0}, B, 90.0, f"{B}.cover.json", 80.0, PAINTS),
    Step("desilence_coarse", "desilencer", {B: 90.0}, COARSE, 80.0, "spine/ALL.c.desilenced.map.json", 95.0,
         "95.0s is not shorter than its input 90.0s"),
    Step("burst_removal", "burst-removal", {COARSE: 80.0}, CLEANED, 79.25, f"{CLEANED}.cuts.json", 81.0,
         "81.0s is not shorter than its input 80.0s"),
    Step("desilence_final", "desilencer", {COARSE: 80.0}, TIGHT, 70.0, "spine/ALL.d.desilenced.map.json", 80.0,
         "80.0s is not shorter than its input 80.0s"),
    Step("desilence_final", "desilencer", {COARSE: 80.0, CLEANED: 79.0}, TIGHTER, 70.0, "spine/ALL.e.desilenced.map.json",
         79.5, "79.5s is not shorter than its input 79.0s"),
    Step("transcribe", "transcriber", {TIGHT: 70.0}, WORDS, "w" * 501, None, "w" * 500, "word JSON is empty"),
]
every_step = pytest.mark.parametrize("made", STEPS, ids=[f"{s.name}-{Path(s.result).name.split('.')[1]}" for s in STEPS])


def run_step(project: Path, name: str, stub: str = "", *redo: str) -> C.NodeUpdate:
    state = run_state(project, stub)
    state.update(bursts="12.5-13.1", redo=list(redo))
    return G.NODES[name](state)


@every_step
def test_a_step_sends_its_agent_and_checks_what_it_made(project: Path, disk: FakeDisk, agent: FakeAgent, made: Step) -> None:
    disk.write(made.before)
    agent.leaves, agent.answer = made.leaves, (1, "a bad ending")   # only the file on disk counts
    length = f"{made.made:.1f}" if isinstance(made.made, float) else "0.0"
    assert step(run_step(project, made.name), made.name) == ("ran", f"{Path(made.result).name} ({length}s)")
    assert agent.names == [made.agent]
    assert disk.asked == [*made.asked, f"format=duration {made.result}"]


@every_step
def test_a_step_keeps_a_good_file_until_it_is_told_to_redo_it(project: Path, disk: FakeDisk, agent: FakeAgent,
                                                              made: Step) -> None:
    disk.write(made.before | made.leaves)
    assert step(run_step(project, made.name), made.name) == ("skipped", f"{Path(made.result).name} present")
    assert disk.asked == made.asked
    assert agent.names == []
    assert step(run_step(project, made.name, "", made.name), made.name)[0] == "ran"
    assert agent.names == [made.agent]


@every_step
def test_a_step_stops_on_a_file_that_fails_its_check(project: Path, disk: FakeDisk, agent: FakeAgent, made: Step) -> None:
    disk.write(made.before)
    agent.leaves, agent.answer = {**made.leaves, made.result: made.bad}, (0, "ALL DONE")
    name = Path(made.result).name
    assert failure(run_step(project, made.name)) == f"{made.name}: {name} failed verification: {made.why}\nALL DONE"
    assert failure(run_step(project, made.name)) == f"{made.name}: {name} on disk is not acceptable: {made.why}"
    assert agent.names == [made.agent]


@every_step
def test_a_step_stops_when_its_agent_makes_nothing(project: Path, disk: FakeDisk, agent: FakeAgent, made: Step) -> None:
    disk.write(made.before)
    agent.answer = (3, "I could not do it")
    assert failure(run_step(project, made.name)) == (
        f"{made.name}: {made.agent} did not write {project / made.result} (agent rc 3)\nI could not do it")


@pytest.mark.parametrize("name", ["defumble", "cover_blackout", "desilence_coarse"])
def test_a_stubbed_step_asks_the_stub_agent(project: Path, disk: FakeDisk, agent: FakeAgent, name: str) -> None:
    disk.write({A: 5.0, B: 5.0, COARSE: 5.0})   # a stub never looks at the disk
    assert step(run_step(project, name, "ok"), name) == ("stub", "")
    agent.answer = (1, "STUB agent")
    assert failure(run_step(project, name, "fail")) == f"{name}: stub agent failure\nSTUB agent"
    assert len(agent.names) == 2 and disk.asked == []


@pytest.mark.parametrize("name", ["gate_spine_review", "burst_removal", "desilence_final", "transcribe", "verify_spine"])
def test_a_stubbed_step_without_an_agent(project: Path, agent: FakeAgent, name: str) -> None:
    for kind in ("ok", "fail"):
        assert step(run_step(project, name, kind), name) == ("stub", "")
    assert agent.names == []


# ── gate_spine_review ───────────────────────────────────────────────────────────────────────────────────────────────
def test_the_gate_asks_mike_to_listen(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    questions: list[dict[str, object]] = []

    def interrupt(question: dict[str, object]) -> dict[str, list[str]]:
        """langgraph.types.interrupt: keeps the question and approves at once instead of stopping the run."""
        questions.append(question)
        return {"approve": ["spine_review"]}

    monkeypatch.setattr("langgraph.types.interrupt", interrupt)
    assert step(G.gate_spine_review(run_state(project)), "gate_spine_review") == ("ran", "approved on resume")
    assert questions == [{
        "gate": "spine_review", "project": "spine-video",
        "what": "the COARSE spine: listen for bursts (give timestamps with --bursts a-b,c-d on the resume), flag content, AND "
                "give the FINAL silence definition on the same resume (--sil-pre <intro s> --sil-post <body s>, defaults 0.25 / "
                "0.5; the sentence residual --pad-tail/--pad-head is NOT given here: it is set at launch because the coarse "
                "pass already carries it, so changing it now needs --redo desilence_coarse and a fresh listen; the same goes "
                "for the INTRO's own residual, a setting saved with spine_pads.py): the cleanup + the tight two-zone pass + "
                "the transcription run right after this gate, so a silently defaulted value costs a full redo (Mike, 2026-10-10)",
        "review": [str(project / COARSE), str(project / "PROJECT-LOG.md")],
        "resume": 'python video-creation/longform-edited/graph/run.py longform --project "spine-video" --resume --approve spine_review'}]


# ── burst_removal, desilence_final and transcribe, where they differ ─────────────────────────────────────────────────
@pytest.mark.parametrize("bursts", [None, "", " , "])
def test_no_bursts_means_no_cleaning(project: Path, disk: FakeDisk, agent: FakeAgent, bursts: str | None) -> None:
    disk.write({COARSE: 80.0})
    state = run_state(project)
    state["bursts"] = bursts
    assert step(G.burst_removal(state), "burst_removal") == ("skipped", "no bursts given at the spine review")
    disk.write({CLEANED: 79.0, f"{CLEANED}.cuts.json": "[]"})   # cleaned on an earlier run
    assert step(G.burst_removal(state), "burst_removal") == ("skipped", "ALL.d.cleaned.mp4 present")
    disk.write({CLEANED: 80.0})
    assert failure(G.burst_removal(state)) == (
        "burst_removal: ALL.d.cleaned.mp4 on disk is not acceptable: 80.0s is not shorter than its input 80.0s")
    assert agent.names == []


@pytest.mark.parametrize(("coarse_sil", "said"), [(None, "0.700"), (0.45, "0.450")])
def test_a_final_definition_like_the_coarse_one_needs_no_pass(project: Path, disk: FakeDisk, agent: FakeAgent,
                                                              coarse_sil: float | None, said: str) -> None:
    state = run_state(project)
    state.update(coarse_sil=coarse_sil, sil_pre=float(said), sil_post=float(said))
    for name in (COARSE, CLEANED):   # the cleaned spine, once there is one
        disk.write({name: 80.0})
        assert step(G.desilence_final(state), "desilence_final") == (
            "skipped", f"final definition = the coarse pass ({said} s, whole video): {Path(name).name} is the final spine")
    disk.write({TIGHTER: 70.0, "spine/ALL.e.desilenced.map.json": "{}"})   # a tight spine that is there is judged
    assert step(G.desilence_final(state), "desilence_final") == ("skipped", "ALL.e.desilenced.mp4 present")
    assert agent.names == []


@pytest.mark.parametrize(("sil_pre", "sil_post"), [(0.7, None), (None, 0.7), (None, None)])
def test_one_length_like_the_coarse_one_still_needs_the_pass(project: Path, disk: FakeDisk, agent: FakeAgent,
                                                             sil_pre: float | None, sil_post: float | None) -> None:
    disk.write({COARSE: 80.0})
    state = run_state(project)
    state.update(sil_pre=sil_pre, sil_post=sil_post)
    failure(G.desilence_final(state))   # the agent makes nothing here
    assert agent.names == ["desilencer"]


def test_transcribe_needs_a_final_spine(project: Path, disk: FakeDisk, agent: FakeAgent) -> None:
    disk.write({PROXY: 100.0, A: 90.0, B: 90.0})
    assert failure(run_step(project, "transcribe")) == "transcribe: no final desilenced spine in spine/"
    assert agent.names == []
