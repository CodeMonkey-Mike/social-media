"""Livestream thumbnail for the AI Engineering Simplified channel: the giant-word look on orange (Mike, 2027-01-01).

For the next stream: copy this file into the new stream's folder, change WORD, SUB and WORD_WIDTH, run it, open thumbnail.jpg.
Mike's cut-out is plates/ai-live-mike.png (full frame, already in position, kept on the machine, not in git).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WORD = "100"          # 3 or 4 characters: it stands BEHIND him
WORD_WIDTH = 1400     # 1400 = his head covers half the last character (fine for 0 or X); 1240 = it stays whole (G, S, R)
SUB = "PRs A WEEK"    # the rest of the hook, one line

HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[2] / "cache/fonts"
MONTSERRAT, MONO = FONTS / "Montserrat-Italic-VF.ttf", FONTS / "IBMPlexMono-SemiBold.ttf"
W, H = 1920, 1080
TOP, BOTTOM, DOTS = (255, 128, 30), (255, 84, 10), (200, 45, 0)
WHITE, BLACK, SHADE = (255, 255, 255), (15, 12, 10), (120, 25, 0)
WORD_HEIGHT, WORD_MIDDLE, SUB_BOX = 600, 463, (850, 110)   # the giant word is centred on WORD_MIDDLE


def ink(text, f):
    b = f.getbbox(text)
    return b[2] - b[0], b[3] - b[1], b[0], b[1]


def italic(size):
    f = ImageFont.truetype(str(MONTSERRAT), size)
    f.set_variation_by_axes([900])
    return f


def fit(text, box):
    """The largest heavy italic whose ink stays inside the box."""
    w, h, _, _ = ink(text, italic(200))
    return italic(int(min(200 * box[0] / w, 200 * box[1] / h)))


def put(c, text, f, x, y, fill):
    """Draw with the INK's top left at x, y."""
    _, _, ox, oy = ink(text, f)
    ImageDraw.Draw(c).text((x - ox, y - oy), text, font=f, fill=fill)


def background():
    """The orange gradient with print dots that grow toward the right edge."""
    yy, xx = np.mgrid[0:H, 0:W]
    t = np.clip(xx / W * .35 + yy / H * .65, 0, 1)[..., None]
    g = np.array(TOP) * (1 - t) + np.array(BOTTOM) * t + np.random.default_rng(1).normal(0, 1.2, (H, W, 1))
    c = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")
    cell = 30
    r = np.hypot(xx % cell - cell / 2, yy % cell - cell / 2)
    size = np.clip((xx / W - .35) * 1.2 + (yy / H - .5) * .5, 0, 1) * 15
    dots = Image.new("RGBA", (W, H), (*DOTS, 255))
    dots.putalpha(Image.fromarray((np.clip(size - r, 0, 1) * 130).astype(np.uint8)))
    c.alpha_composite(dots)
    return c


def tag(c, x=66, y=56):
    f = ImageFont.truetype(str(MONO), 44)
    w, h, _, _ = ink("LIVESTREAM", f)
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([x, y, x + w + 104, y + 76], 38, fill=BLACK)
    d.ellipse([x + 30, y + 27, x + 52, y + 49], fill=(255, 70, 50))
    put(c, "LIVESTREAM", f, x + 70, y + (76 - h) // 2, WHITE)


def compose():
    c = background()
    f = fit(WORD, (WORD_WIDTH, WORD_HEIGHT))
    y = WORD_MIDDLE - ink(WORD, f)[1] // 2
    shadow = Image.new("RGBA", (W, H), (*SHADE, 0))
    put(shadow, WORD, f, 70, y + 18, (*SHADE, 150))
    c.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))
    put(c, WORD, f, 58, y, WHITE)
    mike = Image.open(HERE.parent / "plates/ai-live-mike.png")
    shadow = Image.new("RGBA", (W, H), (*SHADE, 0))
    shadow.putalpha(mike.getchannel("A").filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * .5)))
    c.alpha_composite(shadow)
    c.alpha_composite(mike)
    put(c, SUB, fit(SUB, SUB_BOX), 66, 868, BLACK)
    tag(c)
    return c.convert("RGB")


if __name__ == "__main__":
    compose().save(HERE / "thumbnail.jpg", quality=94, subsampling=0)
    print("wrote", HERE / "thumbnail.jpg")
