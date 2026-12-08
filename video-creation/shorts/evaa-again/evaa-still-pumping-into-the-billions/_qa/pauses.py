"""Real pauses (RMS < -40 dB for >= 60 ms, 10 ms hop) vs Whisper word gaps."""
import json, subprocess, numpy as np
raw = subprocess.run(["ffmpeg","-v","error","-i","whisper/control.m4a","-ac","1","-ar","48000","-f","f32le","-"],capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.float32); hop = 480; win = 960
db = np.array([20*np.log10(np.sqrt(np.mean(x[i:i+win]**2))+1e-9) for i in range(0, len(x)-win, hop)])
q = db < -40
pauses, i = [], 0
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if (j - i) * 0.01 >= 0.06: pauses.append((i*0.01, j*0.01))
        i = j
    else: i += 1
w = [x for s in json.load(open("../whisper-words.json", encoding="utf-8"))["segments"] for x in s["words"]]
print("REAL PAUSES:", " ".join(f"{a:.2f}-{b:.2f}" for a, b in pauses))
print("WHISPER GAPS>=0.06 (after word):")
for k in range(1, len(w)):
    g = w[k]["start"] - w[k-1]["end"]
    if g >= 0.06: print(f"  {w[k-1]['end']:.2f}-{w[k]['start']:.2f} after {w[k-1]['word'].strip()!r} before {w[k]['word'].strip()!r}")
