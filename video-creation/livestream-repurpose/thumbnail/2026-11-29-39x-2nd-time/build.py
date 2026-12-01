"""Thumbnail "39x for the 2nd time in a month" (2026-11-29): a re-edit of 2026-11-21-39x-while-everyone-cries (the stream
7GFhVr_-weQ "$EVAA $KAS $PIEVERSE - Best 100x Alts While The Market Bleeds"), built from that build's own pieces, never from
YouTube's re-compressed copy of the result.

From ../2026-11-21-39x-while-everyone-cries (imported by path, as PREV):
  source.jpg, assets/clean-plate.png   the red-dust bull scene with the old headline taken out
  assets/new-logo.png + logo_coin()    the violet "E" coin, rebuilt exactly as before
  white_headline()                     the white Impact headline, fed new lines
Here:
  assets/pip-og.png         Pieverse's own "Meet Pip" OG image (pieverse.io/images/og/meet-pip-og.png, 1200x630): Pip, the
                            Pieverse cat, a 3D render on a navy backdrop. Cut out by colour (cream on navy; rembg left dark
                            fringes and a half-transparent tail), the pedestal's gold ring below the feet left off.
  assets/donor-next-10x.jpg the "THE NEXT 10X" stream thumbnail (FjEKAfWxhko, maxres): the SAME bull scene in a grey grade,
                            with nothing in the bottom-left. Under the old Kaspa coin there was only a smear (the 11-21 build
                            filled the blue coin's hole low-res because the Kaspa coin covered all of it); Pip is narrower, so
                            that spot is rebuilt from the donor's real pixels, colour-mapped onto the red grade.
  assets/clean-plate.png    PREV's plate + that bottom-left patch (made once by make_plate, delete it to remake it).
Two changes: the headline, and the Kaspa coin bottom left -> Pip standing in the dirt.
Run:  python build.py   ->  thumbnail.jpg
"""
import importlib.util
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from thumb_kit import H, W, export  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    'prev_39x', os.path.join(os.path.dirname(HERE), '2026-11-21-39x-while-everyone-cries', 'build.py'))
PREV = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PREV)

A = lambda *p: os.path.join(HERE, 'assets', *p)
K = W / 1280.0                                   # source px -> canvas px

# The headline, in the source's layout: a long line 1 across the top, a shorter line 2 right-aligned under it. Line 2 at full
# size would start at x 427 and cut the bull's right horn tip (x <= 470, y 120-200 source px), so it is set a touch smaller
# and starts at ~x 486.
LINE1, LINE2 = '39X FOR THE 2ND TIME', 'IN A MONTH'
L2_SCALE = 0.86

# Pip, on the canvas: height (top of the ears -> bottom of the feet) and where the feet stand.
PIP_H = 520
PIP_CX = 205                                     # centre x of the body
PIP_FEET = 1024                                  # canvas y of the bottom of the feet (the dirt surface is ~y 900-960)
BURY = 18                                        # px of the feet hidden in the dirt
PIP_CROP = (735, 120, 995, 409)                  # Pip in pip-og.png, down to the bottom of the feet (the gold ring is below)


# ---- the plate: PREV's plate with the bottom-left rebuilt from the donor ----------------------------------------------

def register(donor, src):
    """Similarity transform donor -> source (SIFT on the shared background; CLAHE first, the grades differ)."""
    cl = cv2.createCLAHE(2.0, (8, 8))
    g1 = cl.apply(cv2.cvtColor(donor, cv2.COLOR_RGB2GRAY))
    g2 = cl.apply(cv2.cvtColor(src, cv2.COLOR_RGB2GRAY))
    sift = cv2.SIFT_create(6000)
    k1, d1 = sift.detectAndCompute(g1, None)
    k2, d2 = sift.detectAndCompute(g2, None)
    good = [m for m, n in cv2.BFMatcher().knnMatch(d1, d2, k=2) if m.distance < .7 * n.distance]
    p1 = np.float32([k1[m.queryIdx].pt for m in good])
    p2 = np.float32([k2[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    print(f'register: {int(inl.sum())} inliers of {len(good)}, scale {np.hypot(M[0, 0], M[1, 0]):.4f}, '
          f'shift ({M[0, 2]:.1f}, {M[1, 2]:.1f})')
    return M


def poly(rgb):
    x = rgb.reshape(-1, 3) / 255.0
    r, g, b = x[:, 0], x[:, 1], x[:, 2]
    return np.stack([np.ones_like(r), r, g, b, r * r, g * g, b * b, r * g, r * b, g * b, r * g * b], 1)


def make_plate(out):
    src = np.array(Image.open(PREV.A('clean-plate.png')).convert('RGB'))
    donor = np.array(Image.open(A('donor-next-10x.jpg')).convert('RGB'))
    M = register(donor, src)
    dw = cv2.warpAffine(donor, M, (src.shape[1], src.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    bm, _ = PREV.blue_coin()                                               # the blue "?" coin under the old Kaspa coin
    hole = cv2.dilate(bm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    # the donor's own clutter near the hole: its green Robinhood feather
    d = dw.astype(np.int16)
    feather = cv2.dilate(((d[..., 1] > d[..., 0] + 30) & (d[..., 1] > d[..., 2] + 30)).astype(np.uint8), np.ones((25, 25), np.uint8))
    ring = cv2.dilate(hole, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (161, 161))) - hole
    ring[:280] = 0
    ring[:, 470:] = 0
    ring[feather > 0] = 0

    # colour map donor -> source: a 2nd-order polynomial in RGB, fit on the clean ring around the hole
    sel = ring.reshape(-1) > 0
    X = poly(dw)
    coef, *_ = np.linalg.lstsq(X[sel], src.reshape(-1, 3)[sel].astype(np.float64), rcond=None)
    mapped = (X @ coef).reshape(src.shape)
    err = np.abs(mapped.reshape(-1, 3)[sel] - src.reshape(-1, 3)[sel]).mean(0)
    print('colour map: ring px', int(sel.sum()), 'mean abs error', err.round(1))
    # what the map misses, low-frequency only, carried into the hole by normalised convolution
    diff = (src.astype(np.float64) - mapped) * ring[..., None]
    wgt = cv2.GaussianBlur(ring.astype(np.float64), (0, 0), 30)
    corr = np.dstack([cv2.GaussianBlur(diff[..., c], (0, 0), 30) for c in range(3)]) / np.maximum(wgt, 1e-3)[..., None]
    corr *= np.clip(wgt / .05, 0, 1)[..., None]
    patch = np.clip(mapped + corr, 0, 255)

    m = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 3)[..., None]
    out_im = lift_old_shadow(np.clip(src * (1 - m) + patch * m, 0, 255))
    Image.fromarray(out_im.astype(np.uint8)).save(out)
    print('plate ->', out)


# The OLD headline's drop shadow ("BIGGEST BULL RUN", the source's line 1) runs as a dark band at source rows ~124-142 under
# where its letters were. The 11-21 plate left it (its mask stopped at row 132 over the horns, and the old 'CRIES' sat right
# under it); under the new, shorter line 1 it floats off below the text (Mike, 2026-11-29). It is lifted, not filled: per
# column, the haze's own brightness is ramped from row SH_A to row SH_B, and wherever the band is darker than that ramp it is
# brightened by the (smooth) ratio. The horn tips sit in the band and were darkened with it, so they get the same lift; they
# are only left out of the brightness estimate. Left of SH_X1 only: Mike's hair starts at ~x 862.
SH_A, SH_B, SH_X1 = 112, 158, 860
HORN_BOXES = [(170, 126, 208, 168), (438, 104, 480, 168)]          # x0, y0, x1, y1 source px: the two horn tips


def lift_old_shadow(a):
    a = a.astype(np.float64)
    L = a.mean(-1)
    w = np.ones_like(L)
    for x0, y0, x1, y1 in HORN_BOXES:
        w[y0:y1, x0:x1] = 0
    # the band is a row of blotches (one per old letter): its brightness is measured tight (3 x 2 px), so each blotch gets
    # its own lift, while the ramp's two anchor rows are measured wide (25 px), so no blotch sets them
    tight = lambda v: cv2.GaussianBlur(v, (0, 0), sigmaX=3, sigmaY=2)
    wide = lambda v: cv2.GaussianBlur(v, (0, 0), sigmaX=25, sigmaY=2)
    tw = tight(w)
    Ls = tight(L * w) / np.maximum(tw, 1e-3)                      # horns left out of the estimate
    Lw = wide(L * w) / np.maximum(wide(w), 1e-3)
    mid = lambda v: cv2.GaussianBlur(v, (0, 0), sigmaX=14, sigmaY=4)
    Lm = mid(L * w) / np.maximum(mid(w), 1e-3)                    # inside a horn box: the band around it, read wider
    k = np.clip(tw / .6, 0, 1)
    Ls = Ls * k + Lm * (1 - k)
    top, bot = Lw[SH_A], Lw[SH_B]
    t = ((np.arange(SH_A, SH_B + 1) - SH_A) / (SH_B - SH_A))[:, None]
    ramp = top[None, :] * (1 - t) + bot[None, :] * t
    gain = np.ones_like(L)
    gain[SH_A:SH_B + 1] = np.clip(ramp / np.maximum(Ls[SH_A:SH_B + 1], 1), 1, 1.8)
    gain[:, SH_X1:] = 1
    gain = cv2.GaussianBlur(gain, (0, 0), 1.5)
    gain[:, SH_X1 - 20:] = 1 + (gain[:, SH_X1 - 20:] - 1) * np.linspace(1, 0, gain.shape[1] - SH_X1 + 20)[None, :].clip(0, 1)
    print(f'old shadow lifted: max gain {gain.max():.2f}')
    return np.clip(a * gain[..., None], 0, 255)


# ---- Pip ----------------------------------------------------------------------------------------------------------

def pip_rgba():
    """Pip cut out of the OG image by colour: the navy backdrop has R <= 55, Pip's cream and shadows R >= 110. The lavender
    ear insides, eyes and mouth sit inside the silhouette, so the holes are filled. Upscaled 4x before the matte is made, so
    the edge is smooth at the size Pip is set."""
    im = Image.open(A('pip-og.png')).convert('RGB').crop(PIP_CROP)
    s = 4
    big = np.array(im.resize((im.width * s, im.height * s), Image.LANCZOS)).astype(np.float32)
    r, g, b = big[..., 0], big[..., 1], big[..., 2]
    soft = np.clip((r - 62) / 48, 0, 1)
    gold = (r > 180) & (g > 140) & (b < 125)
    hard = ((soft > .5) & ~gold).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard)
    body = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    cs, _ = cv2.findContours(body, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    filled = np.zeros_like(body)
    cv2.drawContours(filled, cs, -1, 1, -1)
    inner = cv2.erode(filled, np.ones((5, 5), np.uint8)).astype(np.float32)
    alpha = np.maximum(inner, soft * cv2.dilate(filled, np.ones((5, 5), np.uint8)))
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.0)
    # the feet: fade the last few rows, which pick up the pedestal's top
    hh = alpha.shape[0]
    alpha[hh - 3 * s:] *= np.linspace(1, 0, 3 * s)[:, None]
    # take the navy spill off the edge: un-premultiply against the backdrop colour
    bg = np.array([22, 36, 62], np.float32)
    a3 = np.clip(alpha, .02, 1)[..., None]
    rgb = np.clip((big - bg * (1 - a3)) / a3, 0, 255)
    rgb = np.where(alpha[..., None] > .02, rgb, 0)
    ys, xs = np.where(alpha > .05)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    out = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA').crop(box)
    print('pip cutout', out.size, '(4x of the OG crop)')
    return out


def pip_layer():
    """Pip on the canvas: sized, lit into the red dust (warm tint, a red rim from the haze, darker toward the ground), with a
    contact shadow under the feet."""
    p = pip_rgba()
    w = round(PIP_H * p.width / p.height)
    p = p.resize((w, PIP_H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    a = np.array(p).astype(np.float32)
    al = a[..., 3] / 255
    rgb = a[..., :3]
    # more form (the OG render is soft and flat at this size), then warm the cream toward the scene's light
    rgb = 255 * (rgb / 255) ** 1.3
    rgb *= np.array([1.03, .965, .92], np.float32)
    # rim: a thin edge band lit by the red haze, top left only (a full rim read as a pink sticker outline)
    core = cv2.erode((al > .5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32)
    rim = np.clip(al - cv2.GaussianBlur(core, (0, 0), 3), 0, 1)
    yy, xx = np.mgrid[0:PIP_H, 0:w].astype(np.float32)
    side = np.clip(1 - xx / w - .8 * (yy / PIP_H), 0, 1)
    rimc = np.array([240, 132, 100], np.float32)
    k = (rim * side * .35)[..., None]
    rgb = rgb * (1 - k) + rimc * k
    # darker toward the ground and the lower right (away from the light)
    shade = 1 - .30 * np.clip((yy / PIP_H - .5) / .5, 0, 1) - .08 * (xx / w)
    rgb *= shade[..., None]
    # the feet sink into the dirt: a ragged dirt line (clod-sized bumps) BURY px above the feet's bottom, the body darker
    # just above it (the coins were shaded toward the ground the same way)
    rng = np.random.default_rng(11)
    bumps = cv2.GaussianBlur(rng.normal(0, 1, (1, w)).astype(np.float32), (0, 0), 7)[0]
    bumps = bumps / (np.abs(bumps).max() + 1e-6) * 7
    line = PIP_H - BURY + bumps
    al = al * np.clip((line[None, :] - yy) / 2.5, 0, 1)
    rgb *= (1 - .45 * np.clip(1 - (line[None, :] - yy) / 40, 0, 1))[..., None]
    pip = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8), 'RGBA')

    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # contact shadow: a flat dark ellipse under the feet, then a softer wide one
    sh = Image.new('L', (W, H), 0)
    sa = np.array(sh).astype(np.float32)
    cx, cy = PIP_CX, PIP_FEET - BURY
    cv2.ellipse(sa, (cx, cy), (round(w * .40), 22), 0, 0, 360, 200, -1)
    sa = cv2.GaussianBlur(sa, (0, 0), 14)
    sb = np.zeros_like(sa)
    cv2.ellipse(sb, (cx + 18, cy + 4), (round(w * .58), 40), 0, 0, 360, 110, -1)
    sb = cv2.GaussianBlur(sb, (0, 0), 26)
    shadow = np.clip(np.maximum(sa, sb), 0, 255)
    sl = np.zeros((H, W, 4), np.uint8)
    sl[..., :3] = (40, 8, 4)
    sl[..., 3] = shadow.astype(np.uint8)
    layer.alpha_composite(Image.fromarray(sl, 'RGBA'))
    layer.alpha_composite(pip, (round(PIP_CX - w / 2), PIP_FEET - PIP_H))
    return layer


# ---- build ----------------------------------------------------------------------------------------------------------

def build():
    plate_path = A('clean-plate.png')
    if not os.path.exists(plate_path):
        make_plate(plate_path)
    a8 = np.array(Image.open(plate_path).convert('RGB').resize((W, H), Image.LANCZOS))

    # the green coin -> the violet logo coin, exactly as PREV built it
    mask, ell = PREV.old_coin()
    old = cv2.resize(mask, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.uint8)
    old = cv2.GaussianBlur(old.astype(np.float32), (0, 0), 1.6)
    clip = cv2.dilate((old > .5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32)
    clip = cv2.GaussianBlur(clip, (0, 0), 1.0)
    a8 = PREV.fill_hole(a8, cv2.dilate((old > .5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))))
    canvas = Image.fromarray(a8).convert('RGBA')
    coin = PREV.logo_coin(ell)
    low = np.array([np.where(old[:, x] > .5)[0].max() if (old[:, x] > .5).any() else -1 for x in range(W)], np.float32)
    low = cv2.GaussianBlur(low[None, :], (0, 0), 6)[0]
    yy = np.arange(H, dtype=np.float32)[:, None]
    shade = 1 - .55 * np.clip(1 - (low[None, :] - yy) / 150, 0, 1) * (low[None, :] > 0)
    coin[..., :3] *= shade[..., None]
    coin[..., 3] *= clip
    canvas.alpha_composite(Image.fromarray(np.clip(coin, 0, 255).astype(np.uint8), 'RGBA'))

    # bottom left: Pip in place of the Kaspa coin
    canvas.alpha_composite(pip_layer())

    PREV.LINE1, PREV.LINE2, PREV.L2_SCALE = LINE1, LINE2, L2_SCALE
    PREV.white_headline(canvas)
    export(canvas, os.path.join(HERE, 'thumbnail.jpg'))


if __name__ == '__main__':
    build()
