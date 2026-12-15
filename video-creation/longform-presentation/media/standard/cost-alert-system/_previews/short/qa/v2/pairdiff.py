# Mean abs diff between two stills, optionally masking a caption band (y0-y1), to check a seam's before/inside frames match.
import sys
import numpy as np
from PIL import Image
a, b, y0, y1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
A = np.asarray(Image.open(a).convert('RGB')).astype(np.int16)
B = np.asarray(Image.open(b).convert('RGB')).astype(np.int16)
m = np.ones(A.shape[:2], bool)
if y1 > y0:
    m[y0:y1] = False
d = np.abs(A - B)[m]
print(f'{a} vs {b} mask y{y0}-{y1}: mean {d.mean():.3f} max {d.max()} px>8: {(d.max(axis=-1) > 8).sum() if d.ndim > 1 else (d > 8).sum()}')
