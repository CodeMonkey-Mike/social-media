"""O1 overlay: glow-on-black -> true RGBA IN PLACE (sibling clip 4 precedent; original kept here as *.orig.png).
alpha = luminance boosted (glow + sparkles feather out), PLUS the avocado body made fully opaque (holes filled), so its
dark pupils and dark skin rim stay dark over the WHITE CMC page instead of turning see-through. Cropped to its bbox."""
import os, shutil, numpy as np
from PIL import Image
from scipy import ndimage
SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../render-assets/broll-eag1-guac-glow.png"))
ORIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "broll-eag1-guac-glow.orig.png")
if not os.path.exists(ORIG):
    shutil.copy2(SRC, ORIG)
im = Image.open(ORIG).convert("RGB")
a = np.asarray(im).astype(np.float32)
lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
alpha = np.clip((lum - 10) * 1.9, 0, 255)
core = lum > 55
lab, n = ndimage.label(core)
sizes = ndimage.sum(core, lab, range(1, n + 1))
body = lab == (1 + int(np.argmax(sizes)))
body = ndimage.binary_fill_holes(ndimage.binary_closing(body, iterations=6))
body = ndimage.binary_erosion(body, iterations=2)
alpha = np.maximum(alpha, body * 255.0)
alpha = ndimage.gaussian_filter(alpha, 0.8)
ys, xs = np.where(alpha > 8)
y0, y1, x0, x1 = max(0, ys.min() - 6), min(a.shape[0], ys.max() + 7), max(0, xs.min() - 6), min(a.shape[1], xs.max() + 7)
rgba = np.dstack([a, alpha]).clip(0, 255).astype(np.uint8)[y0:y1, x0:x1]
Image.fromarray(rgba, "RGBA").save(SRC)
print("wrote", SRC, rgba.shape, "body px", int(body.sum()))
