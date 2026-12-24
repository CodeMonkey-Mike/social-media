"""Pins how batch_graph.py takes and gives back a stage lock (_stage_lock), and how it looks whether a process is alive
(pid_alive) (Mike's order D3-1, roadmap D3): the same before and after that code is cut into modules.

THE TOOL BEHIND THE LOCK IS REAL: it would take the `chatgpt` lock the live builds wait for. Here every process is a
stand-in (fake_processes.py). Each test calls the function on batch_graph, and compares the command it runs, its answer
and all it prints.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_stage_lock_and_pid.py
"""
from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Generator
from pathlib import Path

import pytest

import batch_graph as bg
from fake_processes import FakeProcesses, fake_processes, said, tools_of_the_build_step

TOOL = Path(__file__).resolve().parents[2] / "shorts" / "_tooling" / "stage_lock.py"
TASK = "\r\npython.exe                    4242 Console                    1     45,120 K\r\n"
NO_TASK = "INFO: No tasks are running which match the specified criteria.\r\n"


@pytest.fixture(name="world")
def stand_ins(tmp_path: Path) -> Generator[FakeProcesses]:
    with fake_processes(tmp_path) as world:
        yield world


# ── _stage_lock ─────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("action", "extra"), [
    # this process is the holder, and the wait is 12 hours
    ("acquire", ["--holder-pid", str(os.getpid()), "--timeout-min", "720"]),
    ("release", [])])
def test_the_lock_is_asked_of_its_tool(world: FakeProcesses, capsys: pytest.CaptureFixture[str], action: str,
                                       extra: list[str]) -> None:
    assert TOOL.is_file()
    world.answers = [(0, "ACQUIRED chatgpt\n")]
    assert tools_of_the_build_step().stage_lock(action, "chatgpt", "kaspa/clip-1") == 0
    assert said(capsys) == [f"<run {sys.executable}>"]      # what the tool says is only shown when it fails
    run, = world.runs
    assert run.cmd == [sys.executable, "-u", str(TOOL), action, "chatgpt", "--owner", "kaspa/clip-1", *extra]
    assert run.options == {
        "cwd": str(world.root), "stdout": subprocess.PIPE, "stderr": subprocess.STDOUT, "text": True,
        "encoding": "utf-8", "errors": "replace"}


@pytest.mark.parametrize(("printed", "shown"), [
    ("  TIMEOUT after 720 min\n", "TIMEOUT after 720 min"),
    ("a" + "b" * 299 + "c\n\n", "b" * 299 + "c"),           # the last 300 characters
    ("", ""), (None, "")])
@pytest.mark.parametrize("action", ["acquire", "release"])
def test_a_lock_that_fails_says_why_and_gives_its_code(world: FakeProcesses, capsys: pytest.CaptureFixture[str],
                                                       action: str, printed: str | None, shown: str) -> None:
    world.answers = [(3, printed)]
    assert tools_of_the_build_step().stage_lock(action, "render", "clip-1") == 3
    assert said(capsys) == [f"<run {sys.executable}>", f"[batch] stage_lock {action} render (clip-1) exit 3: {shown}"]


# ── pid_alive ───────────────────────────────────────────────────────────────────────────────────────────────────────
def alive(monkeypatch: pytest.MonkeyPatch, system: str, pid: int | None) -> bool:
    """pid_alive's answer on the kind of system named: only for the length of the call, for pytest reads the name too."""
    with monkeypatch.context() as patch:
        patch.setattr(os, "name", system)
        return bg.pid_alive(pid)


@pytest.mark.parametrize("system", ["nt", "posix"])
@pytest.mark.parametrize("pid", [None, 0])
def test_no_pid_is_dead_without_asking(world: FakeProcesses, monkeypatch: pytest.MonkeyPatch,
                                       capsys: pytest.CaptureFixture[str], system: str, pid: int | None) -> None:
    assert alive(monkeypatch, system, pid) is False
    assert (said(capsys), world.runs) == ([], [])


@pytest.mark.parametrize(("rc", "printed", "answer"), [(0, TASK, True), (0, NO_TASK, False), (1, "", False),
                                                       (1, TASK, True)])       # the exit code is not looked at
def test_windows_is_asked_for_the_task(world: FakeProcesses, monkeypatch: pytest.MonkeyPatch,
                                       capsys: pytest.CaptureFixture[str], rc: int, printed: str, answer: bool) -> None:
    world.answers = [(rc, printed)]
    assert alive(monkeypatch, "nt", 4242) is answer
    assert said(capsys) == ["<run tasklist>"]
    run, = world.runs
    assert run.cmd == ["tasklist", "/FI", "PID eq 4242", "/NH"]
    assert run.options == {"capture_output": True, "text": True}


@pytest.mark.parametrize(("error", "answer"), [(None, True), (ProcessLookupError(), False),
                                               (PermissionError(), False)])    # someone else's process counts as dead
def test_elsewhere_the_process_is_sent_nothing_to_see_if_it_is_there(
        world: FakeProcesses, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
        error: OSError | None, answer: bool) -> None:
    world.kill_error = error
    assert alive(monkeypatch, "posix", 4242) is answer
    assert said(capsys) == ["<kill 4242 0>"]
    assert world.runs == []
