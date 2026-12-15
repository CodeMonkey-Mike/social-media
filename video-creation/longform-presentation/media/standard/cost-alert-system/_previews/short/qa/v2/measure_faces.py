# Face box per frame on the short's FACE span intermediates (OpenCV Haar), to place the face-span captions off the face.
import sys, cv2, json
out = {}
for path in sys.argv[1:]:
    cap = cv2.VideoCapture(path)
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    rows = []
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        small = cv2.resize(g, (540, 960))
        fs = casc.detectMultiScale(small, 1.1, 5, minSize=(120, 120))
        if len(fs):
            x, y, w, h = max(fs, key=lambda r: r[2] * r[3])
            rows.append((i, 2 * x, 2 * y, 2 * (x + w), 2 * (y + h)))
        i += 1
    n = i
    if rows:
        xs0 = [r[1] for r in rows]; ys0 = [r[2] for r in rows]; xs1 = [r[3] for r in rows]; ys1 = [r[4] for r in rows]
        cx = sorted([(r[1] + r[3]) / 2 for r in rows])
        out[path] = dict(frames=n, detected=len(rows), x0_min=min(xs0), x1_max=max(xs1), y0_min=min(ys0), y0_med=sorted(ys0)[len(ys0)//2],
                         y1_max=max(ys1), cx_med_pct=round(100 * cx[len(cx)//2] / 1080, 1), cx_min_pct=round(100 * cx[0] / 1080, 1), cx_max_pct=round(100 * cx[-1] / 1080, 1),
                         at_1s=[r for r in rows if abs(r[0] - 30) <= 3])
print(json.dumps(out, indent=1, default=int))
