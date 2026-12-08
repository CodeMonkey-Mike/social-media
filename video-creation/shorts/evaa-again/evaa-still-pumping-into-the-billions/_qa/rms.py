"""Per-20 ms RMS (dBFS) of an audio span: python rms.py <file> <start> <end>"""
import subprocess, sys, numpy as np
f, s, e = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s), "-t", str(e - s), "-i", f, "-vn", "-ac", "1", "-ar", "48000",
                      "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.float32)
n = 960
out = []
for i in range(0, len(x) - n + 1, n):
    r = np.sqrt(np.mean(x[i:i+n] ** 2)) + 1e-9
    out.append(f"{s + i/48000:.2f}:{20*np.log10(r):.0f}")
print(" ".join(out))
