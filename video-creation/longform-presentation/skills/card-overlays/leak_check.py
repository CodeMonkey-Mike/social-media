"""leak_check.py: does the recording show through inside a cover run? A part of cover_runs.py's QA.

Inside a run the FINAL must BE the run clip. Frames of both are compared at the middle of every card window and round every
card change; the run's own fade-in / fade-out edges are the sanctioned move to and from the recording and are left out."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np

from card_overlays import IN_FRAMES, OUT_S
from card_overlays_types import Rect, Run
from video_frames import frame_at

LEAK_PSNR = 30.0                  # dB: a frame of the FINAL inside a run must match the run clip at least this well


class Sample(NamedTuple):
    """One frame of a run (counted from the run's first), and how well the FINAL matches the run's clip there, in dB."""
    run_id: str
    frame: int
    t: float
    psnr: float


def frames_to_compare(run: Run, fps: int) -> list[int]:
    idxs: set[int] = set()
    for s in run["segments"]:
        idxs.add(s["f0"] + s["frames"] // 2)
        if s["f0"]:                                      # a card change: the frames where a leak would show
            idxs.update(s["f0"] + d for d in (-1, 0, 1, 3, 6, IN_FRAMES))
    edge_in, edge_out = IN_FRAMES + 2, round(OUT_S * fps) + 2
    return [i for i in sorted(idxs) if edge_in <= i < run["frames"] - edge_out]


def psnr(got: Any, ref: Any) -> float:
    mse = float(np.mean((got.astype(np.float32) - ref.astype(np.float32)) ** 2))
    return 99.0 if mse < 1e-9 else float(10 * np.log10(255.0 ** 2 / mse))


def _best_match(got: Any, clip: Path, i: int, fps: int, size: tuple[int, int]) -> float:
    """The clip's frame i, then its neighbours: the spine keeps its own frame timestamps, so one frame off is allowed."""
    best = -1.0
    for j in (i, i - 1, i + 1):
        ref = frame_at(clip, (j + 0.5) / fps, *size)
        if ref is None:
            continue
        best = max(best, psnr(got, ref))
        if best >= LEAK_PSNR:
            break
    return best


def compare(plan: list[Run], final: Path, runs_dir: Path, region: Rect, size: tuple[int, int], fps: int) -> list[Sample]:
    """Every sample, in the order of the runs and their frames, taken four at a time at this small size. A frame of the FINAL
    that can't be read is no sample."""
    def one(job: tuple[Run, int]) -> Sample | None:
        run, i = job
        got = frame_at(final, (run["f_in"] + i + 0.5) / fps, *size, crop=region)
        if got is None:
            return None
        return Sample(run["id"], i, (run["f_in"] + i) / fps, _best_match(got, runs_dir / f"{run['id']}.mp4", i, fps, size))

    jobs = [(run, i) for run in plan for i in frames_to_compare(run, fps)]
    with ThreadPoolExecutor(max_workers=4) as ex:
        return [r for r in ex.map(one, jobs) if r]


def verdict(samples: list[Sample]) -> tuple[bool, list[str]]:
    """Whether nothing leaks, and the lines that say it: the first 20 leaks and the machine line."""
    bad = [s for s in samples if s.psnr < LEAK_PSNR]
    worst = min((s.psnr for s in samples), default=99.0)
    leaks = [f"  LEAK  {s.run_id} frame {s.frame} ({s.t:.2f} s): {s.psnr:.1f} dB" for s in bad[:20]]
    return not bad, [*leaks, f"LEAK-CHECK {'FAIL' if bad else 'PASS'} samples={len(samples)} min_psnr={worst:.1f}"]
