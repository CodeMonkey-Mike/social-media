#!/usr/bin/env python
"""
frame_sheets.py: contact sheets of a window of a video, every tile stamped with its time (board-camera.md, step 1).

    python video-creation/longform-edited/skills/board-camera/frame_sheets.py <video> <start_s> <end_s> <out prefix>
        [--fps 2 | --every N] [--cols 6] [--rows 6] [--tile 320]

Two ways to read a reference, and both are needed:
  --fps 2      the whole passage, two frames a second: WHAT is on screen, in what order.
  --every 1    every frame of ONE move (a second or two): HOW it gets from one picture to the next.
A motion is never written down from the first kind alone: that is how "81 camera moves, 51 of them zooms" was once
read as "a card slides out as the next slides in" (kitchen, 2026-12-19).

A window may run past the end of the video: the frames that exist are shown, the last sheet is written even when it
is not full, and a window with no frame in it at all is an error.

Writes <out prefix>-01.jpg, -02.jpg ... and prints each path. Exit 0 · 1 no frame in the window · 2 usage.
"""
from __future__ import annotations

import argparse
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import cv2
from PIL import Image, ImageDraw, ImageFont

Picture = Any                       # a Pillow image (the type checker has no Pillow to read)
Font = Any                          # a Pillow font
FONT = "C:/Windows/Fonts/consolab.ttf"


def stamp(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:05.2f}"


def frame_numbers(start: float, end: float, native: float, fps: float | None, every: int) -> list[int]:
    """Which frames of the video go on the sheets."""
    if fps is None:
        return list(range(int(round(start * native)), int(round(end * native)) + 1, every))
    count = int(round((end - start) * fps))
    return [int(round((start + i / fps) * native)) for i in range(count + 1)]


def label_font(tile_w: int) -> Font:
    try:
        return ImageFont.truetype(FONT, max(12, tile_w // 20))
    except OSError:                 # not on Windows: the built-in font is small but it is there
        return ImageFont.load_default()


def paste_tile(sheet: Picture, frame: Picture, slot: int, cols: int, label: str, font: Font) -> None:
    w, h = frame.size
    x, y = (slot % cols) * w, (slot // cols) * h
    sheet.paste(frame, (x, y))
    draw = ImageDraw.Draw(sheet)
    box = draw.textbbox((x + 4, y + 2), label, font=font)
    draw.rectangle((x, y, box[2] + 4, box[3] + 4), fill=(0, 0, 0))
    draw.text((x + 4, y + 2), label, fill=(255, 235, 59), font=font)
    draw.rectangle((x, y, x + w - 1, y + h - 1), outline=(60, 60, 60))


def read_tiles(video: Path, numbers: list[int], tile_w: int) -> Iterator[tuple[Picture, str]]:
    """Each wanted frame that the video really has, scaled to a tile, with its time stamp. It stops at the video's end."""
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise SystemExit(f"frame_sheets: cannot open {video}")
    native = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
    tile_h = int(round(tile_w * cap.get(cv2.CAP_PROP_FRAME_HEIGHT) / cap.get(cv2.CAP_PROP_FRAME_WIDTH)))
    at = -2
    for idx in numbers:
        if idx != at + 1:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        at = idx
        if not ok:                  # past the last frame: what was read so far still goes on a sheet
            break
        tile = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        yield tile, stamp(idx / native)
    cap.release()


def save_sheet(tiles: list[tuple[Picture, str]], out: Path, cols: int, rows: int, font: Font) -> None:
    """One sheet of cols x rows, filled left to right, top to bottom; the slots after the last tile stay dark."""
    w, h = tiles[0][0].size
    sheet = Image.new("RGB", (cols * w, rows * h), (20, 20, 20))
    for slot, (tile, label) in enumerate(tiles):
        paste_tile(sheet, tile, slot, cols, label, font)
    sheet.save(out, quality=88)


def make_sheets(video: Path, numbers: list[int], prefix: Path, cols: int, rows: int, tile_w: int) -> list[Path]:
    """Every tile on a sheet, the last sheet included when it is not full. An empty list = no frame in the window."""
    font, per = label_font(tile_w), cols * rows
    prefix.parent.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    batch: list[tuple[Picture, str]] = []

    def flush() -> None:
        out = prefix.with_name(f"{prefix.name}-{len(written) + 1:02d}.jpg")
        save_sheet(batch, out, cols, rows, font)
        written.append(out)
        batch.clear()

    for tile in read_tiles(video, numbers, tile_w):
        batch.append(tile)
        if len(batch) == per:
            flush()
    if batch:
        flush()
    return written


def main() -> int:
    ap = argparse.ArgumentParser(description="Contact sheets of a video window, each tile stamped with its time.")
    ap.add_argument("video", type=Path)
    ap.add_argument("start", type=float)
    ap.add_argument("end", type=float)
    ap.add_argument("prefix", type=Path)
    pick = ap.add_mutually_exclusive_group()
    pick.add_argument("--fps", type=float, default=None, help="frames a second to show (the overview)")
    pick.add_argument("--every", type=int, default=1, help="show every Nth frame of the video (one move, in full)")
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--rows", type=int, default=6)
    ap.add_argument("--tile", type=int, default=320)
    args = ap.parse_args()
    if args.end <= args.start:
        print("frame_sheets: end must be after start", file=sys.stderr)
        return 2
    cap = cv2.VideoCapture(str(args.video))
    native = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
    cap.release()
    numbers = frame_numbers(args.start, args.end, native, args.fps, args.every)
    sheets = make_sheets(args.video, numbers, args.prefix, args.cols, args.rows, args.tile)
    if not sheets:
        print(f"frame_sheets: no frame of {args.video.name} between {args.start} s and {args.end} s", file=sys.stderr)
        return 1
    for path in sheets:
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
