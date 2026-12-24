"""Pins how batch_graph.py runs a headless agent: spawn_agent, with everything around the process it starts (Mike's order
D3-1, roadmap D3): the same before and after that code is cut into a module.

THE PROCESS THIS CODE STARTS IS A REAL AGENT. Here every process is a stand-in, and the program it would start does not
exist (fake_processes.py). Each test calls batch_graph.spawn_agent, and compares the command, the files and the whole
text it prints, stand-ins included. The retry rules are the toolkit's real ones, with their wait replaced.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_agent_run.py
"""
from __future__ import annotations

import os
import re
import subprocess
from collections.abc import Generator
from pathlib import Path
from typing import NoReturn

import pytest

import batch_graph as bg
from fake_processes import BATCH, STAMP, FakeProcesses, Plan, fake_processes, said

NODE, AGENT, LOG = "lane2_select", "clip-strategist", "agent-clip-strategist-kaspa.log"
PROMPT = "Select the clips.\n\n  - at most 8\n"
STATE = {"batch": BATCH}
SPAWNING = f"[batch] {NODE}: spawning headless agent {AGENT} (log {LOG})"
ON_OPUS = f"[batch] {NODE}: spawning headless agent {AGENT} (--model opus) (log {LOG})"
OVERLOADED = "API Error: 529 Overloaded. This is a server-side issue\n"
FABLE_IS_OUT = "You've reached your Fable limit. Switch to another model\n"


@pytest.fixture(name="world")
def stand_ins(tmp_path: Path) -> Generator[FakeProcesses]:
    with fake_processes(tmp_path) as world:
        yield world


def spawn(marker: Path | None = None, prompt: str = PROMPT) -> tuple[int, str]:
    return bg.spawn_agent(STATE, NODE, AGENT, prompt, LOG, marker)


def command(*model: str, prompt: str = PROMPT, base: tuple[str, ...] = ("claude-stand-in.exe",)) -> list[str]:
    """The flags are cut out of one text: check-fable-fallback.py takes a file that has two of them as texts of their
    own for one that starts agents."""
    flags = "-p --agent clip-strategist --dangerously-skip-permissions --output-format text".split()
    return [*base, *flags, *model, prompt]


def beat(line: str) -> str:
    return f"<beat {NODE}: {AGENT}: {line}>"


def ended(rc: int, minutes: str = "0.0") -> str:
    return f"[batch] {NODE}: agent {AGENT} exit {rc} after {minutes} min"


def one_run(rc: int, *lines: str, first: str = SPAWNING, pid: int = 4242) -> list[str]:
    """What one run of the agent prints and sets off."""
    return ["<claude_cmd>", first, f"<start {pid}>", *(beat(line) for line in lines), f"<wait {pid}>", ended(rc)]


# ── one run ─────────────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("stub", "rc"), [("ok", 0), ("fail", 1)])
def test_a_stub_starts_nothing(world: FakeProcesses, capsys: pytest.CaptureFixture[str], stub: str, rc: int) -> None:
    out = bg.spawn_agent({**STATE, "stub": stub}, NODE, AGENT, PROMPT, LOG, world.marker)
    assert out == (rc, "STUB agent clip-strategist")
    assert said(capsys) == []                       # not even a look for the claude program
    assert list(world.data.iterdir()) == []
    assert not world.marker.parent.exists()


@pytest.mark.parametrize("rc", [0, 3])
def test_a_run_to_its_end(world: FakeProcesses, capsys: pytest.CaptureFixture[str], rc: int) -> None:
    world.plans = [Plan(("I read the transcript\n", "\n", "  done, 8 clips  "), rc=rc, line_seconds=61)]
    assert spawn() == (rc, "I read the transcript\n\n  done, 8 clips  ")
    assert said(capsys) == ["<claude_cmd>", SPAWNING, "<start 4242>", beat("I read the transcript"), beat(""),
                            beat("done, 8 clips"), "<wait 4242>", ended(rc, "3.0")]
    assert all(state is STATE for state in world.beats_for)


def test_the_process_is_the_agent_in_the_repos_folder(world: FakeProcesses, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "PYTHONUNBUFFERED", "SET_FOR_THIS_TEST"):
        monkeypatch.setenv(name, "x")
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}
    del env["CLAUDECODE"], env["CLAUDE_CODE_ENTRYPOINT"]
    world.plans = [Plan()]
    spawn()
    start, = world.starts
    assert start.cmd == command()
    assert start.options == {
        "stdin": subprocess.DEVNULL, "stdout": subprocess.PIPE, "stderr": subprocess.STDOUT, "text": True,
        "encoding": "utf-8", "errors": "replace", "env": env, "cwd": str(world.root)}


@pytest.mark.parametrize(("base", "prompt"), [
    (("claude-stand-in.exe",), PROMPT),
    (("cmd.exe", "/c", "claude.cmd"), "Select the clips. - at most 8"),
    (("CMD.EXE", "/c", "claude.cmd"), "Select the clips. - at most 8")])
def test_the_prompt_is_one_line_only_for_the_shim(world: FakeProcesses, base: tuple[str, ...], prompt: str) -> None:
    world.claude = list(base)
    world.plans = [Plan()]
    spawn()
    start, = world.starts
    assert start.cmd == command(prompt=prompt, base=base)


def test_a_program_that_does_not_start_leaves_no_file(world: FakeProcesses, monkeypatch: pytest.MonkeyPatch,
                                                      capsys: pytest.CaptureFixture[str]) -> None:
    def refused(*_: object, **__: object) -> NoReturn:
        raise FileNotFoundError("no claude")
    monkeypatch.setattr(subprocess, "Popen", refused)
    with pytest.raises(FileNotFoundError, match="no claude"):
        spawn(world.marker)
    assert said(capsys) == ["<claude_cmd>", SPAWNING]
    assert list(world.data.iterdir()) == []
    assert not world.marker.parent.exists()


# ── its log and its heartbeat ───────────────────────────────────────────────────────────────────────────────────────
def test_the_log_is_added_to(world: FakeProcesses) -> None:
    log = world.data / LOG
    log.write_text("an older run\n", encoding="utf-8")
    world.plans = [Plan(("Überblick, 8 clips\n", "no newline at the end"))]
    spawn()
    assert re.fullmatch(rf"an older run\n\n===== clip-strategist @ {STAMP} =====\n"
                        r"Überblick, 8 clips\nno newline at the end", log.read_text(encoding="utf-8"))


def test_the_log_has_each_line_before_its_heartbeat(world: FakeProcesses) -> None:
    held: list[str] = []
    world.on_beat = lambda: held.append((world.data / LOG).read_text(encoding="utf-8"))
    world.plans = [Plan(("one\n", "two\n"))]
    spawn()
    assert [re.sub(STAMP, "T", text) for text in held] == [
        "\n===== clip-strategist @ T =====\none\n", "\n===== clip-strategist @ T =====\none\ntwo\n"]


def test_the_data_folder_is_made(world: FakeProcesses) -> None:
    world.data.rmdir()
    world.plans = [Plan()]
    assert spawn() == (0, "")
    assert re.fullmatch(rf"\n===== clip-strategist @ {STAMP} =====\n", (world.data / LOG).read_text(encoding="utf-8"))


def test_a_heartbeat_has_the_first_120_characters_of_its_line(world: FakeProcesses,
                                                              capsys: pytest.CaptureFixture[str]) -> None:
    line = f"  {'x' * 119}yz and more\n"
    world.plans = [Plan((line,))]
    assert spawn() == (0, line)
    assert said(capsys) == one_run(0, f"{'x' * 119}y")
    assert (world.data / LOG).read_text(encoding="utf-8").endswith(f"=====\n{line}")


# ── its marker ──────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_marker_holds_the_pid_for_as_long_as_the_agent_runs(world: FakeProcesses) -> None:
    held: list[str] = []
    world.on_beat = lambda: held.append(world.marker.read_text(encoding="utf-8"))
    world.plans = [Plan(("one\n", "two\n"), pid=77)]
    assert not world.marker.parent.exists()
    spawn(world.marker)
    first, second = held
    assert re.fullmatch(f"77 {STAMP}", first)
    assert first == second
    assert list(world.marker.parent.iterdir()) == []


@pytest.mark.parametrize("name", ["a-file/.building.pid", "no\0name/.building.pid"])
def test_a_marker_that_can_not_be_written_changes_nothing(world: FakeProcesses, capsys: pytest.CaptureFixture[str],
                                                          name: str) -> None:
    (world.root / "a-file").write_text("not a folder", encoding="utf-8")
    world.plans = [Plan(("one\n",))]
    assert spawn(world.root / name) == (0, "one\n")
    assert said(capsys) == one_run(0, "one")


def test_a_marker_that_is_gone_already_changes_nothing(world: FakeProcesses, capsys: pytest.CaptureFixture[str]) -> None:
    world.on_beat = world.marker.unlink
    world.plans = [Plan(("one\n",))]
    assert spawn(world.marker) == (0, "one\n")
    assert said(capsys) == one_run(0, "one")


def test_an_older_marker_is_written_over(world: FakeProcesses) -> None:
    held: list[str] = []
    world.on_beat = lambda: held.append(world.marker.read_text(encoding="utf-8"))
    world.marker.parent.mkdir(parents=True)
    world.marker.write_text("11 an older run, and a long one at that", encoding="utf-8")
    world.plans = [Plan(("one\n",), pid=77)]
    spawn(world.marker)
    assert re.fullmatch(f"77 {STAMP}", held[0])


def test_a_run_that_is_broken_off_leaves_its_marker(world: FakeProcesses, capsys: pytest.CaptureFixture[str]) -> None:
    world.plans = [Plan(("one\n",), pid=77, breaks_off=KeyboardInterrupt())]
    with pytest.raises(KeyboardInterrupt):
        spawn(world.marker)
    assert said(capsys) == one_run(0, "one", pid=77)[:-2]      # not waited for, no last line
    assert re.fullmatch(f"77 {STAMP}", world.marker.read_text(encoding="utf-8"))
    assert (world.data / LOG).read_text(encoding="utf-8").endswith("=====\none\n")


# ── run again, by the toolkit's rules ───────────────────────────────────────────────────────────────────────────────
def test_an_overload_is_waited_out_and_the_agent_runs_again(world: FakeProcesses,
                                                            capsys: pytest.CaptureFixture[str]) -> None:
    held: list[str] = []
    world.on_beat = lambda: held.append(world.marker.read_text(encoding="utf-8").split()[0])
    world.plans = [Plan((OVERLOADED,), rc=1, pid=77), Plan(("done\n",), pid=78)]
    assert spawn(world.marker) == (0, "done\n")
    assert said(capsys) == [
        *one_run(1, OVERLOADED.strip(), pid=77),
        f"[batch] {NODE}: API overloaded (529), respawning {AGENT} once in 60s", "<the toolkit waits 60>",
        *one_run(0, "done", pid=78)]
    assert [start.cmd for start in world.starts] == [command(), command()]
    assert held == ["77", "78"]
    assert not world.marker.exists()
    header = rf"\n===== clip-strategist @ {STAMP} =====\n"
    assert re.fullmatch(f"{header}{re.escape(OVERLOADED)}{header}done\n",
                        (world.data / LOG).read_text(encoding="utf-8"))


def test_with_the_fable_allowance_out_it_runs_on_opus(world: FakeProcesses, capsys: pytest.CaptureFixture[str]) -> None:
    world.plans = [Plan((FABLE_IS_OUT,), rc=1), Plan(("done\n",), rc=5)]
    assert spawn() == (5, "done\n")
    assert said(capsys) == [
        *one_run(1, FABLE_IS_OUT.strip()),
        f"[batch] {NODE}: Fable allowance exhausted, respawning {AGENT} with --model opus",
        *one_run(5, "done", first=ON_OPUS)]
    assert [start.cmd for start in world.starts] == [command(), command("--model", "opus")]


def test_after_an_overload_the_fable_rule_still_holds(world: FakeProcesses, capsys: pytest.CaptureFixture[str]) -> None:
    world.claude = ["cmd.exe", "/c", "claude.cmd"]
    world.plans = [Plan((OVERLOADED,), rc=1), Plan((FABLE_IS_OUT,), rc=1), Plan((OVERLOADED,), rc=1)]
    assert spawn() == (1, OVERLOADED)               # each rule once
    assert said(capsys).count("<claude_cmd>") == 3
    flat = {"prompt": "Select the clips. - at most 8"}
    shim = ("cmd.exe", "/c", "claude.cmd")
    assert [start.cmd for start in world.starts] == [
        command(base=shim, **flat), command(base=shim, **flat), command("--model", "opus", base=shim, **flat)]


def test_an_agent_that_fails_for_another_reason_runs_once(world: FakeProcesses) -> None:
    world.plans = [Plan(("I could not find the transcript\n",), rc=1)]
    assert spawn() == (1, "I could not find the transcript\n")


def test_an_agent_that_ends_well_runs_once_whatever_it_says(world: FakeProcesses) -> None:
    world.plans = [Plan((OVERLOADED, FABLE_IS_OUT))]
    assert spawn() == (0, OVERLOADED + FABLE_IS_OUT)
