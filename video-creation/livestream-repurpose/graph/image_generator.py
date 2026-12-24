"""image_generator.py: runs the image generator on one short's worklist, with its backstop (cut from batch_graph.py,
order D3-1).

WHAT run_generator STARTS IS REAL: it makes images in Mike's ChatGPT. Only batch_graph._run_generator may call it, with
the `chatgpt` stage lock held: the checks set their fakes on that name, and a call from anywhere else goes past them
(test_batch_graph_faked_names.py fails on one). Everything that differs with the caller comes in as an argument, the
generator's path, the clock and the waiting too.
"""
from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import IO

from intake_graph import now_iso

# The generator bounds itself (each image ~8 min of capture waits + one retry; an image cap is
# waited out up to 3 h; another run holding the Chrome profile up to 30 min). This is only the
# backstop for a wedged process: per image to make, plus the cap and profile allowances.
GEN_MIN_PER_IMAGE = 20
GEN_ALLOWANCE_MIN = 3 * 60 + 30


def _limit_seconds(n_missing: int) -> int:
    return (GEN_MIN_PER_IMAGE * max(1, n_missing) + GEN_ALLOWANCE_MIN) * 60


def _command(program: Path, worklist: Path, batch: str) -> list[str]:
    return [sys.executable, "-u", str(program), "--list", str(worklist), "--prefix", "broll", "--batch", batch]


def _start(cmd: list[str], folder: Path, out: IO[str]) -> subprocess.Popen[bytes]:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.Popen(cmd, cwd=str(folder), stdin=subprocess.DEVNULL, stdout=out,
                            stderr=subprocess.STDOUT, env=env)


def _kill_tree(pid: int) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    else:
        try:
            os.kill(pid, 9)
        except OSError:
            pass


def _write_marker(marker: Path | None, pid: int) -> None:
    if marker is not None:
        try:
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.write_text(f"{pid} {now_iso()}", encoding="utf-8")
        except OSError:
            pass


def _remove_marker(marker: Path | None) -> None:
    if marker is not None:
        try:
            marker.unlink()
        except OSError:
            pass


def _watch(proc: subprocess.Popen[bytes], limit_s: int, *, elapsed: Callable[[], float], sleep: Callable[[float], None],
           beat: Callable[[str], None], say: Callable[[str], None]) -> None:
    """Looks every 10 seconds until the generator has ended, with a heartbeat every 5 minutes. Over its limit it is
    killed, and not looked at again."""
    beat_at = 0.0
    while proc.poll() is None:
        sleep(10)
        el = elapsed()
        if el - beat_at >= 300:
            beat(f"generating images ({int(el // 60)} min)")
            beat_at = el
        if el > limit_s:
            say(f"generator still running after {int(el // 60)} min (backstop {limit_s // 60} min): stopping it")
            _kill_tree(proc.pid)
            break


def run_generator(worklist: Path, n_missing: int, *, program: Path, folder: Path, batch: str, n: int, log: Path,
                  marker: Path | None, node: str, beat: Callable[[str], None], sleep: Callable[[float], None],
                  clock: Callable[[], float]) -> int:
    """Step 2 in CODE: run gen_batch.py on the clip's worklist, caller holding the chatgpt lock.
    No agent wraps it any more (2026-11-23): the image-gen agent ran it in a tool call that its
    CLI cuts off at 10 min, so every clip's run died after one or two images, Chrome closed and
    reopened, and the agent re-ran it (clip 2 of evaa-pieverse: 146 min). gen_batch skips files
    that exist, rejects a captured reference or a duplicate sibling itself, and waits out
    ChatGPT's image cap itself, so there is nothing here to decide.

    `program` is gen_batch.py, `folder` is where it runs, and `marker` holds its pid while it does. `node` and `n`, the
    short's number, are named in what is printed."""
    def say(m: str) -> None:
        print(f"[batch] {node}: clip {n} {m}", flush=True)
    def beat_for_clip(m: str) -> None:
        beat(f"clip {n}: {m}")
    cmd = _command(program, worklist, batch)
    limit_s = _limit_seconds(n_missing)
    say(f"generating {n_missing} image(s) (log {log.name})")
    t0 = clock()
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(f"\n===== gen_batch @ {now_iso()} =====\n")
        fh.flush()
        proc = _start(cmd, folder, fh)
        _write_marker(marker, proc.pid)
        try:
            _watch(proc, limit_s, elapsed=lambda: clock() - t0, sleep=sleep, beat=beat_for_clip, say=say)
        finally:
            rc = proc.wait()
            _remove_marker(marker)
    say(f"generator exit {rc} after {(clock() - t0) / 60:.1f} min")
    return rc
