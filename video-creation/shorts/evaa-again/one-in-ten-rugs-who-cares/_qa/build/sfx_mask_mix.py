"""One-off (this clip only): offline SFX-masking mixes for the row-7a whisper check, zero renders.

Parses SFX_EA4 from the comp constants, mixes every cue onto the BARE spine exactly as Remotion plays it
(start t, gain vol, truncated at dur, optional linear tail fade), and pushes both the mix and the bare spine
(the encode-matched CONTROL) through the same 48 kHz / AAC chain as the render. A second candidate mix swaps the
climax cue for a low boom. Writes the jobs JSON for whisper_jobs.py (staggered short windows per cue).
"""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLIP = HERE.parents[1]
BATCH = CLIP.parent
VC = BATCH.parents[1]
SPINE = BATCH / "render-assets" / "one-in-ten-rugs-who-cares.mp4"
SFXROOT = VC / "assets"
CONST = VC / "remotion" / "src" / "constants-evaa-again-one-in-ten-rugs-who-cares.ts"

src = CONST.read_text(encoding="utf-8")
body = src.split("export const SFX_EA4")[1]
cues = []
for m in re.finditer(r"\{\s*t:\s*([\d.]+),\s*src:\s*staticFile\('([^']+)'\),\s*vol:\s*([\d.]+),\s*dur:\s*([\d.]+)(?:,\s*fade:\s*([\d.]+))?", body):
    cues.append(dict(t=float(m[1]), src=m[2], vol=float(m[3]), dur=float(m[4]), fade=float(m[5]) if m[5] else 0.0))
print(f"{len(cues)} cues parsed")


def mix(cuelist, out):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(SPINE)]
    for c in cuelist:
        cmd += ["-i", str(SFXROOT / c["src"])]
    parts, labels = ["[0:a]aresample=48000,aformat=channel_layouts=stereo[base]"], ["[base]"]
    for i, c in enumerate(cuelist, 1):
        f = f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{c['dur']},asetpts=PTS-STARTPTS,volume={c['vol']}"
        if c["fade"]:
            f += f",afade=t=out:st={max(0, c['dur'] - c['fade']):.3f}:d={c['fade']}"
        f += f",adelay={int(round(c['t'] * 1000))}:all=1[s{i}]"
        parts.append(f)
        labels.append(f"[s{i}]")
    parts.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first[m]")
    cmd += ["-filter_complex", ";".join(parts), "-map", "[m]", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])


ctrl = HERE / "mask-control.m4a"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SPINE), "-vn", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", str(ctrl)], check=True)
mixA = HERE / "mask-mixA.m4a"
mix(cues, mixA)
# candidate B: the climax whoosh replaced by a short low boom, crest on the cut (23.40), attack 0.03
cuesB = [c for c in cues if c["t"] < 23] + [dict(t=23.37, src="sfx/Boom - Big Reveal-short.wav", vol=0.08, dur=1.05, fade=0.3)]
mixB = HERE / "mask-mixB.m4a"
mix(cuesB, mixB)

W = {  # staggered windows per cue (two offsets each), seconds in the spine
    "s1cover": ["0.0,2.5", "0.0,3.3"],
    "s2hook": ["1.4,4.2", "2.0,4.3"],
    "s3kaspa": ["3.4,6.4", "4.0,7.0"],
    "s4ding": ["7.0,10.0", "7.6,10.6"],
    "s5rug": ["9.8,12.9", "10.4,13.6"],
    "s6ching": ["14.1,17.1", "14.7,17.7"],
    "s7lab": ["16.8,19.8", "17.4,20.4"],
    "s8climax": ["21.8,25.2", "22.4,25.2"],
}
jobs = []
for k, wins in W.items():
    for j, w in enumerate(wins):
        for tag, f in (("ctrl", ctrl), ("mixA", mixA)):
            jobs.append({"id": f"{k}-w{j}-{tag}", "audio": str(f), "model": "medium.en", "clip": w, "language": "en"})
        if k == "s8climax":
            jobs.append({"id": f"{k}-w{j}-mixB", "audio": str(mixB), "model": "medium.en", "clip": w, "language": "en"})
# the 'players' vs 'plays' question (clip-plan stt fix, confirm by ear): two extra control windows
for j, w in enumerate(["9.3,12.3", "9.9,11.7"]):
    jobs.append({"id": f"plays-w{j}-ctrl", "audio": str(ctrl), "model": "medium.en", "clip": w, "language": "en"})
(HERE / "mask-jobs.json").write_text(json.dumps(jobs, indent=1), encoding="utf-8")
print(f"{len(jobs)} jobs -> {HERE / 'mask-jobs.json'}")
