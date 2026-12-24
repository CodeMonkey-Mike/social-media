"""fake_processes.py: stand-ins for every process the runners of batch_graph.py start, end or look for: a headless agent,
the image generator, the stage lock's tool, and the look at a process. For test_batch_agent_run.py,
test_batch_image_generator.py and test_batch_stage_lock_and_pid.py only (order D3-1): nothing else imports it.

THE CODE UNDER TEST STARTS REAL AGENTS AND REAL IMAGE GENERATION IN MIKE'S CHATGPT. So two layers are swapped for the
length of a `with`. subprocess.Popen, subprocess.run and os.kill are stand-ins on their own modules, which holds
wherever the code is, and they refuse everything a test did not plan. And the programs themselves are made up:
`claude_cmd` and `chatgpt_image_dir` on batch_graph name a program and a folder that do not exist.

The folders are in pytest's temp folder, and the clock only moves when the code sleeps or a process prints. Each stand-in
prints one <line>, so what a runner prints and what it sets off come out as one text, in the order it happened.
"""
from __future__ import annotations

import os
import subprocess
import time
from collections.abc import Callable, Generator, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import IO, cast

import pytest

import batch_graph as bg
import clip_build
import headless_agent
from livestream_types import ClipUpdate

BATCH = "kaspa"
STAMP = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d"      # now_iso's time


def nothing() -> None:
    return None


@dataclass
class Plan:
    """How the next process goes."""
    lines: tuple[str, ...] = ()             # what it prints, when its output comes back through a pipe
    rc: int = 0
    polls: int = 0                          # how many times it is found running before it has ended
    pid: int = 4242
    line_seconds: float = 0                 # how long each line takes
    breaks_off: BaseException | None = None   # raised where its output would go on


@dataclass(frozen=True)
class Start:
    """One process that was started. For an output that goes into a file: which one, how it was opened, what it held."""
    cmd: list[str]
    options: dict[str, object]              # every keyword, but the output's file
    log: Path | None = None
    log_mode: str = ""
    log_text: str = ""


class FakeProcess:
    """What the stand-in for subprocess.Popen gives back. Like the real one, it has its exit code from the moment it
    was waited for, or was found to have ended."""

    def __init__(self, plan: Plan, world: FakeProcesses) -> None:
        self.pid = plan.pid
        self.returncode: int | None = None
        self.stdout = self._prints()
        self._plan, self._world, self._polls = plan, world, plan.polls

    def _prints(self) -> Iterator[str]:
        for line in self._plan.lines:
            self._world.now += self._plan.line_seconds
            yield line
        if self._plan.breaks_off is not None:
            raise self._plan.breaks_off

    def poll(self) -> int | None:
        if self._polls:
            self._polls -= 1
            return None
        self.returncode = self._plan.rc
        return self.returncode

    def wait(self) -> int:
        print(f"<wait {self.pid}>")
        self.returncode = self._plan.rc
        return self.returncode


@dataclass
class FakeProcesses:
    """The folders of a made-up batch, and what the stand-ins answer."""
    root: Path
    plans: list[Plan] = field(default_factory=list[Plan])               # the next processes to be started, in order
    answers: list[tuple[int, str | None]] = field(default_factory=list[tuple[int, str | None]])   # of subprocess.run
    claude: list[str] = field(default_factory=lambda: ["claude-stand-in.exe"])
    on_beat: Callable[[], None] = nothing
    on_sleep: Callable[[], None] = nothing
    kill_error: OSError | None = None
    now: float = 5000.0                                                 # the clock; it does not start at 0
    starts: list[Start] = field(default_factory=list[Start])
    runs: list[Start] = field(default_factory=list[Start])
    beats_for: list[object] = field(default_factory=list[object])       # the state each heartbeat was given

    def __post_init__(self) -> None:
        self.data = self.root / "data"
        self.folder = self.root / "shorts" / BATCH / "clip-1"
        self.marker = self.folder / ".building.pid"
        self.image_tools = self.root / "no-image-tools"
        self.data.mkdir()

    # ── on the subprocess and os modules ──
    def popen(self, cmd: list[str], **options: object) -> FakeProcess:
        assert self.plans, f"no process start was planned: {cmd}"
        plan = self.plans.pop(0)
        if options["stdout"] == subprocess.PIPE:
            self.starts.append(Start(cmd, options))
        else:
            out = cast(IO[str], options.pop("stdout"))
            log = Path(out.name)
            self.starts.append(Start(cmd, options, log, out.mode, log.read_text(encoding="utf-8")))
        print(f"<start {plan.pid}>")
        return FakeProcess(plan, self)

    def run(self, cmd: list[str], **options: object) -> subprocess.CompletedProcess[str]:
        assert self.answers, f"no process run was planned: {cmd}"
        self.runs.append(Start(cmd, options))
        print(f"<run {cmd[0]}>")
        rc, out = self.answers.pop(0)
        return subprocess.CompletedProcess(cmd, rc, cast(str, out))

    def kill(self, pid: int, signal: int) -> None:
        print(f"<kill {pid} {signal}>")
        if self.kill_error is not None:
            raise self.kill_error

    # ── on batch_graph ──
    def beat(self, state: Mapping[str, object], node: str, event: str) -> None:
        self.beats_for.append(state)
        print(f"<beat {node}: {event}>")
        self.on_beat()

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        print(f"<sleep {seconds}>")
        self.now += seconds
        self.on_sleep()

    def claude_cmd(self) -> list[str]:
        print("<claude_cmd>")
        return list(self.claude)

    def chatgpt_image_dir(self) -> Path:
        """Like the real one, it names this repo's settings file in the environment, for the processes started next."""
        os.environ.setdefault("CHATGPT_IMAGE_SETTINGS", "this repo's settings")
        return self.image_tools

    # ── in the toolkit's launcher ──
    def wait_out_the_overload(self, seconds: float) -> None:
        print(f"<the toolkit waits {seconds}>")


@contextmanager
def fake_processes(root: Path) -> Generator[FakeProcesses]:
    """Every process, the clock and the heartbeat a stand-in, and the batch's folders under `root`."""
    world = FakeProcesses(root)
    swaps: dict[str, object] = {
        "REPO_ROOT": root, "DATA": world.data, "SHORTS": root / "shorts", "_beat": world.beat,
        "time": SimpleNamespace(sleep=world.sleep, monotonic=world.monotonic), "claude_cmd": world.claude_cmd,
        "chatgpt_image_dir": world.chatgpt_image_dir}
    retry = headless_agent.run_with_fallbacks       # its own wait after an overload is the default of a parameter
    defaults = cast(tuple[object, ...], retry.__defaults__)
    assert defaults.count(time.sleep) == 1
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(subprocess, "Popen", world.popen)
        patch.setattr(subprocess, "run", world.run)
        patch.setattr(os, "kill", world.kill)
        patch.setattr(retry, "__defaults__",
                      tuple(world.wait_out_the_overload if value is time.sleep else value for value in defaults))
        for name, value in swaps.items():
            patch.setattr(bg, name, value)
        patch.setenv("CHATGPT_IMAGE_SETTINGS", "")      # so it is put back at the end,
        del os.environ["CHATGPT_IMAGE_SETTINGS"]        # and not there before a test
        yield world
    assert world.plans == [], "planned, and never started"


def tools_of_the_build_step() -> clip_build.ClipTools:
    """What batch_graph gives a node of the build step. Its `run_generator` is batch_graph._run_generator, and its
    `stage_lock` is batch_graph._stage_lock: those two are private there, and this is how other code gets them."""
    given: list[clip_build.ClipTools] = []

    def node(_: bg.ClipBuildState, tools: clip_build.ClipTools) -> ClipUpdate:
        given.append(tools)
        return {}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(clip_build, "make_images", node)
        bg.clip_images({"batch": BATCH, "clip": {}})
    tools, = given
    return tools


def said(capsys: pytest.CaptureFixture[str]) -> list[str]:
    return capsys.readouterr().out.splitlines()
