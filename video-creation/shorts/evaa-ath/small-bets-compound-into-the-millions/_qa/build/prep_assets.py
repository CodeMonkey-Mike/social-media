"""evaa-ath clip 3: stage-2 asset prep (run once; idempotent).

  1. logo-eath3-lab.png       = schedule-tweets/images/reference/LAB.png as-is (flask + LAB wordmark, the real mark).
  2. logo-eath3-lab-flask.png = the flask icon only, cropped from LAB.png, keyed on its lime (alpha), 4x Lanczos.
  3. broll-eath3-ovl-rotate.png -> true RGBA IN PLACE (glow-on-black -> alpha-from-luminance, SKILL "Transparent
     overlays"); the visual-qa-checked RGB original is kept here as ovl-rotate-original-rgb.png.
"""
import os, shutil
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *['..'] * 6))
RA = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'render-assets'))
REF = os.path.join(REPO, 'schedule-tweets', 'images', 'reference', 'LAB.png')

shutil.copy2(REF, os.path.join(RA, 'logo-eath3-lab.png'))

im = Image.open(REF).convert('RGB')
print('LAB.png', im.size)
a = np.asarray(im).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
lime = np.clip((g - b - 22) * 4.0, 0, 255) * (g > 105)      # lime/yellow-green strokes, not the blue-grey backdrop
alpha = Image.fromarray(lime.astype(np.uint8))
# the flask occupies the left of the logo: find its columns (before the gap that precedes the "L")
cols = (lime > 128).sum(axis=0)
x = 0
while x < len(cols) and cols[x] == 0: x += 1
x0 = x
while x < len(cols) and not (cols[x] == 0 and cols[x:x + 6].sum() == 0): x += 1
x1 = x
rows = (lime[:, x0:x1] > 128).sum(axis=1)
ys = np.nonzero(rows)[0]
y0, y1 = int(ys[0]), int(ys[-1]) + 1
pad = 4
box = (max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad))
print('flask box', box)
rgba = im.copy(); rgba.putalpha(alpha)
fl = rgba.crop(box)
fl = fl.resize((fl.width * 4, fl.height * 4), Image.LANCZOS)
fl.save(os.path.join(RA, 'logo-eath3-lab-flask.png'))
print('flask', fl.size)
prev = Image.new('RGB', fl.size, (10, 20, 10)); prev.paste(fl, (0, 0), fl); prev.save(os.path.join(HERE, 'flask-preview.png'))

src = os.path.join(RA, 'broll-eath3-ovl-rotate.png')
orig = os.path.join(HERE, 'ovl-rotate-original-rgb.png')
if not os.path.exists(orig):
    shutil.copy2(src, orig)
o = Image.open(orig).convert('RGB')
lum = o.convert('L').point(lambda v: 0 if v < 12 else min(255, int(v * 1.8)))
oa = o.copy(); oa.putalpha(lum)
oa.save(src)
prev = Image.new('RGB', o.size, (40, 40, 48)); prev.paste(oa, (0, 0), oa); prev.save(os.path.join(HERE, 'rotate-preview.png'))
print('rotate alpha', oa.mode, oa.size)
