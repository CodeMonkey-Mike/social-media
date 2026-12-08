"""Offline SFX mix for the row-7a masking batch (clip 2 of 70x). Mimics Remotion: each cue starts at
round(t*30)/30, plays `dur` s (frame-rounded) at linear `vol`, optional linear fade over the last `fade` s.
Writes control.m4a (bare spine through 48k AAC) and mix.m4a (spine + cues, same chain)."""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
VC = HERE.parents[4]
SPINE = VC / "shorts/70x/render-assets/lab-20x-call-did-353x.mp4"
SFX = VC / "assets/sfx"
cues = json.load(open(sys.argv[1] if len(sys.argv) > 1 else HERE / "sfx_cues.json"))
out_mix = HERE / (sys.argv[2] if len(sys.argv) > 2 else "mix.m4a")
FPS = 30
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
run(["ffmpeg", "-y", "-v", "error", "-i", str(SPINE), "-vn", "-ac", "2", "-ar", "48000", "-c:a", "aac", "-b:a", "320k", str(HERE / "control.m4a")])
inputs, chains = ["-i", str(SPINE)], []
labels = ["[0:a]aresample=48000,aformat=channel_layouts=stereo[base]"]
for i, c in enumerate(cues, 1):
    inputs += ["-i", str(SFX / c["src"])]
    start = round(c["t"] * FPS) / FPS
    durF = max(1, round(c.get("dur", 2) * FPS)); dur = durF / FPS
    f = f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{dur:.4f},asetpts=PTS-STARTPTS,volume={c['vol']}"
    if c.get("fade"):
        fd = max(1, round(c["fade"] * FPS)) / FPS
        f += f",afade=t=out:st={max(0, dur - fd - 1 / FPS):.4f}:d={fd:.4f}"
    f += f",adelay={int(round(start * 1000))}|{int(round(start * 1000))}[c{i}]"
    labels.append(f)
mix = "[base]" + "".join(f"[c{i}]" for i in range(1, len(cues) + 1)) + f"amix=inputs={len(cues) + 1}:normalize=0:duration=first[out]"
labels.append(mix)
run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(labels), "-map", "[out]", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", str(out_mix)])
print("ok", out_mix)
