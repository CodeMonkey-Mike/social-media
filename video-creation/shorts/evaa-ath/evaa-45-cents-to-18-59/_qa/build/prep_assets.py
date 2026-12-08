"""evaa-ath clip 1: stage-2 asset prep (run once; idempotent).

  1. logo-eat1-evaa.png       = the EVAA emblem only (three white slabs), keyed out of evaa.png's indigo (alpha), 3x.
  2. broll-eat1-ovl-arrow.png -> true RGBA IN PLACE (glow-on-black -> alpha-from-luminance); the visual-qa-checked RGB
     original is kept here as ovl-arrow-original-rgb.png.
  3. broll-eat1-beanstalk.png (visual-qa FAIL after round 2) -> moved OUT of render-assets to
     _qa/rejected/broll-eat1-beanstalk.FAILED-final.png (B3 is remapped to the code-drawn EvaaRunUp card; zero orphans).
  4. the SFX this clip uses that the batch's render-assets/sfx/ does not hold yet (copied from video-creation/assets/sfx/,
     same relative path, so staticFile('sfx/<rel>') resolves).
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
em.save(os.path.join(RA, 'logo-eat1-evaa.png'))
print('evaa emblem', ev.size, bx, em.size, 'plate rgb', tuple(int(v) for v in e[5, 5]))
prev = Image.new('RGB', em.size, (58, 0, 224)); prev.paste(em, (0, 0), em); prev.save(os.path.join(HERE, 'evaa-preview.png'))

# 2: O1 overlay -> alpha from luminance
src = os.path.join(RA, 'broll-eat1-ovl-arrow.png')
orig = os.path.join(HERE, 'ovl-arrow-original-rgb.png')
if not os.path.exists(orig):
    shutil.copy2(src, orig)
o = Image.open(orig).convert('RGB')
lum = o.convert('L').point(lambda v: 0 if v < 12 else min(255, int(v * 1.8)))
oa = o.copy(); oa.putalpha(lum)
bb = lum.point(lambda v: 255 if v > 20 else 0).getbbox()
oa.save(src)
prev = Image.new('RGB', o.size, (235, 238, 242)); prev.paste(oa, (0, 0), oa); prev.save(os.path.join(HERE, 'arrow-preview-on-white.png'))
print('arrow alpha', oa.mode, oa.size, 'content bbox', bb)

# 3: the FAILED image out of render-assets
bs = os.path.join(RA, 'broll-eat1-beanstalk.png')
if os.path.exists(bs):
    dst = os.path.join(CLIP, '_qa', 'rejected', 'broll-eat1-beanstalk.FAILED-final.png')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.move(bs, dst)
    print('moved failed beanstalk ->', dst)

# 4: SFX
for rel in ['transition_rapid_whoosh-tight.wav', 'Boom - Big Reveal-short.wav', 'Cash Register-ching.wav',
            'Riser Sound Effect-2s.wav', 'Impacts/Kick_Impact_01-short.wav', 'kinetic-text/knock-pop.wav',
            'kinetic-text/pop-1.mp3', 'kinetic-text/whoosh-4.mp3', 'kinetic-text/fast-swoosh.wav',
            'kinetic-text/swoosh-2.wav', 'kinetic-text/twinkle.wav']:
    d = os.path.join(RA, 'sfx', rel)
    if not os.path.exists(d):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(os.path.join(VC, 'assets', 'sfx', rel), d)
        print('sfx copied', rel)
    else:
        print('sfx present', rel)
