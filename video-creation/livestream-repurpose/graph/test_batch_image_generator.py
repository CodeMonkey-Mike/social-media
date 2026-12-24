"""Pins how batch_graph.py runs the image generator on one short's worklist: _run_generator, with its marker, its
heartbeat and its backstop (Mike's order D3-1, roadmap D3): the same before and after that code is cut into a module.

THE PROCESS THIS CODE STARTS MAKES REAL IMAGES IN MIKE'S CHATGPT. Here every process is a stand-in, and the folder of the
image tools does not exist (fake_processes.py). Each test calls batch_graph._run_generator, as a node of the build step
does, and compares the command, the files and the whole text it prints, stand-ins included.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_image_generator.py
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from collections.abc import Generator
from pathlib import Path
from typing import NoReturn

import pytest

import batch_graph as bg
from fake_processes import BATCH, STAMP, FakeProcesses, Plan, fake_processes, said, tools_of_the_build_step

NODE = "lane2_build"
STATE: bg.ClipBuildState = {"batch": BATCH, "clip": {}}
HEADER = rf"\n===== gen_batch @ {STAMP} =====\n"
LIMIT_MINUTES = 230                                 # with one image to make: 20 for it, and 3.5 hours on top


@pytest.fixture(name="world")
def stand_ins(tmp_path: Path) -> Generator[FakeProcesses]:
    with fake_processes(tmp_path) as world:
        yield world


def generate(missing: int = 1, marker: Path | None = None) -> int:
    return tools_of_the_build_step().run_generator(STATE, NODE, {"n": 1, "slug": "clip-1"}, missing, marker)


def line(text: str) -> str:
    return f"[batch] {NODE}: clip 1 {text}"


def beat(minutes: int) -> str:
    return f"<beat {NODE}: clip 1: generating images ({minutes} min)>"


GENERATING = line("generating 1 image(s) (log gen-kaspa-1.log)")


# ── a run to its end ────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("rc", [0, 3])
def test_a_run_to_its_end(world: FakeProcesses, capsys: pytest.CaptureFixture[str], rc: int) -> None:
    world.plans = [Plan(rc=rc, polls=9)]
    assert generate(missing=4) == rc
    assert said(capsys) == [line("generating 4 image(s) (log gen-kaspa-1.log)"), "<start 4242>", *["<sleep 10>"] * 9,
                            "<wait 4242>", line(f"generator exit {rc} after 1.5 min")]


def test_a_run_that_has_ended_at_the_first_look_has_no_wait(world: FakeProcesses,
                                                            capsys: pytest.CaptureFixture[str]) -> None:
    world.plans = [Plan()]
    assert generate() == 0
    assert said(capsys) == [GENERATING, "<start 4242>", "<wait 4242>", line("generator exit 0 after 0.0 min")]


def test_the_process_is_gen_batch_on_the_shorts_worklist(world: FakeProcesses, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLAUDECODE", "x")           # stays: the generator is no agent
    monkeypatch.setenv("PYTHONIOENCODING", "cp1252")
    world.plans = [Plan()]
    generate()
    start, = world.starts
    assert start.cmd == [
        sys.executable, "-u", str(world.image_tools / "gen_batch.py"), "--list", str(world.folder / "broll-images.json"),
        "--prefix", "broll", "--batch", "kaspa"]
    assert start.options == {
        "cwd": str(world.root), "stdin": subprocess.DEVNULL, "stderr": subprocess.STDOUT,
        # CHATGPT_IMAGE_SETTINGS: set when the image tools' folder is looked up, so the generator must get it too
        "env": {**os.environ, "PYTHONIOENCODING": "utf-8", "CHATGPT_IMAGE_SETTINGS": "this repo's settings"}}


def test_its_log_is_added_to_and_has_its_first_line_before_the_start(world: FakeProcesses) -> None:
    log = world.data / "gen-kaspa-1.log"
    log.write_text("an older run\n", encoding="utf-8")
    world.plans = [Plan()]
    generate()
    start, = world.starts
    assert (start.log, start.log_mode) == (log, "a")
    assert re.fullmatch("an older run\n" + HEADER, start.log_text)
    assert log.read_text(encoding="utf-8") == start.log_text


def test_a_short_with_another_name_and_number(world: FakeProcesses, capsys: pytest.CaptureFixture[str]) -> None:
    world.plans = [Plan()]
    tools_of_the_build_step().run_generator(STATE, "a_node", {"n": 12, "slug": "why-kaspa"}, 2, None)
    assert said(capsys) == ["[batch] a_node: clip 12 generating 2 image(s) (log gen-kaspa-12.log)", "<start 4242>",
                            "<wait 4242>", "[batch] a_node: clip 12 generator exit 0 after 0.0 min"]
    start, = world.starts
    assert str(world.root / "shorts" / "kaspa" / "why-kaspa" / "broll-images.json") in start.cmd


# ── while it runs ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_heartbeat_every_five_minutes(world: FakeProcesses, capsys: pytest.CaptureFixture[str]) -> None:
    world.plans = [Plan(polls=61)]
    generate()
    assert said(capsys) == [GENERATING, "<start 4242>", *["<sleep 10>"] * 30, beat(5), *["<sleep 10>"] * 30, beat(10),
                            "<sleep 10>", "<wait 4242>", line("generator exit 0 after 10.2 min")]
    assert all(state is STATE for state in world.beats_for)


def test_the_five_minutes_are_counted_from_the_last_heartbeat(world: FakeProcesses,
                                                              capsys: pytest.CaptureFixture[str]) -> None:
    def slow_machine() -> None:                     # each sleep of 10 seconds takes 170
        world.now += 160
    world.on_sleep = slow_machine
    world.plans = [Plan(polls=5)]
    generate()
    assert [text for text in said(capsys) if text.startswith("<beat")] == [beat(5), beat(11)]    # at 340 and 680 s


@pytest.mark.parametrize(("missing", "minutes"), [(0, 230), (1, 230), (3, 270)])
def test_the_limit_is_twenty_minutes_an_image_and_three_and_a_half_hours(
        world: FakeProcesses, capsys: pytest.CaptureFixture[str], missing: int, minutes: int) -> None:
    world.answers = [(0, "")]
    world.plans = [Plan(polls=10_000, rc=1)]
    assert generate(missing) == 1
    lines = said(capsys)
    assert lines.count("<sleep 10>") == minutes * 6 + 1      # over the limit, not at it
    end = lines[lines.index(beat(minutes)) + 1:]
    assert end[:2] == ["<sleep 10>", line(f"generator still running after {minutes} min (backstop {minutes} min): "
                                          "stopping it")]
    assert end[3:] == ["<wait 4242>", line(f"generator exit 1 after {minutes}.2 min")]


# ── the backstop ends it ────────────────────────────────────────────────────────────────────────────────────────────
def over_its_limit(world: FakeProcesses, monkeypatch: pytest.MonkeyPatch, system: str) -> None:
    """The first look finds the generator over its limit, on the kind of system named. The name is only changed for the
    length of the call: pathlib reads it too."""
    def hours_go_by() -> None:
        world.now += LIMIT_MINUTES * 60
    world.on_sleep = hours_go_by
    world.plans = [Plan(polls=9, rc=1, pid=77)]
    with monkeypatch.context() as patch:
        patch.setattr(os, "name", system)
        rc = generate(marker=world.marker)
    assert rc == 1
    assert not world.marker.exists()


STOPPED = [GENERATING, "<start 77>", "<sleep 10>", beat(LIMIT_MINUTES),
           line(f"generator still running after {LIMIT_MINUTES} min (backstop {LIMIT_MINUTES} min): stopping it")]
ENDED = ["<wait 77>", line(f"generator exit 1 after {LIMIT_MINUTES}.2 min")]


def test_on_windows_its_whole_tree_is_killed(world: FakeProcesses, capsys: pytest.CaptureFixture[str],
                                             monkeypatch: pytest.MonkeyPatch) -> None:
    world.answers = [(128, "not found")]            # its answer is not looked at
    over_its_limit(world, monkeypatch, "nt")
    assert said(capsys) == [*STOPPED, "<run taskkill>", *ENDED]
    run, = world.runs
    assert run.cmd == ["taskkill", "/PID", "77", "/T", "/F"]
    assert run.options == {"capture_output": True}


@pytest.mark.parametrize("error", [None, ProcessLookupError()])
def test_elsewhere_the_process_is_killed(world: FakeProcesses, capsys: pytest.CaptureFixture[str],
                                         monkeypatch: pytest.MonkeyPatch, error: OSError | None) -> None:
    world.kill_error = error
    over_its_limit(world, monkeypatch, "posix")
    assert said(capsys) == [*STOPPED, "<kill 77 9>", *ENDED]
    assert world.runs == []


# ── its marker, and a run that breaks off ───────────────────────────────────────────────────────────────────────────
def test_the_marker_holds_the_pid_for_as_long_as_it_runs(world: FakeProcesses) -> None:
    held: list[str] = []
    world.on_sleep = lambda: held.append(world.marker.read_text(encoding="utf-8"))
    world.plans = [Plan(polls=2, pid=77)]
    assert not world.marker.parent.exists()
    generate(marker=world.marker)
    first, second = held
    assert re.fullmatch(f"77 {STAMP}", first)
    assert first == second
    assert list(world.marker.parent.iterdir()) == []


def test_a_marker_that_can_not_be_written_changes_nothing(world: FakeProcesses,
                                                          capsys: pytest.CaptureFixture[str]) -> None:
    (world.root / "a-file").write_text("not a folder", encoding="utf-8")
    world.plans = [Plan()]
    assert generate(marker=world.root / "a-file" / ".building.pid") == 0
    assert said(capsys) == [GENERATING, "<start 4242>", "<wait 4242>", line("generator exit 0 after 0.0 min")]


def test_a_marker_that_is_gone_already_changes_nothing(world: FakeProcesses) -> None:
    world.on_sleep = world.marker.unlink
    world.plans = [Plan(polls=1)]
    assert generate(marker=world.marker) == 0


def test_a_marker_with_no_possible_name_stops_the_step_and_not_the_generator(
        world: FakeProcesses, capsys: pytest.CaptureFixture[str]) -> None:
    """Only an OSError is let go here; an agent's marker lets every error go."""
    world.plans = [Plan()]
    with pytest.raises(ValueError, match="null"):
        generate(marker=world.root / "no\0name" / ".building.pid")
    assert said(capsys) == [GENERATING, "<start 4242>"]


@pytest.mark.parametrize("error", [RuntimeError("the clock broke"), KeyboardInterrupt()])
def test_a_run_that_is_broken_off_is_waited_for_and_its_marker_goes(
        world: FakeProcesses, capsys: pytest.CaptureFixture[str], error: BaseException) -> None:
    def broken() -> NoReturn:
        raise error
    world.on_sleep = broken
    world.plans = [Plan(polls=5)]
    with pytest.raises(type(error)):
        generate(marker=world.marker)
    assert said(capsys) == [GENERATING, "<start 4242>", "<sleep 10>", "<wait 4242>"]
    assert list(world.marker.parent.iterdir()) == []


# ── before it starts ────────────────────────────────────────────────────────────────────────────────────────────────
def test_with_no_data_folder_nothing_starts(world: FakeProcesses, capsys: pytest.CaptureFixture[str]) -> None:
    world.data.rmdir()
    with pytest.raises(FileNotFoundError):
        generate(marker=world.marker)
    assert said(capsys) == [GENERATING]
    assert not world.marker.parent.exists()


def test_with_no_image_tools_nothing_is_said_or_written(world: FakeProcesses, monkeypatch: pytest.MonkeyPatch,
                                                        capsys: pytest.CaptureFixture[str]) -> None:
    def missing() -> NoReturn:
        raise RuntimeError("the chatgpt-image tools are not there")
    monkeypatch.setattr(bg, "chatgpt_image_dir", missing)
    with pytest.raises(RuntimeError, match="not there"):
        generate(marker=world.marker)
    assert said(capsys) == []
    assert list(world.data.iterdir()) == []
