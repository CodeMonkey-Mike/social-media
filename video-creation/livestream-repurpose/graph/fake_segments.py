"""fake_segments.py: a made-up repo with the batch `kaspa` in it, and stand-ins for everything a subcommand of run.py
reaches outside itself. For the tests of run.py only (test_run_*.py and test_segment_run.py, order D3-1): nothing else
imports it.

RUN.PY IS NEVER RUN, with any argument: a real run starts Mike's pipeline and takes the machine's turn. It is imported,
and `call` calls a subcommand through its table, with sys.argv as its start block leaves it.

fake_segments() swaps the names for the length of a `with`: the repo's root, the folder with the checkpoints, the run
records and the heartbeat, the builder of each graph, ffprobe, the clock and the date, the Remotion repo, and the run
queue's files. The paths the BATCH LANES footer reads are fake_batch.py's, which also refuses every start of a process.
Each stand-in prints one <line>, so what a subcommand prints and what it sets off come out as one text, in the order it
happened.
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import sys
from collections.abc import Callable, Generator, Mapping
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from io import TextIOBase
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest

import intake_graph as ig
import run
from fake_batch import NAME, FakeBatch, fake_batch

GRAPH = Path(__file__).resolve().parent
REAL_REPO = GRAPH.parents[2]
START = datetime(2026, 12, 24, 9, 30, 0)
RUN_SECONDS = 90.26                             # how long the made-up graph takes
GOOD_SIZE, GOOD_LENGTH = b"1080,1920,1:1\r\n", b"2700.4\r\n"    # what ffprobe says of the vertical master
# Each subcommand's builder: a subcommand that isn't here would get its real graph.
BUILDERS = {"cut": "build_cut_graph", "tighten": "build_tighten_graph", "finish": "build_finish_graph",
            "publish": "build_publish_graph"}
# Their names have stand-ins of their own: intake_graph's below, batch_graph's in fake_batch.py.
ON_THEIR_OWN = {"intake_graph", "batch_graph"}
Builder = Callable[..., Any]                    # LangGraph's compiled graph has no type a caller can use
WRITE_JSON, SET_CURRENT_BATCH = ig.write_json_atomic, ig.set_current_batch


def put(patch: pytest.MonkeyPatch, name: str, stand_in: object) -> None:
    """The one place that says WHERE a stand-in for a name of run.py is put: on run.py and on every other module of this
    folder that has the name. So a module newly cut from run.py gets it too, and can't reach the real thing."""
    holders = [module for module in [*sys.modules.values()] if name in vars(module) and is_part_of_run_py(module)]
    assert holders, f"no module has {name} any more"
    for module in holders:
        patch.setattr(module, name, stand_in)


def is_part_of_run_py(module: ModuleType) -> bool:
    return (Path(vars(module).get("__file__") or "").parent == GRAPH and module.__name__ not in ON_THEIR_OWN
            and not module.__name__.startswith(("test_", "fake_")))


# ── what a call said ────────────────────────────────────────────────────────────────────────────────────────────────
@dataclass
class Heard:
    """Both streams as one text, line by line in the order they were printed. A line on stderr starts with `! `."""
    lines: list[str] = field(default_factory=list[str])

    def stream(self, mark: str) -> TextIOBase:
        return Stream(self, mark)


class Stream(TextIOBase):
    def __init__(self, heard: Heard, mark: str) -> None:
        self._heard, self._mark, self._begun = heard, mark, ""

    def write(self, s: str, /) -> int:
        *whole, self._begun = (self._begun + s).split("\n")
        self._heard.lines.extend(self._mark + line for line in whole)
        return len(s)


@dataclass(frozen=True)
class Call:
    """How one call of a subcommand went. In `said`, <root> is the made-up root, and a path has forward slashes."""
    said: str
    code: object = None                         # the exit code
    crash: BaseException | None = None          # any other exception that came out


@dataclass(frozen=True)
class Invoked:
    """One start of a graph."""
    given: Any
    config: object
    checkpoints: Path                           # the database file under the checkpointer it was built with


# ── the made-up repo ────────────────────────────────────────────────────────────────────────────────────────────────
@dataclass
class FakeSegments:
    root: Path
    batch: FakeBatch                            # what the footer reads
    final: dict[str, Any] | BaseException = field(default_factory=dict[str, Any])   # how the next graph ends
    size: bytes | Exception = GOOD_SIZE         # ffprobe's two answers
    length: bytes | Exception = GOOD_LENGTH
    lengths: dict[str, bytes | Exception] = field(default_factory=dict[str, bytes | Exception])   # of a file by its name
    no_remotion: Exception | None = None        # what the look for the Remotion repo raises
    now: datetime = START
    invoked: list[Invoked] = field(default_factory=list[Invoked])
    builders: dict[str, Builder] = field(default_factory=dict[str, Builder])    # a graph of a test's own
    connections: list[sqlite3.Connection] = field(default_factory=list[sqlite3.Connection])

    def __post_init__(self) -> None:
        self.repo = self.root / "repo"
        self.here = self.root / "here"                          # the current folder
        self.shorts = self.repo / "video-creation" / "shorts" / NAME
        self.master = self.repo / "media" / "kaspa VERTICAL.mp4"
        self.data = self.root / "graph-data"                    # not there: a run makes it
        self.checkpoints = self.data / "graph_checkpoints.sqlite"
        self.renders = self.root / "remotion" / "out" / NAME    # not there: a test makes it
        self.here.mkdir()
        self.put_file(self.master, "no real video")

    # ── what is on disk ──
    def put_file(self, path: Path, data: object) -> Path:
        self.batch.put(path, data)
        return path

    def copy_real(self, *files: str) -> None:
        """Copies of this repo's own files at the same place in the made-up one: what run.py loads from there by its path."""
        for file in files:
            (self.repo / file).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REAL_REPO / file, self.repo / file)

    def contents(self) -> dict[str, bytes]:
        """Every file under the root, and what is in it."""
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def records(self) -> list[dict[str, Any]]:
        """lane_runs.json."""
        path = self.data / "lane_runs.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []

    def heartbeat(self) -> dict[str, Any] | None:
        """lane_progress.json."""
        path = self.data / "lane_progress.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None

    def files(self, folder: Path) -> list[str]:
        """Everything under a folder, the folders too."""
        return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*"))

    # ── the stand-ins ──
    def write_json(self, path: Path, data: Any) -> None:
        """A run record or the heartbeat: written as ever, and said."""
        print(f"<{path.name}: {(data[-1] if isinstance(data, list) else data)['status']}>")
        WRITE_JSON(path, data)

    def set_current_batch(self, batch: str) -> None:
        print(f"<the heartbeat is {batch}'s>")
        SET_CURRENT_BATCH(batch)

    def monotonic(self) -> float:
        return 5000 + (self.now - START).total_seconds()

    def today(self) -> date:
        return self.now.date()

    def clock(self) -> datetime:
        return self.now

    def remotion_dir(self) -> Path:
        print("<the Remotion repo is asked for>")
        if self.no_remotion:
            raise self.no_remotion
        return self.renders.parents[1]

    def ffprobe(self, cmd: list[str], **_: object) -> bytes:
        assert cmd[0] == "ffprobe", f"no process was planned: {cmd}"
        asks_size = any("width" in word for word in cmd)
        print(f"<ffprobe: the {'size' if asks_size else 'length'} of {Path(cmd[-1]).name}>")
        answer = self.size if asks_size else self.lengths.get(Path(cmd[-1]).name, self.length)
        if isinstance(answer, Exception):
            raise answer
        return answer

    def builder(self, segment: str) -> Builder:
        def build(*, checkpointer: Any) -> Any:
            self.connections.append(checkpointer.conn)
            print(f"<{segment} graph built>")
            own = self.builders.get(segment)
            return own(checkpointer=checkpointer) if own else SimpleNamespace(invoke=invoke, checkpointer=checkpointer)

        def invoke(given: object, config: object) -> dict[str, Any]:
            with ThreadPoolExecutor(1) as elsewhere:        # LangGraph saves from threads of its own too
                database = elsewhere.submit(database_of, self.connections[-1]).result()
            self.invoked.append(Invoked(given, config, database))
            print(f"<{segment} graph runs>")
            ig.write_progress({"lane_name": segment, "batch": ig.current_batch, "status": "node_done"})
            self.now += timedelta(seconds=RUN_SECONDS)
            if isinstance(self.final, BaseException):
                raise self.final
            return self.final
        return build

    # ── calling a subcommand ──
    def call(self, segment: str, *options: str) -> Call:
        heard = Heard()
        code, crash = None, None
        with (pytest.MonkeyPatch.context() as patch, redirect_stdout(heard.stream("")),
              redirect_stderr(heard.stream("! "))):
            patch.setattr(sys, "argv", ["run.py", *options])
            try:
                run.SEGMENTS[segment]()
            except SystemExit as stop:
                code = stop.code
            except BaseException as e:          # KeyboardInterrupt too: a test plans it
                crash = e
        return Call(self.tidied("".join(f"{line}\n" for line in heard.lines)), code, crash)

    def tidied(self, text: str) -> str:
        return text.replace(str(self.root), "<root>").replace("\\", "/")


@contextmanager
def fake_segments(root: Path) -> Generator[FakeSegments]:
    """The made-up repo under `root`, with every path and outside effect of run.py a stand-in of its."""
    assert Path(run.__file__).parent == GRAPH, "this is another run.py"     # the longform track has one too
    with fake_batch(root) as batch, pytest.MonkeyPatch.context() as patch:
        world = FakeSegments(root, batch)
        for name, stand_in in {
                "REPO_ROOT": world.repo, "DATA": world.data, "CHECKPOINT_DB": world.checkpoints,
                "date": SimpleNamespace(today=world.today), "datetime": SimpleNamespace(now=world.clock),
                "time": SimpleNamespace(monotonic=world.monotonic), "set_current_batch": world.set_current_batch,
                "remotion_dir": world.remotion_dir,
                **{name: world.builder(segment) for segment, name in BUILDERS.items()}}.items():
            put(patch, name, stand_in)
        for name, stand_in in {
                "DATA": world.data, "LANE_RUNS": world.data / "lane_runs.json",
                "LANE_PROGRESS": world.data / "lane_progress.json", "current_batch": None,
                "datetime": SimpleNamespace(now=world.clock), "write_json_atomic": world.write_json}.items():
            patch.setattr(ig, name, stand_in)
        for name, file in {"STATE": "", "QUEUE": "queue.json", "LOCK": "queue.lock"}.items():
            patch.setattr(run.RQ, name, root / "run-queue" / file)
        patch.setattr(subprocess, "check_output", world.ffprobe)
        patch.setattr(sys, "path", [*sys.path])
        patch.setenv("COLUMNS", "100")          # the width of argparse's help
        patch.chdir(world.here)
        yield world
        for connection in world.connections:
            connection.close()


def database_of(connection: sqlite3.Connection) -> Path:
    (_, _, file), = connection.execute("PRAGMA database_list").fetchall()
    return Path(file)


def one_state(world: FakeSegments) -> Mapping[str, Any]:
    """The state the one graph that ran was started with."""
    invoked, = world.invoked
    return invoked.given
