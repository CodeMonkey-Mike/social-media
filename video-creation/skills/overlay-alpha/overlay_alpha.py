"""overlay_alpha.py: turn a glow-on-black PNG into a true transparent overlay (Mike's method, 2026-05-25).

ChatGPT can't draw a real transparent background (asked for one, it paints a checkerboard into a flat image), so an
overlay is generated "brightly glowing, on a pure solid black background" and converted here: alpha is the pixel's
luminance, boosted, so black turns fully transparent, the glowing subject stays opaque and the glow feathers out.
The colours are kept as they are, so a converted file still shows the original on black wherever its alpha is
ignored, and converting a file twice gives the same file.

    python video-creation/skills/overlay-alpha/overlay_alpha.py <png> [<png> ...] [--out-dir DIR]
                                                                [--floor 12] [--gain 1.8]

In place by default (the comp keeps its file names); --out-dir writes converted copies there instead. --floor: a
luminance below it is fully transparent. --gain: how fast the rest turns opaque. 12 and 1.8 are the values every
overlay so far used. Exit 1 if a file is missing (the others are still converted).

One tool since 2026-12-10: it replaces six one-off copies of the same loop, each with its own hardcoded file list.
Doc: overlay-alpha.md beside this file.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image

FLOOR = 12
GAIN = 1.8


def to_alpha(src: Path, dst: Path, floor: int = FLOOR, gain: float = GAIN) -> tuple[int, int]:
    """Write src to dst as an RGBA PNG whose alpha is src's boosted luminance. Returns the alpha range (low, high)."""
    with Image.open(src) as im:
        rgb = im.convert("RGB")         # an already converted file loses its alpha here, so a second pass is the same
    def lut(v: int) -> int:
        return 0 if v < floor else min(255, int(v * gain))
    alpha = rgb.convert("L").point(lut)
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha)
    dst.parent.mkdir(parents=True, exist_ok=True)
    rgba.save(dst)
    return alpha.getextrema()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Turn glow-on-black PNGs into true transparent overlays.")
    ap.add_argument("pngs", nargs="+", type=Path, help="the PNGs to convert")
    ap.add_argument("--out-dir", type=Path, help="write converted copies here instead of converting in place")
    ap.add_argument("--floor", type=int, default=FLOOR, help=f"luminance below this is fully transparent ({FLOOR})")
    ap.add_argument("--gain", type=float, default=GAIN, help=f"how fast the rest turns opaque ({GAIN})")
    args = ap.parse_args(argv)
    missing = 0
    for src in args.pngs:
        if not src.is_file():
            print(f"  MISSING: {src}")
            missing += 1
            continue
        dst = args.out_dir / src.name if args.out_dir else src
        low, high = to_alpha(src, dst, args.floor, args.gain)
        print(f"  {src.name} -> {dst} (alpha {low}-{high})")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
