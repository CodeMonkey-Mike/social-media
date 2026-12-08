"""evaa-ath clip 7: RMS profile (dBFS, 40 ms hops) of the spine audio over given spans.  python rms.py a-b [a-b ...]"""
import subprocess, sys, numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__))
SPINE = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'render-assets', 'evaa-run-two-weeks-old-keep-a-moon-bag-impact.mp4'))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SPINE, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
SR, H = 16000, 0.02
for span in sys.argv[1:]:
    a, b = map(float, span.split('-'))
    out = []
    t = a
    while t < b - 1e-6:
        seg = x[int(t * SR):int((t + H) * SR)]
        db = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9) if len(seg) else -99
        out.append(f'{t:.2f}:{db:.0f}')
        t += H
    print(span, ' '.join(out))
