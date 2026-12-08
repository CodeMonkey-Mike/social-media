"""RMS (dB) of the bare spine in 20 ms steps over given ranges: python rms.py a-b [c-d ...]"""
import subprocess, sys, numpy as np, os
SP = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'render-assets', 'kaspa-no-binance-in-a-bear-market.mp4'))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SP, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
for rg in sys.argv[1:]:
    a, b = map(float, rg.split('-'))
    out = []
    t = a
    while t < b - 1e-6:
        s = x[int(t * 16000):int((t + 0.02) * 16000)]
        db = 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)
        out.append(f'{t:.2f}:{db:.0f}')
        t += 0.02
    print(rg, ' '.join(out))
