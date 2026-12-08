"""evaa-ath clip 5: stage-2 asset prep (run once; idempotent).

  1. logo-eath5-pengu.png = schedule-tweets/images/reference/pengu.webp, square crop on the penguin + its gold
     pedestal, circle-masked (alpha), 512x512. The REAL Pengu mascot for the code cards (K2) and the watermark-free
     cover chip. Nothing about the art is redrawn.
  2. logo-eath5-toshi.png = schedule-tweets/images/reference/toshi.png as-is (982x946 RGBA, the real Toshi cat).
  3. broll-eath5-ovl-crown.png -> true RGBA IN PLACE (glow-on-black -> alpha-from-luminance, SKILL "Transparent
     overlays"); the visual-qa-checked RGB original is kept here as ovl-crown-original-rgb.png.
"""
import os, shutil
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *['..'] * 6))
RA = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'render-assets'))
REF = os.path.join(REPO, 'schedule-tweets', 'images', 'reference')

# 1. Pengu circle mark
im = Image.open(os.path.join(REF, 'pengu.webp')).convert('RGB')
assert im.size == (2400, 1456), im.size
box = (600, 90, 1780, 1270)           # the penguin (x ~740-1640, y ~200-1160, tuft clear of the rim) + the pedestal top
sq = im.crop(box).resize((512, 512), Image.LANCZOS)
mask = Image.new('L', (512 * 4, 512 * 4), 0)
ImageDraw.Draw(mask).ellipse((0, 0, 512 * 4 - 1, 512 * 4 - 1), fill=255)
mask = mask.resize((512, 512), Image.LANCZOS)
sq.putalpha(mask)
sq.save(os.path.join(RA, 'logo-eath5-pengu.png'))
prev = Image.new('RGB', (512, 512), (40, 40, 48)); prev.paste(sq, (0, 0), sq); prev.save(os.path.join(HERE, 'pengu-mark-preview.png'))
print('pengu mark', sq.size)

# 2. Toshi as-is
shutil.copy2(os.path.join(REF, 'toshi.png'), os.path.join(RA, 'logo-eath5-toshi.png'))
print('toshi copied')

# 3. crown alpha-from-luminance in place
src = os.path.join(RA, 'broll-eath5-ovl-crown.png')
orig = os.path.join(HERE, 'ovl-crown-original-rgb.png')
if not os.path.exists(orig):
    shutil.copy2(src, orig)
o = Image.open(orig).convert('RGB')
lum = o.convert('L').point(lambda v: 0 if v < 12 else min(255, int(v * 1.8)))
oa = o.copy(); oa.putalpha(lum)
oa.save(src)
prev = Image.new('RGB', o.size, (40, 40, 48)); prev.paste(oa, (0, 0), oa); prev.save(os.path.join(HERE, 'crown-preview.png'))
print('crown alpha', oa.mode, oa.size)
