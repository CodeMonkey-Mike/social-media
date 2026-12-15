#!/usr/bin/env python
"""cut_hole.py: make the webcam rectangle of every deck-*.png fully transparent, everything else fully opaque.

  python cut_hole.py <deck folder>

The rectangle is x 1371-1919, y 400-1079 inclusive (Mike's webcam in the cost-alert-system screen share). Each file is
checked after the cut: a pixel inside = alpha 0, just outside (x 1370 and y 399) = alpha 255, size 1920x1080.
Machine line: CUT-HOLE PASS|FAIL files=N
"""
import sys
from pathlib import Path

from PIL import Image

X0, Y0, X1, Y1 = 1371, 400, 1919, 1079  # inclusive


def main():
    d = Path(sys.argv[1])
    fails, n = [], 0
    for p in sorted(d.glob("deck-*.png")):
        im = Image.open(p).convert("RGBA")
        if im.size != (1920, 1080):
            fails.append(f"{p.name} is {im.size}")
            continue
        a = Image.new("L", im.size, 255)
        a.paste(0, (X0, Y0, X1 + 1, Y1 + 1))
        im.putalpha(a)
        im.save(p)
        chk = Image.open(p)
        probes = {(X0, Y0): 0, (X1, Y1): 0, (1600, 700): 0, (X0 - 1, Y0): 255, (X0, Y0 - 1): 255,
                  (X0 - 1, Y1): 255, (X1, Y0 - 1): 255, (100, 100): 255}
        for xy, want in probes.items():
            got = chk.getpixel(xy)[3]
            if got != want:
                fails.append(f"{p.name} alpha at {xy} = {got}, want {want}")
        n += 1
        print(f"  {p.name}  hole x {X0}-{X1} y {Y0}-{Y1}")
    for f in fails:
        print(f"  FAIL  {f}")
    print(f"CUT-HOLE {'FAIL' if fails or not n else 'PASS'} files={n}")
    return 1 if fails or not n else 0


if __name__ == "__main__":
    sys.exit(main())
