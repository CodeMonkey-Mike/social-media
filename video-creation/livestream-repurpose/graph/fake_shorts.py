"""fake_shorts.py: a made-up batch folder, and stand-ins for the three things the Lane 2 segment graphs reach outside
themselves: the start of a script (`run_streaming`), ffprobe, and setup_render_assets.py's `verify_gop`, which starts
ffprobe itself. For the tests of those graphs only (test_cut_graph.py, test_tighten_graph.py, test_finish_graph.py,
test_finish_checks.py, test_publish_graph.py, test_publish_checks.py, test_shorts_graph_shape.py and what they share,
fake_finish.py and fake_publish.py; order D3-1): nothing else imports it.

NO SCRIPT IS EVER STARTED. fake_shorts() swaps the names for the length of a `with`, in every module of this folder that
has them, so a graph finds the stand-in wherever its code lives. subprocess.Popen refuses, and the `with` fails at its
end when anything asked it: ffprobe's helpers in intake_graph.py swallow every error.

A test says how each script ends (`says`), which files it leaves (`leaves`), how long and how big each clip is
(`lengths`, `sizes`), and what verify_gop has against a staged spine (`gops`). What the graph started and asked is in
`starts` and `asked`, in the order it happened.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Callable, Generator, Mapping
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from dataclasses import dataclass, field
from io import StringIO
from pathlib import Path
from types import ModuleType
from typing import Any, NamedTuple

import pytest

GRAPH = Path(__file__).resolve().parent
GONE = object()                                 # in `files`: the file isn't there
Node = Callable[[Mapping[str, Any]], dict[str, Any]]


class Start(NamedTuple):
    """One script that was started, and what for."""
    cmd: list[str]
    lane: int
    node: str | None
    stub: str


class Ran(NamedTuple):
    """How a whole graph went: the nodes that ran, in order, and the state at the end."""
    nodes: list[str]
    final: dict[str, Any]


class Broken(NamedTuple):
    """One thing that is not as it should be, on disk or in the state, and the text a verify node has for it."""
    error: str
    files: Mapping[str, object] = {}            # a file of the batch's folder -> what it holds
    lengths: Mapping[str, float | None] = {}
    sizes: Mapping[str, tuple[int, int, str] | None] = {}
    state: Mapping[str, object] = {}
    asked: list[str] | None = None              # what ffprobe was asked, where a test says it
    gops: Mapping[str, str | None] = {}


def by_error(broken: Broken) -> str:
    """The name of a parametrized test."""
    return broken.error[:60]


@dataclass
class FakeShorts:
    """The batch `kaspa`, and what the stand-ins answer."""
    folder: Path
    says: dict[str, tuple[int, str] | BaseException] = field(default_factory=dict[str, tuple[int, str] | BaseException])
    leaves: dict[str, Mapping[str, object]] = field(default_factory=dict[str, Mapping[str, object]])   # node -> files
    lengths: dict[str, float | None] = field(default_factory=dict[str, float | None])    # by the path in the folder
    sizes: dict[str, tuple[int, int, str] | None] = field(default_factory=dict[str, tuple[int, int, str] | None])
    gops: dict[str, str | None] = field(default_factory=dict[str, str | None])
    starts: list[Start] = field(default_factory=list[Start])
    asked: list[str] = field(default_factory=list[str])
    refused: list[object] = field(default_factory=list[object])

    # ── what is on disk ──
    def put(self, files: Mapping[str, object]) -> None:
        """A str as it is, GONE removes the file, anything else as JSON."""
        for name, holds in files.items():
            path = self.folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if holds is GONE:
                path.unlink(missing_ok=True)
            else:
                path.write_text(holds if isinstance(holds, str) else json.dumps(holds), encoding="utf-8")

    def date(self, name: str, seconds: float) -> None:
        """When a file was last written."""
        os.utime(self.folder / name, (seconds, seconds))

    def break_it(self, broken: Broken) -> None:
        self.put(broken.files)
        self.lengths.update(broken.lengths)
        self.sizes.update(broken.sizes)
        self.gops.update(broken.gops)

    def tidied(self, text: str) -> str:
        return text.replace(str(self.folder), "<folder>").replace("\\", "/")

    # ── the stand-ins ──
    def run_streaming(self, cmd: list[str], lane: int = 1, node: str | None = None, stub: str = "") -> tuple[int, str]:
        self.starts.append(Start(cmd, lane, node, stub))
        ending = self.says[node or ""]
        if isinstance(ending, BaseException):
            raise ending
        self.put(self.leaves.get(node or "", {}))
        return ending

    def ffprobe_duration(self, path: Path) -> float | None:
        return self.lengths.get(self._asks("length", path))

    def ffprobe_geometry(self, path: Path) -> tuple[int, int, str] | None:
        return self.sizes.get(self._asks("size", path))

    def verify_gop(self, path: Path) -> str | None:
        return self.gops.get(self._asks("gop", path))

    def _asks(self, what: str, path: Path) -> str:
        name = path.relative_to(self.folder).as_posix()
        self.asked.append(f"{what} of {name}")
        return name

    def refuse(self, *args: object, **_: object) -> None:
        self.refused.append(args)
        raise AssertionError(f"no process was planned: {args}")


@contextmanager
def fake_shorts(root: Path) -> Generator[FakeShorts]:
    """The batch's folder under `root`, with a space in its path, and every outside effect a stand-in."""
    world = FakeShorts(root / "made up shorts" / "kaspa")
    world.folder.mkdir(parents=True)
    with pytest.MonkeyPatch.context() as patch:
        for name in ("run_streaming", "ffprobe_duration", "ffprobe_geometry"):
            put(patch, name, getattr(world, name))
        patch.setattr(subprocess, "Popen", world.refuse)
        patch.setattr(sys, "path", [*sys.path])         # verify_assets puts the scripts' folder in front of it
        patch.setitem(sys.modules, "setup_render_assets", module_with(world.verify_gop))
        yield world
    assert world.refused == []


def module_with(verify_gop: Callable[[Path], str | None]) -> ModuleType:
    """A setup_render_assets.py with nothing else in it. A node imports it when it runs."""
    module = ModuleType("setup_render_assets")
    vars(module)["verify_gop"] = verify_gop
    return module


def put(patch: pytest.MonkeyPatch, name: str, stand_in: object) -> None:
    """The one place that says WHERE a stand-in is put: in every module of this folder that has the name. So a module
    newly cut from shorts_graph.py gets it too, and can't reach the real thing."""
    holders = [module for module in [*sys.modules.values()] if name in vars(module) and is_part_of_the_graphs(module)]
    assert {module.__name__ for module in holders} - {"intake_graph"}, f"no graph has {name} any more"
    for module in holders:
        patch.setattr(module, name, stand_in)


def is_part_of_the_graphs(module: ModuleType) -> bool:
    return (Path(vars(module).get("__file__") or "").parent == GRAPH
            and not module.__name__.startswith(("test_", "fake_")))


# ── running a graph ─────────────────────────────────────────────────────────────────────────────────────────────────
def node(app: Any, name: str) -> Node:                      # Any: LangGraph's compiled graph has no type to use
    """A node's own function, by its name in the graph: a test needn't know which module it is in."""
    return app.builder.nodes[name].runnable.func


def run_graph(app: Any, given: Mapping[str, Any] | None, thread: str | None = None) -> Ran:
    """`given`: the state it starts with, None to go on from the last checkpoint of `thread`."""
    config = {"configurable": {"thread_id": thread}} if thread else None
    ran = Ran([], {})
    for mode, chunk in app.stream(given, config=config, stream_mode=["updates", "values"]):
        if mode == "updates":
            ran.nodes.extend(chunk)
        else:
            ran.final.clear()
            ran.final.update(chunk)
    return ran


def as_text(value: object) -> str:
    """A state or a node's return as JSON, for a comparison that sees the order of the keys as well."""
    return json.dumps(value, indent=1, ensure_ascii=False)


def without(given: Mapping[str, Any], *keys: str) -> dict[str, Any]:
    return {key: value for key, value in given.items() if key not in keys}


class Printed(NamedTuple):
    """What a script printed on each stream, and its exit code: None when it just came to its end."""
    out: str
    err: str
    code: object


def run_here(start: Start) -> Printed:
    """The script of a stub (`python -c <script>`), run inside this process."""
    out, err, code = StringIO(), StringIO(), None
    with redirect_stdout(out), redirect_stderr(err):
        try:
            exec(start.cmd[-1], {})
        except SystemExit as stop:
            code = stop.code
    return Printed(out.getvalue(), err.getvalue(), code)
