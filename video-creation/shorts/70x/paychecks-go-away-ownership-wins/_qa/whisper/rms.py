"""70x clip 3: 10 ms RMS envelope of the bare spine (dBFS) over given spans, to place SFX crests in REAL silence."""
import subprocess, sys
import numpy as np
SPINE = r'..\..\..\render-assets\paychecks-go-away-ownership-wins.mp4'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SPINE, '-vn', '-ac', '1', '-ar', '48000', '-f', 's16le', '-'],
                     capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
for span in sys.argv[1:]:
    a, b = map(float, span.split('-'))
    out = []
    for t in np.arange(a, b, 0.02):
        s = x[int(t * 48000):int((t + 0.02) * 48000)]
        db = 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)
        out.append(f'{t:.2f}:{db:.0f}')
    print(span, ' '.join(out))
