"""Tests for chunked_render.py's command line: how --frames is read (D1-8-T17, 2026-12-21).

A --frames value that isn't two whole numbers joined by one dash stops with argparse's own usage error (exit 2) before
the run-queue turn is taken and before anything is bundled or rendered (it used to reach _render's unpacking AFTER the
turn and the bundle). A good value reaches render() as the same tuple as before. main() runs with the turn, render(),
notify() and log() replaced by stand-ins that record each call: no queue, no Remotion, no ffmpeg, no toast.
Run: python -m pytest -q -p no:cacheprovider video-creation/skills/chunked-render/test_chunked_render_cli.py"""
import atexit
import io
import os
import shutil
import sys
import tempfile
from collections.abc import Generator
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

os.environ["RUN_QUEUE_STATE_DIR"] = tempfile.mkdtemp(prefix="chunked-render-cli-test-")   # never the real queue
os.environ["RUN_QUEUE_NO_TOAST"] = "1"                                                     # never pop a toast
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chunked_render as CR

atexit.register(shutil.rmtree, os.environ["RUN_QUEUE_STATE_DIR"], ignore_errors=True)   # leave nothing in %TEMP%

Calls = list[tuple[str, object]]

# (the --frames arguments, the frames render() must get): the same tuple as before the fix, for every one
GOOD: list[tuple[list[str], tuple[int, int] | None]] = [
    ([], None),                       # no --frames: the whole composition
    (["--frames", ""], None),         # an empty value means the same, as before
    (["--frames", "0-1799"], (0, 1799)),
    (["--frames", "0-0"], (0, 0)),
    (["--frames", "5-3"], (5, 3)),    # passed on: _render's own check knows the length and reports it
    (["--frames", " 3-7 "], (3, 7)),  # int() strips the spaces, as before
    (["--frames", "3 - 7"], (3, 7)),
    (["--frames", "+3-7"], (3, 7)),
]

BAD: list[list[str]] = [
    ["--frames", "100"],              # no dash: used to die in _render after the turn and the bundle
    ["--frames", "1-2-3"],
    ["--frames", "a-b"],
    ["--frames=-5-10"],
    ["--frames", "3-"],
    ["--frames", "-"],
    ["--frames", "   "],
]


@contextmanager
def stand_ins(frames_args: list[str], err: io.StringIO) -> Generator[Calls]:
    """sys.argv set for main(), the run-queue turn, render(), notify() and log() replaced by stand-ins that record each
    call, stdout and stderr caught; all of it put back on the way out. Yields the list of calls."""
    calls: Calls = []

    @contextmanager
    def turn(label: str, kind: str = "run", project: str = "", skip: bool = False) -> Generator[None]:
        calls.append(("turn", label))
        yield

    def render(**kw: object) -> dict[str, str | int | float]:
        calls.append(("render", kw["frames"]))
        return {}

    def notify(title: str, body: str) -> bool:
        calls.append(("notify", body))
        return True

    def log(msg: str) -> None:
        calls.append(("log", msg))

    argv = ["chunked_render.py", "--comp", "FakeComp", "--out", "out.mp4", "--public-dir", "public", *frames_args]
    with patch.object(sys, "argv", argv), patch.object(CR.run_queue, "turn", turn), patch.object(CR, "render", render), \
            patch.object(CR, "notify", notify), patch.object(CR, "log", log), \
            redirect_stdout(io.StringIO()), redirect_stderr(err):
        yield calls


def test_a_good_value_reaches_render_as_the_same_tuple() -> None:
    for frames_args, want in GOOD:
        with stand_ins(frames_args, io.StringIO()) as calls:
            CR.main()
        assert calls == [("turn", "FakeComp render"), ("render", want)], (frames_args, calls)


def test_a_bad_value_stops_with_a_usage_error_before_the_turn() -> None:
    for frames_args in BAD:
        err = io.StringIO()
        code: object = "no exit"
        with stand_ins(frames_args, err) as calls:
            try:
                CR.main()
            except SystemExit as stop:
                code = stop.code
        assert code == 2, f"{frames_args}: exit {code!r}, want 2 (argparse's usage error); calls {calls}"
        assert calls == [], f"{frames_args}: the run went on past the bad --frames: {calls}"
        value = frames_args[-1].removeprefix("--frames=")
        said = err.getvalue()
        assert "usage:" in said and "argument --frames" in said and "A-B" in said and repr(value) in said, said
