"""solana thumbnail, step 2: compose in CODE (no image model anywhere).

Mike's ask (2026-12-14): a thumbnail like his published Pieverse one (youtu.be/7x2CVZQG6WQ, `refs/pieverse-thumb-published.jpg`:
him on the right of a dark charcoal plate, a glowing chart line on five faint grid lines at the left, the Pieverse icon in a
white disc above it, the words "STILL INSANELY / EARLY" at the bottom left), with:
  - the words "IT'S HAPPENING NOW";
  - the Solana logo IN COLOUR in place of the Pieverse icon (`refs/solana-logomark-tokenlist.png`, the official mark from
    Solana's token list, 512 px on black);
  - the Solana theme and colours: the line, the big word and the light in the logo's purple to green gradient;
  - the orange / golden glow on him turned "slightly purple like Solana".

    python cut_mike.py                     (once: work/mike-cut.png)
    python compose_thumb.py [A B ...]      -> takes/take-<X>.png + take-<X>-1920.jpg, takes/takes-sheet.jpg

His portrait is only pixel-filtered (no feature moved or redrawn): the golden cast is pulled back to plain skin, the plate's
teal cheek light becomes a soft purple (teal_to_purple), a purple wash + rim come from the chart side and a purple glow sits behind him.
The chart line is ILLUSTRATIVE (a drawn climbing line like the Pieverse one), not SOL's price series: no axis, no number.
"""
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

Arr = Any   # numpy image arrays (the type check runs without numpy / cv2 / Pillow installed)
Img = Any   # PIL objects, same reason

HERE = Path(__file__).resolve().parent
THUMB = HERE.parent
WORK, TAKES, REFS = THUMB / "work", THUMB / "takes", THUMB / "refs"
W, H = 1920, 1080
SS = 2
# the Solana logo gradient, measured on solana.com (PR #28): purple -> blue -> green
STOPS = [(0.0, (153, 69, 255)), (0.2, (135, 82, 243)), (0.4, (84, 151, 213)), (0.6, (67, 180, 202)), (0.8, (40, 224, 185)),
         (1.0, (25, 251, 155))]
PURPLE = np.array([153, 69, 255], np.float32)
LIGHT = np.array([0.66, 0.36, 1.00], np.float32)     # the colour of the purple light on him
BODY_Y = 1010                                          # the row of his chin in the cut
FONT_I = r"C:/Users/mnede/Documents/Claude/social-media/video-creation/cache/fonts/Montserrat-Italic-VF.ttf"
FONT_B = r"C:/Windows/Fonts/ariblk.ttf"


def grad(t: Any) -> Arr:
    """Colour(s) of the logo gradient at t in 0..1 (array in, (n, 3) out)."""
    t = np.clip(np.asarray(t, np.float32), 0, 1)
    xs = [s for s, _ in STOPS]
    return np.stack([np.interp(t, xs, [c[i] for _, c in STOPS]) for i in range(3)], -1).astype(np.float32)


def font(size: int) -> Img:
    try:
        f = ImageFont.truetype(FONT_I, size)
        f.set_variation_by_axes([900])
        return f
    except Exception:
        return ImageFont.truetype(FONT_B, size)


# ---------------------------------------------------------------- portrait
def load_cut() -> tuple[Arr, Arr]:
    c = np.asarray(Image.open(WORK / "mike-cut.png")).astype(np.float32) / 255.0
    rgb, a = c[..., :3].copy(), c[..., 3].copy()
    a = np.clip((a - 0.10) / 0.90, 0, 1) ** 1.25      # the plate's outline glow survives as a faint fringe: pull it in
    return rgb, a


def hsv_shift(rgb: Arr, gold_keep: float) -> Arr:
    """gold_keep = how much of the warm (orange / golden) saturation stays (1 = untouched)."""
    hsv = cv2.cvtColor(np.clip(rgb, 0, 1), cv2.COLOR_RGB2HSV)
    hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    warm = np.clip((hh + 12) / 12, 0, 1) * np.clip((58 - hh) / 14, 0, 1)
    warm = np.where(hh > 340, 1.0, warm)
    ss2 = ss * (1 - warm * (1 - gold_keep))
    hh2 = np.where(warm > 0, hh - 4.0 * warm * (hh < 180), hh)
    hh2 = np.where(hh2 < 0, hh2 + 360, hh2)
    return cv2.cvtColor(np.dstack([hh2, ss2, vv]).astype(np.float32), cv2.COLOR_HSV2RGB)


def teal_to_purple(rgb: Arr, amt: float) -> Arr:
    """The plate's teal light on his cheek becomes a soft purple, as ONE smooth chroma in Lab: a per-pixel hue shift walked its
    uneven light through green and blue and left a blotch (takes of 2026-12-14). Weight = how far a pixel's a* sits below skin's,
    blurred; skin brightness only (the dark hair and the navy jacket are left alone)."""
    lab = cv2.cvtColor(np.clip(rgb, 0, 1).astype(np.float32), cv2.COLOR_RGB2Lab)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    w = np.clip((10.0 - A) / 16.0, 0, 1) * np.clip((L - 18.0) / 12.0, 0, 1)
    w = cv2.GaussianBlur(w, (0, 0), 9)
    ta, tb = 6.0 + 16.0 * amt, 10.0 - 34.0 * amt              # amt 0 = plain skin shadow, 1 = a clear purple
    out = cv2.cvtColor(np.dstack([L, A * (1 - w) + ta * w, B * (1 - w) + tb * w]).astype(np.float32), cv2.COLOR_Lab2RGB)
    return np.clip(out, 0, 1)


def relight(rgb: Arr, a: Arr, wash: float, rim: float, gold_keep: float, cheek: float) -> Arr:
    """Purple light from the LEFT (the chart side; he stands on the right)."""
    h = a.shape[0]
    out = teal_to_purple(hsv_shift(rgb, gold_keep), cheek)
    lum = (out * np.array([0.30, 0.59, 0.11], np.float32)).sum(-1)
    soft = cv2.GaussianBlur(a, (0, 0), 28)
    gx, gy = cv2.Sobel(soft, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(soft, cv2.CV_32F, 0, 1, ksize=5)
    mag = np.sqrt(gx * gx + gy * gy) + 1e-6
    nx, ny = -gx / mag, -gy / mag
    facing = np.clip(-nx * 0.95 + ny * -0.30, 0, 1)
    inside = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    body = np.clip((np.arange(h, dtype=np.float32)[:, None] - BODY_Y) / 90.0, 0, 1)
    band = np.clip(1 - inside / 190.0, 0, 1) ** 1.6 * cv2.GaussianBlur(facing, (0, 0), 14) * (1 - 0.80 * body)
    k = (wash * band)[..., None]
    out = out * (1 - k) + (lum[..., None] * LIGHT[None, None, :] * 1.75) * k
    edge = np.clip(1 - inside / 34.0, 0, 1) ** 1.3 * cv2.GaussianBlur(facing, (0, 0), 6) * (1 - 0.45 * body)
    out = out + (rim * edge * (0.25 + 0.9 * lum))[..., None] * LIGHT[None, None, :]
    out *= np.array([0.975, 0.955, 1.0], np.float32)            # a breath of purple in the shadows
    fr = np.clip((0.75 - a) / 0.75, 0, 1)[..., None] * 0.65      # half-transparent hair takes the glow, not the old gold
    out = out * (1 - fr) + (0.35 + lum[..., None]) * LIGHT[None, None, :] * 0.8 * fr
    hsv = cv2.cvtColor(np.clip(out, 0, 1), cv2.COLOR_RGB2HSV)    # the navy jacket keeps its navy
    purple = np.clip((hsv[..., 0] - 245) / 15, 0, 1) * np.clip((305 - hsv[..., 0]) / 15, 0, 1)
    hsv[..., 1] *= 1 - 0.45 * purple * body
    return np.clip(cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB), 0, 1)


# ---------------------------------------------------------------- plate, grid, chart, badge, words
def background(purple_amt: float) -> Arr:
    """The Pieverse plate: flat charcoal (36, 32, 33), lifting to grey at the bottom left, five faint grid lines over the
    chart; here with soft Solana purple pools under the chart and behind him."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bg = np.empty((H, W, 3), np.float32)
    bg[:] = (34, 30, 34)
    lift = np.exp(-(((xx - 0) / 900) ** 2 + ((yy - H) / 520) ** 2))
    bg += lift[..., None] * np.array([46, 42, 50], np.float32)
    for cx, cy, rx, ry, amt in [(480, 520, 640, 420, 1.0), (1500, 420, 520, 520, 0.55), (1050, 140, 420, 260, 0.35)]:
        g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
        bg += g[..., None] * (PURPLE * 0.11 * purple_amt * amt)[None, None, :]
    for y in (175, 307, 438, 568, 700):                          # the grid rows, measured on the Pieverse thumbnail
        bg[y:y + 2, 68:885] += np.array([22, 20, 26], np.float32)
    vig = 1 - 0.30 * np.clip((((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.78)) ** 2), 0, 1.6)
    return np.clip(bg * vig[..., None], 0, 255)


def chart(img: Arr, pts: list[tuple[int, int]], dot: tuple[int, int, int]) -> Arr:
    big = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(big)
    p = [(x * SS, y * SS) for x, y in pts]
    d.line(p, fill=255, width=9 * SS, joint="curve")
    m = np.asarray(big.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
    glow = cv2.GaussianBlur(m, (0, 0), 7) * 0.70 + cv2.GaussianBlur(m, (0, 0), 22) * 0.70 + cv2.GaussianBlur(m, (0, 0), 60) * 0.60
    x0, x1 = pts[0][0], pts[-1][0]
    col = grad((np.arange(W, dtype=np.float32) - x0) / (x1 - x0))[None, :, :]   # the logo gradient along the line
    img = img + glow[..., None] * col * 0.75
    img = img * (1 - m[..., None]) + col * m[..., None]
    core = cv2.erode(m, np.ones((3, 3), np.uint8))
    img = img * (1 - 0.45 * core[..., None]) + 255.0 * 0.45 * core[..., None]
    x, y, r = dot                                                   # the white dot the Pieverse line ends on
    disc = np.zeros((H, W), np.float32)
    cv2.circle(disc, (x, y), r, 1.0, -1, cv2.LINE_AA)
    img = img + cv2.GaussianBlur(disc, (0, 0), 10)[..., None] * 120
    return img * (1 - disc[..., None]) + 255.0 * disc[..., None]


def logomark() -> tuple[Arr, Arr]:
    """The colour mark off its black square: alpha = the brightest channel (the mark's colours all run near 255 in one
    channel), colour = rgb / alpha. Cropped to the mark."""
    im = np.asarray(Image.open(REFS / "solana-logomark-tokenlist.png").convert("RGB")).astype(np.float32) / 255.0
    a = np.clip(im.max(-1) / 0.98, 0, 1)
    ys, xs = np.where(a > 0.05)
    im, a = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1], a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    rgb = np.clip(im / np.maximum(a[..., None], 1e-3), 0, 1)
    return rgb, a


def badge(img: Arr, cx: int, cy: int, r: int, kind: str) -> Arr:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    disc = np.clip(r - dist + 0.5, 0, 1)
    ring = np.exp(-np.clip(dist - r, 0, None) / 26.0) * (dist > r - 1)
    img = img + (ring * 0.85)[..., None] * (grad(np.clip((xx - (cx - r)) / (2 * r), 0, 1)) * 0.9)
    fill = np.array([250, 250, 250] if kind == "white" else [8, 6, 12], np.float32)
    img = img * (1 - disc[..., None]) + fill * disc[..., None]
    rgb, a = logomark()
    mw = int(round(r * 1.18))
    mh = int(round(a.shape[0] * mw / a.shape[1]))
    rgb = cv2.resize(rgb, (mw, mh), interpolation=cv2.INTER_AREA)
    a = cv2.resize(a, (mw, mh), interpolation=cv2.INTER_AREA)
    x0, y0 = int(cx - mw / 2), int(cy - mh / 2)
    sub = img[y0:y0 + mh, x0:x0 + mw]
    img[y0:y0 + mh, x0:x0 + mw] = sub * (1 - a[..., None]) + rgb * 255.0 * a[..., None]
    return img


def words(img: Arr, lines: list[tuple[str, int, int, int, str]]) -> Arr:
    """Heavy ITALIC words (Montserrat Black Italic), each line white or in the logo gradient, with the reference's soft
    drop shadow. lines = [(text, size, x_left, baseline, 'white' | 'grad')]."""
    for text, size, x, y, fill in lines:
        big = Image.new("L", (W * SS, H * SS), 0)
        d = ImageDraw.Draw(big)
        f = font(size * SS)
        d.text((x * SS, y * SS), text, font=f, fill=255, anchor="ls")
        bx = d.textbbox((x * SS, y * SS), text, font=f, anchor="ls")
        m = np.asarray(big.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0
        shadow = cv2.GaussianBlur(np.roll(m, 8, axis=0), (0, 0), 10) * 0.80
        img = img * (1 - np.clip(shadow, 0, 0.85)[..., None])
        if fill == "grad":
            x0, x1 = bx[0] / SS, bx[2] / SS
            col = grad((np.arange(W, dtype=np.float32) - x0) / max(1.0, x1 - x0))[None, :, :]
            img = img + cv2.GaussianBlur(m, (0, 0), 14)[..., None] * col * 0.55
        else:
            col = np.full((1, W, 3), 255.0, np.float32)
        img = img * (1 - m[..., None]) + col * m[..., None]
        print(f"  '{text}': x {bx[0] / SS:.0f}-{bx[2] / SS:.0f}, y {bx[1] / SS:.0f}-{bx[3] / SS:.0f}")
    return img


# ---------------------------------------------------------------- takes
# the Pieverse line's shape, x2 for 1920: flat and noisy, a first jump, two bumps, a run up to a spike, a dip, a last spike
PTS = [(68, 650), (82, 600), (96, 622), (112, 572), (124, 560), (138, 612), (160, 588), (178, 520), (190, 490), (204, 560),
       (226, 548), (250, 578), (276, 590), (300, 570), (330, 560), (360, 568), (396, 556), (402, 470), (414, 520),
       (440, 548), (470, 520), (488, 468), (504, 540), (530, 528), (560, 526), (590, 520), (622, 512), (650, 470),
       (680, 446), (706, 408), (726, 380), (744, 356), (760, 228), (776, 300), (800, 380), (826, 420), (846, 432),
       (860, 398), (872, 300), (878, 176)]
DOT = (884, 272, 14)
TEXT = [("IT'S HAPPENING", 92, 66, 836, "white"), ("NOW", 252, 58, 1034, "grad")]   # the Pieverse words end at x ~855
TAKE = {
    "A": dict(badge="black", light=dict(wash=0.42, rim=0.60, gold_keep=0.62, cheek=0.55), purple=1.0),
    "B": dict(badge="white", light=dict(wash=0.42, rim=0.60, gold_keep=0.62, cheek=0.55), purple=1.0),
    "C": dict(badge="black", light=dict(wash=0.64, rim=0.88, gold_keep=0.55, cheek=0.85), purple=1.6),
    "D": dict(badge="white", light=dict(wash=0.64, rim=0.88, gold_keep=0.55, cheek=0.85), purple=1.6),
}


def build(name: str, cfg: dict[str, Any]) -> None:
    print(f"take {name}:")
    rgb, a = load_cut()
    rgb = relight(rgb, a, **cfg["light"])
    s = 0.735                                    # him on the right, where he stands in the Pieverse thumbnail
    ph, pw = a.shape
    nw, nh = int(round(pw * s)), int(round(ph * s))
    prem = cv2.resize(np.dstack([rgb * a[..., None], a]), (nw, nh), interpolation=cv2.INTER_AREA)
    ox, oy = int(round(1490 - 985 * s)), int(round(34 - 30 * s))     # 985 / 30 = his face centre line / hair top in the cut
    person = np.zeros((H, W, 4), np.float32)
    x0, y0, x1, y1 = max(ox, 0), max(oy, 0), min(ox + nw, W), min(oy + nh, H)
    person[y0:y1, x0:x1] = prem[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    pa = person[..., 3]

    img = background(cfg["purple"])
    img = chart(img, PTS, DOT)
    img = badge(img, 285, 290, 140, cfg["badge"])
    halo = cv2.GaussianBlur(pa, (0, 0), 16) * 0.55 + cv2.GaussianBlur(pa, (0, 0), 46) * 0.45   # the purple glow behind him
    ramp = np.linspace(1.0, 0.45, W, dtype=np.float32)[None, :]
    img = img + (halo * ramp * (1 - pa))[..., None] * PURPLE[None, None, :] * (0.50 + 0.12 * cfg["purple"])
    img = img * (1 - 0.35 * cv2.GaussianBlur(pa, (0, 0), 6) * (1 - pa))[..., None]
    img = img * (1 - pa[..., None]) + person[..., :3] * 255.0
    img = words(img, TEXT)

    out = Image.fromarray(np.clip(img + 0.5, 0, 255).astype(np.uint8), "RGB")
    TAKES.mkdir(exist_ok=True)
    out.save(TAKES / f"take-{name}.png")
    q = 94
    while True:
        out.save(TAKES / f"take-{name}-1920.jpg", quality=q, subsampling=0)
        if (TAKES / f"take-{name}-1920.jpg").stat().st_size < 1_900_000 or q < 80:
            break
        q -= 3


def sheet(names: list[str]) -> None:
    f = ImageFont.truetype(r"C:/Windows/Fonts/arialbd.ttf", 30)
    rows = (len(names) + 1) // 2
    sh = Image.new("RGB", (960 * 2 + 12, 540 * rows + 12 * (rows - 1)), (60, 60, 60))
    for i, n in enumerate(names):
        im = Image.open(TAKES / f"take-{n}.png").resize((960, 540), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 64, 46], fill=(0, 0, 0))
        d.text((18, 6), n, font=f, fill=(255, 255, 0))
        sh.paste(im, ((i % 2) * 972, (i // 2) * 552))
    sh.save(TAKES / "takes-sheet.jpg", quality=90)


if __name__ == "__main__":
    names = [n for n in sys.argv[1:] if n in TAKE] or list(TAKE)
    for n in names:
        build(n, TAKE[n])
    sheet(sorted(p.stem[5:] for p in TAKES.glob("take-?.png")))
