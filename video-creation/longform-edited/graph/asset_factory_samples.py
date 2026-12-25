"""asset_factory_samples.py: stands in for everything outside the longform graph's assets node, for the node's tests.

`Outside` has the five builders, visual-qa, the whiteboard lane, and ffprobe with ffmpeg. Each leaves what a test tells it to, in
a made-up project in pytest's temp folder. Under them are whiteboard_samples.py's stand-ins, for a test with the real lane. Only
tests import this module: no graph does.
"""
from __future__ import annotations

import json
import re
import subprocess
from collections.abc import Callable, Mapping, Sequence, Set
from pathlib import Path
from typing import Any, NamedTuple

import asset_factory
import common as C
import longform_graph as G
import pytest
import whiteboard_samples as board
from asset_samples import Plan, put, write_json

NAME = "factory-video"
QA_LOG = f"agent-assets-visual-qa-{NAME}.log"
LENGTH = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1"]
PROBED = {"capture_output": True, "text": True, "encoding": "utf-8", "errors": "replace", "timeout": 120}

Agents = dict[str, tuple[int, str]]            # {agent: (its exit code, what it said)}
Lane = Callable[..., list[str]]                # the whiteboard lane, by what the node hands it


class Spec(NamedTuple):
    """What the node hands to C.spawn_agents_parallel for one builder."""
    builder: str
    prompt: str
    log_name: str


class LaneCall(NamedTuple):
    """What the node hands to the whiteboard lane, but for the state."""
    node: str
    proj: Path
    ids: list[str]
    prev: dict[str, Any]
    words: Path | None
    plan: Plan


class Judged(NamedTuple):
    """What visual-qa says: PASS for every file it is shown, but for these."""
    fails: Mapping[str, Mapping[str, object]] = {}   # {a file's name: what stands in its entry over the PASS}
    unseen: Set[str] = frozenset()                   # names it says nothing of
    more: Sequence[object] = ()                      # entries nobody asked for
    says: str | None = None                          # its answer, when it saves no verdict
    returncode: int = 0


class Frame(NamedTuple):
    """What ffmpeg does when it is asked for a clip's middle frame."""
    returncode: int = 0
    leaves: bool = True


def nothing() -> None:
    """What happens while an agent works, when a test says nothing."""


class Outside:
    """The agents and programs around the node: what each was asked, and what it does."""

    def __init__(self, lane: board.Outside) -> None:
        self.board = lane                                   # whiteboard_samples.py's, under the real lane
        self.project = lane.project
        self.specs: list[Spec] = []
        self.lanes: list[LaneCall] = []
        self.judged: list[board.AgentCall] = []
        self.commands: list[list[str]] = []
        self.leaves: dict[str, list[str]] = {}              # {id: the files its builder makes}; <id>.png or .mp4 when not here
        self.exits: dict[str, int] = {}                     # {builder: its exit code}; 0 when not here
        self.while_building: Callable[[], object] = nothing
        self.in_the_lane: Callable[[], object] = nothing
        self.lane_problems: list[str] = []
        self.verdict = Judged()
        self.lengths: dict[str, str] = {}                   # {a clip's name: what ffprobe says of it}; 8 s when not here
        self.frames: dict[str, Frame] = {}

    # ── the files ───────────────────────────────────────────────────────────────────────────────────────────────────
    @property
    def verdicts(self) -> Path:
        return self.project / "assets" / "VISUAL-QA.json"

    def frame(self, stem: str) -> Path:
        """Where the middle frame of a clip goes."""
        return self.project / "_previews" / "qa" / "assets" / f"{stem}.mid.png"

    def make(self, plan: Plan, files: Sequence[str] = (), verdicts: Sequence[object] | None = None,
             settings: Mapping[str, object] | None = None) -> None:
        """The project before the run: its plan, the asset files that are there, the verdicts of the last round, and Mike's
        settings for the video."""
        write_json(self.project / "COVER-PLAN.json", plan)
        for name in files:
            put(self.project, name)
        if verdicts is not None:
            self.verdicts.parent.mkdir(parents=True, exist_ok=True)
            write_json(self.verdicts, {"assets": verdicts})
        if settings:
            write_json(self.project / "GRAPH-PROGRESS.json", {"settings": settings})

    def spine(self, words: bool = True, scope: str = "ALL") -> Path:
        """Makes the final spine, with its words JSON or without."""
        spine = self.project / "spine" / f"{scope}.c.desilenced.mp4"
        spine.parent.mkdir(exist_ok=True)
        spine.write_bytes(b"the spine")
        if words:
            write_json(spine.with_suffix(".medium-words.json"), {})
        return spine

    # ── the stand-ins ───────────────────────────────────────────────────────────────────────────────────────────────
    def _leave(self, ident: str, folder: str) -> None:
        for name in self.leaves.get(ident, [f"{ident}.mp4" if folder in ("vid", "clip-inserts", "whiteboard") else f"{ident}.png"]):
            put(self.project, f"{folder}/{name}", f"new {name}".encode())

    def build(self, _state: object, node: str, specs: Sequence[tuple[str, str, str]]) -> Agents:
        """C.spawn_agents_parallel. Each builder makes the files of the ids its prompt asks for."""
        assert node == "assets"
        self.specs += [Spec(*spec) for spec in specs]
        self.while_building()
        for _, prompt, _ in specs:
            (asked,) = re.findall(r"^Build ONLY these ids .*?: (.*)\.$", prompt, re.M)
            for ident, folder in re.findall(r"([\w-]+) -> assets/([\w-]+)/", asked):
                self._leave(ident, folder)
        return {builder: (self.exits.get(builder, 0), f"{builder} is done.") for builder, _, _ in specs}

    def lane(self, _state: object, node: str, proj: Path, todo: Sequence[dict[str, Any]], prev: dict[str, Any], wj: Path | None,
             plan: Plan) -> list[str]:
        """The whiteboard lane."""
        self.lanes.append(LaneCall(node, proj, [e["id"] for e in todo], prev, wj, plan))
        self.in_the_lane()
        for e in todo:
            self._leave(e["id"], "whiteboard")
        return self.lane_problems

    def spawn_agent(self, state: object, node: str, agent: str, prompt: str, log_name: str) -> tuple[int, str]:
        """C.spawn_agent: the node's visual-qa. Any other agent is the whiteboard lane's."""
        if log_name != QA_LOG:
            return self.board.spawn_agent(state, node, agent, prompt, log_name)
        assert not (self.project / "assets" / "VISUAL-QA.new.json").exists()
        self.judged.append(board.AgentCall(node, agent, prompt, log_name))
        says = self.verdict
        if says.says is None:
            entries = [{"path": path, "verdict": "PASS", "defects": [], "fix": "", **says.fails.get(Path(path).name, {})}
                       for path in self.shown() if Path(path).name not in says.unseen]
            (dest,) = re.findall(r"save it to EXACTLY `(.+?)`", prompt)
            write_json(Path(dest), {"assets": [*entries, *says.more]})
        return says.returncode, says.says or "Judged."

    def shown(self) -> list[str]:
        """The files visual-qa was shown the last time, by their paths."""
        return re.findall(r"^- `(.+?)`  \[", self.judged[-1].prompt, re.M) if self.judged else []

    def names_shown(self) -> list[str]:
        return [Path(path).name for path in self.shown()]

    def run(self, cmd: list[str], **options: object) -> subprocess.CompletedProcess[str]:
        """subprocess.run: ffprobe and ffmpeg."""
        if cmd[:-1] == board.COUNT_FRAMES:
            return self.board.run(cmd, **options)
        self.commands.append(cmd)
        if cmd[:-1] == LENGTH:
            assert options == PROBED
            return subprocess.CompletedProcess(cmd, 0, self.lengths.get(Path(cmd[-1]).name, "8.000000\n"), "")
        assert cmd[0] == "ffmpeg" and options == {"capture_output": True, "text": True}
        frame = self.frames.get(Path(cmd[cmd.index("-i") + 1]).name, Frame())
        if frame.leaves:
            Path(cmd[-1]).write_bytes(b"a frame")
        return subprocess.CompletedProcess(cmd, frame.returncode, "", "")


# ── the node, run on them ───────────────────────────────────────────────────────────────────────────────────────────
def use_lane(monkeypatch: pytest.MonkeyPatch, lane: Lane) -> None:
    """Puts a whiteboard lane where the assets node takes its own from. The one place that knows where that is."""
    monkeypatch.setattr(asset_factory, "whiteboard_lane", lane)


def stand_in(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Outside:
    """Makes an empty project and a made-up toolkit, and puts every stand-in in its place. The dashboard heartbeat is stopped by
    whiteboard_samples.stand_in."""
    fake = Outside(board.stand_in(monkeypatch, tmp_path, NAME))
    (tmp_path / "toolkit" / "plugins" / "chatgpt-image" / "scripts").mkdir(parents=True)
    monkeypatch.setenv("CLAUDE_TOOLKIT_DIR", str(tmp_path / "toolkit"))
    monkeypatch.setenv("CHATGPT_IMAGE_SETTINGS", "made-up.json")   # set here, so that sibling_repos.py leaves nothing behind
    monkeypatch.setattr(C, "spawn_agents_parallel", fake.build)
    monkeypatch.setattr(C, "spawn_agent", fake.spawn_agent)
    monkeypatch.setattr(subprocess, "run", fake.run)
    use_lane(monkeypatch, fake.lane)
    return fake


def run_assets(outside: Outside, *redo: str, scope: str = "ALL") -> C.NodeUpdate:
    project = outside.project
    state: G.LongformState = {"project": project.name, "project_dir": str(project), "scope": scope, "stub": "", "until": "",
                              "redo": list(redo)}
    update = G.assets(state)
    assert not (C.LANE_PROGRESS_DIR / f"{project.name}.json").exists(), "the node wrote the real dashboard heartbeat"
    return update


def ran(update: C.NodeUpdate) -> str:
    """The step's detail, of a node that went well."""
    assert "status" not in update and "error" not in update
    step = update.get("steps", {})["assets"]
    assert step["status"] == "ran"
    return step["detail"]


def halted(update: C.NodeUpdate) -> str:
    """The error, of a node that halted the video. Its step says the same, without what an agent answered."""
    error, step = str(update.get("error")), update.get("steps", {})["assets"]
    assert (update.get("status"), step["status"]) == ("failed", "failed")
    assert error.startswith(f"assets: {step['detail']}")
    return error


def saved(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))
