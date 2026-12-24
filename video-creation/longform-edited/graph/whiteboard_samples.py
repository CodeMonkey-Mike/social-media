"""whiteboard_samples.py: stands in for everything outside the longform graph's whiteboard lane, for the lane's tests.

A made-up project, a made-up Remotion repo, and `Outside`: the whiteboard-builder, visual-qa, the render and ffprobe, which leave
what a test tells them to. All of it is in pytest's temp folder. Only tests import this module: no graph does.
"""
from __future__ import annotations

import io
import json
import os
import subprocess
from collections.abc import Callable, Iterable, Mapping, Set
from pathlib import Path
from typing import Any, NamedTuple

import common as C
import longform_graph as G
import pytest
import whiteboard_prompts
import whiteboard_scene

Row = dict[str, Any]   # one entry of COVER-PLAN.json's `whiteboards`
Lane = Callable[["G.LongformState", str, Path, list[Row], Row, "Path | None", Row], list[str]]

PUBLIC = C.REPO_ROOT / "video-creation" / "whiteboard" / "demo" / "pub"
CHUNKED = C.REPO_ROOT / "video-creation" / "skills" / "chunked-render" / "chunked_render.py"
COUNT_FRAMES = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets",
                "-of", "csv=p=0"]
SCENE = "export const Beat = 'as built';"
UTF8 = {"PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}   # all C.run_streaming adds to the environment of a render


# ── the made-up beats ───────────────────────────────────────────────────────────────────────────────────────────────
def row(wid: str = "WB1", t_in: object = 50.0, t_out: object = 70.0, **more: object) -> Row:
    """A row with nothing in it that it can do without."""
    return {"id": wid, "tIn": t_in, "tOut": t_out, "words": "so it moves", "scene": "a box, then an arrow", "pen": "paper-pastel",
            "canvas": "1920x1080", "comp": f"Sample{wid}", "out": f"assets/whiteboard/{wid}.mp4", **more}


def without(the_row: Row, *keys: str) -> Row:
    return {k: v for k, v in the_row.items() if k not in keys}


# ── what each of them leaves behind ─────────────────────────────────────────────────────────────────────────────────
class Built(NamedTuple):
    """What the whiteboard-builder leaves: its scene's file, the scene's name in Root.tsx, and so many stills."""
    scene: str | None = SCENE
    registered: bool = True
    stills: int = 3
    returncode: int = 0


class Judged(NamedTuple):
    """What visual-qa says: PASS for every still in the beat's folder, but for these."""
    fails: Mapping[str, Mapping[str, object]] = {}    # {a still: what stands in its entry over the PASS}
    unseen: Set[str] = frozenset()                    # stills it says nothing of
    says: str | None = None                           # its answer, when it saves no verdict
    returncode: int = 0
    meanwhile: Callable[[], object] | None = None     # what happens to the files while it looks


class Rendered(NamedTuple):
    """What the render leaves, and what ffprobe then says of the clip."""
    frames: str = "600\n"
    returncode: int = 0
    clip: bool = True


class AgentCall(NamedTuple):
    """What the lane hands to C.spawn_agent, but for the state."""
    node: str
    agent: str
    prompt: str
    log_name: str


class Process:
    """What subprocess.Popen gives C.run_streaming."""

    def __init__(self, returncode: int) -> None:
        self.returncode, self.stdout, self.pid = returncode, io.StringIO("chunk 1 of 1\n"), 0

    def wait(self) -> int:
        return self.returncode


class Outside:
    """The two agents, the render and ffprobe: what each was asked, in order. Each takes the next of what a test put in its
    list, and does its work well when the list is empty."""

    def __init__(self, project: Path, remotion: Path) -> None:
        self.project = project
        self.beats, self.root = remotion / "src" / "whiteboard" / "beats", remotion / "src" / "Root.tsx"
        self.asked: list[str] = []
        self.calls: list[AgentCall] = []
        self.commands: list[list[str]] = []
        self.builds: list[Built] = []
        self.verdicts: list[Judged] = []
        self.renders: list[Rendered] = []
        self.frames = ""

    # ── the files ───────────────────────────────────────────────────────────────────────────────────────────────────
    def qa_dir(self, wid: str = "WB1") -> Path:
        return self.project / "_previews" / "qa" / "whiteboard" / wid

    def scene(self, wid: str = "WB1") -> Path:
        return self.beats / f"Sample{wid}.tsx"

    def register(self, wid: str = "WB1") -> None:
        with self.root.open("a", encoding="utf-8") as root:
            root.write(f'<Composition id="Sample{wid}" component={{Beat}} width={{1920}} height={{1080}} />\n')

    def leave(self, built: Built, wid: str = "WB1") -> None:
        """A build on the disk. No scene takes the file away."""
        if built.scene is None:
            self.scene(wid).unlink(missing_ok=True)
        else:
            self.scene(wid).write_text(built.scene, encoding="utf-8")
        if built.registered:
            self.register(wid)
        self.qa_dir(wid).mkdir(parents=True, exist_ok=True)
        for n in range(built.stills):
            (self.qa_dir(wid) / f"{wid}-f{n * 30}.png").write_text(f"still {n}", encoding="utf-8")

    def save_verdict(self, verdict: object, wid: str = "WB1") -> None:
        """The verdict an earlier run left."""
        (self.qa_dir(wid) / "VISUAL-QA.json").write_text(json.dumps(verdict), encoding="utf-8")

    def verdict(self, wid: str = "WB1") -> Row:
        """The verdict on the disk, but for its time."""
        return timeless(self.qa_dir(wid) / "VISUAL-QA.json")

    # ── the stand-ins ───────────────────────────────────────────────────────────────────────────────────────────────
    def spawn_agent(self, _state: object, node: str, agent: str, prompt: str, log_name: str) -> tuple[int, str]:
        self.calls.append(AgentCall(node, agent, prompt, log_name))
        wid = log_name.removesuffix(f"-{self.project.name}.log").rpartition("-")[2]
        stills = sorted(p.name for p in self.qa_dir(wid).glob("*.png"))
        self.asked.append(f"{agent} {wid}, {len(stills)} still(s) there")
        assert (self.project / "assets" / "whiteboard" / f"{wid}.brief.md").is_file()
        return self._judge(wid, stills) if agent == "visual-qa" else self._build(wid)

    def _build(self, wid: str) -> tuple[int, str]:
        built = self.builds.pop(0) if self.builds else Built()
        self.leave(built, wid)
        return built.returncode, "Built."

    def _judge(self, wid: str, stills: Iterable[str]) -> tuple[int, str]:
        judged = self.verdicts.pop(0) if self.verdicts else Judged()
        assert not (self.qa_dir(wid) / "VISUAL-QA.new.json").exists()
        if judged.meanwhile:
            judged.meanwhile()
        if judged.says is None:
            entries = [entry(name, **judged.fails.get(name, {})) for name in stills if name not in judged.unseen]
            (self.qa_dir(wid) / "VISUAL-QA.new.json").write_text(json.dumps({"assets": entries}), encoding="utf-8")
        return judged.returncode, judged.says or "Judged."

    def popen(self, cmd: list[str], **options: object) -> Process:
        out = Path(cmd[cmd.index("--out") + 1])
        self.asked.append(f"render {out.name}")
        self.commands.append(cmd)
        assert options["env"] == {**os.environ, **UTF8}
        rendered = self.renders.pop(0) if self.renders else Rendered()
        self.frames = rendered.frames
        if rendered.clip:
            out.write_text("the clip", encoding="utf-8")
        return Process(rendered.returncode)

    def run(self, cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        assert cmd[:-1] == COUNT_FRAMES
        self.asked.append(f"frames of {Path(cmd[-1]).name}")
        return subprocess.CompletedProcess(cmd, 0, self.frames, "")


def entry(name: str, **more: object) -> Row:
    """visual-qa's entry for one still."""
    return {"path": f"_previews/qa/whiteboard/{name}", "verdict": "PASS", "defects": [], "fix": "", **more}


def timeless(path: Path) -> Row:
    """A JSON file the lane wrote, but for the time in it."""
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert len(saved.pop("at")) == len("2026-12-24T07:46:45")
    return saved


# ── the lane, run on them ───────────────────────────────────────────────────────────────────────────────────────────
def use_remotion(monkeypatch: pytest.MonkeyPatch, outside: Outside) -> None:
    """Puts the made-up Remotion repo where the lane looks for its two paths, which are made on import. The one place that
    knows where they are."""
    for module in (whiteboard_scene, whiteboard_prompts):
        monkeypatch.setattr(module, "WB_BEATS_DIR", outside.beats)
        monkeypatch.setattr(module, "ROOT_TSX", outside.root)


def stand_in(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, name: str = "drawn-video") -> Outside:
    """Makes the project and the Remotion repo, puts every stand-in in its place, and stops the dashboard heartbeat:
    C.write_progress gives up when it can't make the C.DATA folder, and nobody can make a folder inside a file."""
    fake = Outside(tmp_path / name, tmp_path / "remotion")
    fake.project.mkdir()
    fake.beats.mkdir(parents=True)
    fake.root.write_text("export const Root = () => <>\n", encoding="utf-8")
    a_file = tmp_path / "a-file"
    a_file.write_text("", encoding="utf-8")
    use_remotion(monkeypatch, fake)
    monkeypatch.setattr(C, "DATA", a_file / "data")
    monkeypatch.setattr(C, "spawn_agent", fake.spawn_agent)
    monkeypatch.setattr(subprocess, "run", fake.run)
    monkeypatch.setattr(subprocess, "Popen", fake.popen)
    return fake


def run_lane(outside: Outside, *rows: Row, redo: bool = False, prev: Row | None = None, words: Path | None = None,
             plan: Row | None = None) -> list[str]:
    """The lane, called as the assets node calls it, on these rows of the plan. Gives its problems."""
    lane: Lane = getattr(G, "_whiteboard_lane")   # by the name the assets node calls it
    project = outside.project
    state: G.LongformState = {"project": project.name, "project_dir": str(project), "stub": "", "until": "",
                              "redo": ["assets"] if redo else []}
    todo = [{"id": str(r.get("id")), "kind": "whiteboard", "folder": "whiteboard", "row": r, "spec": ""} for r in rows]
    problems = lane(state, "assets", project, todo, prev or {}, words, plan or {})
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "the lane wrote the real dashboard heartbeat"
    return problems
