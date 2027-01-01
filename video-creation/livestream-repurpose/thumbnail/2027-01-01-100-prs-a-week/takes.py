"""Livestream thumbnail takes for AI Engineering Simplified: "How to ship 100 PRs a week". All in code; Mike = assets/mike-cut.png."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[2] / "cache/fonts"
W, H = 1920, 1080
SAIRA, ARCHIVO, MONO = FONTS / "SairaCondensed-ExtraBold.ttf", FONTS / "ArchivoBlack-Regular.ttf", FONTS / "IBMPlexMono-SemiBold.ttf"
MONTI = FONTS / "Montserrat-Italic-VF.ttf"


def font(path, size, weight=None):
    f = ImageFont.truetype(str(path), size)
    if weight:
        f.set_variation_by_axes([weight])
    return f


def ink(text, f):
    b = f.getbbox(text)
    return b[2] - b[0], b[3] - b[1], b[0], b[1]


def fit(text, path, width, weight=None):
    s = 200
    return font(path, int(s * width / ink(text, font(path, s, weight))[0]), weight)


def put(c, text, f, x, y, fill, **kw):
    """Draw with the INK's top left at x, y; returns the ink's bottom."""
    w, h, ox, oy = ink(text, f)
    ImageDraw.Draw(c).text((x - ox, y - oy), text, font=f, fill=fill, **kw)
    return y + h


def gradient(a, b, angle=.35):
    yy, xx = np.mgrid[0:H, 0:W]
    t = np.clip(xx / W * angle + yy / H * (1 - angle), 0, 1)[..., None]
    g = np.array(a) * (1 - t) + np.array(b) * t + np.random.default_rng(1).normal(0, 1.2, (H, W, 1))
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")


def mike(dx=130):
    """The cut-out with the shoulder the old yellow block covered painted back (plain dark sweater), moved right."""
    m = Image.open(HERE / "assets/mike-cut.png")
    p0, p1, p2 = (985, 712), (800, 770), (690, 1085)
    curve = [tuple((1 - t) ** 2 * p0[i] + 2 * t * (1 - t) * p1[i] + t * t * p2[i] for i in (0, 1)) for t in np.linspace(0, 1, 40)]
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(curve + [(1010, 1085), (1010, 712)], fill=255)
    under = Image.new("RGBA", (W, H), (3, 3, 5, 255))
    under.putalpha(mask.filter(ImageFilter.GaussianBlur(1.6)))
    keep = Image.new("L", (W, H), 255)          # the cut's own leftover of that corner goes, the painted one replaces it
    ImageDraw.Draw(keep).rectangle([0, 0, 929, H], fill=0)
    m.putalpha(ImageChops.multiply(m.getchannel("A"), keep))
    under.alpha_composite(m)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(under, (dx, 0))
    return out


def sticker(c, m, color, width=12):
    a = m.getchannel("A").point(lambda v: 255 if v > 110 else 0).resize((W // 2, H // 2))
    a = a.filter(ImageFilter.MaxFilter(width + 1)).filter(ImageFilter.GaussianBlur(2.5)).point(lambda v: min(255, max(0, (v - 90) * 4))).resize((W, H), Image.LANCZOS)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .4)))
    c.alpha_composite(sh)
    lay = Image.new("RGBA", (W, H), color + (255,))
    lay.putalpha(a)
    c.alpha_composite(lay)
    c.alpha_composite(m)


def tag(c, x, y, bg, fg, dot):
    f = font(MONO, 44)
    w, h, _, _ = ink("LIVESTREAM", f)
    ImageDraw.Draw(c).rounded_rectangle([x, y, x + w + 104, y + 76], 38, fill=bg)
    ImageDraw.Draw(c).ellipse([x + 30, y + 27, x + 52, y + 49], fill=dot)
    put(c, "LIVESTREAM", f, x + 70, y + (76 - h) // 2, fg)


def merge_icon(d, x, y, s, col):
    r, w = s * .15, max(3, int(s * .09))
    a, b, e = (x + s * .25, y + s * .18), (x + s * .25, y + s * .82), (x + s * .78, y + s * .55)
    d.line([a, b], fill=col, width=w)
    pts = [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * (x + s * .3) + t * t * e[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * e[1] + t * t * e[1]) for t in np.linspace(0, 1, 20)]
    d.line(pts, fill=col, width=w, joint="curve")
    for cx, cy in (a, b, e):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def take_a():
    """MERGED PURPLE: GitHub's own colour for a merged PR, a wall of merged rows behind giant condensed type."""
    c = gradient((137, 87, 240), (70, 32, 150))
    wall = Image.new("RGBA", (2600, 1900), (0, 0, 0, 0))
    d = ImageDraw.Draw(wall)
    rng = np.random.default_rng(4)
    for col in range(4):
        for row in range(19):
            x, y = col * 640 + 10, row * 98 + (col % 2) * 49
            d.rounded_rectangle([x, y, x + 610, y + 80], 14, fill=(255, 255, 255, 26))
            merge_icon(d, x + 16, y + 18, 44, (255, 255, 255, 80))
            d.rounded_rectangle([x + 80, y + 24, x + 80 + int(rng.integers(220, 470)), y + 38], 7, fill=(255, 255, 255, 58))
            d.rounded_rectangle([x + 80, y + 50, x + 80 + int(rng.integers(100, 240)), y + 60], 5, fill=(255, 255, 255, 34))
    wall = wall.rotate(9, Image.BICUBIC)
    c.alpha_composite(wall.crop((340, 400, 340 + W, 400 + H)))
    tag(c, 70, 64, (255, 255, 255, 255), (60, 25, 135), (235, 40, 60))
    b = put(c, "100", fit("100", SAIRA, 800), 66, 186, (255, 255, 255))
    put(c, "PRs A WEEK", fit("PRs A WEEK", SAIRA, 800), 70, b + 44, (255, 196, 120))
    sticker(c, mike(), (255, 255, 255))
    return c


def take_b():
    """ORANGE POSTER: one flat hot colour, black poster type, a cut-out sticker of Mike."""
    c = gradient((255, 128, 30), (255, 84, 10))
    halftone(c, (200, 45, 0))
    tag(c, 70, 64, (15, 12, 10, 255), (255, 255, 255), (255, 70, 50))
    b = put(c, "100", fit("100", ARCHIVO, 830), 62, 196, (15, 12, 10))
    b = put(c, "PRs", fit("PRs", ARCHIVO, 480), 66, b + 42, (255, 255, 255))
    put(c, "A WEEK", fit("A WEEK", ARCHIVO, 590), 66, b + 40, (15, 12, 10))
    sticker(c, mike(), (255, 255, 255))
    return c


def take_c():
    """CONTRIBUTION GRAPH: a light page, "100" spelled in the squares of a GitHub activity graph, in orange."""
    c = gradient((250, 248, 244), (232, 228, 220))
    d = ImageDraw.Draw(c)
    glyph = {"1": ["010", "110", "010", "010", "010", "010", "111"], "0": ["1111", "1001", "1001", "1001", "1001", "1001", "1111"]}
    rows = ["0" + "0".join(glyph[ch][r] for ch in "100") + "0" for r in range(7)]
    rows = ["0" * len(rows[0])] + rows + ["0" * len(rows[0])]
    rng = np.random.default_rng(7)
    hot = [(255, 106, 0), (244, 82, 0), (255, 132, 36)]
    s, gap = 54, 10
    for r, line in enumerate(rows):
        for q in range(30):
            on = q < len(line) and line[q] == "1"
            x, y = 62 + q * (s + gap), 176 + r * (s + gap)
            d.rounded_rectangle([x, y, x + s, y + s], 11, fill=hot[rng.integers(3)] if on else (219, 214, 205))
    tag(c, 62, 58, (20, 20, 24, 255), (255, 255, 255), (255, 90, 30))
    put(c, "PRs A WEEK", fit("PRs A WEEK", SAIRA, 790), 64, 800, (20, 20, 24))
    sticker(c, mike(), (255, 255, 255))
    return c


def halftone(c, color, strength=130):
    """Print dots that grow toward the right edge."""
    yy, xx = np.mgrid[0:H, 0:W]
    cell = 30
    r = np.hypot(xx % cell - cell / 2, yy % cell - cell / 2)
    size = np.clip((xx / W - .35) * 1.2 + (yy / H - .5) * .5, 0, 1) * 15
    dots = Image.new("RGBA", (W, H), color + (255,))
    dots.putalpha(Image.fromarray((np.clip(size - r, 0, 1) * strength).astype(np.uint8)))
    c.alpha_composite(dots)


def clean_hair(m, dx):
    """Old wall showing between the curls and along the hair's rim: light pixels there turn transparent. The face is out of reach."""
    px = np.asarray(m).astype(np.float32)
    lum, alpha = px[..., :3] @ np.array([.299, .587, .114], np.float32), m.getchannel("A")
    solid = alpha.point(lambda v: 255 if v > 200 else 0)
    inner = np.asarray(solid.resize((W // 4, H // 4)).filter(ImageFilter.MinFilter(9)).resize((W, H))) > 128
    zone = ~inner
    zone[60:640, 1600 + dx:] = True
    zone[640:] = False
    fade = 1 - np.clip((lum - 80) / 55, 0, 1)
    px[..., 3] = np.where(zone, px[..., 3] * fade, px[..., 3])
    return Image.fromarray(px.astype(np.uint8), "RGBA")


def giant(c, word, sub, word_col, sub_col, shade, tag_cols):
    """The livestream layout: one giant leaning word BEHIND him, the rest small under it, the tag on top."""
    f = fit(word, MONTI, 1400, 900)
    sh = Image.new("RGBA", (W, H), shade + (0,))
    put(sh, word, f, 70, 196, shade + (150,))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    put(c, word, f, 58, 178, word_col)
    m = clean_hair(mike(215), 215)
    sh = Image.new("RGBA", (W, H), shade + (0,))
    sh.putalpha(m.getchannel("A").filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * .5)))
    c.alpha_composite(sh)
    c.alpha_composite(m)
    put(c, sub, fit(sub, MONTI, 850, 900), 66, 868, sub_col)
    tag(c, 66, 56, *tag_cols)
    return c


def take_d():
    """BLUE GIANT 100: the channel's blue, the giant-word livestream layout."""
    return giant(gradient((20, 120, 255), (0, 40, 170)), "100", "PRs A WEEK", (255, 255, 255), (120, 235, 255), (0, 12, 70),
                 ((255, 255, 255, 255), (0, 40, 140), (235, 40, 60)))


def take_e():
    """ORANGE GIANT 100: the same layout on take B's orange with its print dots."""
    c = gradient((255, 128, 30), (255, 84, 10))
    halftone(c, (200, 45, 0))
    return giant(c, "100", "PRs A WEEK", (255, 255, 255), (15, 12, 10), (120, 25, 0),
                 ((15, 12, 10, 255), (255, 255, 255), (255, 70, 50)))


TAKES = {"a-merged-purple": take_a, "b-orange-poster": take_b, "c-contribution-graph": take_c, "d-blue-giant-100": take_d, "e-orange-giant-100": take_e}


def make(name):
    im = TAKES[name]().convert("RGB")
    im.save(HERE / f"takes/{name}.jpg", quality=94, subsampling=0)
    return name


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        print(list(ex.map(make, sys.argv[1:] or TAKES)))
    pair = [Image.open(HERE / f"takes/{n}.jpg") for n in ("e-orange-giant-100", "d-blue-giant-100")]
    sheet = Image.new("RGB", (1920, 700), (15, 15, 15))
    for i, im in enumerate(pair):
        sheet.paste(im.resize((960, 540), Image.LANCZOS), (i * 960, 0))
        sheet.paste(im.resize((200, 112), Image.LANCZOS), (i * 960 + 380, 564))
    sheet.save(HERE / "_qa/orange-vs-blue.jpg", quality=92)
