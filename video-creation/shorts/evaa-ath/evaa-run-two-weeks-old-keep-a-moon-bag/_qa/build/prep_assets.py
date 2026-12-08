"""evaa-ath clip 2: stage-2 asset prep (run once; idempotent).

  1. logo-eat2-lab.png        = schedule-tweets/images/reference/LAB.png as-is (flask + LAB wordmark, the real mark).
  2. logo-eat2-lab-flask.png  = the flask icon only, cropped from LAB.png, keyed on its lime (alpha), 4x Lanczos.
  3. logo-eat2-evaa.png       = the EVAA emblem only (three white slabs), keyed out of evaa.png's indigo (alpha), 3x.
  4. broll-eat2-ovl-boom.png  -> true RGBA IN PLACE (glow-on-black -> alpha-from-luminance); the visual-qa-checked RGB
     original is kept here as ovl-boom-original-rgb.png.
  5. broll-eat2-lab-geyser.png (visual-qa FAIL after round 2) -> moved OUT of render-assets to
     _qa/rejected/broll-eat2-lab-geyser.FAILED-final.png (B2 is remapped to the code-drawn LabErupt card; zero orphans).
  6. the SFX this clip adds to the batch's render-assets/sfx/ (copied from video-creation/assets/sfx/).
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

# 1 + 2: LAB
REF = os.path.join(REFD, 'LAB.png')
shutil.copy2(REF, os.path.join(RA, 'logo-eat2-lab.png'))
im = Image.open(REF).convert('RGB')
a = np.asarray(im).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
lime = np.clip((g - b - 22) * 4.0, 0, 255) * (g > 105)
alpha = Image.fromarray(lime.astype(np.uint8))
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
rgba = im.copy(); rgba.putalpha(alpha)
fl = rgba.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.LANCZOS)
fl.save(os.path.join(RA, 'logo-eat2-lab-flask.png'))
print('flask', box, fl.size)
prev = Image.new('RGB', fl.size, (10, 20, 10)); prev.paste(fl, (0, 0), fl); prev.save(os.path.join(HERE, 'flask-preview.png'))

# 3: EVAA emblem (white slabs on indigo #3a00e0-ish): alpha = whiteness
ev = Image.open(os.path.join(REFD, 'evaa.png')).convert('RGB')
e = np.asarray(ev).astype(np.float32)
mn = e.min(axis=2)                                   # indigo has a low channel (~0-30); white has all channels high
al = np.clip((mn - 60) * (255.0 / 150.0), 0, 255).astype(np.uint8)
ys, xs = np.nonzero(al > 128)
bx = (int(xs.min()) - 3, int(ys.min()) - 3, int(xs.max()) + 4, int(ys.max()) + 4)
white = Image.new('RGB', ev.size, (255, 255, 255)); white.putalpha(Image.fromarray(al))
em = white.crop(bx)
em = em.resize((em.width * 3, em.height * 3), Image.LANCZOS)
em.save(os.path.join(RA, 'logo-eat2-evaa.png'))
print('evaa emblem', bx, em.size)
prev = Image.new('RGB', em.size, (58, 0, 224)); prev.paste(em, (0, 0), em); prev.save(os.path.join(HERE, 'evaa-preview.png'))

# 4: O1 overlay -> alpha from luminance
src = os.path.join(RA, 'broll-eat2-ovl-boom.png')
orig = os.path.join(HERE, 'ovl-boom-original-rgb.png')
if not os.path.exists(orig):
    shutil.copy2(src, orig)
o = Image.open(orig).convert('RGB')
lum = o.convert('L').point(lambda v: 0 if v < 12 else min(255, int(v * 1.8)))
oa = o.copy(); oa.putalpha(lum)
oa.save(src)
prev = Image.new('RGB', o.size, (235, 238, 242)); prev.paste(oa, (0, 0), oa); prev.save(os.path.join(HERE, 'boom-preview-on-white.png'))
print('boom alpha', oa.mode, oa.size)

# 5: the FAILED image out of render-assets
gs = os.path.join(RA, 'broll-eat2-lab-geyser.png')
if os.path.exists(gs):
    dst = os.path.join(CLIP, '_qa', 'rejected', 'broll-eat2-lab-geyser.FAILED-final.png')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.move(gs, dst)
    print('moved failed geyser ->', dst)

# 6: SFX
for rel in ['kinetic-text/pop-1.mp3', 'kinetic-text/knock-pop.wav', 'kinetic-text/twinkle.wav', 'Impacts/Impact_Hit_01-2-short.wav']:
    d = os.path.join(RA, 'sfx', os.path.basename(rel))
    if not os.path.exists(d):
        shutil.copy2(os.path.join(VC, 'assets', 'sfx', rel), d)
    print('sfx', os.path.basename(rel))
