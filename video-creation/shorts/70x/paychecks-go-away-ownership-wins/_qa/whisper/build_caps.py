"""70x clip 3: the EXACT caption build (canonical captions skill, montserrat), run from anywhere.

  python build_caps.py
1. make whisper-words-verified.json = the clip's own whisper-words.json + the stage-2 word fixes listed in FIXES
   (each one backed by the medium.en control decodes of the ONE SFX-masking batch, results.json).
2. build_captions.py --words whisper-words-verified.json --style montserrat --var CAPTIONS_SX3 (defaults otherwise)
3. write remotion/src/captionsSeventyXPaychecks.ts = a header + the builder's output, byte for byte.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
VC = os.path.abspath(os.path.join(CLIP, '..', '..', '..'))
SRC = os.path.join(CLIP, 'whisper-words.json')
VER = os.path.join(CLIP, 'whisper-words-verified.json')
OUT = os.path.join(VC, 'remotion', 'src', 'captionsSeventyXPaychecks.ts')
COLORIZE = 'r=paychecks,jobs,away,lower,losers y=ownership,dividend,dividends,assets,money gr=winners'
# (start, heard, fixed, why)
FIXES = [
]

d = json.load(open(SRC, encoding='utf-8'))
n = 0
for seg in d['segments']:
    for w in seg['words']:
        for (st, heard, fixed, why) in FIXES:
            if abs(w['start'] - st) < 0.02 and w['word'].strip() == heard:
                w['word'] = w['word'].replace(heard.strip(), fixed); n += 1
assert n == len(FIXES), (n, FIXES)
json.dump(d, open(VER, 'w', encoding='utf-8'), indent=1)

r = subprocess.run([sys.executable, os.path.join(VC, 'skills', 'captions', 'build_captions.py'), '--words', VER,
                    '--style', 'montserrat', '--var', 'CAPTIONS_SX3', '--colorize', COLORIZE],
                   capture_output=True, text=True, encoding='utf-8')
if r.returncode:
    sys.exit(r.stderr)
body = r.stdout[r.stdout.index('export const'):]
fixes = '; '.join(f'"{h.strip()}" -> "{f.strip()}" at {s:.2f} ({why})' for s, h, f, why in FIXES) or 'none'
hdr = f"""// batch 70x / clip #3 - `paychecks-go-away-ownership-wins` (FULL)
// CANONICAL captions skill output. Never hand-authored. Rebuilt by this EXACT invocation:
//   python video-creation/shorts/70x/paychecks-go-away-ownership-wins/_qa/whisper/build_caps.py
//   = whisper-words-verified.json, then build_captions.py --style montserrat --var CAPTIONS_SX3
//     --colorize "{COLORIZE}"
// WORD SOURCE: whisper-words-verified.json = the clip's own whisper-words.json with these fixes: {fixes}.
// The word stream was scanned for unexplained gaps: the largest are 0.46 s (18.18-18.64) and 0.42 s (8.98-9.40), both
// real sentence-end pauses; no omitted speech. Stage-1 STT traps already correct in this clip's words: "world" (5.14),
// "making their money" (10.00), "If you're here right now" (12.20).
"""
open(OUT, 'w', encoding='utf-8', newline='\n').write(hdr + body)
print(r.stderr.strip()); print('wrote', OUT); print(body)
