"""Thumbnail "quantum chips" (2026-12-08): an edit of the "Was I Right? Skip November and Go Straight To The BULL!"
stream thumbnail (Xb4Z_nsSXMY, 2026-10-17; built before this folder existed, so source.jpg is YouTube's 1280x720).

Two changes only (Mike, 2026-12-08):
  1. the flying Tesla (car + its three jet plumes) -> a glowing blue chip with electricity coming out (quantum chips)
  2. "NOVEMBER" on the calendar -> "JANUARY" (the "202" and Mike's hair over the last digit stay as they were)

How:
  make_plate  the calendar cells the car + plumes covered are rebuilt from CLEAN cells of the same column (the grid is
              measured: column lines x 128/273/407/564/706, row lines y 152/250/356/454/552/641), the donor's own day
              number erased, tone-matched to the target spot by a quadratic fit of the paper colour (the red rim light on
              the right), then the real day number put back (copied from the source where it shows, else drawn).
  title       "NOVEMBER" filled out row by row, "JANUARY" in Bahnschrift Bold (DIN, the source's face) at the same cap
              height, right-aligned to where the R ended so the gap to "202" is unchanged.
  chip        drawn in code at 1920x1080: navy package, glowing die with a qubit grid, pins on four sides, a blue glow
              and branching lightning bolts out of the edges.
Run:  python build.py   ->  thumbnail.jpg  (+ assets/clean-plate.png, remade every run)
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from thumb_kit import H, W, export  # noqa: E402

A = lambda *p: os.path.join(HERE, 'assets', *p)
SRC = os.path.join(HERE, 'source.jpg')
S = W / 1280.0                                      # source px -> canvas px

XS = [128, 273, 407, 564, 706]                      # calendar column lines (source px)
YS = [152, 250, 356, 454, 552, 641]                 # row lines (under the SUN/MON/... bar)
FONT = 'C:/Windows/Fonts/bahnschrift.ttf'

# Car body + the three jet plumes (source px), generous.
CAR = [(212, 352), (224, 336), (312, 296), (358, 272), (545, 270), (605, 296), (716, 326), (740, 348), (740, 414),
       (724, 450), (655, 460), (552, 470), (500, 482), (398, 466), (248, 446), (214, 412)]
PLUMES = [(266, 436, 320, 592), (444, 452, 532, 566), (648, 442, 702, 556)]   # x0, y0, x1, y1

# target cell (col, row) -> (donor cell, number: 'src' = the source's own / 'draw', keep the source where the car
# never reached: 'feather' (24: the start of the big CRASH arrow) / 'full' replace)
CELLS = {
    (0, 1): ((0, 0), 'draw', 'full'),      # 8
    (1, 1): ((1, 0), 'draw', 'full'),      # 9
    (2, 1): ((2, 0), 'draw', 'full'),     # 10 (its number is half under the roof)
    (3, 1): ((0, 3), 'draw', 'full'),      # 11: a bitcoin stamp cell like the source's, from 22
    (0, 2): ((0, 0), 'draw', 'full'),      # 15
    (1, 2): ((1, 0), 'draw', 'full'),     # 16
    (2, 2): ((2, 0), 'draw', 'full'),     # 17
    (3, 2): ((3, 0), 'draw', 'full'),     # 18
    (1, 3): ((1, 0), 'draw', 'full'),     # 23
    (2, 3): ((2, 0), 'draw', 'feather'),   # 24
    (3, 3): ((3, 0), 'draw', 'full'),      # 25
    (1, 4): ((1, 0), 'draw', 'full'),     # 30 (the left plume's glow lay over it)
}
NUM = {'dx': 7, 'dy': 10, 'h': 16, 'col': (42, 52, 56)}   # the source's day numbers, measured on "8"

def day(c, r):
    return r * 7 + c + 1


def car_mask():
    m = np.zeros((720, 1280), np.uint8)
    cv2.fillPoly(m, [np.array(CAR, np.int32)], 1)
    for x0, y0, x1, y1 in PLUMES:
        cv2.ellipse(m, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1, -1)
    return cv2.dilate(m, np.ones((7, 7), np.uint8))


def paper_map(a, bad, mike):
    """The paper colour everywhere on the calendar, from the source's CLEAN light pixels (no car, no red ink, no
    digits, no Mike), spread by normalised convolution, finest scale that has support. Local, so the red rim light
    near Mike carries into the cells next to him (a global polynomial fit left them grey)."""
    f = a.astype(np.float64)
    sat = f.max(2) - f.min(2)
    far = cv2.dilate(bad, np.ones((31, 31), np.uint8)) == 0      # the car's silver edge must not count as paper
    ok = (f.mean(2) > 100) & (f[..., 0] - f[..., 1] < 70) & (sat < 90) & far & (mike < 0.05)
    ok = cv2.erode(ok.astype(np.uint8), np.ones((3, 3), np.uint8))
    win = np.zeros_like(ok)
    win[YS[0] + 3:YS[-1] - 2, XS[0] + 3:900] = 1
    w = (ok & win).astype(np.float64)
    # coarse to fine, each finer scale blended in by how much support it has (a hard switch drew the car's outline)
    T = None
    for sg in (160, 80, 40, 20, 10):
        den = cv2.GaussianBlur(w, (0, 0), sg)
        est = np.stack([cv2.GaussianBlur(f[..., k] * w, (0, 0), sg) for k in range(3)], -1) / np.maximum(den, 1e-6)[..., None]
        if T is None:
            T = est
        else:
            al = np.clip((den - 0.15) / 0.5, 0, 1)[..., None]
            T = al * est + (1 - al) * T

    def P(xa, ya):
        return T[np.clip(np.round(ya).astype(int), 0, 719), np.clip(np.round(xa).astype(int), 0, 1279)]
    return P


def cell_box(c, r, pad=2):
    return XS[c] - pad, YS[r] - pad, XS[c + 1] + pad, YS[r + 1] + pad


def num_box(c, r):
    return XS[c] + 3, YS[r] + 3, XS[c] + 44, YS[r] + 32


def erase_number(cellimg, x0, y0, P):
    """Take the donor's own day number (dark, grey) out of its top-left corner: paper from the fit (an inpaint pulled
    the header bar's dark into it)."""
    h = cellimg.shape[0]
    f = cellimg.astype(np.int16)
    dark = ((f.mean(2) < 95) & ((f.max(2) - f.min(2)) < 45)).astype(np.uint8)
    keep = np.zeros_like(dark)
    keep[5:min(36, h), 5:48] = 1
    m = cv2.dilate(dark & keep, np.ones((5, 5), np.uint8)).astype(bool)
    yy, xx = np.mgrid[0:h, 0:cellimg.shape[1]].astype(np.float64)
    out = cellimg.copy()
    out[m] = np.clip(P(x0 + xx[m], y0 + yy[m]), 0, 255).astype(np.uint8)
    return out


def draw_number(img, c, r, text, ref):
    """Day number in Bahnschrift Bold, cap height + colour of the source's own numbers."""
    pil = Image.fromarray(img)
    big = 4
    font = ImageFont.truetype(FONT, 21 * big)
    font.set_variation_by_name('Bold')
    L = Image.new('L', (60 * big, 30 * big), 0)
    ImageDraw.Draw(L).text((0, 0), text, font=font, fill=255)
    L = L.crop(L.getbbox())
    hh = ref['h']
    L = L.resize((max(1, round(L.width * hh / L.height)), hh), Image.LANCZOS)
    col = Image.new('RGB', L.size, ref['col'])
    pil.paste(col, (XS[c] + ref['dx'], YS[r] + ref['dy']), L)
    return np.asarray(pil).copy()


def make_plate(out):
    src = np.asarray(Image.open(SRC).convert('RGB')).copy()
    bad = car_mask()
    mike = np.asarray(Image.open(person_mask_path()).convert('L'), np.float64) / 255
    P = paper_map(src, bad, mike)
    plate = src.copy()
    hair = cv2.dilate((mike > 0.12).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)

    for (c, r), ((dc, dr), numsrc, mode) in CELLS.items():
        tx0, ty0, tx1, ty1 = cell_box(c, r)
        dx0, dy0, dx1, dy1 = cell_box(dc, dr)
        donor = erase_number(src[dy0:dy1, dx0:dx1].copy(), dx0, dy0, P)
        # tone: donor paper -> target paper (ratio of the fit at the matching spots)
        hh, ww = donor.shape[:2]
        yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float64)
        ratio = P(dx0 + xx, dy0 + yy)
        donor = np.clip(donor.astype(np.float64) / np.maximum(ratio, 1), 0, 4)
        donor[hair[dy0:dy1, dx0:dx1]] = 1.0             # WED donors: Mike's hair over cell 4's right end -> paper
        th, tw = ty1 - ty0, tx1 - tx0
        donor = cv2.resize(donor, (tw, th), interpolation=cv2.INTER_CUBIC)
        yy, xx = np.mgrid[0:th, 0:tw].astype(np.float64)
        cell = np.clip(donor * P(tx0 + xx, ty0 + yy), 0, 255).astype(np.uint8)
        keep = plate[ty0:ty1, tx0:tx1].copy()
        plate[ty0:ty1, tx0:tx1] = cell
        if numsrc == 'src':
            nx0, ny0, nx1, ny1 = num_box(c, r)
            plate[ny0:ny1, nx0:nx1] = src[ny0:ny1, nx0:nx1]
        else:
            plate = draw_number(plate, c, r, str(day(c, r)), NUM)
        # where the car never reached inside this cell, the source's own pixels stay (feathered)
        m = bad[ty0:ty1, tx0:tx1].astype(np.float32)
        m = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)), (0, 0), 3)[..., None]
        if mode == 'full':
            m[:] = 1
        if numsrc == 'src':
            nx0, ny0, nx1, ny1 = num_box(c, r)
            m[ny0 - ty0:ny1 - ty0, nx0 - tx0:nx1 - tx0] = 1
        plate[ty0:ty1, tx0:tx1] = (plate[ty0:ty1, tx0:tx1] * m + keep * (1 - m)).astype(np.uint8)

    # Leftovers of the car outside the rebuilt cells (19's left edge, 30's top, the grid lines): inpaint.
    rebuilt = np.zeros_like(bad)
    for (c, r) in CELLS:
        x0, y0, x1, y1 = cell_box(c, r, pad=-3)
        rebuilt[y0:y1, x0:x1] = 1
    rest = (bad & (1 - rebuilt)).astype(np.uint8)
    edge = np.zeros_like(rest)
    edge[300:460, XS[4] + 2:760] = 1                    # 19's left edge: plain pink paper (its stamp starts at ~735)
    e = (rest & edge).astype(bool)
    yy, xx = np.mgrid[0:720, 0:1280].astype(np.float64)
    noise = np.random.default_rng(5).normal(0, 1.5, (e.sum(), 1))
    plate[e] = np.clip(P(xx[e], yy[e]) + noise, 0, 255).astype(np.uint8)
    rest = rest & (1 - edge)
    plate = cv2.inpaint(plate, rest * 255, 4, cv2.INPAINT_TELEA)
    # the grid lines through the rebuilt area, redrawn from the source's line colour
    line_col = tuple(int(v) for v in np.median(src[YS[1] - 1:YS[1] + 2, 150:250].reshape(-1, 3), 0))
    for x in XS[1:5]:
        cv2.line(plate, (x, YS[1] - 1), (x, YS[4]), line_col, 2)
    for y in YS[1:5]:
        cv2.line(plate, (XS[0], y), (750 if y in (YS[2], YS[3]) else XS[4], y), line_col, 2)
    m3 = mike[..., None]                                # Mike + his hair back on top, from the source
    plate = (plate * (1 - m3) + src * m3).astype(np.uint8)

    title(plate, src)
    Image.fromarray(plate).save(out)


def title(plate, src):
    """NOVEMBER -> JANUARY, right-aligned to the old R."""
    x0, x1, y0, y1 = 262, 598, 48, 113
    # fill each row by a straight blend of the paper just left and right of the word
    for y in range(y0, y1):
        lft = src[y, x0 - 6:x0 - 1].astype(np.float64).mean(0)
        rgt = src[y, 600:606].astype(np.float64).mean(0)
        t = np.linspace(0, 1, x1 - x0)[:, None]
        plate[y, x0:x1] = (lft * (1 - t) + rgt * t).astype(np.uint8)
    noise = np.random.default_rng(3).normal(0, 1.6, (y1 - y0, x1 - x0, 1))
    plate[y0:y1, x0:x1] = np.clip(plate[y0:y1, x0:x1] + noise, 0, 255).astype(np.uint8)
    # letters: cap height 50 (y 55-105), right edge 590, colour = the "202"'s dark
    g = src[55:105, 615:715].astype(np.int16)
    col = tuple(int(v) for v in np.median(src[55:105, 615:715][g.mean(2) < 80], 0))
    big = 4
    font = ImageFont.truetype(FONT, 80 * big)
    font.set_variation_by_name('Bold')
    L = Image.new('L', (900 * big, 120 * big), 0)
    ImageDraw.Draw(L).text((0, 0), 'JANUARY', font=font, fill=255)
    L = L.crop(L.getbbox())
    # width per cap height, matched to the source's own NOVEMBER (320 x 50)
    Ln = Image.new('L', (900 * big, 120 * big), 0)
    ImageDraw.Draw(Ln).text((0, 0), 'NOVEMBER', font=font, fill=255)
    Ln = Ln.crop(Ln.getbbox())
    xscale = (320 / 50) / (Ln.width / Ln.height)
    hgt = 51
    wid = round(L.width / L.height * hgt * xscale)
    L = L.resize((wid, hgt), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.35))
    pil = Image.fromarray(plate)
    pil.paste(Image.new('RGB', L.size, col), (590 - wid, 55), L)
    plate[:] = np.asarray(pil)


# ---------------------------------------------------------------- the chip (canvas px)

def bolt(rng, p0, p1, disp, depth=6):
    pts = [np.array(p0, float), np.array(p1, float)]
    for _ in range(depth):
        new = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            mid = (a + b) / 2
            d = b - a
            n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
            new += [mid + n * rng.normal(0, disp), b]
        pts = new
        disp *= 0.55
    return [tuple(p) for p in pts]


def electricity(size, center, half, rng):
    """Branching bolts out of the chip's edges: a list of polylines (with widths)."""
    cx, cy = center
    out = []
    # (angle deg, 0 = right, 90 = down; length canvas px). The upward ones stay short: "JANUARY" stays clear.
    specs = [(-150, 130), (-30, 130), (-2, 230), (28, 260), (62, 140), (100, 120), (135, 200), (165, 260),
             (192, 230), (218, 160)]
    for ang, ln in specs:
        a = np.deg2rad(ang + rng.normal(0, 6))
        d = np.array([np.cos(a), np.sin(a)])
        # start on the package edge (square of half-size `half`)
        t = half / max(abs(d[0]), abs(d[1]))
        p0 = (cx + d[0] * t * 0.98, cy + d[1] * t * 0.98)
        L = ln * rng.uniform(0.85, 1.15)
        p1 = (cx + d[0] * (t + L), cy + d[1] * (t + L))
        main = bolt(rng, p0, p1, L * 0.22)
        out.append((main, 1.0))
        for _ in range(rng.integers(1, 3)):
            k = rng.integers(len(main) // 4, len(main) * 3 // 4)
            q0 = np.array(main[k])
            b = a + rng.choice([-1, 1]) * rng.uniform(0.4, 0.9)
            bl = L * rng.uniform(0.25, 0.45)
            q1 = q0 + np.array([np.cos(b), np.sin(b)]) * bl
            out.append((bolt(rng, q0, q1, bl * 0.25, 5), 0.55))
    return out


def chip_layer(center, half):
    """RGBA chip (package, pins, glowing die) at canvas size, supersampled 2x."""
    k = 2
    cx, cy = center[0] * k, center[1] * k
    h = half * k
    im = Image.new('RGBA', (W * k, H * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # pins: 9 per side, bright metal with a blue tint
    n, pl, pw = 9, 34 * k, 13 * k
    for i in range(n):
        o = -h + (i + 0.5) * (2 * h / n)
        for (x0, y0, x1, y1) in [(cx + o - pw / 2, cy - h - pl, cx + o + pw / 2, cy - h + 6),
                                 (cx + o - pw / 2, cy + h - 6, cx + o + pw / 2, cy + h + pl),
                                 (cx - h - pl, cy + o - pw / 2, cx - h + 6, cy + o + pw / 2),
                                 (cx + h - 6, cy + o - pw / 2, cx + h + pl, cy + o + pw / 2)]:
            d.rounded_rectangle((x0, y0, x1, y1), radius=3 * k, fill=(150, 205, 255, 255), outline=(40, 90, 170, 255),
                                width=2 * k)
    # package: thickness (darker, offset down), then the top face
    r = 26 * k
    d.rounded_rectangle((cx - h, cy - h + 16 * k, cx + h, cy + h + 16 * k), radius=r, fill=(6, 14, 34, 255))
    top = Image.new('RGBA', im.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(top)
    td.rounded_rectangle((cx - h, cy - h, cx + h, cy + h), radius=r, fill=(14, 28, 62, 255),
                         outline=(70, 170, 255, 255), width=5 * k)
    im.alpha_composite(top)
    d = ImageDraw.Draw(im)
    # inner bevel ring + traces from the die to the pins
    d.rounded_rectangle((cx - h + 22 * k, cy - h + 22 * k, cx + h - 22 * k, cy + h - 22 * k), radius=16 * k,
                        outline=(40, 110, 210, 255), width=3 * k)
    dh = h * 0.52
    for i in range(n):
        o = -h + (i + 0.5) * (2 * h / n)
        oo = o * dh / h
        for (a, b) in [((cx + o, cy - h + 24 * k), (cx + oo, cy - dh)), ((cx + o, cy + h - 24 * k), (cx + oo, cy + dh)),
                       ((cx - h + 24 * k, cy + o), (cx - dh, cy + oo)), ((cx + h - 24 * k, cy + o), (cx + dh, cy + oo))]:
            d.line([a, b], fill=(60, 160, 255, 255), width=3 * k)
    # the die: glowing cyan square with a 4x4 qubit grid
    d.rounded_rectangle((cx - dh, cy - dh, cx + dh, cy + dh), radius=12 * k, fill=(20, 80, 170, 255),
                        outline=(160, 230, 255, 255), width=4 * k)
    g = 4
    step = 2 * dh / g
    for i in range(g):
        for j in range(g):
            px, py = cx - dh + (i + 0.5) * step, cy - dh + (j + 0.5) * step
            rr = step * 0.2
            d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(215, 250, 255, 255))
            if i < g - 1:
                d.line([(px + rr, py), (px + step - rr, py)], fill=(120, 210, 255, 255), width=3 * k)
            if j < g - 1:
                d.line([(px, py + rr), (px, py + step - rr)], fill=(120, 210, 255, 255), width=3 * k)
    return im.resize((W, H), Image.LANCZOS)


def add(base, layer, gain=1.0):
    """Additive light onto an RGB float array."""
    base += np.asarray(layer, np.float64)[..., :3] * gain


def build():
    os.makedirs(A(), exist_ok=True)
    make_plate(A('clean-plate.png'))
    canvas = Image.open(A('clean-plate.png')).convert('RGB').resize((W, H), Image.LANCZOS)
    rng = np.random.default_rng(11)
    center, half = (int(472 * S), int(372 * S)), int(128 * S / 1.5 * 1.5)
    base = np.asarray(canvas, np.float64).copy()

    # 1. soft blue glow on the calendar behind the chip
    glow = Image.new('RGB', (W, H), 0)
    gd = ImageDraw.Draw(glow)
    for rad, col in [(430, (0, 40, 110)), (300, (10, 90, 200)), (200, (40, 150, 255))]:
        gd.ellipse((center[0] - rad, center[1] - rad, center[0] + rad, center[1] + rad), fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    base = base * (1 - np.asarray(glow, np.float64).mean(2, keepdims=True) / 255 * 0.45)   # darken the paper a bit
    add(base, glow, 0.85)

    # 2. electricity: wide blue haze, mid cyan, thin white core
    bolts = electricity((W, H), center, half, rng)
    for width, col, blur, gain in [(40, (30, 110, 255), 22, 1.3), (16, (70, 190, 255), 6, 1.2), (6, (240, 252, 255), 1.0, 1.2)]:
        L = Image.new('RGB', (W, H), 0)
        ld = ImageDraw.Draw(L)
        for pts, wf in bolts:
            ld.line(pts, fill=col, width=max(1, round(width * wf)), joint='curve')
        add(base, L.filter(ImageFilter.GaussianBlur(blur)), gain)

    # 3. the chip: drop shadow, then the chip, then a rim glow around it
    chip = chip_layer(center, half)
    a = np.asarray(chip.split()[3], np.float64) / 255
    sh = cv2.GaussianBlur(np.roll(np.roll(a, 22, 0), 10, 1), (0, 0), 16)[..., None]
    base = base * (1 - sh * 0.55)
    rim = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26))
    rim = np.asarray(rim, np.float64)[..., None] / 255 * np.array([40, 150, 255])
    base = base + rim * 1.2
    ca = np.asarray(chip, np.float64)
    base = base * (1 - a[..., None]) + ca[..., :3] * a[..., None]
    # die glow on top of the chip
    dg = Image.new('RGB', (W, H), 0)
    dh = half * 0.52
    ImageDraw.Draw(dg).rounded_rectangle((center[0] - dh, center[1] - dh, center[0] + dh, center[1] + dh), radius=10,
                                         fill=(60, 170, 255))
    add(base, dg.filter(ImageFilter.GaussianBlur(22)), 0.7)

    # Mike stays on top: his pixels from the plate wherever the glow reached him (right of the calendar)
    plate = np.asarray(canvas, np.float64)
    mike = person_mask(plate)
    base = base * (1 - mike) + plate * mike
    out = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    export(out, os.path.join(HERE, 'thumbnail.jpg'))


def person_mask(plate):
    m = Image.open(person_mask_path()).convert('L').resize((W, H), Image.LANCZOS)
    return np.asarray(m, np.float64)[..., None] / 255


def person_mask_path():
    """Mike + his hair, so no bolt or glow lands on him. Cut once with rembg (isnet), cached in assets/."""
    p = A('mike-mask.png')
    if not os.path.exists(p):
        from rembg import new_session, remove
        src = Image.open(SRC).convert('RGB').crop((560, 0, 1280, 720))
        m = remove(src, session=new_session('isnet-general-use'), only_mask=True)
        full = Image.new('L', (1280, 720), 0)
        full.paste(m, (560, 0))
        full.save(p)
    return p


if __name__ == '__main__':
    build()
    print(os.path.join(HERE, 'thumbnail.jpg'))
