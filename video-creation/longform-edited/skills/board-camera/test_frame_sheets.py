"""Tests for frame_sheets.py: every frame that exists lands on a sheet, also when the window runs past the video's end.

The bug these cover (found in review, 2026-12-20): a sheet was only saved once it was full or on the LAST WANTED
frame, so a window that reached past the end of the video lost its half-filled last sheet, and a short one wrote no
sheet at all and still exited 0.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/skills/board-camera/test_frame_sheets.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import frame_sheets as fs  # noqa: E402

FPS, FRAMES = 30, 30                # the clip: one second, 30 frames, each a different grey


def clip(path: Path) -> Path:
    out = cv2.VideoWriter(str(path), cv2.VideoWriter.fourcc(*"mp4v"), FPS, (320, 180))
    for i in range(FRAMES):
        out.write(np.full((180, 320, 3), 40 + 6 * i, dtype=np.uint8))
    out.release()
    return path


def tiles(video: Path, start: float, end: float) -> int:
    return sum(1 for _ in fs.read_tiles(video, fs.frame_numbers(start, end, FPS, None, 1), 80))


def test_a_window_past_the_end_keeps_the_frames_that_exist(tmp_path: Path) -> None:
    video = clip(tmp_path / "one-second.mp4")
    assert tiles(video, 0.5, 2.0) == 15                       # frames 15 to 29; the window asked for 15 to 60
    sheets = fs.make_sheets(video, fs.frame_numbers(0.5, 2.0, FPS, None, 1), tmp_path / "late", cols=6, rows=6, tile_w=80)
    assert [p.name for p in sheets] == ["late-01.jpg"]         # 15 tiles, under one sheet of 36: written all the same
    assert Image.open(sheets[0]).size == (6 * 80, 6 * 45)


def test_a_part_filled_last_sheet_is_written(tmp_path: Path) -> None:
    video = clip(tmp_path / "one-second.mp4")
    sheets = fs.make_sheets(video, fs.frame_numbers(0.0, 5.0, FPS, None, 1), tmp_path / "all", cols=4, rows=2, tile_w=80)
    assert [p.name for p in sheets] == ["all-01.jpg", "all-02.jpg", "all-03.jpg", "all-04.jpg"]   # 30 tiles = 8 + 8 + 8 + 6


def test_a_window_with_no_frame_is_an_error(tmp_path: Path) -> None:
    video = clip(tmp_path / "one-second.mp4")
    r = subprocess.run([sys.executable, str(HERE / "frame_sheets.py"), str(video), "5", "6", str(tmp_path / "none")],
                       capture_output=True, text=True)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "no frame of one-second.mp4 between 5.0 s and 6.0 s" in r.stderr
    assert not list(tmp_path.glob("none-*.jpg"))


def test_the_overview_picks_frames_by_time(tmp_path: Path) -> None:
    assert fs.frame_numbers(0.0, 1.0, 30.0, 2.0, 1) == [0, 15, 30]
    assert fs.frame_numbers(0.0, 0.2, 30.0, None, 2) == [0, 2, 4, 6]
