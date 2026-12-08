"""Row-mean gradient scan for the screen-share / webcam seam: python seam.py <spine> t1 t2 ..."""
import subprocess, sys, numpy as np
f = sys.argv[1]
for t in sys.argv[2:]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", t, "-i", f, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.uint8).reshape(1920, 1080).astype(float)
    rm = a.mean(axis=1)
    d = np.abs(np.diff(rm))
    lo, hi = 780, 940
    k = lo + int(np.argmax(d[lo:hi]))
    top3 = sorted(range(lo, hi), key=lambda i: -d[i])[:3]
    print(f"t={t}: max step between rows {k}/{k+1} ({d[k]:.1f}); top3 {[(i, round(d[i],1)) for i in top3]}")
