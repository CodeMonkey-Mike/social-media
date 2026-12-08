"""70x clip 3: stage-2 asset prep (run once; idempotent).

  1. The two images still FAILED after visual-qa round 2 leave render-assets/ for _qa/rejected/ (zero orphans):
     broll-70x3-hook-paychecks.png (fake writing on the checks) and broll-70x3-dividend-tree.png (dollar signs on the
     coins). Their beats are remapped (BROLL-PLAN "Stage-2 remaps"), never regenerated here.
  2. broll-70x3-ovl-trophy.png -> true RGBA IN PLACE (glow-on-black -> un-premultiplied alpha from max channel), so the
     gold reads over the WHITE TradingView chart. The visual-qa-checked RGB original is kept as
     _qa/build/ovl-trophy-original-rgb.png.
"""
import os, shutil
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
RA = os.path.abspath(os.path.join(CLIP, '..', 'render-assets'))
REJ = os.path.join(CLIP, '_qa', 'rejected')
os.makedirs(REJ, exist_ok=True)

for f in ('broll-70x3-hook-paychecks.png', 'broll-70x3-dividend-tree.png'):
    src = os.path.join(RA, f)
    if os.path.exists(src):
        dst = os.path.join(REJ, f.replace('.png', '.failed-final.png'))
        shutil.move(src, dst)
        print('moved', f, '->', dst)

src = os.path.join(RA, 'broll-70x3-ovl-trophy.png')
orig = os.path.join(HERE, 'ovl-trophy-original-rgb.png')
if not os.path.exists(orig):
    shutil.copy2(src, orig)
o = np.asarray(Image.open(orig).convert('RGB')).astype(np.float32)
mx = o.max(axis=2)
a = np.clip((mx - 14) * 2.4, 0, 255)                      # pure black -> 0, the gold body (max >= ~120) -> opaque
safe = np.maximum(a, 1) / 255.0
rgb = np.clip(o / safe[..., None], 0, 255)                # un-premultiply: no dark fringe over a light chart
rgba = np.dstack([rgb, a]).astype(np.uint8)
Image.fromarray(rgba, 'RGBA').save(src)
for bg, name in (((255, 255, 255), 'trophy-on-white.png'), ((20, 20, 30), 'trophy-on-dark.png')):
    im = Image.new('RGB', (o.shape[1], o.shape[0]), bg)
    im.paste(Image.fromarray(rgba, 'RGBA'), (0, 0), Image.fromarray(rgba, 'RGBA'))
    im.resize((im.width // 3, im.height // 3)).save(os.path.join(HERE, name))
print('trophy RGBA', rgba.shape)
