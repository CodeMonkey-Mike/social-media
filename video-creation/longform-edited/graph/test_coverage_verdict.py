"""Pins what the longform graph's coverage node does with the answer of the cover plan's check, while longform_graph.py is
split into one module per stage (Mike's order D3-1, roadmap D3): a COVER-PLAN.json on the disk is judged without sending the
agent, a bad one halts the video with the reason in the node's own sentence, and a good one goes on to render_cover_plan.py.

Each reason is pinned in test_cover_plan_check.py, test_whiteboard_check.py and test_deck_area_check.py. Nothing real runs,
and the made-up project is in pytest's temp folder. Four things are replaced:
- `C.spawn_agent`, which fails the test: no agent is needed here;
- `subprocess.Popen`, so render_cover_plan.py doesn't start: a stand-in keeps the command and leaves its two documents;
- `subprocess.run`, which the node uses for ffprobe only: the spine is an empty file of 120 seconds;
- `Path.read_text`, for the Remotion repo's pen.ts only.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_coverage_verdict.py
"""
from __future__ import annotations

import io
import json
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402
from cover_plan_samples import FACES, GONE, Changes, Plan, changed, gated, mixed  # noqa: E402
from test_cover_plan_check import PEN_FILE, PENS  # noqa: E402

SPINE = "spine/ALL.d.desilenced"
RENDER = GRAPH.parent / "scripts" / "render_cover_plan.py"
NO_CLIP: Changes = {"clip_inserts": [], "clip_inserts_note": "none", "cover_beats/4": GONE}   # a clip would be tried on the sound


class FakeRender:
    """subprocess.Popen under C.run_streaming, for render_cover_plan.py: keeps each command and leaves the documents."""

    def __init__(self, project: Path) -> None:
        self.project = project
        self.commands: list[list[str]] = []
        self.stdout, self.returncode, self.pid = io.StringIO(), 0, 0

    def __call__(self, cmd: list[str], **_options: object) -> FakeRender:
        self.commands.append(cmd)
        for name, words in (("BROLL-PLAN.md", "envato, chatgpt"), ("EDIT-PLAN-prep.md", "beat")):
            (self.project / name).write_text(words.ljust(400, "."), encoding="utf-8")
        return self

    def wait(self) -> int:
        return self.returncode


def fake_ffprobe(cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
    assert cmd[0] == "ffprobe" and cmd[4] == "format=duration"
    return subprocess.CompletedProcess(cmd, 0, "120.000000\n", "")


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A project with a final spine, its words, and the document that lists the visible windows."""
    folder = tmp_path / "covered-video"
    (folder / "spine").mkdir(parents=True)
    for end in (".mp4", ".medium-words.json"):
        (folder / f"{SPINE}{end}").write_text("", encoding="utf-8")
    beats = ("[FACE]", "[SCREENSHARE]", "[SCREENSHARE]")
    rows = "".join(f"| {n} | {a:.2f} - {z:.2f} | CH1 Beat {n} {beat} |\n" for n, ((a, z), beat) in enumerate(zip(FACES, beats), 1))
    (folder / "AS-RECORDED.md").write_text(f"## FACE windows\n| # | window | beat |\n{rows}", encoding="utf-8")
    return folder


@pytest.fixture(autouse=True)
def render(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, project: Path) -> Iterator[FakeRender]:
    """Every stand-in, and no dashboard heartbeat: C.write_progress gives up when it can't make the C.DATA folder, and
    nobody can make a folder inside a file (as in test_longform_stub_run.py)."""
    def no_agent(*_args: object) -> tuple[int, str]:
        pytest.fail("the node sent its agent, with a plan on the disk")

    read_text = Path.read_text

    def read(path: Path, encoding: str | None = None, errors: str | None = None) -> str:
        return PENS if path == PEN_FILE else read_text(path, encoding, errors)

    a_file = tmp_path / "a-file"
    a_file.write_text("", encoding="utf-8")
    fake = FakeRender(project)
    monkeypatch.setattr(C, "DATA", a_file / "data")
    monkeypatch.setattr(C, "spawn_agent", no_agent)
    monkeypatch.setattr(subprocess, "Popen", fake)
    monkeypatch.setattr(subprocess, "run", fake_ffprobe)
    monkeypatch.setattr(Path, "read_text", read)
    yield fake
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "the node wrote the real dashboard heartbeat"


def coverage(project: Path, plan: Plan, card_pause: float | None = None) -> C.NodeUpdate:
    """The node's answer, with the plan already on the disk."""
    (project / "COVER-PLAN.json").write_text(json.dumps(plan), encoding="utf-8")
    return G.coverage({"project": project.name, "project_dir": str(project), "stub": "", "until": "", "card_pause": card_pause})


def halted_by(why: str) -> str:
    return (f"coverage: COVER-PLAN.json failed verification: {why} (fix COVER-PLAN.json and resume; "
            "--redo coverage re-runs the strategist instead)")


def test_a_bad_plan_halts_the_video_with_the_reason(project: Path, render: FakeRender) -> None:
    update = coverage(project, changed(gated(), {**NO_CLIP, "cover_beats/2/tIn": 17}))
    assert update.get("status") == "failed"
    assert update.get("error") == halted_by("1.00s uncovered between 16.00s and 17.00s (not a FACE window)")
    assert render.commands == []


def test_a_good_plan_goes_on_to_its_documents(project: Path, render: FakeRender) -> None:
    update = coverage(project, changed(gated(), NO_CLIP))
    assert "status" not in update and "error" not in update
    step = update.get("steps", {})["coverage"]
    assert (step["status"], step["detail"]) == ("ran", (
        "COVER-PLAN.json ok (13 cover beats, 0 clip insert(s), 2 whiteboard beat(s) 46s = 38% of the runtime), "
        "BROLL-PLAN + EDIT-PLAN-prep rendered"))
    assert render.commands == [[sys.executable, "-u", str(RENDER), str(project)]]


@pytest.mark.parametrize(("card_pause", "runtime", "share"), [(None, "121.5", "37.9"), (10.0, "130.0", "35.4")])
def test_the_video_s_whiteboard_share_and_card_pause_count(project: Path, card_pause: float | None, runtime: str,
                                                           share: str) -> None:
    C.set_setting(project, "whiteboard_share", "0.10-0.20")
    said = str(coverage(project, changed(gated(), NO_CLIP), card_pause).get("error"))
    assert f"whiteboard beats fill 46.0s = {share}% of the estimated runtime {runtime}s" in said


@pytest.mark.parametrize(("face_mode", "why"), [
    ("gated", "face_body rows are only for FACE MODE = screenshare (this video is gated-face)"),
    ("screenshare", "FACE window 1 (0.00-10.00s) has no face_body row (every screen share needs its deck-area content)")])
def test_the_video_s_face_mode_counts(project: Path, face_mode: str, why: str) -> None:
    C.set_setting(project, "face_mode", face_mode)
    assert coverage(project, changed(mixed(), NO_CLIP)).get("error") == halted_by(why)


def test_a_mixed_video_gets_the_kinds_of_its_windows_before_the_check(project: Path, render: FakeRender) -> None:
    C.set_setting(project, "face_mode", "mixed")
    assert "error" not in coverage(project, changed(mixed(), {**NO_CLIP, "visible_windows": GONE}))
    written = json.loads((project / "COVER-PLAN.json").read_text(encoding="utf-8"))
    assert written["visible_windows"] == mixed()["visible_windows"] and len(render.commands) == 1
