"""Thumbnail "Alt Coins / $20 to $200k" (2026-12-01): a re-edit of 2026-11-19-token-reveal (the stream DXbeSMQg1Ps,
"Token reveal / my new 200x"), built from that build's own pieces, never from YouTube's re-compressed copy of the result.

From ../2026-11-19-token-reveal (imported by path, as TR):
  assets/plate.png          the scene with the old headline, the glass and the flame's K taken out
  recolor_fire, fire_question  the indigo flame with the "?" (unchanged: Mike named only the coin)
  the coin                  same ellipse, tilt, reeded edge, raised rim, gradient and finger shadows as TR.coin_rgba
  peach.green_word          the green tilted headline, fed a new line
Here:
  assets/evaa-logo.png      EVAA's logo (its X profile picture, 400x400: white "E" bars on (52, 0, 236) violet), the same
                            file the 11-21 coin used. Its white mark replaces the "?" on the coin, embossed the same way.
  source.jpg                the published "Token reveal" thumbnail (reference only).
Three changes: the coin's "?" -> the EVAA mark; "Token reveal" -> "Alt Coins"; "my new" / "200x" -> "$20 to" / "$200k".
Run:  python build.py   ->  thumbnail.jpg
All coordinates below are SOURCE px (1280x720) unless they say canvas.
"""
import importlib.util
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from thumb_kit import GOLD_BOT, GOLD_MID, GOLD_TOP, HEADLINE_FONT, OUTLINE, H, W, export  # noqa: E402

_spec = importlib.util.spec_from_file_location('tr_build', os.path.join(ROOT, '2026-11-19-token-reveal', 'build.py'))
TR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TR)
peach = TR.peach

A = lambda *p: os.path.join(HERE, 'assets', *p)
K = W / 1280.0

# ---- headline -------------------------------------------------------------------------------------------------------
GREEN_LINE = dict(text='Alt Coins', size=150, angle=5.5, origin=(42.0, 205.0))
# the gold pair, each line centred on GOLD_CX (between the flame and the coin)
GOLD_CX = 478
GOLD_LINES = [dict(text='$20 to', size=96, base=280), dict(text='$200k', size=136, base=410)]

COIN = TR.COIN
LOGO_H = .96                                           # the mark's height, in face semi-axes (ry); the "?" was 1.02
LOGO_DX = 20                                           # the mark sits a touch right of the face centre, so his
                                                       # fingertips hide less of the bars' notched left ends


# ---- the EVAA mark --------------------------------------------------------------------------------------------------

def evaa_polys():
    """The logo's white mark as polygons (logo px): its three bars traced on an 8x upscale and simplified to straight
    edges, so the mark is redrawn clean at any size (an upscaled 400 px bitmap left stair-steps on the slanted edges)."""
    lg = np.array(Image.open(A('evaa-logo.png')).convert('RGB')).astype(np.float32)
    al = np.clip((lg.min(-1) - 40) / 170, 0, 1)                            # violet ground ~0, white mark ~255
    up = cv2.resize(al, None, fx=8, fy=8, interpolation=cv2.INTER_CUBIC)
    cs, _ = cv2.findContours((up > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    return [cv2.approxPolyDP(c, 8.0, True)[:, 0, :].astype(np.float32) / 8 for c in cs]


def evaa_mask(big, cx, cy, height):
    """The mark as an L mask on a `big` canvas, centred on (cx, cy), `height` px tall (canvas units)."""
    polys = evaa_polys()
    pts = np.concatenate(polys)
    (x0, y0), (x1, y1) = pts.min(0), pts.max(0)
    k = height / (y1 - y0)
    m = Image.new('L', big, 0)
    d = ImageDraw.Draw(m)
    for p in polys:
        d.polygon([(cx + (x - (x0 + x1) / 2) * k, cy + (y - (y0 + y1) / 2) * k) for x, y in p], fill=255)
    return m


# ---- the coin: TR.coin_rgba with the EVAA mark in place of the "?" ---------------------------------------------------

def coin_rgba():
    Z = 4
    cx, cy = COIN['cx'] * K * Z, COIN['cy'] * K * Z
    rx, ry, e = COIN['rx'] * K * Z, COIN['ry'] * K * Z, COIN['edge'] * K * Z
    big = (W * Z, H * Z)
    lay = TR.peach_layer

    def ell(dx, sx, sy):
        m = Image.new('L', big, 0)
        ImageDraw.Draw(m).ellipse((cx + dx - sx, cy - sy, cx + dx + sx, cy + sy), fill=255)
        return m

    out = Image.new('RGBA', big, (0, 0, 0, 0))
    side = Image.new('L', big, 0)
    sd = ImageDraw.Draw(side)
    for i in range(int(e) + 1):
        sd.ellipse((cx + i - rx, cy - ry, cx + i + rx, cy + ry), fill=255)
    side_rgb = Image.new('RGBA', big, (30, 4, 150, 255))
    reed = Image.new('RGBA', big, (0, 0, 0, 0))
    rd = ImageDraw.Draw(reed)
    for k in range(-60, 61):
        t = k / 60.0
        y = cy + ry * np.sin(t * np.pi / 2)
        x0 = cx + rx * np.cos(t * np.pi / 2)
        rd.line((x0, y, x0 + e, y), fill=(14, 0, 90, 150) if k % 2 else (90, 60, 230, 110), width=max(2, int(Z * 1.5)))
    side_rgb.putalpha(side)
    out.alpha_composite(side_rgb)
    reed.putalpha(ImageChops.multiply(reed.getchannel('A'), side))
    out.alpha_composite(reed)

    face = ell(0, rx, ry)
    h, w = big[1], big[0]
    gy, gx = np.mgrid[0:h:8, 0:w:8].astype(np.float32)
    t = np.clip(((gx * 8 - (cx - rx)) / (2 * rx)) * .45 + ((gy * 8 - (cy - ry)) / (2 * ry)) * .55, 0, 1)
    top, mid, bot = np.array([118, 78, 255.]), TR.INDIGO, np.array([26, 0, 128.])
    col = np.where(t[..., None] < .5, top + (mid - top) * (t[..., None] / .5), mid + (bot - mid) * ((t[..., None] - .5) / .5))
    grad = Image.fromarray(col.astype(np.uint8)).resize(big, Image.BILINEAR).convert('RGBA')
    grad.putalpha(face)
    out.alpha_composite(grad)
    rw = .085
    inner = ell(0, rx * (1 - rw), ry * (1 - rw))
    ring = ImageChops.subtract(face, inner)
    c0, c1, c2 = np.array([200, 185, 255.]), np.array([120, 90, 250.]), np.array([48, 14, 170.])
    rcol = np.where(t[..., None] < .5, c0 + (c1 - c0) * (t[..., None] / .5), c1 + (c2 - c1) * ((t[..., None] - .5) / .5))
    rimg = Image.fromarray(rcol.astype(np.uint8)).resize(big, Image.BILINEAR).convert('RGBA')
    rimg.putalpha(ring)
    out.alpha_composite(rimg)
    bevel = ImageChops.subtract(inner, ell(0, rx * (1 - rw) - 3 * Z, ry * (1 - rw) - 3 * Z))
    out.alpha_composite(lay(bevel, (16, 0, 80), .85, big))
    ir = ImageChops.subtract(ell(0, rx * .80, ry * .80), ell(0, rx * .80 - 2.5 * Z, ry * .80 - 2.5 * Z))
    out.alpha_composite(lay(ir, (170, 150, 255), .55, big))

    # the EVAA mark: white, embossed (dark shadow down-right, lavender lip up-left), squeezed to the face's aspect
    q = evaa_mask(big, cx, cy, ry * LOGO_H)
    sqx = rx / ry
    q = q.transform(big, Image.AFFINE, (1 / sqx, 0, cx - cx / sqx, 0, 1, 0), resample=Image.BICUBIC)
    q = ImageChops.offset(q, round(LOGO_DX * K * Z), 0)
    out.alpha_composite(lay(ImageChops.offset(q, int(5 * Z), int(7 * Z)).filter(ImageFilter.GaussianBlur(4 * Z)), (8, 0, 50), .75, big))
    out.alpha_composite(lay(ImageChops.offset(q, int(-2 * Z), int(-2 * Z)), (190, 175, 255), 1.0, big))
    qg = np.linspace(0, 1, h // 8, dtype=np.float32)[:, None, None]
    qcol = np.array([255, 255, 255.]) * (1 - qg) + np.array([222, 214, 255.]) * qg
    qf = Image.fromarray(np.broadcast_to(qcol, (h // 8, w // 8, 3)).astype(np.uint8)).resize(big, Image.BILINEAR).convert('RGBA')
    qf.putalpha(q)
    out.alpha_composite(qf)

    spec = ell(-rx * .28, rx * .55, ry * .42).filter(ImageFilter.GaussianBlur(rx * .25))
    spec = ImageChops.multiply(spec, inner)
    out.alpha_composite(lay(spec.filter(ImageFilter.GaussianBlur(10 * Z)), (255, 255, 255), .28, big))

    out = out.rotate(COIN['tilt'], resample=Image.BICUBIC, center=(cx, cy))
    out = out.resize((W, H), Image.LANCZOS)
    return np.array(out).astype(np.float32)


# ---- gold words, centred on GOLD_CX (TR.gold_lines' look) -----------------------------------------------------------

def gold_lines(canvas):
    for ln in GOLD_LINES:
        font = ImageFont.truetype(HEADLINE_FONT, round(ln['size'] * K))
        txt = Image.new('L', (W, H), 0)
        stroke = Image.new('L', (W, H), 0)
        org = (GOLD_CX * K, ln['base'] * K)
        ImageDraw.Draw(txt).text(org, ln['text'], font=font, fill=255, anchor='ms')
        ImageDraw.Draw(stroke).text(org, ln['text'], font=font, fill=255, anchor='ms', stroke_width=6, stroke_fill=255)
        bb = txt.getbbox()
        print(f"{ln['text']!r}: x {bb[0] / K:.0f}-{bb[2] / K:.0f}, y {bb[1] / K:.0f}-{bb[3] / K:.0f} (source px)")
        y1, y2 = bb[1], bb[3]
        t = np.clip((np.arange(H, dtype=np.float32) - y1) / max(y2 - y1, 1), 0, 1)
        c0, c1, c2 = (np.array(c, np.float32) for c in (GOLD_TOP, GOLD_MID, GOLD_BOT))
        col = np.where((t < .45)[:, None], c0 + (c1 - c0) * (t / .45)[:, None], c1 + (c2 - c1) * ((t - .45) / .55)[:, None])
        fill = Image.fromarray(np.broadcast_to(col[:, None, :], (H, W, 3)).astype(np.uint8)).convert('RGBA')
        fill.putalpha(txt)
        canvas.alpha_composite(peach._layer(stroke.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)), (0, 0, 0), .85))
        canvas.alpha_composite(peach._layer(ImageChops.offset(stroke, 6, 9).filter(ImageFilter.GaussianBlur(3)), (0, 0, 0), .85))
        canvas.alpha_composite(peach._layer(stroke, OUTLINE))
        canvas.alpha_composite(fill)


# ---- build ----------------------------------------------------------------------------------------------------------

def build():
    plate = TR.rgb(os.path.join(ROOT, '2026-11-19-token-reveal', 'assets', 'plate.png'))
    orig = TR.rgb(TR.P('source.jpg'))
    matte = np.array(Image.open(TR.P('assets', 'hands-matte.png')).convert('L')).astype(np.float32) / 255

    a = TR.recolor_fire(plate)
    coin = coin_rgba()
    shift = lambda m, dx, dy: np.roll(np.roll(m, dy, 0), dx, 1)
    sh = .50 * cv2.GaussianBlur(shift(matte, 9, 12), (0, 0), 10) + .38 * cv2.GaussianBlur(shift(matte, 3, 5), (0, 0), 3.5)
    coin[..., :3] *= (1 - np.clip(sh, 0, .72))[..., None]
    ca = coin[..., 3:4] / 255
    a = a * (1 - ca) + coin[..., :3] * ca
    a = a * (1 - matte[..., None]) + orig * matte[..., None]                     # fingers back in front
    canvas = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

    TR.fire_question(canvas)
    peach.green_word(canvas, **GREEN_LINE)
    gold_lines(canvas)
    export(canvas, os.path.join(HERE, 'thumbnail.jpg'))


if __name__ == '__main__':
    build()
