"""evaa-ath clip 7: stage-2 asset prep (run once; idempotent).

  1. logo-eat7-lab.png = the LAB flask icon only (no wordmark), keyed out of reference/LAB.png on its lime
     (alpha = green over blue), 4x Lanczos. Clip 7's own file (the plan's reference-gate row), not clip 2's.
  2. broll-eat7-ovl-sprout.png -> true RGBA IN PLACE (glow-on-black -> alpha-from-luminance); the visual-qa-checked
     RGB original is kept here as ovl-sprout-original-rgb.png.
All 5 images passed visual-qa round 2, so nothing is rejected or remapped. Every SFX the comp uses is already staged in
the batch's render-assets/sfx/ (checked below).
"""
import os, shutil
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
RA = os.path.abspath(os.path.join(CLIP, '..', 'render-assets'))
VC = os.path.abspath(os.path.join(CLIP, '..', '..', '..'))
REPO = os.path.dirname(VC)
REFD = os.path.join(REPO, 'schedule-tweets', 'images', 'reference')

# 1: LAB flask (lime on a dark pixel-art backdrop): alpha = how much greener than blue
im = Image.open(os.path.join(REFD, 'LAB.png')).convert('RGBA')
a = np.array(im).astype(np.float32)
mask = (a[:, :, 1] > 140) & (a[:, :, 1] > a[:, :, 2] + 40)
ys, xs = np.where(mask[:, :185])
x0, x1, y0, y1 = xs.min() - 6, xs.max() + 7, ys.min() - 6, ys.max() + 7
c = a[y0:y1, x0:x1].copy()
c[:, :, 3] = np.clip((c[:, :, 1] - np.maximum(c[:, :, 2], 60) - 20) / 90.0, 0, 1) * 255
fl = Image.fromarray(c.astype(np.uint8), 'RGBA')
fl = fl.resize((fl.width * 4, fl.height * 4), Image.LANCZOS)
fl.save(os.path.join(RA, 'logo-eat7-lab.png'))
print('lab flask', (x0, y0, x1, y1), fl.size)

# 2: O1 sprout -> alpha from luminance
src = os.path.join(RA, 'broll-eat7-ovl-sprout.png')
orig = os.path.join(HERE, 'ovl-sprout-original-rgb.png')
if not os.path.exists(orig):
    shutil.copy2(src, orig)
o = Image.open(orig).convert('RGB')
lum = o.convert('L').point(lambda v: 0 if v < 12 else min(255, int(v * 1.8)))
oa = o.copy(); oa.putalpha(lum)
bb = lum.point(lambda v: 255 if v > 20 else 0).getbbox()
oa.save(src)
for bg, name in [((255, 255, 255), 'sprout-preview-on-white.png'), ((10, 10, 10), 'sprout-preview-on-dark.png')]:
    prev = Image.new('RGB', o.size, bg); prev.paste(oa, (0, 0), oa); prev.thumbnail((500, 500)); prev.save(os.path.join(HERE, name))
print('sprout alpha', oa.mode, oa.size, 'content bbox', bb)

# 3: SFX staged?
for rel in ['transition_rapid_whoosh-tight.wav', 'Boom - Big Reveal-short.wav', 'kinetic-text/fast-swoosh.wav',
            'kinetic-text/knock-pop.wav', 'Impacts/Kick_Impact_01-tight.wav', 'Cash Register-ching.wav',
            'kinetic-text/pop-1.mp3', 'DING-093.wav', 'kinetic-text/twinkle.wav',
            'risers/Tension_Rise_Logo_Reveal_3-1s.wav']:
    d = os.path.join(RA, 'sfx', rel)
    if not os.path.exists(d):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(os.path.join(VC, 'assets', 'sfx', rel), d)
        print('sfx copied', rel)
    else:
        print('sfx present', rel)
