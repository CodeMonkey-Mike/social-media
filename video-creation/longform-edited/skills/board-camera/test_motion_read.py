"""Tests for motion_read.py: a travelling camera passes the board gate; pages joined by a slide fail it.

The clips are made here, a few seconds each: one wall of shapes filmed by a camera that zooms and travels, and two
"pages" joined by a slide of exactly one frame width (the kitchen draft of 2026-12-20, in small).

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/skills/board-camera/test_motion_read.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import motion_read as mr  # noqa: E402

FPS = 30
Image = Any                         # a numpy colour frame (the type checker has no numpy to read)


def wall(seed: int, w: int = 2400, h: int = 1350) -> Image:
    """A dark wall with bright shapes on it: something for the tracker to hold on to at every zoom."""
    rng = np.random.default_rng(seed)
    img = np.full((h, w, 3), 24, dtype=np.uint8)
    for _ in range(260):
        x, y = int(rng.integers(0, w - 90)), int(rng.integers(0, h - 70))
        shade = int(rng.integers(90, 250))
        cv2.rectangle(img, (x, y), (x + int(rng.integers(20, 90)), y + int(rng.integers(14, 70))), (shade, shade, shade), -1)
    return img


def shot(world: Image, cx: float, cy: float, width: float) -> Image:
    """What a camera centred on (cx, cy) and seeing `width` world pixels films, at the tool's own size."""
    scale = mr.W / width
    m = np.array([[scale, 0, mr.W / 2 - scale * cx], [0, scale, mr.H / 2 - scale * cy]], dtype=np.float64)
    return cv2.warpAffine(world, m, (mr.W, mr.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.uint8)


def ease(p: float) -> float:
    return p * p * (3 - 2 * p)


def write(path: Path, frames: list[Image]) -> Path:
    out = cv2.VideoWriter(str(path), cv2.VideoWriter.fourcc(*"mp4v"), FPS, (mr.W, mr.H))
    for f in frames:
        out.write(f)
    out.release()
    return path


def camera_clip(path: Path) -> Path:
    """12 s: every 1.5 s the camera makes a half-second move, a zoom joined to a travel, and drifts in between."""
    world = wall(3)
    views = [(700.0, 500.0, 1200.0), (1500.0, 700.0, 620.0), (1100.0, 600.0, 1500.0), (1800.0, 900.0, 700.0),
             (900.0, 800.0, 1300.0), (600.0, 450.0, 640.0), (1300.0, 650.0, 1700.0), (1700.0, 500.0, 760.0), (1000.0, 700.0, 1250.0)]
    frames: list[Image] = []
    for i in range(len(views) - 1):
        a, b = views[i], views[i + 1]
        for f in range(45):
            p = ease(min(1.0, f / 15))
            drift = 1 - 0.0004 * max(0, f - 15)
            frames.append(shot(world, a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p,
                               float(np.exp(np.log(a[2]) + (np.log(b[2]) - np.log(a[2])) * p)) * drift))
    return write(path, frames)


def slides_clip(path: Path, cut: bool = False) -> Path:
    """12 s: one page held 6 s, a 0.6 s slide of one frame width (or a hard cut), the next page held."""
    a, b = shot(wall(5), 800, 500, 1300), shot(wall(8), 1400, 800, 1300)
    frames: list[Image] = [a] * 180
    if not cut:
        both = np.hstack([a, b])
        for f in range(18):
            x = int(round(mr.W * ease(f / 17)))
            frames.append(both[:, x:x + mr.W].copy())
    frames += [b] * 180
    return write(path, frames)


def read(path: Path) -> tuple[list[mr.Move], mr.Summary]:
    samples = mr.read_samples(mr.read_frames(path, 0.0, None))
    moves = mr.find_moves(samples)
    return moves, mr.summarize(samples, moves)


def test_a_travelling_camera_passes(tmp_path: Path) -> None:
    moves, s = read(camera_clip(tmp_path / "camera.mp4"))
    assert s.moves >= 7, [m.kind for m in moves]
    assert s.zoom_share >= 0.7
    assert s.cuts == 0
    assert mr.board_problems(s) == []


def test_pages_joined_by_a_slide_fail(tmp_path: Path) -> None:
    moves, s = read(slides_clip(tmp_path / "slides.mp4"))
    assert s.zooms == 0, [m.kind for m in moves]
    problems = " ".join(mr.board_problems(s))
    assert "camera move only every" in problems
    assert "of the moves zoom" in problems
    assert "the picture rests" not in problems or s.longest_rest_s > mr.BOARD["longest_rest_s"]


def test_a_hard_cut_is_counted(tmp_path: Path) -> None:
    _, s = read(slides_clip(tmp_path / "cut.mp4", cut=True))
    assert s.cuts == 1
    assert any("hard cut" in p for p in mr.board_problems(s))


def test_the_first_rule_that_holds_names_the_move() -> None:
    def move(secs: float, zoom: float, dx: float, agree: float = 0.9, peak: float = 12.0) -> mr.Move:
        return mr.Move(0.0, secs, peak, zoom, dx, 0.0, agree, "")
    assert mr.kind_of(move(0.6, 1.6, 120)) == "zoom + pan"
    assert mr.kind_of(move(0.6, 1.6, 10)) == "zoom"
    assert mr.kind_of(move(0.6, 1.02, 300)) == "pan"
    assert mr.kind_of(move(0.6, 1.02, 5)) == "in place"
    assert mr.kind_of(move(0.6, 1.6, 120, agree=0.2)) == "objects"
    assert mr.kind_of(move(0.1, 1.0, 0)) == "pop"
    assert mr.kind_of(move(0.07, 1.0, 0, peak=40.0)) == "cut"


def test_the_gate_sets_the_exit_code(tmp_path: Path) -> None:
    tool = str(HERE / "motion_read.py")
    bad = subprocess.run([sys.executable, tool, str(slides_clip(tmp_path / "s.mp4")), "--gate", "board"], capture_output=True, text=True)
    assert bad.returncode == 1 and "BOARD-MOTION FAIL" in bad.stdout
    good = subprocess.run([sys.executable, tool, str(camera_clip(tmp_path / "c.mp4")), "--gate", "board"], capture_output=True, text=True)
    assert good.returncode == 0 and "BOARD-MOTION PASS" in good.stdout
