"""Cut Mike and his mic out of the kitchen video's thumbnail (youtu.be/1QIBQBsBlIQ). His own pixels, no image model."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from pymatting import estimate_alpha_cf, estimate_foreground_ml
from rembg import new_session, remove

HERE = Path(__file__).resolve().parent
src = Image.open(HERE / "assets/source.jpg").convert("RGB")
rgb = np.asarray(src).astype(np.float64) / 255
h, w = rgb.shape[:2]
a0 = np.asarray(remove(src, session=new_session("isnet-general-use"), only_mask=True)).astype(np.float32) / 255
Image.fromarray((a0 * 255).astype(np.uint8)).save(HERE / "_qa/mask0.png")
n, lab, st, _ = cv2.connectedComponentsWithStats((a0 > .5).astype(np.uint8))
main = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
a0[cv2.dilate((lab == main).astype(np.uint8), np.ones((15, 15), np.uint8)) == 0] = 0
k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
fg = cv2.erode((a0 > .9).astype(np.uint8), k(6), borderType=cv2.BORDER_REPLICATE) > 0
bg = cv2.erode((a0 < .1).astype(np.uint8), k(8), borderType=cv2.BORDER_REPLICATE) > 0
tri = np.full((h, w), .5)
tri[fg], tri[bg] = 1, 0
X = 440
alpha = np.zeros((h, w))
alpha[:, X:] = np.clip(estimate_alpha_cf(rgb[:, X:], tri[:, X:]), 0, 1)
alpha[alpha < .03] = 0
alpha[alpha > .97] = 1
f = rgb.copy()
f[:, X:] = estimate_foreground_ml(rgb[:, X:], alpha[:, X:])
f = np.where((alpha >= 1)[..., None], rgb, np.clip(f, 0, 1))
up = cv2.resize(np.dstack([f * alpha[..., None], alpha]).astype(np.float32), (1920, 1080), interpolation=cv2.INTER_LANCZOS4)
A = np.clip(up[..., 3], 0, 1)
C = np.clip(up[..., :3] / np.maximum(A[..., None], 1e-3), 0, 1)
out = Image.fromarray((np.dstack([C, A]) * 255 + .5).astype(np.uint8), "RGBA")
out.save(HERE / "assets/mike-cut.png")
sheet = Image.new("RGB", (1920, 540))
for i, col in enumerate([(120, 70, 220), (255, 110, 20)]):
    c = Image.new("RGBA", (1920, 1080), col + (255,))
    c.alpha_composite(out)
    sheet.paste(c.convert("RGB").resize((960, 540)), (960 * i, 0))
sheet.save(HERE / "_qa/cut.jpg", quality=92)
print("pieces", n - 1, "bbox", out.getbbox())
