"""evaa-ath clip 4: stage-2 asset prep (run once; idempotent).

  1. broll-eath4-hook-x-brawl.png ended visual-qa round 2 FAILED (unrequested Nike-style swooshes on two sneakers; X logo
     too high). RETIRED, never regenerated: moved out of render-assets to _qa/rejected/*.rejected-final.png. Beat B1 is
     now the code-drawn XBrawl full-screen card (same window).
  2. logo-eath4-kaspa.png = schedule-tweets/images/reference/kaspa-logo.png as-is (the real Kaspa coin), used by XBrawl,
     the cover title and K2/K5 (masked round in code).
  3. broll-eath4-ovl-frozen-rocket.png -> true RGBA IN PLACE (glow-on-black -> alpha-from-luminance, SKILL "Transparent
     overlays"), cropped to its bbox; the visual-qa-checked RGB original is kept here as ovl-frozen-rocket-original-rgb.png.
"""
import os, shutil
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
RA = os.path.abspath(os.path.join(CLIP, '..', 'render-assets'))
REPO = os.path.abspath(os.path.join(CLIP, *['..'] * 4))
REF = os.path.join(REPO, 'schedule-tweets', 'images', 'reference', 'kaspa-logo.png')

b1 = os.path.join(RA, 'broll-eath4-hook-x-brawl.png')
rej = os.path.join(CLIP, '_qa', 'rejected', 'broll-eath4-hook-x-brawl.rejected-final.png')
if os.path.exists(b1):
    os.makedirs(os.path.dirname(rej), exist_ok=True)
    shutil.move(b1, rej)
    print('retired', b1, '->', rej)

shutil.copy2(REF, os.path.join(RA, 'logo-eath4-kaspa.png'))
print('kaspa logo staged', Image.open(REF).size)

src = os.path.join(RA, 'broll-eath4-ovl-frozen-rocket.png')
orig = os.path.join(HERE, 'ovl-frozen-rocket-original-rgb.png')
if not os.path.exists(orig):
    shutil.copy2(src, orig)
o = Image.open(orig).convert('RGB')
lum = o.convert('L').point(lambda v: 0 if v < 14 else min(255, int(v * 1.8)))
rgba = o.copy(); rgba.putalpha(lum)
bbox = lum.point(lambda v: 255 if v > 20 else 0).getbbox()
pad = 10
bbox = (max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(o.width, bbox[2] + pad), min(o.height, bbox[3] + pad))
rgba = rgba.crop(bbox)
rgba.save(src)
print('O1 alpha', rgba.size, 'bbox', bbox)
prev = Image.new('RGB', rgba.size, (28, 28, 30)); prev.paste(rgba, (0, 0), rgba); prev.save(os.path.join(HERE, 'ovl-preview.png'))
