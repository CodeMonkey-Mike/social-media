"""bearmarkets_pumpkin_measure.py: measures the pumpkin fire plate, laid over the picture as its row lays it. Cut from
_build-bearmarkets-rows.py (order D3-2).

Types: the checker's environment has no numpy, so an array is typed Any."""
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from bearmarkets_study import PUMPKIN_DY, PUMPKIN_SCALE, PUMPKIN_SWAP_S, PUMPKIN_WIN_S
from comp_grid import COMP_FPS, H, W, js_round
from transition_types import Die, PumpkinMeasure, RunCommand

ALPHA_SIZE = (480, 270)   # the width and height the alpha is read at


def check_streams(streams: list[dict[str, Any]], die: Die) -> None:
    """Stops unless ffprobe saw one video stream and nothing else, in the plate's format and with its alpha tag."""
    if len(streams) != 1 or streams[0]["codec_type"] != "video":
        die(f"pumpkin plate must hold exactly one video stream and no audio, has {[s['codec_type'] for s in streams]}")
    v = streams[0]
    if (v["codec_name"], v["width"], v["height"], v["r_frame_rate"]) != ("vp9", W, H, "30/1"):
        die(f"pumpkin plate is {v['codec_name']} {v['width']}x{v['height']} @ {v['r_frame_rate']}, expected vp9 1920x1080 @ 30")
    if str((v.get("tags") or {}).get("alpha_mode", (v.get("tags") or {}).get("ALPHA_MODE", ""))) != "1":
        die("pumpkin plate carries no alpha_mode=1 tag (the VP9 alpha plane is missing)")


def read_alpha(plate: Path, win: int, run: RunCommand, die: Die) -> Any:
    """The plate's alpha, one 0-255 picture a frame. Stops when there are fewer than `win` frames, or no alpha in them."""
    # per-frame alpha through the libvpx decoder (ffmpeg's native vp9 decoder drops the alpha plane), 480x270
    w, h = ALPHA_SIZE
    raw = run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", str(plate), "-vf",
               f"alphaextract,scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], binary=True)
    nfr = len(raw) // (w * h)
    if nfr < win:
        die(f"pumpkin plate has {nfr} frames, the window needs {win}")
    A = np.frombuffer(raw[: nfr * w * h], dtype=np.uint8).reshape(nfr, h, w)
    if A.min() == 255 or A.max() == 0:
        die("pumpkin plate alpha is flat (no transparency survived the transcode)")
    return A


def placed_coverage(A: Any) -> list[float]:
    """The share of the picture that is opaque (alpha > 0.95) on each frame, once the plate is laid as the row lays it."""
    w, h = ALPHA_SIZE
    # placement: Scale 113 % about the centre, y +15 px at 1080p -> output pixel (x, y) samples plate pixel
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    sx = (xx + 0.5 - w / 2) / PUMPKIN_SCALE + w / 2
    sy = (yy + 0.5 - h / 2 - PUMPKIN_DY * h / H) / PUMPKIN_SCALE + h / 2
    inside = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h)
    ix, iy = np.clip(sx.astype(int), 0, w - 1), np.clip(sy.astype(int), 0, h - 1)
    cov: list[float] = []
    for f in range(len(A)):
        placed = np.where(inside, A[f][iy, ix], 0)
        cov.append(float((placed > 0.95 * 255).mean()))
    return cov


def cut_of(swap: int, win: int, die: Die) -> float:
    """The row's `cut`: the fraction of a window of `win` frames at which the engine swaps the scenes on frame `swap`."""
    cut = round((swap - 0.5) / (win - 1), 4)
    first_b = next(f for f in range(win) if f / (win - 1) >= cut)
    if first_b != swap:
        die(f"pumpkin cut {cut} swaps on frame {first_b}, expected {swap}")
    return cut


def measure_plate(plate: Path, run: RunCommand, die: Die) -> PumpkinMeasure:
    if not plate.is_file():
        die(f"pumpkin plate missing: {plate} (run with --ingest-pumpkin <source .mov>)")
    pr = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(plate)]))
    check_streams(pr["streams"], die)
    win = js_round(PUMPKIN_WIN_S * COMP_FPS)
    swap = js_round(PUMPKIN_SWAP_S * COMP_FPS)
    A = read_alpha(plate, win, run, die)
    cov = placed_coverage(A)
    cut = cut_of(swap, win, die)
    first90 = next((f for f in range(len(cov)) if cov[f] >= 0.90), None)
    return {
        "frames": len(cov), "mb": plate.stat().st_size / 1e6, "win": win, "swap": swap, "cut": cut,
        "cov": cov, "cov_swap": cov[swap], "cov_19": cov[js_round(1.9 * COMP_FPS)], "cov_0": cov[0],
        "first90": first90, "cov_max": max(cov[:win]), "alpha_min": int(A.min()), "alpha_max": int(A.max()),
        "flash_vs_cut_s": round((swap - js_round(win / 2)) / COMP_FPS, 2),
        "start_vs_cut_s": round(-js_round(win / 2) / COMP_FPS, 2),
        "md5": hashlib.md5(plate.read_bytes()).hexdigest()[:10],
    }
