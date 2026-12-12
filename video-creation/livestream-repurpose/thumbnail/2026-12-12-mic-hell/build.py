"""Thumbnail "Best cryptos to buy a new microphone" (2026-12-12, the "mic hell" stream).

assets/frame.png   = the recording at 13.5 s (2026-12-12 10-13-54.mkv): brows down, teeth bared, mic in hand,
                     looking at the lens. Picked off a contact sheet of 8 fps over 6-18 s (sharpest + fiercest).
assets/cut.png     = thumb_kit.cut_person(frame) (isnet-general-use).
assets/example.jpg = the "Alt Coins $20 to $200k" stream thumbnail (IcmGZSkTpsQ, maxresdefault): its violet fireball with
                     the "?" is lifted as is (alpha by how far a pixel is from the blue wall behind it).
Background         = ../plates/blue.png. Headline styled after peach/build.py (peach word, gold, green with glow).
"""
import os
import sys
from typing import Any

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
from look import look  # noqa: E402
from thumb_kit import GOLD_BOT, GOLD_MID, GOLD_TOP, HEADLINE_FONT, H, W, export  # noqa: E402

def A(*p: str) -> str:
    return os.path.join(HERE, 'assets', *p)

Arr = Any   # numpy image arrays (cv2 / PIL round trips)
Img = Any   # PIL images (the type check runs without Pillow installed)
Color = tuple[int, int, int]


def scaled(mask: Img, k: float) -> Img:
    """An L mask times k."""
    def f(v: int) -> int:
        return int(v * k)
    return Image.eval(mask, f)


# ---- Mike ----------------------------------------------------------------------------------------------------------
SCALE, DX, DY, TILT = 1.16, 400, 46, -4.0
AI_PLACE = (1.04, 330, 78, -4.0)                     # the ChatGPT take: scale, dx, dy, tilt          # scaled about the bottom-right corner, then shifted; tilt deg CCW

# ---- headline (Peach style, turned like the Peach line) ------------------------------------------------------------
ANGLE = 4.0
PEACH_TOP, PEACH_BOT = (255, 200, 160), (255, 150, 106)
GREEN = (22, 244, 75)
LINES = [  # text, style, size, baseline origin (canvas px)
    ('BEST CRYPTOS', 'peach', 150, (48, 205)),
    ('TO BUY A NEW', 'gold', 140, (60, 380)),
    ('Microphone', 'green', 168, (52, 572)),
]

# ---- fireball (example px, 1280x720) -------------------------------------------------------------------------------
FIRE_BOX = (0, 205, 300, 664)
FIRE_H, FIRE_X, FIRE_Y = 500, 14, 570              # canvas height, left, top


def layer_on(size: tuple[int, int], color: Color, mask: Img, opacity: float) -> Img:
    im = Image.new('RGBA', size, tuple(color) + (0,))
    im.putalpha(scaled(mask, opacity))
    return im


def mike(take: str) -> Img:
    if take == 'ai':      # ChatGPT edit of frame.png (ai-prompt.txt), cut with thumb_kit.cut_person
        person = Image.open(A('ai-take-1-cut.png')).convert('RGBA')
        sc, dx, dy, tilt = AI_PLACE
        return place(person, sc, dx, dy, tilt)
    rgb = np.array(Image.open(A('frame.png')).convert('RGB'))
    alpha = np.array(Image.open(A('cut.png')).split()[3]).astype(np.float32) / 255
    f, a = look(rgb, alpha)
    person = Image.fromarray((np.dstack([np.clip(f, 0, 1), a]) * 255).astype(np.uint8), 'RGBA')
    return place(person, SCALE, DX, DY, TILT)


def place(person: Img, scale: float, dx: int, dy: int, tilt: float) -> Img:
    person = person.rotate(tilt, resample=Image.BICUBIC, center=(1100, 1080))   # dy hides the lifted corner
    c = person.resize((round(W * scale), round(H * scale)), Image.LANCZOS)
    pad = c.width + abs(dx)
    big = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0))
    big.alpha_composite(c, (pad + W - c.width + dx, pad + H - c.height + dy))
    return big.crop((pad, pad, pad + W, pad + H))


def fireball() -> Img:
    ex = np.array(Image.open(A('example.jpg')).convert('RGB')).astype(np.float32)
    x0, y0, x1, y1 = FIRE_BOX
    crop = ex[y0:y1, x0:x1]
    # the wall behind it is dark blue/teal (R < ~45): the fire is violet-white, so R carries it
    r = crop[..., 0]
    g, b = crop[..., 1], crop[..., 2]
    alpha = np.clip((r - 38) / 70, 0, 1)
    alpha *= np.clip((b - r + 10) / 30, 0, 1)                           # violet / white only: the gold "$" is out
    alpha *= np.clip((r - g + 60) / 40, 0, 1)                           # the green "Alt Coins" is out
    yy = np.arange(crop.shape[0])[:, None] / crop.shape[0]
    lum = crop.mean(-1)
    fade = np.clip((0.99 - yy) / 0.12, 0, 1) ** 1.5
    alpha *= np.maximum(fade, np.clip((lum - 150) / 50, 0, 1))         # the white "?" is kept whole                           # fade out above the ledge in the example
    xx = np.arange(crop.shape[1])[None, :] / crop.shape[1]
    alpha *= np.clip((0.99 - xx) / 0.08, 0, 1)
    bg = np.array([8, 45, 110], np.float32)
    col = np.clip((crop - bg * (1 - alpha[..., None])) / np.maximum(alpha[..., None], 1e-3), 0, 255)
    rgba = np.dstack([col, alpha * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA')
    s = FIRE_H / im.height
    im = im.resize((round(im.width * s), FIRE_H), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    glow = Image.new('RGBA', (W, H), (120, 70, 255, 0))
    ga = Image.new('L', (W, H), 0)
    ga.paste(im.split()[3], (FIRE_X, FIRE_Y))
    glow.putalpha(scaled(ga.filter(ImageFilter.GaussianBlur(40)), .7))
    layer.alpha_composite(glow)
    layer.alpha_composite(im, (FIRE_X, FIRE_Y))
    return layer


# ---- headline -----------------------------------------------------------------------------------------------------

def word_mask(text: str, size: int, origin: tuple[float, float]) -> Img:
    Z = 2
    font = ImageFont.truetype(HEADLINE_FONT, size * Z)
    ox, oy = origin[0] * Z, origin[1] * Z
    m = Image.new('L', (W * Z, H * Z), 0)
    ImageDraw.Draw(m).text((ox, oy), text, font=font, fill=255, anchor='ls')
    m = m.rotate(ANGLE, resample=Image.BICUBIC, center=(ox, oy))
    return m.resize((W, H), Image.LANCZOS)


def layer(mask: Img, color: Color, opacity: float = 1.0) -> Img:
    im = Image.new('RGBA', (W, H), tuple(color) + (0,))
    im.putalpha(scaled(mask, opacity))
    return im


def vgrad(mask: Img, stops: list[tuple[float, Color]]) -> Img:
    bb = mask.getbbox()
    t = np.clip((np.arange(H, dtype=np.float32) - bb[1]) / max(bb[3] - bb[1], 1), 0, 1)
    xs = [s for s, _ in stops]
    cols = np.stack([np.interp(t, xs, [c[k] for _, c in stops]) for k in range(3)], -1)[:, None, :]
    im = Image.fromarray(np.broadcast_to(cols, (H, W, 3)).astype(np.uint8)).convert('RGBA')
    im.putalpha(mask)
    return im


def dark_base(canvas: Img, txt: Img) -> None:
    canvas.alpha_composite(layer(ImageChops.offset(txt.filter(ImageFilter.MaxFilter(9)), 8, 12).filter(ImageFilter.GaussianBlur(14)), (0, 4, 20), .70))
    canvas.alpha_composite(layer(txt.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2.2)), (0, 2, 12), .90))
    canvas.alpha_composite(layer(ImageChops.offset(txt, 5, 7).filter(ImageFilter.GaussianBlur(1.6)), (0, 0, 6), .96))


def draw_line(canvas: Img, text: str, style: str, size: int, origin: tuple[float, float]) -> None:
    txt = word_mask(text, size, origin)
    print(f'{text!r}: bbox {txt.getbbox()}')
    if style == 'peach':
        dark_base(canvas, txt)
        canvas.alpha_composite(vgrad(txt, [(0, PEACH_TOP), (1, PEACH_BOT)]))
    elif style == 'gold':
        dark_base(canvas, txt)
        canvas.alpha_composite(vgrad(txt, [(0, GOLD_TOP), (.45, GOLD_MID), (1, GOLD_BOT)]))
    else:
        canvas.alpha_composite(layer(ImageChops.offset(txt, 7, 10).filter(ImageFilter.GaussianBlur(9)), (0, 10, 30), .55))
        canvas.alpha_composite(layer(txt.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(13)), (20, 235, 80), .50))
        canvas.alpha_composite(layer(txt.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.4)), (2, 96, 36), .85))
        canvas.alpha_composite(layer(txt, GREEN))
        lip = ImageChops.subtract(txt, txt.filter(ImageFilter.MinFilter(7))).filter(ImageFilter.GaussianBlur(1.0))
        canvas.alpha_composite(layer(ImageChops.multiply(lip, txt), (120, 255, 150), .55))


def build(take: str, out: str) -> None:
    canvas = Image.open(os.path.join(HERE, '..', 'plates', 'blue.png')).convert('RGBA').resize((W, H), Image.LANCZOS)
    canvas.alpha_composite(fireball())
    canvas.alpha_composite(mike(take))
    for text, style, size, origin in LINES:
        draw_line(canvas, text, style, size, origin)
    export(canvas, os.path.join(HERE, out))


if __name__ == '__main__':
    build('ai', 'thumbnail.jpg')          # Mike's notes 2026-12-12: hyper-real, green shirt, real sweat
    build('code', 'take-code-only.jpg')   # the same look done in code only (look.py), kept for comparison
