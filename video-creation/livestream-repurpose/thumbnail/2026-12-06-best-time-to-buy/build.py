"""Thumbnail for a new livestream (2026-12-06), modeled on "Best Time To Buy" (W8cKRpVfeEE, built in
../2026-10-23-best-time-to-buy/).

Mike: keep that thumbnail, drop every coin except the "?" one, and make it bigger to fill the space.
Same plate, same photo of Mike (loaded by path from the 10-23 build), same placement and headline;
the five small coins become ONE big "?" coin in the block they used (below the headline, left of Mike).
Run:  python build.py   ->  thumbnail.jpg
"""
import os
import sys

from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
SRC = os.path.join(KIT, '2026-10-23-best-time-to-buy')
sys.path.insert(0, KIT)
from thumb_kit import W, H, badge, cut_person, export, headline, icon_text, place_person  # noqa: E402

LINES = ['Best Time', 'To Buy']
D = 510            # the coin: from just under the headline (bottom y 518) to 30 px off the frame bottom
CX = 450           # its centre x: the middle of the old five-coin block (x 64-846); Mike's shoulder is at x ~980
TOP = 540
K = D / 234        # the 10-23 coins were 234 px: ring and shadow grow with the coin so it keeps their look

canvas = Image.open(os.path.join(KIT, 'plates', 'blue.png')).convert('RGBA')
photo = Image.open(os.path.join(SRC, 'assets', 'mike-photo.png')).convert('RGBA')
place_person(canvas, cut_person(photo), scale=.95, dx=180)       # as on 10-23

coin = badge(D, (70, 160, 240), (24, 98, 200), icon_text('?'), .56, ring_w=round(7 * K))
px, py = CX - D // 2, TOP
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
s_ = Image.new('RGBA', coin.size, (0, 0, 0, 0))
s_.putalpha(coin.split()[3].point(lambda v: int(v * .7)))
sh.alpha_composite(s_, (px + round(8 * K), py + round(14 * K)))
canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12 * K)))
canvas.alpha_composite(coin, (px, py))

headline(canvas, LINES)
export(canvas, os.path.join(HERE, 'thumbnail.jpg'))
