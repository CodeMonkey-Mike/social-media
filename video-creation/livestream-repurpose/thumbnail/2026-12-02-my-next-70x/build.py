"""Thumbnail "my next 70x" (2026-12-02): a re-edit of "my 100x plays" (2026-11-09-my-100x-plays, live on 4aH0ce6RUeA), built
from that build's own pieces (its source.jpg + clean-plate.png), never from YouTube's re-compressed copy.

Three changes, each lifted from an earlier build here:
  1. the JCT coin -> the EVAA coin of "39x while everyone cries" (2026-11-21, live on 7GFhVr_-weQ): its violet logo coin
     (`logo_coin`, the white EVAA bars on a violet face, milled silver rim), built to the 11-09 green coin's ellipse and
     clipped to its silhouette, exactly as the JCT coin was, so the dirt in front and the bowl behind stay.
  2. the flat blue "?" coin (bottom left) -> the textured blue "?" coin of "Awesome Buys" (2026-11-22, live on
     Lt91vdeiU4Q), at the SAME size and place as there, over the bowl's lower left (Mike, 2026-12-02: the first take,
     set small in the old coin's corner, was too small). Both thumbnails are the same bull scene, so the 11-22 source is
     registered onto the 11-09 one (SIFT on the shared background: scale ~1.028, shift ~(-5, -1)) and the coin comes over
     with that transform, as its own pixels, tone-matched. The old coin's spot and the dirt in front of the new coin's
     buried bottom come from the 11-22 picture too (the dirt there differs between the two thumbnails).
  3. the headline: "my next 70x", white Impact, one line, same place and style as "my 100x plays".
Run:  python build.py   ->  thumbnail.jpg
"""
import importlib.util
import os
import sys

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from thumb_kit import HEADLINE_FONT, H, W, export  # noqa: E402,F401


def _load(folder):
    spec = importlib.util.spec_from_file_location('b_' + folder.replace('-', '_'), os.path.join(ROOT, folder, 'build.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


m09 = _load('2026-11-09-my-100x-plays')          # the scene: source, plate, green-coin ellipse, headline style
m21 = _load('2026-11-21-39x-while-everyone-cries')   # the EVAA logo coin
m22 = _load('2026-11-22-awesome-buys')           # the blue "?" coin's scene + `register`
P = lambda folder, *p: os.path.join(ROOT, folder, *p)
K = W / 1280.0

LINES, X, Y, GAP = ['my next 70x'], 52, 46, 26
SIZE = 228                                       # set to span about the old line's width; see the print for its extent

NEW_BOX = (380, 720, 30, 420)                    # rows, cols to look for the blue coin in the 11-22 source
OLD_BOX = (520, 720, 0, 260)                     # rows, cols to look for the old blue coin in the 11-09 source
DIRT_BAND = 45                                   # 11-22 px of its own dirt brought along under its buried bottom edge
OLD_PAD = 10                                     # 11-09 px around the old coin also taken from the 11-22 picture


def _ell(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def blue_mask(s8, box):
    """A blue "?" coin by colour (blue face + rim, the light glyph), closed over the glyph and the reeding, holes filled."""
    s = s8.astype(np.int16)
    b = ((s[..., 2] > s[..., 0] + 40) | (s.min(-1) > 200)).astype(np.uint8)
    keep = np.zeros_like(b)
    keep[box[0]:box[1], box[2]:box[3]] = 1
    b &= keep
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = np.zeros_like(m)
    cv2.drawContours(out, [max(cs, key=cv2.contourArea)], -1, 1, -1)
    return out


def dirt_band(m):
    """DIRT_BAND px under the coin's lowest pixel per column, faded over the last third (where it was buried)."""
    band = np.zeros(m.shape, np.float32)
    ramp = np.clip(np.linspace(1.5, 0, DIRT_BAND), 0, 1)
    for x in range(m.shape[1]):
        col = np.where(m[:, x] > 0)[0]
        if len(col):
            y = col.max() + 1
            n = min(DIRT_BAND, m.shape[0] - y)
            band[y:y + n, x] = ramp[:n]
    return cv2.GaussianBlur(band, (0, 0), 3) * (m == 0)


def blue_from_example(a8, old_c):
    """The 11-22 blue coin + the dirt it needs, on the canvas, where it sits in "Awesome Buys". Returns (dirt, coin), two
    RGBA float layers: `dirt` (the old coin's spot + the dirt in front of the new coin's bottom) goes on first."""
    s22 = np.array(Image.open(P('2026-11-22-awesome-buys', 'source.jpg')).convert('RGB'))
    p22 = np.array(Image.open(P('2026-11-22-awesome-buys', 'assets', 'clean-plate.png')).convert('RGB'))
    p09 = np.array(Image.open(P('2026-11-09-my-100x-plays', 'assets', 'clean-plate.png')).convert('RGB'))
    print('11-22 scene -> 11-09 scene:')
    Mc = m22.register(p22, p09) * K                                       # 11-22 px -> canvas px
    warp = lambda a, flags: cv2.warpAffine(a, Mc, (W, H), flags=flags, borderMode=cv2.BORDER_REPLICATE)
    img = warp(s22, cv2.INTER_LANCZOS4).astype(np.float32)
    m = blue_mask(s22, NEW_BOX)
    cm = warp(m.astype(np.float32), cv2.INTER_LINEAR)
    band = warp(dirt_band(m), cv2.INTER_LINEAR)
    ys, xs = np.where(cm > .5)
    print(f'blue coin on the canvas: x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()} ({xs.max() - xs.min() + 1} px across)')

    # tone: the smooth 11-09 minus 11-22 difference where both show the same background (lower half, left of Mike, off
    # both coins, close in colour), carried over the coin by normalised convolution
    ref = a8.astype(np.float32)
    both = np.zeros((H, W), np.float32)
    both[round(330 * K):, :round(840 * K)] = 1
    both *= (cv2.dilate((cm > .5).astype(np.uint8), _ell(12)) == 0) & (cv2.dilate(old_c, _ell(12)) == 0)
    both *= np.abs(ref - img).max(-1) < 40
    sig = 30 * K
    den = np.maximum(cv2.GaussianBlur(both, (0, 0), sig), 1e-3)
    off = np.dstack([cv2.GaussianBlur((ref[..., c] - img[..., c]) * both, (0, 0), sig) / den for c in range(3)])
    print('tone offset on the coin: mean', off[cm > .5].mean(0).round(1), f'(from {int(both.sum())} matching px)')
    img = img + off

    # the coin: a soft 1 px edge, edge colours pushed out from inside (no fringe of the bowl or the dust)
    al = cv2.erode((cm > .5).astype(np.uint8), _ell(1)).astype(np.float32)
    al = cv2.GaussianBlur(al, (0, 0), 0.9)
    inner = cv2.erode((al > .99).astype(np.uint8), _ell(1)).astype(np.float32)
    den = np.maximum(cv2.GaussianBlur(inner, (0, 0), 2.5), 1e-3)
    pushed = np.dstack([cv2.GaussianBlur(img[..., c] * inner, (0, 0), 2.5) / den for c in range(3)])
    coin = np.dstack([np.where(inner[..., None] > 0, img, pushed), al * 255])

    # the dirt: the old coin's spot (+ OLD_PAD, feathered) and the band in front of the new coin's bottom
    spot = cv2.GaussianBlur(cv2.dilate(old_c, _ell(round(OLD_PAD * K))).astype(np.float32), (0, 0), 4)
    dirt = np.dstack([img, np.maximum(spot, band) * 255])
    return dirt, coin


def build():
    plate = Image.open(P('2026-11-09-my-100x-plays', 'assets', 'clean-plate.png')).convert('RGB')
    a8 = np.array(plate.resize((W, H), Image.LANCZOS))

    # 1. the green coin's place (the JCT coin in 11-09) -> the EVAA coin: same ellipse, same silhouette clip, same shading
    mask, ell = m09.old_coin()
    print('green coin ellipse', ell)
    old = cv2.GaussianBlur(cv2.resize(mask, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32), (0, 0), 1.6)
    clip = cv2.GaussianBlur(cv2.dilate((old > .5).astype(np.uint8), _ell(3)).astype(np.float32), (0, 0), 1.0)
    a8 = m21.fill_hole(a8, cv2.dilate((old > .5).astype(np.uint8), _ell(8)))

    # 2. the old blue coin's mask, then the 11-22 coin where it sits in "Awesome Buys"
    s09 = np.array(Image.open(P('2026-11-09-my-100x-plays', 'source.jpg')).convert('RGB'))
    old_c = cv2.resize(blue_mask(s09, OLD_BOX), (W, H), interpolation=cv2.INTER_NEAREST)
    dirt, blue = blue_from_example(a8, old_c)
    left = (np.maximum(dirt[..., 3], blue[..., 3]) < 250) & (old_c > 0)
    print('old blue coin pixels left showing:', int(left.sum()))
    canvas = Image.fromarray(a8).convert('RGBA')
    canvas.alpha_composite(Image.fromarray(np.clip(dirt, 0, 255).astype(np.uint8), 'RGBA'))

    coin = m21.logo_coin(ell)
    low = np.array([np.where(old[:, x] > .5)[0].max() if (old[:, x] > .5).any() else -1 for x in range(W)], np.float32)
    low = cv2.GaussianBlur(low[None, :], (0, 0), 6)[0]
    yy = np.arange(H, dtype=np.float32)[:, None]
    shade = 1 - .55 * np.clip(1 - (low[None, :] - yy) / 150, 0, 1) * (low[None, :] > 0)
    coin[..., :3] *= shade[..., None]
    coin[..., 3] *= clip
    canvas.alpha_composite(Image.fromarray(np.clip(coin, 0, 255).astype(np.uint8), 'RGBA'))
    canvas.alpha_composite(Image.fromarray(np.clip(blue, 0, 255).astype(np.uint8), 'RGBA'))

    # 3. the headline
    m09.white_headline(canvas, LINES, X, Y, SIZE, GAP)
    export(canvas, os.path.join(HERE, 'thumbnail.jpg'))


if __name__ == '__main__':
    build()
