#!/usr/bin/env python
"""
motion_read.py: read the CAMERA of a video, frame by frame, and say how it moves (board-camera.md, steps 1 and 5).

    python video-creation/longform-edited/skills/board-camera/motion_read.py <video> [--start S] [--end S]
        [--csv out.csv] [--gate board]

For every frame of the window it measures how much the picture changed since the frame before, and the one camera
move that explains most of that change (a zoom, a pan, how many tracked points agree). It then groups the frames
into MOVES and prints them: when each starts, how long it lasts, how far it zooms and travels, and what kind it is.

Use it on a REFERENCE video before a board is planned (the motion is measured, never described from a few frames:
the kitchen video's first plan read 81 moves, 51 of them zooms, as "a card slides out as the next slides in"), and on
OUR render before Mike sees it.

`--gate board` compares the window with the reference (Jesse Eckel, youtu.be/cNTmqT14EoU, 2:48 to 6:22, measured
2026-12-20) and exits 1 when it is not a travelling camera: see BOARD below.

Machine lines: MOTION-READ moves=N zooms=N pans=N cuts=N every=S zoom_share=P longest_rest=S
               BOARD-MOTION PASS|FAIL <reasons>          (with --gate board)
Exit: 0 read (and the gate passed) · 1 the gate failed · 2 usage.
"""
from __future__ import annotations

import argparse
import csv
import io
import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np

Gray = Any                          # one small grey frame (a numpy uint8 array; the type checker has no numpy to read)
W, H = 640, 360                     # every frame is read at this size: the numbers below are in these pixels
MERGE_GAP = 3                       # frames: two bursts this close are one move
MIN_MOVE_S = 0.2                    # a shorter burst is an object popping, not a camera move
ZOOM_LOG = 0.12                     # a move whose zoom is past exp(+-0.12), about 13%, is a zoom
PAN_PX = 25.0                       # a move that travels this far, with no zoom, is a pan
AGREE = 0.45                        # under this share of agreeing points the camera cannot be read (objects are moving)

# What the reference does, with room to spare. Read by this tool on 2026-12-20:
#   the reference (214 s) ................ a camera move every 3.0 s, 72% of them zooms, longest rest 13.8 s, no cut
#   the kitchen minute rebuilt as a board . every 1.8 s, 83% zooms, longest rest 3.4 s, no cut
#   the same minute built as slides ....... every 10.5 s, 17% zooms, longest rest 27.4 s (each slide: a pan of -640,
#                                           exactly one frame width)
BOARD = {"every_s": 4.0, "zoom_share": 0.5, "longest_rest_s": 15.0, "cuts": 0}


@dataclass(frozen=True)
class Sample:
    """One frame against the frame before it."""
    t: float
    diff: float                     # mean absolute change of the picture, 0 to 255
    zoom: float                     # 1.0 = no zoom
    dx: float                       # how far the frame centre moved, pixels
    dy: float
    agree: float                    # share of tracked points the move explains


@dataclass(frozen=True)
class Move:
    start: float
    secs: float
    peak: float
    zoom: float
    dx: float
    dy: float
    agree: float
    kind: str


def read_frames(video: Path, start: float, end: float | None) -> Iterator[tuple[float, Gray]]:
    """The frames of the window, small and grey, with their time."""
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise SystemExit(f"motion_read: cannot open {video}")
    fps = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
    first = int(round(start * fps))
    last = int(round(end * fps)) if end is not None else int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) - 1
    cap.set(cv2.CAP_PROP_POS_FRAMES, first)
    for idx in range(first, last + 1):
        ok, frame = cap.read()
        if not ok:
            break
        small = cv2.resize(frame, (W, H), interpolation=cv2.INTER_AREA)
        yield idx / fps, cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.uint8)
    cap.release()


def frame_motion(t: float, prev: Gray, cur: Gray) -> Sample:
    """How the picture changed between two frames, and the one zoom-and-pan that best explains it."""
    diff = float(np.mean(cv2.absdiff(cur, prev)))
    still = Sample(t, diff, 1.0, 0.0, 0.0, 0.0)
    corners = cv2.goodFeaturesToTrack(prev, maxCorners=400, qualityLevel=0.01, minDistance=8)
    if corners is None or len(corners) < 12:
        return still
    moved, status, _err = cv2.calcOpticalFlowPyrLK(prev, cur, corners, None, winSize=(31, 31), maxLevel=4)
    kept = status.ravel() == 1
    a, b = corners[kept], moved[kept]
    if len(a) < 12:
        return still
    matrix, inliers = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    if matrix is None:
        return still
    cx, cy = W / 2, H / 2
    return Sample(
        t, diff,
        zoom=float(np.hypot(matrix[0, 0], matrix[1, 0])),
        dx=float(matrix[0, 0] * cx + matrix[0, 1] * cy + matrix[0, 2] - cx),
        dy=float(matrix[1, 0] * cx + matrix[1, 1] * cy + matrix[1, 2] - cy),
        agree=float(inliers.sum()) / len(a),
    )


def read_samples(frames: Iterator[tuple[float, Gray]]) -> list[Sample]:
    out: list[Sample] = []
    prev: Gray | None = None
    for t, cur in frames:
        out.append(Sample(t, 0.0, 1.0, 0.0, 0.0, 0.0) if prev is None else frame_motion(t, prev, cur))
        prev = cur
    return out


# The kind of a move: the first rule that holds names it. A new kind is a new row here, never a longer if-chain.
def _zoomed(m: Move) -> bool:
    return abs(float(np.log(max(m.zoom, 1e-6)))) > ZOOM_LOG


def _travel(m: Move) -> float:
    return abs(m.dx) + abs(m.dy)


KINDS: list[tuple[str, Callable[[Move], bool]]] = [
    ("cut", lambda m: m.secs <= 0.1 and m.peak > 25),
    ("pop", lambda m: m.secs < MIN_MOVE_S),
    ("objects", lambda m: m.agree < AGREE),
    ("zoom + pan", lambda m: _zoomed(m) and _travel(m) >= 60),
    ("zoom", _zoomed),
    ("pan", lambda m: _travel(m) > PAN_PX),
    ("in place", lambda m: True),
]


def kind_of(m: Move) -> str:
    return next(name for name, holds in KINDS if holds(m))


def hot_runs(samples: list[Sample]) -> tuple[list[tuple[int, int]], float]:
    """The runs of frames where the picture changes fast, and the floor that separates them from rest."""
    diffs = np.array([s.diff for s in samples])
    floor = max(1.2, 3.0 * float(np.median(diffs)))
    hot = diffs > floor
    runs: list[tuple[int, int]] = []
    i, n = 0, len(samples)
    while i < n:
        if not hot[i]:
            i += 1
            continue
        j, k, gap = i, i, 0
        while k < n and gap <= MERGE_GAP:
            if hot[k]:
                j, gap = k, 0
            else:
                gap += 1
            k += 1
        runs.append((i, j))
        i = j + 1
    return runs, floor


def find_moves(samples: list[Sample]) -> list[Move]:
    if len(samples) < 3:
        return []
    step = samples[1].t - samples[0].t
    moves: list[Move] = []
    for a, b in hot_runs(samples)[0]:
        seg = samples[a:b + 1]
        m = Move(
            start=seg[0].t, secs=len(seg) * step, peak=max(s.diff for s in seg),
            zoom=float(np.prod([s.zoom for s in seg])), dx=sum(s.dx for s in seg), dy=sum(s.dy for s in seg),
            agree=float(np.mean([s.agree for s in seg])), kind="",
        )
        moves.append(Move(m.start, m.secs, m.peak, m.zoom, m.dx, m.dy, m.agree, kind_of(m)))
    return moves


@dataclass(frozen=True)
class Summary:
    seconds: float
    moves: int                      # real camera moves: everything but cuts and pops
    zooms: int
    pans: int
    cuts: int
    every_s: float                  # seconds of video per move
    zoom_share: float
    longest_rest_s: float


def count_kind(moves: list[Move], prefix: str) -> int:
    return sum(1 for m in moves if m.kind.startswith(prefix))


def longest_rest(first: float, last: float, real: list[Move]) -> float:
    """The longest stretch of the window with no camera move in it."""
    edges = [first] + [x for m in real for x in (m.start, m.start + m.secs)] + [last]
    return max(edges[i + 1] - edges[i] for i in range(0, len(edges) - 1, 2))


def summarize(samples: list[Sample], moves: list[Move]) -> Summary:
    """The window in six numbers. `samples` holds at least two frames (main refuses fewer)."""
    first, last = samples[0].t, samples[-1].t
    real = [m for m in moves if m.kind not in ("cut", "pop")]
    zooms = count_kind(real, "zoom")
    per_move = max(len(real), 1)
    return Summary(
        seconds=last - first, moves=len(real), zooms=zooms, pans=count_kind(real, "pan"), cuts=count_kind(moves, "cut"),
        every_s=(last - first) / len(real) if real else float("inf"),
        zoom_share=zooms / per_move,
        longest_rest_s=longest_rest(first, last, real),
    )


def board_problems(s: Summary) -> list[str]:
    """Why this window is NOT a travelling camera. Empty = it is one."""
    out: list[str] = []
    if s.every_s > BOARD["every_s"]:
        out.append(f"a camera move only every {s.every_s:.1f} s (a board: every {BOARD['every_s']} s or less)")
    if s.zoom_share < BOARD["zoom_share"]:
        out.append(f"{100 * s.zoom_share:.0f}% of the moves zoom (a board: {100 * BOARD['zoom_share']:.0f}% or more)")
    if s.longest_rest_s > BOARD["longest_rest_s"]:
        out.append(f"the picture rests {s.longest_rest_s:.1f} s (a board: {BOARD['longest_rest_s']} s at most)")
    if s.cuts > BOARD["cuts"]:
        out.append(f"{s.cuts} hard cut(s) (a board: none)")
    return out


def mmss(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:05.2f}"


def print_report(moves: list[Move], s: Summary) -> None:
    print("  start     secs   zoom    pan x  pan y  agree  kind")
    for m in moves:
        print(f"  {mmss(m.start)}  {m.secs:5.2f}  x{m.zoom:5.2f}  {m.dx:6.0f} {m.dy:6.0f}  {m.agree:4.2f}   {m.kind}")
    print(f"MOTION-READ moves={s.moves} zooms={s.zooms} pans={s.pans} cuts={s.cuts} every={s.every_s:.2f} "
          f"zoom_share={s.zoom_share:.2f} longest_rest={s.longest_rest_s:.2f}")


def write_csv(path: Path, samples: list[Sample]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t", "diff", "zoom", "dx", "dy", "agree"])
        w.writerows([f"{s.t:.3f}", f"{s.diff:.2f}", f"{s.zoom:.4f}", f"{s.dx:.1f}", f"{s.dy:.1f}", f"{s.agree:.2f}"] for s in samples)


def main() -> int:
    ap = argparse.ArgumentParser(description="Read the camera of a video, frame by frame (board-camera.md).")
    ap.add_argument("video", type=Path)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--csv", type=Path, default=None)
    ap.add_argument("--gate", choices=["board"], default=None)
    args = ap.parse_args()
    samples = read_samples(read_frames(args.video, args.start, args.end))
    if len(samples) < 3:
        print("motion_read: fewer than 3 frames in the window", file=sys.stderr)
        return 2
    moves = find_moves(samples)
    summary = summarize(samples, moves)
    print_report(moves, summary)
    if args.csv:
        write_csv(args.csv, samples)
    if args.gate is None:
        return 0
    problems = board_problems(summary)
    print("BOARD-MOTION " + ("PASS" if not problems else "FAIL " + "; ".join(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
