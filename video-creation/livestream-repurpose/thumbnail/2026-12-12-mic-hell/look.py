"""Mike's look for the mic-hell thumbnail (2026-12-12, take 2 after his notes): every step works on the FRAME
(assets/frame.png, 1920x1080) with the cut's alpha, before build.py places him.

1. teal off the face: the webcam lit his right cheek cyan; those pixels inside the face get the skin's hue.
2. a bright green shirt: the shirt (inside the cut, outside the face / hands / hair / mic) is re-coloured, its own
   shading kept as the brightness.
3. hyper-real grade: red-pushed, very saturated skin, strong local contrast (clarity) and fine detail.
4. sweat: no beads. A wet sheen (specular glints on the skin's own texture, densest on the forehead and temples)
   plus a few long drips running down the skin, drawn as thin glints with a darker wet line beside them.
5. clean edge: the colour of the outer edge band is replaced by the colour just inside it (no light halo from the
   wall behind his hair), and the alpha is choked a little.
"""
from typing import Any

import cv2
import numpy as np

Arr = Any

# the face (frame px): an ellipse around forehead, cheeks and chin, hair excluded by colour
FACE_C, FACE_AX = (1105, 520), (205, 300)
# drips (frame px): a polyline start point, length, sideways drift, width
DRIPS = [(1012, 330, 120, 6, 4.0), (1200, 360, 150, -8, 4.5), (948, 470, 110, 4, 3.5), (1268, 440, 140, -6, 4.0),
         (1080, 300, 70, 3, 3.0), (1236, 600, 80, -2, 3.5)]
NECK = [(950, 770), (1125, 755), (1095, 830), (1045, 895), (1000, 840)]   # the V of skin under the chin
SHIRT_GREEN = np.array([40, 215, 70], np.float32) / 255


def hsv_of(f: Arr) -> Arr:
    return cv2.cvtColor(np.clip(f, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV)   # H 0-360, S/V 0-1


def ellipse_mask(shape: tuple[int, int], c: tuple[int, int], ax: tuple[int, int], soft: float) -> Arr:
    m = np.zeros(shape, np.float32)
    cv2.ellipse(m, c, ax, 0, 0, 360, 1.0, -1)
    return cv2.GaussianBlur(m, (0, 0), soft)


def masks(f: Arr, alpha: Arr) -> tuple[Arr, Arr, Arr]:
    """face, skin, shirt (0-1 floats)."""
    hsv = hsv_of(f)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    face = ellipse_mask(alpha.shape, FACE_C, FACE_AX, 12) * alpha
    warm = ((h < 45) | (h > 330)) & (s > 0.12) & (v > 0.25)
    skin = cv2.GaussianBlur(warm.astype(np.float32), (0, 0), 2)
    near_skin = cv2.dilate(cv2.morphologyEx(warm.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), np.ones((11, 11), np.uint8)) > 0
    light = (v > 0.30) & ~near_skin
    neck = np.zeros(alpha.shape, np.uint8)
    cv2.fillPoly(neck, [np.array(NECK, np.int32)], 1)
    light &= neck == 0
    light[950:1010, 1290:1360] = False                 # the mic stand's chrome
    core = cv2.erode((alpha > 0.5).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(np.float32)
    shirt = light.astype(np.float32) * core * (1 - ellipse_mask(alpha.shape, FACE_C, (FACE_AX[0] + 25, FACE_AX[1] + 10), 6))
    shirt[:560] = 0                                   # nothing above the shoulders is shirt
    shirt = cv2.morphologyEx(shirt, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    shirt = cv2.GaussianBlur(shirt, (0, 0), 1.5)
    return face, skin, shirt


def fix_face_cast(f: Arr, face: Arr) -> Arr:
    """The cyan-lit cheek gets the chroma of his lit skin, through a smooth weight (no blocks)."""
    lab = cv2.cvtColor(np.clip(f, 0, 1).astype(np.float32), cv2.COLOR_RGB2LAB)
    a_, b_ = lab[..., 1], lab[..., 2]
    cool = np.clip((-a_ - b_ + 4) / 14, 0, 1) * face                    # green-blue side of neutral
    cool = cv2.GaussianBlur(cool, (0, 0), 9)
    ok = (face > 0.9) & (a_ > 8) & (b_ > 8)
    ta, tb = float(np.median(a_[ok])), float(np.median(b_[ok]))
    lab[..., 1] = a_ * (1 - cool) + ta * cool
    lab[..., 2] = b_ * (1 - cool) + tb * cool
    lab[..., 0] = lab[..., 0] * (1 + 0.12 * cool)                       # the shaded side was also dim
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)


def green_shirt(f: Arr, shirt: Arr) -> Arr:
    lum = f @ np.array([0.30, 0.55, 0.15], np.float32)
    lum = np.clip((lum - 0.18) / 0.62, 0, 1) ** 1.25                      # its folds and shading, contrast kept
    col = SHIRT_GREEN[None, None, :] * (0.18 + 0.95 * lum[..., None])
    col = np.clip(col + np.clip(lum - 0.85, 0, 1)[..., None] * 1.5, 0, 1)  # the brightest folds glint toward white
    w = shirt[..., None]
    return f * (1 - w) + col * w


def hyper_grade(f: Arr, skin: Arr) -> Arr:
    hsv = hsv_of(f)
    h = hsv[..., 0]
    k = skin * np.exp(-((((h + 180) % 360) - 180 - 15) / 30) ** 2)
    hsv[..., 0] = np.where(h > 180, h, h - 4 * k)                        # skin toward red
    hsv[..., 0] = np.mod(hsv[..., 0], 360)
    hsv[..., 1] = np.clip(hsv[..., 1] * (1 + 0.5 * k), 0, 1)
    f = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    f = f * (1 + 0.04 * k[..., None] * np.array([1.0, -0.6, -0.8], np.float32))
    lab = cv2.cvtColor(np.clip(f, 0, 1), cv2.COLOR_RGB2LAB)                 # lum_l 0-100
    lum_l = lab[..., 0]
    big = cv2.GaussianBlur(lum_l, (0, 0), 25)
    lum_l = lum_l + (lum_l - big) * 0.45                                               # clarity: every fold and frown line pops
    mid = cv2.GaussianBlur(lum_l, (0, 0), 4)
    lum_l = lum_l + (lum_l - mid) * 0.35
    fine = cv2.GaussianBlur(lum_l, (0, 0), 1.2)
    lum_l = lum_l + (lum_l - fine) * 0.45
    lab[..., 0] = np.clip(lum_l, 0, 100)
    f = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    return np.clip((f - 0.5) * 1.08 + 0.5, 0, 1)


def sweat(f: Arr, face: Arr, skin: Arr, seed: int = 7) -> Arr:
    """A wet sheen + drips. Specular = the skin's own small bright bumps (high-pass), pushed to white where the face
    catches light, so it follows his pores instead of sitting on top as shapes."""
    rng = np.random.default_rng(seed)
    hh, ww = face.shape
    lum = f @ np.array([0.3, 0.59, 0.11], np.float32)
    hp = lum - cv2.GaussianBlur(lum, (0, 0), 2.5)
    zone = face * skin
    fore = ellipse_mask((hh, ww), (1110, 370), (170, 90), 25)
    temples = ellipse_mask((hh, ww), (955, 500), (40, 90), 20) + ellipse_mask((hh, ww), (1262, 470), (40, 90), 20)
    nose = ellipse_mask((hh, ww), (1090, 590), (40, 55), 12)
    wet = np.clip(0.35 + fore + 0.8 * temples + 0.7 * nose, 0, 1.6) * zone
    noise = cv2.GaussianBlur(rng.random((hh, ww)).astype(np.float32), (0, 0), 1.3)
    noise = np.clip((noise - noise.mean()) / noise.std(), 0, None)
    glint = np.clip(hp * 12, 0, 1) ** 2 * wet * 0.9 + 0 * noise
    f = f * (1 - 0.06 * wet[..., None]) + 0.0                              # wet skin reads a touch darker / richer
    spec = cv2.GaussianBlur(glint, (0, 0), 0.6)[..., None]
    f = f + spec * np.array([1.0, 0.98, 0.94], np.float32) * 0.9
    f = drips(f, zone)
    return np.clip(f, 0, 1)


def drips(f: Arr, zone: Arr) -> Arr:
    hh, ww = zone.shape
    Z = 3
    line_hi = np.zeros((hh * Z, ww * Z), np.float32)
    line_dk = np.zeros_like(line_hi)
    bulb = np.zeros_like(line_hi)
    for (x, y, length, drift, width) in DRIPS:
        pts = []
        for i in range(41):
            t = i / 40
            px = x + drift * t ** 1.5 + 1.5 * np.sin(t * 7 + x)
            py = y + length * t
            pts.append((px * Z, py * Z))
        p = np.array(pts, np.float32)
        for i in range(40):
            t = i / 40
            wdt = width * (0.45 + 0.55 * t) * Z
            a, b = p[i], p[i + 1]
            cv2.line(line_dk, (int(a[0] + wdt * .5), int(a[1])), (int(b[0] + wdt * .5), int(b[1])), 0.55, max(1, int(wdt * .7)), cv2.LINE_AA)
            cv2.line(line_hi, (int(a[0] - wdt * .25), int(a[1])), (int(b[0] - wdt * .25), int(b[1])), 0.35 + 0.35 * t, max(1, int(wdt * .35)), cv2.LINE_AA)
        ex, ey = p[-1]
        bw = width * 1.25 * Z
        cv2.ellipse(line_dk, (int(ex + bw * .3), int(ey + bw * .5)), (int(bw * .9), int(bw * 1.25)), 0, 0, 360, 0.6, -1, cv2.LINE_AA)
        cv2.ellipse(bulb, (int(ex - bw * .25), int(ey - bw * .1)), (max(1, int(bw * .3)), int(bw * .75)), -10, 0, 360, 1.0, -1, cv2.LINE_AA)
    def down(m: Arr, s: float) -> Arr:
        return cv2.resize(cv2.GaussianBlur(m, (0, 0), s), (ww, hh), interpolation=cv2.INTER_AREA) * zone
    dk = down(line_dk, 2.0)
    hi = down(line_hi, 1.6)
    bl = down(bulb, 1.0)
    f = f * (1 - 0.30 * dk[..., None] * np.array([0.6, 1.0, 1.0], np.float32))   # wet line: darker, redder
    f = f + (hi * 0.7 + bl * 0.8)[..., None]
    return f


def clean_edge(f: Arr, alpha: Arr) -> tuple[Arr, Arr]:
    a = cv2.erode(alpha, np.ones((7, 7), np.uint8))
    a = cv2.GaussianBlur(a, (0, 0), 1.2)
    core = (cv2.erode(alpha, np.ones((17, 17), np.uint8)) > 0.98).astype(np.float32)
    num = cv2.GaussianBlur(f * core[..., None], (0, 0), 6)
    den = cv2.GaussianBlur(core, (0, 0), 6)[..., None]
    inside = num / np.maximum(den, 1e-4)
    band = np.clip(1 - core, 0, 1)[..., None] * (den > 0.02)
    f = f * (1 - band) + inside * band
    return f, a


def look(rgb: Arr, alpha: Arr) -> tuple[Arr, Arr]:
    """rgb uint8 frame, alpha 0-1 -> (rgb 0-1 float, alpha 0-1)."""
    f = rgb.astype(np.float32) / 255
    f = f * np.array([1.08, 0.97, 0.95], np.float32)
    face, skin, shirt = masks(np.clip(f, 0, 1), alpha)
    f = fix_face_cast(f, face)
    f = green_shirt(f, shirt)
    _, skin, _ = masks(np.clip(f, 0, 1), alpha)
    f = hyper_grade(f, skin * (1 - shirt))
    f = sweat(f, face, skin)
    return clean_edge(f, alpha)
