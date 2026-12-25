"""Pins how batch_graph.py keeps lane 3 running beside a batch: launch_lane3, which starts its process, and join_lane3,
which waits for it at the end (Mike's order D3-1, roadmap D3): the same before and after that code is cut into a module.

THE PROCESS THIS CODE STARTS IS A REAL LANE 3 RUN: a real agent, real images in Mike's ChatGPT, real writes to his
posting queues. Here subprocess.Popen is a stand-in on the subprocess module itself (fake_batch.py), so it holds
wherever the code is, and it refuses every start a test did not plan. Each test runs a node on a made-up batch, and
compares all it returns and the whole text it prints, stand-ins included. A step's time ("at") is the one value not
compared.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_lane3_process.py
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from collections.abc import Generator
from pathlib import Path
from typing import Any, NoReturn

import pytest

import batch_graph as bg
from fake_batch import FakeBatch, fake_batch, failure, one_step, untimed

LAUNCH, JOIN = "launch_lane3", "join_lane3"
RUN_PY = Path(__file__).resolve().parent / "run.py"
FIRST_LINE = r"\n===== lane3 launched by batch orchestrator @ \d{4}-\d\d-\d\dT\d\d:\d\d:\d\d =====\n"


@pytest.fixture(name="batch")
def made_up_batch(tmp_path: Path) -> Generator[FakeBatch]:
    with fake_batch(tmp_path) as batch:
        yield batch


def launch(batch: FakeBatch, **extras: object) -> dict[str, Any]:
    out = untimed(bg.launch_lane3(batch.state(**extras)))
    assert batch.pids == []                         # every process that was planned was started
    return out


def join(batch: FakeBatch, **extras: object) -> dict[str, Any]:
    state = batch.state(**extras)
    batch.given.clear()
    out = untimed(bg.join_lane3(state))
    assert all(given is state for given in batch.given)
    assert batch.pids == []
    return out


def said(capsys: pytest.CaptureFixture[str]) -> list[str]:
    return capsys.readouterr().out.splitlines()


def looks(pid: int | None, running: bool) -> str:
    return f"<pid {pid} running: {running}; markers []>"


def started(batch: FakeBatch, pid: int) -> list[str]:
    return [f"<process {pid} started>", f"[batch] lane3 running concurrently: pid {pid}, log {batch.lane3_log}"]


def waits(pid: int, minutes: int) -> list[str]:
    return [looks(pid, True), f"<beat join_lane3: waiting on lane 3 (pid {pid}, {minutes} min)>", "<sleep 30>"]


# ── launch_lane3 ────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_stub_launch_reads_nothing(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put(batch.registry, {"batches": ["not an entry"]})
    batch.put(batch.lane3_pid, "not a pid")
    assert launch(batch, stub="ok") == one_step(LAUNCH, "stub")
    assert said(capsys) == ["[batch] launch_lane3: stub"]


def test_a_lane_three_that_is_done_is_not_started(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_lane3("done")
    batch.put(batch.lane3_pid, "not a pid")         # not looked at
    assert launch(batch) == one_step(LAUNCH, "skipped", "lane 3 already done")
    assert said(capsys) == ["[batch] launch_lane3: skipped — lane 3 already done"]


def test_a_lane_three_that_is_running_is_left_alone(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_lane3("pending")
    batch.put(batch.lane3_pid, " 4242\n")
    batch.polls = {4242: 1}
    assert launch(batch) == {"lane3_pid": 4242,
                             **one_step(LAUNCH, "skipped", "lane 3 already running pid 4242")}
    assert said(capsys) == [looks(4242, True), "[batch] launch_lane3: skipped — lane 3 already running pid 4242"]
    assert batch.lane3_pid.read_text(encoding="utf-8") == " 4242\n"
    assert not batch.lane3_log.exists()


@pytest.mark.parametrize(("held", "looked_for"), [("4242", 4242), ("4242\n", 4242), ("", 0), (" \n", 0), (None, None)])
def test_with_no_living_process_lane_three_is_started(batch: FakeBatch, capsys: pytest.CaptureFixture[str],
                                                      held: str | None, looked_for: int | None) -> None:
    batch.put_lane3("partial")
    if held is not None:
        batch.put(batch.lane3_pid, held)
    batch.pids = [777]
    assert launch(batch) == {"lane3_pid": 777, **one_step(LAUNCH, "ran", "pid 777")}
    looked = [] if looked_for is None else [looks(looked_for, False)]
    assert said(capsys) == [*looked, *started(batch, 777), "[batch] launch_lane3: ran — pid 777"]
    assert batch.lane3_pid.read_text(encoding="utf-8") == "777"
    start, = batch.starts
    assert start.pid_file_text == held                              # written only after the start


def test_the_process_is_run_py_lane3_in_a_group_of_its_own(batch: FakeBatch, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "PYTHONUNBUFFERED", "SET_FOR_THIS_TEST"):
        monkeypatch.setenv(name, "x")
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}
    del env["CLAUDECODE"], env["CLAUDE_CODE_ENTRYPOINT"]
    batch.pids = [777]                              # no registry, no data folder yet
    launch(batch)
    start, = batch.starts
    assert start.cmd == [sys.executable, "-u", str(RUN_PY), "lane3", "--batch", "kaspa", "--resume"]
    assert start.options == {
        "stderr": subprocess.STDOUT, "cwd": str(batch.root), "env": env, "close_fds": True,
        # CREATE_NEW_PROCESS_GROUP and DETACHED_PROCESS: it lives on when the batch stops at a gate
        "creationflags": 0x200 | 0x8 if os.name == "nt" else 0}


def test_its_log_is_added_to_and_has_its_first_line_before_the_start(batch: FakeBatch) -> None:
    batch.put(batch.lane3_log, "an older run\n")
    batch.pids = [777]
    launch(batch)
    start, = batch.starts
    assert (start.log, start.log_mode) == (batch.lane3_log, "a")
    assert re.fullmatch("an older run\n" + FIRST_LINE, start.log_text)
    assert batch.lane3_log.read_text(encoding="utf-8") == start.log_text


def test_a_start_that_fails_leaves_the_old_pid_file(batch: FakeBatch, monkeypatch: pytest.MonkeyPatch) -> None:
    def refused(*_: object, **__: object) -> NoReturn:
        raise OSError("no more processes")
    monkeypatch.setattr(subprocess, "Popen", refused)
    batch.put(batch.lane3_pid, "4242")
    with pytest.raises(OSError, match="no more processes"):
        launch(batch)
    assert batch.lane3_pid.read_text(encoding="utf-8") == "4242"
    assert re.fullmatch(FIRST_LINE, batch.lane3_log.read_text(encoding="utf-8"))


def test_a_pid_file_with_something_else_in_it_stops_the_run(batch: FakeBatch) -> None:
    batch.put(batch.lane3_pid, "not a pid")
    for node in (bg.launch_lane3, bg.join_lane3):
        with pytest.raises(ValueError, match="'not a pid'"):
            node(batch.state())


# ── join_lane3 ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_stub_join_reads_nothing(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    batch.put(batch.registry, {"batches": ["not an entry"]})
    batch.put(batch.lane3_pid, "not a pid")
    assert join(batch, stub="ok") == one_step(JOIN, "stub")
    assert said(capsys) == ["[batch] join_lane3: stub"]


def test_a_lane_three_that_is_done_at_once_is_a_skipped_step(batch: FakeBatch,
                                                             capsys: pytest.CaptureFixture[str]) -> None:
    batch.put_lane3("done")
    batch.polls = {11: 9}
    assert join(batch, lane3_pid=11) == one_step(JOIN, "skipped", "lane 3 done (waited 0 min)")
    assert said(capsys) == ["[batch] join_lane3: skipped — lane 3 done (waited 0 min)"]     # no look at the process


def done_at_beat(batch: FakeBatch, last: int) -> None:
    """Lane 3 is done while the node sleeps after its heartbeat number `last`."""
    batch.put_lane3("pending")
    beats: list[int] = []

    def on_beat() -> None:
        beats.append(1)
        if len(beats) == last:
            batch.put_lane3("done")
    batch.on_beat = on_beat


def test_it_waits_with_a_heartbeat_before_each_sleep(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    done_at_beat(batch, 5)
    batch.polls = {11: 9}
    assert join(batch, lane3_pid=11) == one_step(JOIN, "ran", "lane 3 done (waited 2 min)")
    assert said(capsys) == [                        # the registry is read first: no sixth look at the process
        *waits(11, 0), *waits(11, 0), *waits(11, 1), *waits(11, 1), *waits(11, 2),
        "[batch] join_lane3: ran — lane 3 done (waited 2 min)"]


@pytest.mark.parametrize(("in_state", "held", "pid"), [
    ({"lane3_pid": 11}, "22", 11), ({}, "22\n", 22), ({"lane3_pid": None}, "22", 22), ({"lane3_pid": 0}, "22", 22)])
def test_the_process_is_the_states_else_the_files(batch: FakeBatch, capsys: pytest.CaptureFixture[str],
                                                  in_state: dict[str, object], held: str, pid: int) -> None:
    done_at_beat(batch, 1)
    batch.put(batch.lane3_pid, held)
    batch.polls = {11: 9, 22: 9}
    assert join(batch, **in_state) == one_step(JOIN, "ran", "lane 3 done (waited 0 min)")
    assert said(capsys) == [*waits(pid, 0), "[batch] join_lane3: ran — lane 3 done (waited 0 min)"]


AGAIN = "[batch] join_lane3: lane 3 not running and not done — relaunching once"


@pytest.mark.parametrize("flag", ["pending", "partial", None])
def test_a_process_that_died_is_started_again(batch: FakeBatch, capsys: pytest.CaptureFixture[str],
                                              flag: str | None) -> None:
    batch.put_lane3(flag)
    batch.polls = {11: 2, 12: 1}
    batch.pids = [12]
    batch.on_beat = lambda: batch.put_lane3("done" if batch.starts else flag)
    assert join(batch, lane3_pid=11) == one_step(JOIN, "ran", "lane 3 done (waited 1 min)")
    assert said(capsys) == [*waits(11, 0), *waits(11, 0), looks(11, False), AGAIN, *started(batch, 12), *waits(12, 1),
                            "[batch] join_lane3: ran — lane 3 done (waited 1 min)"]
    start, = batch.starts
    assert start.cmd == [sys.executable, "-u", str(RUN_PY), "lane3", "--batch", "kaspa", "--resume"]
    assert (start.log, batch.lane3_pid.read_text(encoding="utf-8")) == (batch.lane3_log, "12")


@pytest.mark.parametrize(("held", "looked_for"), [("", 0), (None, None)])
def test_without_a_pid_it_is_started_once_and_no_wait_is_no_run(batch: FakeBatch, capsys: pytest.CaptureFixture[str],
                                                                held: str | None, looked_for: int | None) -> None:
    if held is not None:
        batch.put(batch.lane3_pid, held)
    batch.pids = [12]
    batch.on_end = lambda _: batch.put_lane3("done")    # done between the two looks: it is started again all the same
    assert join(batch) == one_step(JOIN, "skipped", "lane 3 done (waited 0 min)")
    assert said(capsys) == [looks(looked_for, False), AGAIN, *started(batch, 12),
                            "[batch] join_lane3: skipped — lane 3 done (waited 0 min)"]


def test_a_process_that_died_twice_fails_the_step(batch: FakeBatch, capsys: pytest.CaptureFixture[str]) -> None:
    error = (f"lane 3 process ended without pipelines.repurpose=done (twice). Read {batch.lane3_log} and re-run "
             "`run.py lane3 --batch kaspa --resume`.")
    for first, second in ((11, 12), (12, 13)):          # once per call: a later call starts it once more
        batch.pids = [second]
        batch.polls = {first: 1, second: 1}
        assert join(batch, lane3_pid=first) == failure(JOIN, error)
        assert said(capsys) == [*waits(first, 0), looks(first, False), AGAIN, *started(batch, second),
                                *waits(second, 0), looks(second, False), f"[batch] join_lane3: failed — {error}"]


# ── one stand-in for both ───────────────────────────────────────────────────────────────────────────────────────────
def test_a_stand_in_for_the_start_on_batch_graph_reaches_both_nodes(batch: FakeBatch, monkeypatch: pytest.MonkeyPatch,
                                                                    capsys: pytest.CaptureFixture[str]) -> None:
    def start(_: object) -> int:
        batch.put_lane3("done")
        print("<start>")
        return 99
    swaps: dict[str, object] = {"_launch_lane3_process": start}
    for name, value in swaps.items():
        monkeypatch.setattr(bg, name, value)
    assert launch(batch) == {"lane3_pid": 99, **one_step(LAUNCH, "ran", "pid 99")}
    batch.put_lane3("pending")
    assert join(batch) == one_step(JOIN, "skipped", "lane 3 done (waited 0 min)")
    assert said(capsys) == ["<start>", "[batch] launch_lane3: ran — pid 99", looks(None, False), AGAIN, "<start>",
                            "[batch] join_lane3: skipped — lane 3 done (waited 0 min)"]
    assert batch.starts == []
