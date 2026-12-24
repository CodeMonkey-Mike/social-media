"""Pins what the longform graph's coverage node does around its agent, while longform_graph.py is split into one module per
stage (Mike's order D3-1, roadmap D3): when it sends the agent and when it takes the COVER-PLAN.json on the disk, how it reads
the visible windows, what it writes into the plan, its check of the clip inserts on the real sound, the command that lays the
plan out in its documents, each sentence it halts a video with, and the order of all that.

The prompt is pinned in test_coverage_prompt.py, and what the node says of a bad plan in test_coverage_verdict.py.

Nothing real runs, and the made-up project is in pytest's temp folder. `Outside` stands for everything outside the node:
- `C.spawn_agent`, so no `claude` agent starts;
- `subprocess.run`, which the node uses for ffprobe only: the spine is an empty file of 120 seconds;
- `bake_card_pauses` in sys.modules, whose `snap` looks for the silences in the sound;
- `subprocess.Popen`, so render_cover_plan.py doesn't start: what C.run_streaming is given arrives there as it is;
- `Path.read_text`, for the Remotion repo's pen.ts only.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_coverage_node.py
"""
from __future__ import annotations

import io
import json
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
from cover_plan_samples import FACES, GONE, KINDS, Changes, Plan, bare, changed, gated, mixed  # noqa: E402
from test_cover_plan_check import PEN_FILE, PENS  # noqa: E402

SPINE = "spine/ALL.d.desilenced.mp4"
RENDER = GRAPH.parent / "scripts" / "render_cover_plan.py"
READY = ", BROLL-PLAN + EDIT-PLAN-prep rendered"
WITH_THE_CLIP = f"COVER-PLAN.json ok (14 cover beats, 1 clip insert(s), 2 whiteboard beat(s) 46s = 35% of the runtime){READY}"
NO_TROUGH = ("coverage: clip insert splice point(s) have no silence trough on the final spine: {} (move splice_at to a different "
             "sentence boundary in COVER-PLAN.json, e.g. the end of the previous or next spoken line, and resume; never mid-word)")
# two more clips, at 30 s and 34 s, with the pauses they play in
THREE_CLIPS: Changes = {
    "cover_beats/+": {"tIn": 30, "tOut": 30, "cover_type": "clip-insert"},
    "clip_inserts/+": {"id": "CLIP-2", "source": "a talk", "caption": "A", "splice_at": "30", "seconds": 5}}
AND_THE_THIRD: Changes = {
    "cover_beats/+": {"tIn": 34, "tOut": 34, "cover_type": "clip-insert"},
    "clip_inserts/+": {"id": "CLIP-3", "source": "a talk", "caption": "A", "splice_at": 34.004, "seconds": 5}}


# ── the stand-ins ───────────────────────────────────────────────────────────────────────────────────────────────────
class Outside:
    """Everything outside the node, made up: what it was asked, in order, and what it answers."""

    def __init__(self, project: Path) -> None:
        self.project = project
        self.asked: list[str] = []
        self.commands: list[list[str]] = []
        self.agent_writes: str | None = None         # COVER-PLAN.json, by the agent's own hand
        self.agent_answer: tuple[int, str] = (0, "")
        self.troughs: dict[float, tuple[float | None, str]] = {24.0: (24.013, "trough 23.980-24.046, gate guard -61.2 dB")}
        self.documents = {"BROLL-PLAN.md": "envato, chatgpt".ljust(400, "."), "EDIT-PLAN-prep.md": "beat".ljust(400, ".")}
        self.stdout, self.returncode, self.pid = io.StringIO("rendered\n"), 0, 0   # render_cover_plan.py's process

    def spawn_agent(self, _state: object, node: str, agent: str, _prompt: str, log_name: str) -> tuple[int, str]:
        self.asked.append(f"{agent} for {node}, log {log_name}")
        if self.agent_writes is not None:
            (self.project / "COVER-PLAN.json").write_text(self.agent_writes, encoding="utf-8")
        return self.agent_answer

    def run(self, cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        assert cmd[0] == "ffprobe" and cmd[4] == "format=duration"
        self.asked.append(f"length of {Path(cmd[-1]).relative_to(self.project).as_posix()}")
        return subprocess.CompletedProcess(cmd, 0, "120.000000\n", "")

    def snap(self, spine: Path, t: float) -> tuple[float | None, str]:
        self.asked.append(f"silence at {t} in {spine.relative_to(self.project).as_posix()}")
        return self.troughs[t]

    def popen(self, cmd: list[str], **_options: object) -> Outside:
        self.asked.append(Path(cmd[2]).name)
        self.commands.append(cmd)
        for name, text in self.documents.items():
            (self.project / name).write_text(text, encoding="utf-8")
        return self

    def wait(self) -> int:
        return self.returncode


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A project with a final spine, its words, and the document that lists the visible windows."""
    folder = tmp_path / "covered-video"
    (folder / "spine").mkdir(parents=True)
    for name in (SPINE, "spine/ALL.d.desilenced.medium-words.json"):
        (folder / name).write_text("", encoding="utf-8")
    beats = ("[FACE]", "[SCREENSHARE]", "[SCREENSHARE]")
    rows = "".join(f"| {n} | {a:.2f} - {z:.2f} | CH1 Beat {n} {beat} |\n" for n, ((a, z), beat) in enumerate(zip(FACES, beats), 1))
    (folder / "AS-RECORDED.md").write_text(f"## FACE windows\n| # | window | beat |\n{rows}", encoding="utf-8")
    return folder


@pytest.fixture(autouse=True)
def outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path) -> Iterator[Outside]:
    """Every stand-in, and no dashboard heartbeat: C.write_progress gives up when it can't make the C.DATA folder, and
    nobody can make a folder inside a file (as in test_longform_stub_run.py)."""
    read_text = Path.read_text

    def read(path: Path, encoding: str | None = None, errors: str | None = None) -> str:
        return PENS if path == PEN_FILE else read_text(path, encoding, errors)

    a_file = tmp_path / "a-file"
    a_file.write_text("", encoding="utf-8")
    fake = Outside(project)
    bake_card_pauses = ModuleType("bake_card_pauses")
    setattr(bake_card_pauses, "snap", fake.snap)
    monkeypatch.setitem(sys.modules, "bake_card_pauses", bake_card_pauses)
    monkeypatch.setattr(C, "DATA", a_file / "data")
    monkeypatch.setattr(C, "spawn_agent", fake.spawn_agent)
    monkeypatch.setattr(subprocess, "run", fake.run)
    monkeypatch.setattr(subprocess, "Popen", fake.popen)
    monkeypatch.setattr(Path, "read_text", read)
    yield fake
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "the node wrote the real dashboard heartbeat"


def coverage(project: Path, *redo: str, scope: str = "ALL") -> C.NodeUpdate:
    return G.coverage({"project": project.name, "project_dir": str(project), "scope": scope, "stub": "", "until": "",
                       "redo": list(redo)})


def on_disk(project: Path, plan: Plan) -> str:
    """Puts the plan on the disk, in one line, and gives the text."""
    text = json.dumps(plan)
    (project / "COVER-PLAN.json").write_text(text, encoding="utf-8")
    return text


def ran(update: C.NodeUpdate) -> str:
    """The step's detail, of a node that went well."""
    assert "status" not in update and "error" not in update
    step = update.get("steps", {})["coverage"]
    assert step["status"] == "ran"
    return step["detail"]


def halted(update: C.NodeUpdate) -> str:
    """The error, of a node that halted the video."""
    assert update.get("status") == "failed" and update.get("steps", {})["coverage"]["status"] == "failed"
    return str(update.get("error"))


# ── before the agent ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("stub", ["ok", "fail"])
def test_a_stub_reads_nothing(tmp_path: Path, outside: Outside, stub: str) -> None:
    update = G.coverage({"project": "no-video", "project_dir": str(tmp_path / "no-video"), "stub": stub, "until": ""})
    assert "error" not in update and update.get("steps", {})["coverage"]["status"] == "stub"
    assert outside.asked == []


@pytest.mark.parametrize("gone", [SPINE, "spine/ALL.d.desilenced.medium-words.json"])
def test_a_video_without_its_final_spine_or_words(project: Path, outside: Outside, gone: str) -> None:
    (project / gone).unlink()
    assert halted(coverage(project)) == "coverage: final spine / word JSON missing"
    assert outside.asked == []


def test_a_mixed_video_whose_window_kinds_cant_be_read(project: Path, outside: Outside) -> None:
    C.set_setting(project, "face_mode", "mixed")
    (project / "AS-RECORDED.md").write_text("## FACE windows\n| 1 | 0.00 - 10.00 | CH1 Beat 1 |\n", encoding="utf-8")
    assert halted(coverage(project)) == (
        "coverage: FACE MODE = mixed: the visible windows' kinds cannot be read: AS-RECORDED FACE window(s) 1 (0.00-10.00s) name "
        "no kind (`[FACE]` or `[SCREENSHARE]` in the scripted-beat cell) and the cover-blackout map carries none (fix "
        "AS-RECORDED.md's FACE windows rows, then --redo coverage)")
    assert outside.asked == [f"length of {SPINE}"]


def test_the_window_kinds_are_checked_against_the_map_of_the_same_scope(project: Path) -> None:
    C.set_setting(project, "face_mode", "mixed")
    for name in ("CH1.d.desilenced.mp4", "CH1.d.desilenced.medium-words.json"):
        (project / "spine" / name).write_text("", encoding="utf-8")
    kinds = [{"start": n, "kind": kind} for n, kind in enumerate(reversed(KINDS))]
    (project / "spine" / "CH1.b.blackout.mp4.cover.json").write_text(json.dumps(kinds), encoding="utf-8")
    assert "the cover-blackout map's window 1 is screenshare" in halted(coverage(project, scope="CH1"))


# ── the agent and the plan ──────────────────────────────────────────────────────────────────────────────────────────
STRATEGIST = "coverage-strategist for coverage, log agent-coverage-covered-video.log"


@pytest.mark.parametrize(("writes", "answer", "said"), [
    (None, (1, "I could not"), "(rc 1)\nI could not"), (None, (0, ""), "(rc 0)"), ("{}", (0, "Done."), "(rc 0)\nDone."),
    ('{"cover_beats": []}', (0, ""), "(rc 0)"), ("not JSON", (0, '```json\n{"beats": 1}\n```'), '(rc 0)\n```json\n{"beats": 1}\n```')])
def test_the_agent_leaves_no_usable_plan(project: Path, outside: Outside, writes: str | None, answer: tuple[int, str],
                                         said: str) -> None:
    outside.agent_writes, outside.agent_answer = writes, answer
    assert halted(coverage(project)) == f"coverage: coverage-strategist returned no usable COVER-PLAN.json {said}"
    assert outside.asked == [f"length of {SPINE}", STRATEGIST]


def test_a_plan_the_agent_only_said_is_put_on_the_disk(project: Path, outside: Outside) -> None:
    outside.agent_answer = (1, f"The plan:\n```json\n{json.dumps(bare())}\n```\n")   # its exit code doesn't count
    (project / "AS-RECORDED.md").unlink()
    assert ran(coverage(project)) == f"COVER-PLAN.json ok (1 cover beats, 0 clip insert(s)){READY}"
    assert json.loads((project / "COVER-PLAN.json").read_text(encoding="utf-8")) == bare()


@pytest.mark.parametrize(("text", "why"), [
    (b"", "Expecting value: line 1 column 1 (char 0)"),
    (b"\xff{}", "'utf-8' codec can't decode byte 0xff in position 0: invalid start byte")])
def test_a_plan_on_the_disk_that_is_no_json(project: Path, outside: Outside, text: bytes, why: str) -> None:
    """The agent isn't sent for it: the plan is fixed by hand, or done again with --redo."""
    (project / "COVER-PLAN.json").write_bytes(text)
    assert halted(coverage(project)) == f"coverage: COVER-PLAN.json invalid JSON: {why}"
    assert outside.asked == [f"length of {SPINE}"]


def test_a_plan_that_is_a_list(project: Path) -> None:
    (project / "COVER-PLAN.json").write_text("[]", encoding="utf-8")
    assert "failed verification: missing key cover_beats (fix" in halted(coverage(project))


def test_a_plan_the_agent_wrote_is_judged_too(project: Path, outside: Outside) -> None:
    """The check comes before the clip inserts are tried on the sound, and before the documents."""
    outside.agent_writes = json.dumps(changed(gated(), {"budget": {"envato_used": 9, "envato_video_max": 3}}))
    assert halted(coverage(project)) == (
        "coverage: COVER-PLAN.json failed verification: Envato budget exceeded (9/3) (fix COVER-PLAN.json and resume; "
        "--redo coverage re-runs the strategist instead)")
    assert outside.asked == [f"length of {SPINE}", STRATEGIST]


def test_a_plan_on_the_disk_needs_no_agent(project: Path, outside: Outside) -> None:
    text = on_disk(project, gated())
    assert ran(coverage(project, "music_plan")) == WITH_THE_CLIP    # another node's --redo
    assert outside.asked == [f"length of {SPINE}", f"silence at 24.0 in {SPINE}", "render_cover_plan.py"]
    assert outside.commands == [[sys.executable, "-u", str(RENDER), str(project)]]
    assert (project / "COVER-PLAN.json").read_text(encoding="utf-8") == text


def test_redo_sends_the_agent_and_forces_the_documents(project: Path, outside: Outside) -> None:
    on_disk(project, bare())
    outside.agent_writes = json.dumps(gated())
    assert ran(coverage(project, "coverage")) == WITH_THE_CLIP
    assert outside.asked == [f"length of {SPINE}", STRATEGIST, f"silence at 24.0 in {SPINE}", "render_cover_plan.py"]
    assert outside.commands == [[sys.executable, "-u", str(RENDER), str(project), "--force"]]


def test_redo_with_an_agent_that_fails_goes_on_with_the_old_plan(project: Path, outside: Outside) -> None:
    """As it is today: the old plan is still on the disk, and the node can't tell it from a new one."""
    on_disk(project, gated())
    outside.agent_answer = (1, "API Error")
    assert ran(coverage(project, "coverage")) == WITH_THE_CLIP


# ── the kinds of a mixed video's windows ────────────────────────────────────────────────────────────────────────────
WRONG_KINDS = [{"n": 1, "tIn": 0.0, "tOut": 10.0, "kind": "screenshare"}]


@pytest.mark.parametrize("before", [GONE, [], WRONG_KINDS])
def test_the_kinds_are_put_into_the_plan(project: Path, before: object) -> None:
    C.set_setting(project, "face_mode", "mixed")
    on_disk(project, changed(mixed(), {"visible_windows": before}))
    ran(coverage(project))
    text = (project / "COVER-PLAN.json").read_text(encoding="utf-8")
    assert json.loads(text) == mixed() and text.startswith('{\n  "cover_beats"')


def test_the_kinds_are_there_when_the_plan_is_refused(project: Path) -> None:
    C.set_setting(project, "face_mode", "mixed")
    on_disk(project, changed(mixed(), {"visible_windows": GONE, "budget_check": GONE}))
    assert "failed verification: missing key budget_check (fix" in halted(coverage(project))
    written = json.loads((project / "COVER-PLAN.json").read_text(encoding="utf-8"))
    assert written["visible_windows"] == mixed()["visible_windows"]


@pytest.mark.parametrize(("face_mode", "plan"), [("mixed", mixed()), ("gated", changed(gated(), {"visible_windows": WRONG_KINDS}))])
def test_a_plan_with_nothing_to_put_in_is_not_written_again(project: Path, face_mode: str, plan: Plan) -> None:
    C.set_setting(project, "face_mode", face_mode)
    text = on_disk(project, plan)
    ran(coverage(project))
    assert (project / "COVER-PLAN.json").read_text(encoding="utf-8") == text


# ── the clip inserts on the real sound ──────────────────────────────────────────────────────────────────────────────
def test_a_clip_insert_with_a_silence_is_printed(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    on_disk(project, gated())
    coverage(project)
    assert ("[longform] coverage: CLIP-1 splice 24.00s -> trough 24.013s (trough 23.980-24.046, gate guard -61.2 dB)\n"
            in capsys.readouterr().out)


def test_a_clip_insert_without_a_silence_halts_the_video(project: Path, outside: Outside) -> None:
    on_disk(project, gated())
    outside.troughs[24.0] = (None, "no silence trough")
    assert halted(coverage(project)) == NO_TROUGH.format("CLIP-1 @24.00s: no silence trough")
    assert outside.commands == []


def test_every_clip_insert_is_tried(project: Path, outside: Outside, capsys: pytest.CaptureFixture[str]) -> None:
    on_disk(project, changed(changed(gated(), THREE_CLIPS), AND_THE_THIRD))
    outside.troughs = {24.0: (None, "a word"), 30.0: (0.0, "at the start"), 34.004: (None, "a breath")}   # 0.0 is a place too
    assert halted(coverage(project)) == NO_TROUGH.format("CLIP-1 @24.00s: a word; CLIP-3 @34.00s: a breath")
    assert outside.asked[1:] == [f"silence at {t} in {SPINE}" for t in (24.0, 30.0, 34.004)]
    assert "[longform] coverage: CLIP-2 splice 30.00s -> trough 0.000s (at the start)\n" in capsys.readouterr().out


def test_a_plan_without_a_clip_insert_needs_no_sound(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "bake_card_pauses", None)   # an import of it fails now
    on_disk(project, changed(gated(), {"clip_inserts": [], "clip_inserts_note": "none", "cover_beats/4": GONE}))
    assert ran(coverage(project)) == (
        f"COVER-PLAN.json ok (13 cover beats, 0 clip insert(s), 2 whiteboard beat(s) 46s = 38% of the runtime){READY}")


def test_the_scripts_folder_is_put_on_the_path_for_it(project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    scripts = str(C.SCRIPTS)
    monkeypatch.setattr(sys, "path", [p for p in sys.path if p != scripts])
    on_disk(project, gated())
    ran(coverage(project))
    ran(coverage(project))
    assert sys.path[0] == scripts and sys.path.count(scripts) == 1


# ── the documents ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_documents_cant_be_rendered(project: Path, outside: Outside) -> None:
    on_disk(project, gated())
    outside.returncode, outside.stdout, outside.documents = 3, io.StringIO("Traceback\nKeyError: 'n'\n"), {}
    assert halted(coverage(project)) == "coverage: render_cover_plan.py failed\nTraceback\nKeyError: 'n'\n"


@pytest.mark.parametrize(("documents", "said"), [
    ({"BROLL-PLAN.md": None, "EDIT-PLAN-prep.md": None}, "BROLL-PLAN.md not rendered acceptably (missing)"),
    ({"BROLL-PLAN.md": "ENVATO"}, "BROLL-PLAN.md not rendered acceptably (too short (<400 bytes), no /chatgpt|image/)"),
    ({"BROLL-PLAN.md": "image".ljust(400)}, "BROLL-PLAN.md not rendered acceptably (no /envato/)"),
    ({"EDIT-PLAN-prep.md": None}, "EDIT-PLAN-prep.md not rendered acceptably (missing)"),
    ({"EDIT-PLAN-prep.md": "." * 399}, "EDIT-PLAN-prep.md not rendered acceptably (too short (<400 bytes), no /beat|layer/)"),
    ({"BROLL-PLAN.md": "Envato, Image".ljust(400), "EDIT-PLAN-prep.md": "LAYER".ljust(400)}, None)])
def test_each_document_is_checked(project: Path, outside: Outside, documents: dict[str, str | None], said: str | None) -> None:
    on_disk(project, gated())
    outside.documents = {name: text for name, text in {**outside.documents, **documents}.items() if text is not None}
    update = coverage(project)
    if said is None:
        assert ran(update) == WITH_THE_CLIP
    else:
        assert halted(update) == f"coverage: {said}"
