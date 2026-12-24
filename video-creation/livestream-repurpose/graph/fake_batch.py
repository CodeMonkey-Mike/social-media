"""fake_batch.py: a made-up batch, and stand-ins for everything these steps of batch_graph.py start, wait for or ask:
the segments of `run.py`, the batch's side of the build step, the publishing step, the final check, and lane 3 (its
process beside the batch, and its own graph). For test_batch_build_fan.py, test_batch_publish.py, test_batch_verify.py,
test_batch_lane3_process.py, test_batch_lane3_graph.py, test_batch_segments.py, test_batch_paths.py and
test_batch_whole_run.py only (order D3-1): nothing else imports it.

fake_batch() swaps the names on batch_graph for the length of a `with`: every path is in pytest's temp folder, and the
headless agents, the `run.py <segment>` processes, the look for a running process, the clock, the date and the dashboard
heartbeat are stand-ins. subprocess.Popen is one too: it only starts what a test planned (`pids`), and refuses the
rest. Each stand-in prints one <line>, so what a node prints and what it sets off come out as one text, in the order it
happened.
"""
from __future__ import annotations

import json
import re
import subprocess
from collections.abc import Callable, Generator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import IO, Any, cast

import pytest

import batch_graph as bg

NAME = "kaspa"
SCRIPTS = Path(__file__).resolve().parents[3] / "repurpose" / "scripts"   # the real queue_writer.py: it only defines things
Answer = Callable[[], tuple[int, str]]
Row = dict[str, Any]    # one short's row in progress.json


def nothing(*_: object) -> None:
    return None


@dataclass(frozen=True)
class Start:
    """One process that was started: what was asked, and what the log and the pid file held at that moment."""
    cmd: list[str]
    options: dict[str, object]      # every keyword but stdout
    log: Path                       # stdout is a file: which one, how it was opened, and what it held
    log_mode: str
    log_text: str
    pid_file_text: str | None


@dataclass
class FakeBatch:
    """The batch `kaspa`, and what the stand-ins answer."""
    root: Path
    answers: list[Answer] = field(default_factory=list[Answer])   # the next agents and segments, in the order they run
    polls: dict[int, int] = field(default_factory=dict[int, int])   # pid -> how many more times it is found running
    pids: list[int] = field(default_factory=list[int])              # the pids of the next processes to be started
    starts: list[Start] = field(default_factory=list[Start])
    day: str = "2026-12-23"
    on_beat: Callable[[], None] = nothing
    on_end: Callable[[int], None] = nothing                       # a process was found to have ended
    given: list[Mapping[str, object]] = field(default_factory=list[Mapping[str, object]])   # each state handed on
    prompts: list[str] = field(default_factory=list[str])

    def __post_init__(self) -> None:
        self.folder = self.root / "shorts" / NAME
        self.progress = self.folder / "progress.json"
        self.meta = self.folder / "publish-meta.json"
        self.queue = self.root / "schedule-tweets" / "data" / "shorts.json"
        self.longs = self.root / "schedule-tweets" / "data" / "longs.json"
        self.registry = self.root / "batches.json"
        self.lane3_log = self.root / "data" / f"lane3-{NAME}.log"
        self.lane3_pid = self.root / "data" / f"lane3-{NAME}.pid"
        self.lane3_plan = self.root / "lane3" / f"{NAME}-lane3-plan.json"
        self.folder.mkdir(parents=True)
        self.queue.parent.mkdir(parents=True)

    # ── what is on disk ──
    def put(self, path: Path, data: object) -> None:
        """A str as it is, anything else as JSON."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")

    def put_shorts(self, *rows: Row, **extras: object) -> None:
        self.put(self.progress, {"batch": NAME, **extras, "clips": list(rows)})

    def put_queue(self, *slugs: str, ident: str = "short-20260910-1") -> None:
        """The shorts of this batch in the posting queue, beside another batch's."""
        self.put(self.queue, {"shorts": [{"batch": "nvidia", "id": "short-20250101-1", "slug": "other"},
                                         *({"batch": NAME, "id": ident, "slug": slug} for slug in slugs)]})

    def put_lane3(self, flag: object) -> None:
        """Where lane 3 stands, by the batch's entry in batches.json."""
        self.put(self.registry, {"batches": [{"batch": "nvidia", "pipelines": {"repurpose": "done"}},
                                             {"batch": NAME, "pipelines": {"repurpose": flag}}]})

    def marker(self, n: int, text: str = "") -> Path:
        """Short n's .building.pid: written when there is a text."""
        path = self.folder / f"clip-{n}" / ".building.pid"
        if text:
            self.put(path, text)
        return path

    def markers(self) -> str:
        return " ".join(sorted(p.parent.name for p in self.folder.glob("*/.building.pid")))

    # ── what the nodes are given ──
    def state(self, **extras: object) -> bg.BatchState:
        return cast(bg.BatchState, {"batch": NAME, "source": None, **extras})

    # ── the stand-ins ──
    def beat(self, state: Mapping[str, object], node: str, event: str) -> None:
        self.given.append(state)
        print(f"<beat {node}: {event}>")
        self.on_beat()

    def pid_alive(self, pid: int | None) -> bool:
        left = self.polls.get(pid or 0, 0)
        print(f"<pid {pid} running: {left > 0}; markers [{self.markers()}]>")
        if pid and left:
            self.polls[pid] = left - 1
        else:
            self.on_end(pid or 0)
        return left > 0

    def sleep(self, seconds: float) -> None:
        print(f"<sleep {seconds}>")

    def today(self) -> str:
        return self.day

    def spawn_agent(self, state: Mapping[str, object], node: str, agent: str, prompt: str, log_name: str,
                    marker: Path | None = None) -> tuple[int, str]:
        self.given.append(state)
        self.prompts.append(prompt)
        print(f"<{node} agent {agent}, log {log_name}, marker {marker}>")
        return self._answer(agent)

    def run_segment(self, state: Mapping[str, object], node: str, args: list[str]) -> tuple[int, str]:
        self.given.append(state)
        print(f"<{node} segment {args}>")
        return self._answer(args[0])

    def popen(self, cmd: list[str], **options: object) -> SimpleNamespace:
        assert self.pids, f"no process start was planned: {cmd}"
        out = cast(IO[str], options.pop("stdout"))
        log = Path(out.name)
        held = self.lane3_pid.read_text(encoding="utf-8") if self.lane3_pid.is_file() else None
        self.starts.append(Start(cmd, options, log, out.mode, log.read_text(encoding="utf-8"), held))
        pid = self.pids.pop(0)
        print(f"<process {pid} started>")
        return SimpleNamespace(pid=pid)

    def _answer(self, who: str) -> tuple[int, str]:
        assert self.answers, f"no answer was planned for {who}"
        return self.answers.pop(0)()


@contextmanager
def fake_batch(root: Path) -> Generator[FakeBatch]:
    """The made-up batch under `root`, with every path and outside effect on batch_graph a stand-in of its."""
    batch = FakeBatch(root)
    swaps: dict[str, object] = {
        "REPO_ROOT": root, "BATCHES": batch.registry, "SHORTS": root / "shorts", "DATA": root / "data",
        "MEDIA": root / "media", "TRANSCRIPTS": root / "transcripts",
        "LANE3_OUT": root / "lane3", "SHORTS_QUEUE": batch.queue, "LONGS_FILE": batch.longs,
        "date": SimpleNamespace(today=batch.today), "time": SimpleNamespace(sleep=batch.sleep), "_beat": batch.beat,
        "pid_alive": batch.pid_alive, "spawn_agent": batch.spawn_agent, "run_segment": batch.run_segment}
    with pytest.MonkeyPatch.context() as patch:
        for name, value in swaps.items():
            patch.setattr(bg, name, value)
        patch.setattr(subprocess, "Popen", batch.popen)     # on the subprocess module: it holds wherever the code is
        for name in ("BATCH_MAX_PREP", "BATCH_MAX_BUILDERS"):
            patch.delenv(name, raising=False)
        patch.syspath_prepend(SCRIPTS)      # the final check puts a folder on sys.path too: both are gone at the end
        yield batch


# ── a short's row, and what a node gives back ───────────────────────────────────────────────────────────────────────
def short(n: int, phase: str = "6-transcribed", **more: object) -> Row:
    return {"n": n, "slug": f"clip-{n}", "phase": phase, **more}


def built(n: int) -> Row:
    return short(n, "7-built", gate="self-QA PASS")


def says(rc: int, text: str = "") -> Answer:
    return lambda: (rc, text)


def untimed(out: Mapping[str, Any]) -> dict[str, Any]:
    """What a node returned, without the time of each step."""
    steps = cast(dict[str, dict[str, str]], out["steps"])
    for step in steps.values():
        assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", step["at"])
    return {**out, "steps": {node: {k: v for k, v in step.items() if k != "at"} for node, step in steps.items()}}


def one_step(node: str, status: str, detail: str = "") -> dict[str, Any]:
    """What a node returns that only has its step to tell."""
    return {"steps": {node: {"status": status, "detail": detail}}}


def failure(node: str, error: str) -> dict[str, Any]:
    return {"status": "failed", "error": error, **one_step(node, "failed", error)}
