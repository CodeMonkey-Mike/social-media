"""evaa-ath clip 6: stage-2 asset prep (run once; idempotent).

  1. logo-eath6-evaa.png       = the EVAA emblem only (three white slabs), keyed out of reference/evaa.png's indigo
     (alpha), 3x Lanczos. Same keying as clip 1's logo-eat1-evaa.png, written under this clip's own name.
  2. broll-eath6-ovl-halo.png -> true RGBA IN PLACE (glow-on-black -> alpha-from-luminance); the visual-qa-checked RGB
     original is kept here as ovl-halo-original-rgb.png.
All 5 images passed visual-qa round 1, so nothing is rejected or remapped. Every SFX the comp uses is already staged
in the batch's render-assets/sfx/ (checked below).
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

# 1: EVAA emblem (white slabs on indigo): alpha = whiteness
ev = Image.open(os.path.join(REFD, 'evaa.png')).convert('RGB')
e = np.asarray(ev).astype(np.float32)
mn = e.min(axis=2)
al = np.clip((mn - 60) * (255.0 / 150.0), 0, 255).astype(np.uint8)
ys, xs = np.nonzero(al > 128)
bx = (int(xs.min()) - 3, int(ys.min()) - 3, int(xs.max()) + 4, int(ys.max()) + 4)
white = Image.new('RGB', ev.size, (255, 255, 255)); white.putalpha(Image.fromarray(al))
em = white.crop(bx)
em = em.resize((em.width * 3, em.height * 3), Image.LANCZOS)
em.save(os.path.join(RA, 'logo-eath6-evaa.png'))
print('evaa emblem', ev.size, bx, em.size)
prev = Image.new('RGB', em.size, (52, 0, 236)); prev.paste(em, (0, 0), em); prev.save(os.path.join(HERE, 'evaa-preview.png'))

# 2: O1 overlay -> alpha from luminance (the halo is gold + white on pure black)
src = os.path.join(RA, 'broll-eath6-ovl-halo.png')
orig = os.path.join(HERE, 'ovl-halo-original-rgb.png')
if not os.path.exists(orig):
    shutil.copy2(src, orig)
o = Image.open(orig).convert('RGB')
lum = o.convert('L').point(lambda v: 0 if v < 12 else min(255, int(v * 1.8)))
oa = o.copy(); oa.putalpha(lum)
bb = lum.point(lambda v: 255 if v > 20 else 0).getbbox()
oa.save(src)
for bg, name in [((235, 238, 242), 'halo-preview-on-white.png'), ((255, 255, 255), 'halo-preview-on-pure-white.png')]:
    prev = Image.new('RGB', o.size, bg); prev.paste(oa, (0, 0), oa); prev.save(os.path.join(HERE, name))
print('halo alpha', oa.mode, oa.size, 'content bbox', bb)

# 3: SFX staged?
for rel in ['transition_rapid_whoosh-tight.wav', 'kinetic-text/knock-pop.wav', 'kinetic-text/fast-swoosh.wav',
            'Boom - Big Reveal-short.wav', 'kinetic-text/whoosh-4.mp3', 'kinetic-text/punch-2.mp3',
            'accents/accent-timpani-clicker-01-a.wav', 'Cash Register-ching.wav', 'Riser Sound Effect-2s.wav']:
    d = os.path.join(RA, 'sfx', rel)
    if not os.path.exists(d):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(os.path.join(VC, 'assets', 'sfx', rel), d)
        print('sfx copied', rel)
    else:
        print('sfx present', rel)
