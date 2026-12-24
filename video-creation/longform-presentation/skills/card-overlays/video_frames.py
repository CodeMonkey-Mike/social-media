"""video_frames.py: the pictures of a video as arrays, read from ffmpeg as raw frames. A part of cover_runs.py.

Types: the checker's environment has no numpy, so a frame array is typed Any."""
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np

from card_overlays_types import Rect


def frame_at(path: Path, t: float, w: int, h: int, crop: Rect | None = None) -> Any | None:
    """The frame at t seconds, cut to `crop` and scaled to w x h. None when ffmpeg gives no whole frame."""
    vf = (f"crop={crop['w']}:{crop['h']}:{crop['x']}:{crop['y']}," if crop else "") + f"scale={w}:{h}"
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, t):.4f}", "-i", str(path), "-frames:v", "1", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.uint8).reshape(h, w, 3) if len(r.stdout) == w * h * 3 else None


def first_frames(clip: Path, size: tuple[int, int], n: int) -> Iterator[Any]:
    """The first n frames of a clip of this size. A longer clip is closed early, a shorter one holds its last frame, and one
    with no frame at all stops the build."""
    w, h = size
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(clip), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)   # a longer clip is closed early: a broken pipe, not an error
    assert dec.stdout is not None
    last = None
    for _ in range(n):
        buf = dec.stdout.read(w * h * 3)
        last = np.frombuffer(buf, dtype=np.uint8).reshape(h, w, 3) if len(buf) == w * h * 3 else last
        if last is None:
            sys.exit(f"{clip} holds no frame")
        yield last
    dec.stdout.close()
    dec.wait()
