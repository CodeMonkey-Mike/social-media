"""Offline SFX mix onto the bare spine (row 7a): control = spine -> 48k AAC; mix = spine + cues -> 48k AAC.
Cue list is parsed from the constants file so the test mixes exactly what the comp will play."""
import re, subprocess, sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
CONST = os.path.join(REPO, "video-creation/remotion/src/constants-evaa-again-evaa-still-pumping-into-the-billions.ts")
PUB = os.path.join(REPO, "video-creation/shorts/evaa-again/render-assets")
SPINE = os.path.join(PUB, "evaa-still-pumping-into-the-billions.mp4")
FPS = 30
tag = sys.argv[1] if len(sys.argv) > 1 else "mix"
src = open(CONST, encoding="utf-8").read()
block = src[src.index("SFX_EAG1: Sfx[] = ["):]
cues = []
for m in re.finditer(r"\{\s*t:\s*([\d.]+),\s*src:\s*staticFile\('([^']+)'\)(.*?)\}", block):
    t, f, rest = float(m.group(1)), m.group(2), m.group(3)
    g = lambda k, d: float(re.search(k + r":\s*([\d.]+)", rest).group(1)) if re.search(k + r":\s*([\d.]+)", rest) else d
    cues.append(dict(t=t, f=f, vol=g("vol", 0.55), dur=g("dur", 2.0), fade=g("fade", 0.0)))
if len(sys.argv) > 2:
    for k, v in json.loads(sys.argv[2]).items():
        cues[int(k)].update(v)
print(json.dumps(cues))
inputs = ["-i", SPINE]
parts = ["[0:a]aresample=48000,aformat=channel_layouts=stereo[base]"]
labels = ["[base]"]
for i, c in enumerate(cues):
    inputs += ["-i", os.path.join(PUB, c["f"]) if os.path.exists(os.path.join(PUB, c["f"])) else os.path.join(REPO, "video-creation/assets", c["f"])]
    durF = max(1, round(c["dur"] * FPS)); d = durF / FPS
    chain = f"[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{d:.4f},volume={c['vol']}"
    if c["fade"]:
        fadeF = max(1, round(c["fade"] * FPS))
        st = (durF - 1 - fadeF) / FPS
        chain += f",afade=t=out:st={st:.4f}:d={fadeF/FPS:.4f}"
    start = round(c["t"] * FPS) / FPS
    chain += f",adelay={int(round(start*1000))}|{int(round(start*1000))}[c{i}]"
    parts.append(chain); labels.append(f"[c{i}]")
parts.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first[out]")
out = os.path.join(HERE, f"{tag}.m4a")
ctl = os.path.join(HERE, "control.m4a")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(parts), "-map", "[out]", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", out], check=True)
if not os.path.exists(ctl):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SPINE, "-vn", "-af", "aresample=48000,aformat=channel_layouts=stereo", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", ctl], check=True)
print("wrote", out, ctl)
