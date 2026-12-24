"""Pins how the longform graph sends the final spine's sound to Adobe Podcast Studio and puts Mike's enhanced track back,
while longform_graph.py is split into one module per stage (Mike's order D3-1, roadmap D3): enhance_handoff, which writes
the WAV, gate_spine, which shows Mike the spine, and enhance_remux, which makes the next spine letter.

Nothing real runs, and the made-up project is in pytest's temp folder. Four things are replaced:
- `C.spawn_agent`: no node here has an agent, so a call fails the test;
- `subprocess.Popen`, so neither ffmpeg nor the remux tool starts: what C.run_streaming is given arrives there as it is;
- `subprocess.run`, which these nodes use for ffprobe only: a film here is an empty file with made-up facts;
- `langgraph.types.interrupt`, which C.gate and C.placeholder stop the run with.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_enhance_speech.py
"""
from __future__ import annotations

import io
import os
import subprocess
import sys
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import NamedTuple

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402


class Film(NamedTuple):
    """What ffprobe says of a film: its length, its frame rate, and by how many seconds its picture outlasts its sound."""
    length: float
    rate: str = "30/1"
    late: float = 0.0


Files = Mapping[str, Film | str]   # by path in the project: a film, or a text file's words


# ── the stand-ins ───────────────────────────────────────────────────────────────────────────────────────────────────
class FakeDisk:
    """The made-up project's files, and the ffprobe that knows its films."""

    def __init__(self, project: Path) -> None:
        self.project = project
        self.films: dict[str, Film] = {}
        self.asked: list[str] = []

    def write(self, files: Files) -> None:
        for name, what in files.items():
            (self.project / name).write_text(what if isinstance(what, str) else "", encoding="utf-8")
            if not isinstance(what, str):
                self.films[name] = what

    def date(self, name: str, when: int) -> None:
        """The file was last changed at this second."""
        os.utime(self.project / name, (when, when))

    def ffprobe(self, cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        """subprocess.run: keeps each question. A file that is no film gets no answer."""
        entries, name = cmd[4], Path(cmd[-1]).relative_to(self.project).as_posix()
        assert cmd[0] == "ffprobe"
        self.asked.append(f"{entries} {name}")
        if name not in self.films:
            return subprocess.CompletedProcess(cmd, 1, "", "Invalid data found when processing input")
        length, rate, late = self.films[name]
        answers = {"format=duration": f"{length:.6f}", "stream=r_frame_rate": f"{rate}\n0/0",
                   "stream=start_time,duration": f"0.0\n{length + late:.6f}\n0.0\n{length:.6f}"}
        return subprocess.CompletedProcess(cmd, 0, answers[entries], "")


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


class FakeMike:
    """langgraph.types.interrupt: keeps each question, leaves the files Mike leaves, and answers at once instead of stopping
    the run."""

    def __init__(self, disk: FakeDisk) -> None:
        self.disk = disk
        self.questions: list[dict[str, object]] = []
        self.leaves: Files = {}
        self.answer: dict[str, list[str]] = {}

    def __call__(self, question: dict[str, object]) -> dict[str, list[str]]:
        self.questions.append(question)
        self.disk.write(self.leaves)
        return self.answer


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "sound-video"
    (folder / "spine").mkdir(parents=True)
    return folder


@pytest.fixture
def disk(monkeypatch: pytest.MonkeyPatch, project: Path) -> FakeDisk:
    fake = FakeDisk(project)
    monkeypatch.setattr(subprocess, "run", fake.ffprobe)
    return fake


@pytest.fixture
def program(monkeypatch: pytest.MonkeyPatch, disk: FakeDisk) -> FakeProgram:
    fake = FakeProgram(disk)
    monkeypatch.setattr(subprocess, "Popen", fake)
    return fake


@pytest.fixture
def mike(monkeypatch: pytest.MonkeyPatch, disk: FakeDisk) -> FakeMike:
    fake = FakeMike(disk)
    monkeypatch.setattr("langgraph.types.interrupt", fake)
    return fake


@pytest.fixture(autouse=True)
def nothing_real(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path, program: FakeProgram,
                 mike: FakeMike) -> Iterator[None]:
    """Every stand-in is there in every test, and the dashboard heartbeat stays away: C.write_progress gives up when it
    can't make the C.DATA folder, and nobody can make a folder inside a file (as in test_longform_stub_run.py)."""
    def no_beat(*_args: object, **_kwargs: object) -> None:
        """The heartbeat of a waiting gate, left out."""

    def no_agent(*_args: object) -> tuple[int, str]:
        pytest.fail("a node of the enhanced sound sent an agent")

    a_file = tmp_path / "a-file"
    a_file.write_text("", encoding="utf-8")
    monkeypatch.setattr(C, "DATA", a_file / "data")
    monkeypatch.setattr(C, "_beat", no_beat)
    monkeypatch.setattr(C, "spawn_agent", no_agent)
    yield
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "a node wrote the real dashboard heartbeat"


@pytest.fixture
def asked_for(project: Path) -> None:
    """The video runs with --enhance-speech on."""
    C.set_setting(project, "enhance_speech", True)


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


PROXY, PAUSED = "spine/ALL.lowbps.mp4", "spine/ALL.f.paused.mp4"
SPINE, WORDS, SEGMENTS = (f"spine/ALL.d.desilenced{end}" for end in (".mp4", ".medium-words.json", ".segments.txt"))
ENHANCED, NEW_WORDS, NEW_SEGMENTS = (f"spine/ALL.e.enhanced{end}" for end in (".mp4", ".medium-words.json", ".segments.txt"))
WAV = "spine/sound-video FINAL.wav"
BACK = "spine/sound-video FINAL enhanced.wav"


# ── what the two working nodes share ────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("node", "said"), [
    ("enhance_handoff", "not requested for this video (run.py --enhance-speech on)"),
    ("enhance_remux", "not requested for this video")])
def test_a_video_that_did_not_ask_is_left_alone(project: Path, disk: FakeDisk, program: FakeProgram, node: str,
                                                said: str) -> None:
    assert step(G.NODES[node](run_state(project)), node) == ("skipped", said)   # before it looks for a spine
    disk.write({SPINE: Film(70.0), BACK: Film(70.0)})
    C.set_setting(project, "enhance_speech", False)
    assert step(G.NODES[node](run_state(project)), node) == ("skipped", said)
    assert program.commands == disk.asked == []


@pytest.mark.parametrize("node", ["enhance_handoff", "enhance_remux"])
def test_a_missing_final_spine_ends_the_run(project: Path, disk: FakeDisk, asked_for: None, node: str) -> None:
    disk.write({PROXY: Film(99.0), "spine/ALL.b.blackout.mp4": Film(90.0), PAUSED: Film(75.0), BACK: Film(70.0)})
    assert failure(G.NODES[node](run_state(project))) == f"{node}: final spine missing"


@pytest.mark.parametrize("node", ["enhance_handoff", "enhance_remux"])
def test_a_spine_with_the_enhanced_track_is_done(project: Path, disk: FakeDisk, program: FakeProgram, asked_for: None,
                                                 node: str) -> None:
    disk.write({SPINE: Film(70.0), ENHANCED: Film(70.0), BACK: Film(70.0)})
    state = run_state(project)
    state["redo"] = [node]
    assert step(G.NODES[node](state), node) == ("skipped", "ALL.e.enhanced.mp4 already carries the enhanced track")
    assert program.commands == disk.asked == []


@pytest.mark.parametrize("node", ["enhance_handoff", "gate_spine", "enhance_remux"])
def test_a_stub_never_looks_at_the_disk(project: Path, disk: FakeDisk, program: FakeProgram, mike: FakeMike,
                                        asked_for: None, node: str) -> None:
    for kind in ("ok", "fail"):
        assert step(G.NODES[node](run_state(project, kind)), node) == ("stub", "")
    assert program.commands == disk.asked == mike.questions == []


# ── enhance_handoff ─────────────────────────────────────────────────────────────────────────────────────────────────
def wav_command(project: Path, spine: str = SPINE) -> list[str]:
    return ["ffmpeg", "-v", "error", "-y", "-i", str(project / spine), "-vn", "-map", "0:a:0", "-af",
            "aresample=async=1:min_hard_comp=0.010:first_pts=0", "-c:a", "pcm_s16le", str(project / WAV)]


def test_the_handoff_writes_the_wav(project: Path, disk: FakeDisk, program: FakeProgram, asked_for: None) -> None:
    disk.write({PROXY: Film(99.0), SPINE: Film(70.0)})
    program.leaves = {WAV: Film(70.07)}
    assert step(G.enhance_handoff(run_state(project)), "enhance_handoff") == (
        "ran", f"WAV for Adobe Podcast Studio: {project / WAV} (70.1s). Enhance it and drop the result into "
               f"{project / 'spine'} with 'enhanced' in its name, or Adobe's own export name (wav / mp3 / m4a / mp4, the same "
               "length)")
    assert program.commands == [wav_command(project)]
    assert disk.asked == [f"format=duration {SPINE}", f"format=duration {WAV}"]


def test_the_handoff_takes_the_spine_of_its_scope(project: Path, disk: FakeDisk, program: FakeProgram,
                                                  asked_for: None) -> None:
    of_chapters = "spine/CH1-CH3.e.desilenced.mp4"
    disk.write({SPINE: Film(70.0), "spine/CH1-CH3.c.desilenced.mp4": Film(31.0), of_chapters: Film(30.0)})
    program.leaves = {WAV: Film(30.0)}
    state = run_state(project)
    state["scope"] = "CH1-CH3"
    assert step(G.enhance_handoff(state), "enhance_handoff")[0] == "ran"
    assert program.commands == [wav_command(project, of_chapters)]


@pytest.mark.parametrize(("wav_from", "redo", "made_again"), [
    (1001, [], False), (1000, [], False), (999, [], True), (1001, ["enhance_handoff"], True), (1001, ["enhance_remux"], False)])
def test_the_handoff_keeps_a_wav_that_is_as_new_as_the_spine(project: Path, disk: FakeDisk, program: FakeProgram,
                                                             asked_for: None, wav_from: int, redo: list[str],
                                                             made_again: bool) -> None:
    disk.write({SPINE: Film(70.0), WAV: Film(70.0)})
    disk.date(SPINE, 1000)
    disk.date(WAV, wav_from)
    state = run_state(project)
    state["redo"] = redo
    status, detail = step(G.enhance_handoff(state), "enhance_handoff")
    assert status == "ran" and detail.startswith(f"WAV for Adobe Podcast Studio: {project / WAV} (70.0s). ")
    assert program.commands == ([wav_command(project)] if made_again else [])


@pytest.mark.parametrize(("returncode", "leaves", "output", "tail"), [
    (1, {WAV: Film(70.0)}, "no such codec\n", "\nno such codec\n"), (0, {}, "", "")])
def test_the_handoff_fails_with_ffmpeg(project: Path, disk: FakeDisk, program: FakeProgram, asked_for: None,
                                       returncode: int, leaves: Files, output: str, tail: str) -> None:
    disk.write({SPINE: Film(70.0)})
    program.returncode, program.leaves, program.output = returncode, leaves, output
    assert failure(G.enhance_handoff(run_state(project))) == (
        f"enhance_handoff: ffmpeg could not write sound-video FINAL.wav{tail}")
    assert disk.asked == []


@pytest.mark.parametrize(("length", "why"), [
    (70.25, None), (69.75, None), (70.26, "is 70.260s, the spine is 70.000s"), (69.74, "is 69.740s, the spine is 70.000s")])
@pytest.mark.parametrize("on_disk", [False, True])
def test_the_handoff_wants_a_wav_as_long_as_the_spine(project: Path, disk: FakeDisk, program: FakeProgram,
                                                      asked_for: None, on_disk: bool, length: float, why: str | None) -> None:
    disk.write({SPINE: Film(70.0)})
    if on_disk:   # a WAV that is kept is measured too
        disk.write({WAV: Film(length)})
        disk.date(SPINE, 1000)
    program.leaves = {WAV: Film(length)}
    update = G.enhance_handoff(run_state(project))
    assert len(program.commands) == (0 if on_disk else 1)
    if why is None:
        assert step(update, "enhance_handoff")[0] == "ran"
    else:
        assert failure(update) == f"enhance_handoff: sound-video FINAL.wav {why}"


def test_the_handoff_when_ffprobe_cannot_tell(project: Path, disk: FakeDisk, program: FakeProgram, asked_for: None) -> None:
    disk.write({SPINE: Film(70.0)})
    program.leaves = {WAV: "no sound"}
    assert failure(G.enhance_handoff(run_state(project))) == (
        "enhance_handoff: sound-video FINAL.wav is 0.000s, the spine is 70.000s")
    disk.films.clear()   # a length it can't tell counts as 0, so two of them are the same length
    assert "FINAL.wav (0.0s). " in step(G.enhance_handoff(run_state(project)), "enhance_handoff")[1]


# ── gate_spine ──────────────────────────────────────────────────────────────────────────────────────────────────────
LOOK, LOG = "the FINAL spine, its transcript, and the review flags in PROJECT-LOG", "PROJECT-LOG.md"


def spine_question(project: Path, what: str, *review: str) -> dict[str, object]:
    return {"gate": "spine", "project": "sound-video", "what": what,
            "review": [name if name == "spine/" else str(project / name) for name in review],
            "resume": 'python video-creation/longform-edited/graph/run.py longform --project "sound-video" --resume --approve '
                      'spine'}


@pytest.mark.parametrize(("asked", "files", "review"), [
    (False, {SPINE: Film(70.0), WORDS: "[]"}, [SPINE, WORDS, LOG]),
    (True, {SPINE: Film(70.0), WORDS: "[]", ENHANCED: Film(70.0)}, [ENHANCED, "spine/", LOG]),   # no words for this letter
    (True, {}, ["spine/", "spine/", LOG])])
def test_the_gate_shows_the_spine(project: Path, disk: FakeDisk, mike: FakeMike, asked: bool, files: Files,
                                  review: list[str]) -> None:
    C.set_setting(project, "enhance_speech", asked)
    disk.write(files)
    mike.answer = {"approve": ["spine"]}
    assert step(G.gate_spine(run_state(project)), "gate_spine") == ("ran", "approved on resume")
    assert mike.questions == [spine_question(project, LOOK, *review)]
    assert disk.asked == []


def test_the_gate_asks_for_the_enhanced_track(project: Path, disk: FakeDisk, mike: FakeMike, asked_for: None) -> None:
    disk.write({SPINE: Film(70.0), WORDS: "[]"})
    failure(G.gate_spine(run_state(project)))   # Mike answers nothing here
    assert mike.questions == [spine_question(
        project, f"{LOOK}; ENHANCE SPEECH: run Adobe Podcast Studio on `{project / WAV}` and drop the enhanced file into "
                 f"`{project / 'spine'}` (any name containing 'enhanced') BEFORE resuming: the next node remuxes it onto the spine",
        SPINE, WORDS, LOG, WAV)]
    assert disk.asked == []


# ── enhance_remux: which file is Mike's ─────────────────────────────────────────────────────────────────────────────
HOW = ("Run Adobe Podcast Studio Enhance Speech on `{wav}` and drop the enhanced file into `{spine}` with 'enhanced' in its "
       "name, or Adobe's own export name (wav / mp3 / m4a / mp4; the same length as the spine). Then re-run: the node remuxes it. "
       "`--done enhance_remux` skips the enhancement for this video.")


def test_the_remux_waits_for_the_enhanced_track(project: Path, disk: FakeDisk, program: FakeProgram, mike: FakeMike,
                                                asked_for: None) -> None:
    disk.write({SPINE: Film(70.0), WAV: Film(70.0)})
    mike.answer = {"done": ["enhance_remux"]}
    assert step(G.enhance_remux(run_state(project)), "enhance_remux") == ("ran", "marked done on resume")
    assert mike.questions == [{
        "placeholder": "enhance_remux", "project": "sound-video", "how": HOW.format(wav=project / WAV, spine=project / "spine"),
        "artifact": "the enhanced track in spine/",
        "resume": 'python video-creation/longform-edited/graph/run.py longform --project "sound-video" --resume --done '
                  'enhance_remux'}]
    assert program.commands == disk.asked == []


def test_the_remux_sees_the_track_that_came_while_it_waited(project: Path, disk: FakeDisk, mike: FakeMike,
                                                            asked_for: None) -> None:
    disk.write({SPINE: Film(70.0)})
    mike.leaves = {BACK: Film(70.0)}
    assert step(G.enhance_remux(run_state(project)), "enhance_remux") == (
        "ran", "artifact present: the enhanced track in spine/")


@pytest.mark.parametrize(("name", "is_mikes"), [
    ("sound-video FINAL enhanced.wav", True), ("Enhanced.mp3", True), ("enhanced.m4a", True), ("enhanced.aac", True),
    ("enhanced.flac", True), ("ALL.d.desilenced-Enhanced.mp4", True), ("enhanced.mov", True), ("enhanced.WAV", True),
    ("sound-video FINAL-esv2-50p-bg-10p-music-10p.wav", True), ("a-esv3.mp4", True),   # Adobe's own export tag
    ("enhanced.ogg", False), ("enhanced.txt", False), ("ENHANCED.wav", False), ("a-esv.wav", False), ("esv2.wav", False),
    ("sound-video FINAL.wav", False),                                         # the WAV he was given
    ("ALL.b.enhanced.mp4", False), ("ALL.b.enhanced.mp4.wav", True),          # our own remux, and a name that only begins so
    ("ALL.b.enhanced.wav", True), ("CH1-CH3.d.enhanced.mp4", True),           # the remux of another scope counts as his
])
def test_which_file_is_mikes(project: Path, disk: FakeDisk, program: FakeProgram, mike: FakeMike, asked_for: None,
                             name: str, is_mikes: bool) -> None:
    (project / "spine" / "enhanced folder.wav").mkdir()
    disk.write({SPINE: Film(70.0), f"spine/{name}": Film(70.0)})
    failure(G.enhance_remux(run_state(project)))   # the remux makes nothing here, and Mike answers nothing
    assert [cmd[4] for cmd in program.commands] == ([str(project / "spine" / name)] if is_mikes else [])
    assert len(mike.questions) == (0 if is_mikes else 1)


@pytest.mark.parametrize("newest", ["a enhanced.wav", "m-esv2-50p.wav", "z Enhanced.mp3"])
def test_the_newest_file_of_mike_wins(project: Path, disk: FakeDisk, program: FakeProgram, asked_for: None,
                                      newest: str) -> None:
    disk.write({SPINE: Film(70.0)})
    for name in ("a enhanced.wav", "m-esv2-50p.wav", "z Enhanced.mp3"):
        disk.write({f"spine/{name}": Film(70.0)})
        disk.date(f"spine/{name}", 2000 if name == newest else 1000)
    failure(G.enhance_remux(run_state(project)))
    assert [cmd[4] for cmd in program.commands] == [str(project / "spine" / newest)]


# ── enhance_remux: the remux and what it makes ──────────────────────────────────────────────────────────────────────
VERIFIED = f"  audio offset at   10.8s: +0.02 ms\nspine -> {ENHANCED} OK\n"


def remux_command(project: Path, spine: str = SPINE, out: str = ENHANCED) -> list[str]:
    tool = GRAPH.parents[1] / "longform-presentation" / "skills" / "card-overlays" / "remux_enhanced.py"
    return [sys.executable, "-u", str(tool), str(project / spine), str(project / BACK), "--out", str(project / out),
            "--tolerance", "0.25"]


@pytest.fixture
def remuxing(disk: FakeDisk, program: FakeProgram, asked_for: None) -> FakeProgram:
    """Mike's track is back, and the remux tool will make a good spine of it."""
    disk.write({SPINE: Film(70.0), BACK: Film(70.0)})
    program.leaves, program.output = {ENHANCED: Film(70.0)}, VERIFIED
    return program


@pytest.mark.parametrize(("beside", "carried"), [
    ({WORDS: "words", SEGMENTS: "segments"}, ".medium-words.json+.segments.txt"), ({WORDS: "words"}, ".medium-words.json"),
    ({SEGMENTS: "segments"}, ".segments.txt"), ({}, "none")])
def test_the_remux_makes_the_next_spine(project: Path, disk: FakeDisk, remuxing: FakeProgram, beside: Files,
                                        carried: str) -> None:
    disk.write(beside)
    for name in beside:
        disk.date(name, 1000)
    assert step(G.enhance_remux(run_state(project)), "enhance_remux") == (
        "ran", "sound-video FINAL enhanced.wav remuxed onto ALL.d.desilenced.mp4 -> ALL.e.enhanced.mp4 (video stream copied, "
               f"sidecars {carried} carried); the FINAL spine is now ALL.e.enhanced.mp4")
    assert remuxing.commands == [remux_command(project)]
    assert disk.asked == [f"{what} {ENHANCED}" for what in ("format=duration", "stream=r_frame_rate", "stream=start_time,duration")]
    copies = {NEW_WORDS: beside.get(WORDS), NEW_SEGMENTS: beside.get(SEGMENTS)}
    for name, words in copies.items():
        copy = project / name
        assert (copy.read_text(encoding="utf-8"), copy.stat().st_mtime) == (words, 1000) if words else not copy.exists()


@pytest.mark.parametrize(("scope", "spine", "out"), [
    ("ALL", "spine/ALL.c.desilenced.mp4", "spine/ALL.d.enhanced.mp4"), ("ALL", "spine/ALL.f.cut.mp4", "spine/ALL.g.enhanced.mp4"),
    ("CH1-CH3", "spine/CH1-CH3.e.desilenced.mp4", "spine/CH1-CH3.f.enhanced.mp4")])
def test_the_new_spine_has_the_next_letter(project: Path, disk: FakeDisk, program: FakeProgram, asked_for: None, scope: str,
                                           spine: str, out: str) -> None:
    disk.write({spine: Film(70.0), BACK: Film(70.0)})
    program.leaves, program.output = {out: Film(70.0)}, VERIFIED
    state = run_state(project)
    state["scope"] = scope
    assert step(G.enhance_remux(state), "enhance_remux")[1].endswith(f"the FINAL spine is now {Path(out).name}")
    assert program.commands == [remux_command(project, spine, out)]


@pytest.mark.parametrize(("returncode", "written", "output"), [
    (1, True, VERIFIED), (0, False, VERIFIED), (0, True, "spine -> x CHECK FAILED, do not use\n"),
    (0, True, f"CHECK FAILED\n{VERIFIED}"), (0, True, "spine -> x\n"), (0, True, "")])
def test_a_remux_that_does_not_verify_leaves_nothing(project: Path, disk: FakeDisk, remuxing: FakeProgram, returncode: int,
                                                     written: bool, output: str) -> None:
    disk.write({WORDS: "words"})
    remuxing.returncode, remuxing.output = returncode, output
    if not written:
        remuxing.leaves = {}
    tail = f"\n{output}" if output else ""
    assert failure(G.enhance_remux(run_state(project))) == (
        "enhance_remux: remux of sound-video FINAL enhanced.wav onto ALL.d.desilenced.mp4 did not verify (length mismatch, or "
        f"the video stream changed); the spine is unchanged{tail}")
    assert {f"spine/{path.name}" for path in (project / "spine").iterdir()} == {SPINE, WORDS, BACK}
    assert disk.asked == []


def test_the_new_spine_must_be_the_highest_letter(project: Path, disk: FakeDisk, remuxing: FakeProgram) -> None:
    disk.write({PROXY: Film(99.0), WORDS: "words"})
    remuxing.leaves = {ENHANCED: Film(70.0), "spine/ALL.f.desilenced.mp4": Film(65.0)}   # made by someone else meanwhile
    assert failure(G.enhance_remux(run_state(project))) == (
        "enhance_remux: ALL.e.enhanced.mp4 is not the highest-letter spine after the remux (chain: ['ALL.d.desilenced.mp4', "
        "'ALL.e.enhanced.mp4', 'ALL.f.desilenced.mp4'])")
    assert (project / ENHANCED).is_file() and (project / NEW_WORDS).is_file()   # the sidecars are copied before this check
    assert disk.asked == []


def test_the_new_spine_is_judged_like_every_spine(project: Path, disk: FakeDisk, remuxing: FakeProgram) -> None:
    disk.write({SEGMENTS: "segments"})
    remuxing.leaves = {ENHANCED: Film(70.0, rate="25/1")}
    assert failure(G.enhance_remux(run_state(project))) == (
        "enhance_remux: ALL.e.enhanced.mp4: fps 25/1 (expected 30/1; comp-build.md section 1)")
    assert (project / ENHANCED).is_file() and (project / NEW_SEGMENTS).is_file()


@pytest.mark.parametrize(("of_proxy", "passes"), [(0.0, False), (0.066, True)])
def test_a_gap_between_picture_and_sound_that_the_proxy_had_is_no_fault(project: Path, disk: FakeDisk, remuxing: FakeProgram,
                                                                        of_proxy: float, passes: bool) -> None:
    disk.write({PROXY: Film(99.0, late=of_proxy)})
    remuxing.leaves = {ENHANCED: Film(70.0, late=0.1)}
    update = G.enhance_remux(run_state(project))
    if passes:
        assert step(update, "enhance_remux")[0] == "ran"
    else:
        assert failure(update) == (
            "enhance_remux: ALL.e.enhanced.mp4: A/V duration drift over 60 ms (beyond what its input already carried)")
    assert disk.asked[-1] == f"stream=start_time,duration {PROXY}"
