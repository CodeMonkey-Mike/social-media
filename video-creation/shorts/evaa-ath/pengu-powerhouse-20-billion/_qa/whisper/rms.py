"""evaa-ath clip 5: RMS (dBFS) of the bare spine in 20 ms steps over the given spans, to find word gaps for cue timing.
  python rms.py 13.5-14.1 25.9-26.5 ...
"""
import subprocess, sys, numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__))
SPINE = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'render-assets', 'pengu-powerhouse-20-billion.mp4'))
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', SPINE, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True)
a = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768
for span in sys.argv[1:]:
    s, e = map(float, span.split('-'))
    row = []
    for t in np.arange(s, e, 0.02):
        seg = a[int(t * 16000):int((t + 0.02) * 16000)]
        db = 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)
        row.append(f'{t:.2f}:{db:.0f}')
    print(span, ' '.join(row))
