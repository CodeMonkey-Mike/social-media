"""Paste Mike's REAL face back onto a generated series-thumbnail take (Mike: "paste my face back"; comments 2026-10-29,
type-conversion 2026-12-01). nano_banana_2 redraws the face it was given (~34 dB PSNR on the face): this puts the
reference thumbnail's whole right side (face, hair, shirt) back, pixel for pixel, and keeps the take's new icon + headline.

  python paste_face.py <take.png> <reference.jpg> <out.jpg> [<debug.png>]

1. The take is centre-cropped to 16:9 and resized to 1920x1080 (export_thumb.py's geometry); the reference is resized
   to 1920x1080 and aligned onto the take with an affine ECC fit on the person side (x >= 1200).
2. Non-background = not the royal-blue gradient (B - R > 50, R < 70, B > 50). The person = the blob touching the right
   edge; text + icons = the other blobs of 300+ px starting left of x=1100 (hair specks are ignored).
3. Per row, the seam must sit right of BOTH headlines (the old one must never ghost through) and left of the person in
   both images; a dynamic-programming seam picks the column of least difference inside that band (moves <= 40 px/row,
   2 per px of move).
4. A 6 px feather (3 px vertical blur), and the reference's background is nudged to the take's colour near the seam,
   fading out over 120 px (the face itself is never re-coloured). Output JPG q94 4:4:4. The debug image draws the seam.
"""
import sys
from typing import Any

import cv2, numpy as np
from PIL import Image

# Types: the checker's environment has no numpy, cv2 or Pillow, so an image, mask or array is typed Any.

take, ref, out = sys.argv[1:4]
dbg = sys.argv[4] if len(sys.argv) > 4 else None
t = Image.open(take).convert("RGB"); w, h = t.size; nw = round(h * 16 / 9)
t = t.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h)) if nw <= w else t.crop((0, (h - round(w * 9 / 16)) // 2, w, (h - round(w * 9 / 16)) // 2 + round(w * 9 / 16)))
T = cv2.cvtColor(np.array(t.resize((1920, 1080), Image.LANCZOS)), cv2.COLOR_RGB2BGR)
R = cv2.resize(cv2.imread(ref), (1920, 1080), interpolation=cv2.INTER_LANCZOS4)
H, W = 1080, 1920

g1 = cv2.cvtColor(T, cv2.COLOR_BGR2GRAY).astype(np.float32); g2 = cv2.cvtColor(R, cv2.COLOR_BGR2GRAY).astype(np.float32)
m = np.zeros((H, W), np.uint8); m[:, 1200:] = 255
_, warp = cv2.findTransformECC(g1, g2, np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE,
                               (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), m, 5)
Rw = cv2.warpAffine(R, warp, (W, H), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)

def nonbg(im: Any) -> Any:
    b, _, r = [im[..., i].astype(int) for i in range(3)]
    bg = (b - r > 50) & (r < 70) & (b > 50)
    return cv2.morphologyEx((~bg).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

def split(nb: Any) -> tuple[Any, Any]:
    n, lab, st, _ = cv2.connectedComponentsWithStats(nb, 8)
    def right_edge_area(j: int) -> Any:
        return st[j, 4] if st[j, 0] + st[j, 2] >= W - 2 else -1
    big = max(range(1, n), key=right_edge_area)   # the person: touches the right edge
    keep = [j for j in range(1, n) if j != big and st[j, 4] >= 300 and st[j, 0] < 1100]   # text, icons (not hair specks)
    return lab == big, np.isin(lab, keep)

pT, lT = split(nonbg(T)); pR, lR = split(nonbg(Rw))
X0 = 880
lo = np.full(H, X0); hi = np.full(H, W - 1)
for y in range(H):
    for lm in (lT, lR):
        xs = np.where(lm[y])[0]
        if len(xs): lo[y] = max(lo[y], xs.max() + 8)
    for pm in (pT, pR):
        xs = np.where(pm[y])[0]
        if len(xs): hi[y] = min(hi[y], xs.min() - 8)
bad = np.where(lo > hi)[0]
print("rows with no clean gap:", len(bad), [(int(y), int(lo[y]), int(hi[y])) for y in bad[::6]])
# where text and hair overlap, the old/new text wins: seam just right of the text
hi = np.maximum(hi, lo)
cost = np.abs(T.astype(int) - Rw.astype(int)).sum(2).astype(np.float64)
INF = 1e18
D = np.full((H, W), INF); P = np.zeros((H, W), int)
D[0, lo[0]:hi[0] + 1] = cost[0, lo[0]:hi[0] + 1]
for y in range(1, H):
    prev = D[y - 1]
    best = np.full(W, INF); arg = np.zeros(W, int)
    for d in range(-40, 41):
        sh = np.full(W, INF); sh[max(0, d):W + min(0, d)] = prev[max(0, -d):W - max(0, d)]
        sh = sh + 2.0 * abs(d)
        better = sh < best; best[better] = sh[better]; arg[better] = (np.arange(W) - d)[better]
    if not np.isfinite(best[lo[y]:hi[y] + 1]).any() or best[lo[y]:hi[y] + 1].min() >= INF:
        j = int(np.argmin(prev)); best[:] = prev[j] + 1e6; arg[:] = j
    row = np.full(W, INF); row[lo[y]:hi[y] + 1] = best[lo[y]:hi[y] + 1] + cost[y, lo[y]:hi[y] + 1]
    D[y] = row; P[y] = arg
seam = np.zeros(H, int); seam[-1] = int(np.argmin(D[-1]))
for y in range(H - 1, 0, -1): seam[y - 1] = P[y, seam[y]]
print("seam x range", seam.min(), seam.max(), "at rows 150..700:", seam[150:700:50].tolist())

# alpha: 1 = reference (real face), feathered, never crossing into the text margin
xx = np.arange(W)[None, :]
FE = 6.0
a = np.clip((xx - seam[:, None]) / FE + 0.5, 0, 1)
a = cv2.GaussianBlur(a, (0, 0), sigmaX=0.1, sigmaY=3.0)
# match the background level across the seam: shift Rw's colour by the median diff in a strip just right of the seam
strip = [(y, x) for y in range(0, H, 2) for x in range(seam[y] + 2, min(seam[y] + 30, W)) if not pR[y, x] and not pT[y, x]]
ys, xs = np.array(strip).T
off = np.median(T[ys, xs].astype(int) - Rw[ys, xs].astype(int), axis=0)
print("bg colour offset T-R (BGR):", off)
# offset applies to Rw's background only near the seam, fading out over 120 px (keeps the face untouched)
fade = np.clip(1 - (xx - seam[:, None]) / 120.0, 0, 1) * (~pR)
Rc = np.clip(Rw.astype(np.float64) + fade[..., None] * off[None, None, :], 0, 255)
o = T.astype(np.float64) * (1 - a[..., None]) + Rc * a[..., None]
o = np.clip(o + 0.5, 0, 255).astype(np.uint8)
Image.fromarray(cv2.cvtColor(o, cv2.COLOR_BGR2RGB)).save(out, quality=94, subsampling=0)
if dbg:
    d = o.copy()
    for y in range(H): d[y, max(0, seam[y] - 1):seam[y] + 1] = (0, 0, 255)
    cv2.imwrite(dbg, d)
print("wrote", out)
