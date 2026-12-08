"""evaa-ath clip 1: the ONE SFX-masking batch (SKILL row 7a), offline, zero renders, + the word checks.

Reads SFX_EAT1 straight from the constants file (t, src, vol, dur, fade), mixes every cue onto the BARE spine audio
exactly as Remotion does (Sequence from round(t*fps), dur truncation, optional linear tail fade), pushes the mix AND the
bare spine through the same 48 kHz AAC chain the render uses (encode-matched control), then writes ONE whisper_jobs.py
jobs file: two STAGGERED short windows per cue region on the mix and on the control (control windows carry word
timestamps, so the same batch settles the plan's "words to check by ear": the 2.90-3.56 "four hundred and eight.").
Every cue lands within ~0.3 s of a spoken word in this clip, so every cue is in a region.

  python sfx_mask.py build      -> mix.m4a, control.m4a, jobs.json
  python sfx_mask.py report     -> side-by-side mix vs control per window (reads results.json)
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
BATCH = os.path.dirname(CLIP)
VC = os.path.abspath(os.path.join(BATCH, '..', '..'))
SPINE = os.path.join(BATCH, 'render-assets', 'evaa-45-cents-to-18-59.mp4')
RA = os.path.join(BATCH, 'render-assets')
CONST = os.path.join(VC, 'remotion', 'src', 'constants-evaa-ath-evaa-45-cents-to-18-59.ts')
DURATION = 47.32
FPS = 30
REGIONS = [
    ('coverhook', [(0.0, 2.9), (0.0, 3.3)]),          # cover whoosh over "This", the hook boom before "It just"
    ('hookout',   [(2.0, 5.0), (2.6, 5.3)]),          # the swoosh back to base + the "400 and..." word question
    ('k1',        [(6.0, 9.9), (6.4, 10.2)]),         # pop on "market", knock before "2.9"
    ('b3',        [(9.6, 12.4), (10.2, 12.7)]),       # whoosh into "And it ran up"
    ('k2b4',      [(14.6, 18.2), (15.0, 18.8)]),      # ding in "six | million", kick before "There were unlocks"
    ('k3b5',      [(21.6, 24.6), (22.0, 25.0)]),      # pop on "sixty five", swoosh before "So the lowest"
    ('k4b6',      [(27.4, 30.8), (27.9, 31.2)]),      # pops on "28 cents" x2, whoosh before "I think"
    ('k5',        [(31.2, 33.9), (31.6, 34.3)]),      # knock before "45 cents"
    ('riser',     [(35.6, 39.9), (36.2, 40.3)]),      # riser under "18 dollars and 59", ching in "nine | cents"
    ('climax',    [(40.5, 43.5), (40.9, 43.9)]),      # boom before "It's crazy"
    ('o1',        [(43.2, 46.4), (43.6, 47.2)]),      # twinkle under "insane. | And I do think"
]

def cues():
    src = open(CONST, encoding='utf-8').read()
    body = src[src.index('export const SFX_EAT1'):]
    out = []
    for m in re.finditer(r"\{\s*t:\s*([\d.]+),\s*src:\s*staticFile\('([^']+)'\),\s*vol:\s*([\d.]+),\s*dur:\s*([\d.]+)(?:,\s*fade:\s*([\d.]+))?", body):
        t, f, vol, dur, fade = float(m.group(1)), m.group(2), float(m.group(3)), float(m.group(4)), float(m.group(5) or 0)
        t = round(t * FPS) / FPS
        dur = max(1, round(dur * FPS)) / FPS
        out.append((t, f, vol, dur, fade))
    return out

def ff(args):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)

def build():
    cs = cues()
    print(len(cs), 'cues:', [(round(c[0], 3), os.path.basename(c[1]), c[2]) for c in cs])
    ins = ['-i', SPINE]
    parts = ['[0:a]aresample=48000,aformat=channel_layouts=stereo[base]']
    labels = ['[base]']
    for i, (t, f, vol, dur, fade) in enumerate(cs, start=1):
        ins += ['-i', os.path.join(RA, f)]
        chain = f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{dur:.4f},asetpts=N/SR/TB,volume={vol}'
        if fade:
            chain += f',afade=t=out:st={max(0.0, dur - fade):.3f}:d={fade}'
        d = int(round(t * 1000))
        chain += f',adelay={d}|{d}[c{i}]'
        parts.append(chain)
        labels.append(f'[c{i}]')
    parts.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=first[mix]')
    ff(ins + ['-filter_complex', ';'.join(parts), '-map', '[mix]', '-t', str(DURATION),
              '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', os.path.join(HERE, 'mix.m4a')])
    ff(['-i', SPINE, '-vn', '-t', str(DURATION), '-c:a', 'aac', '-b:a', '320k', '-ar', '48000',
        os.path.join(HERE, 'control.m4a')])
    jobs = []
    for name, wins in REGIONS:
        for k, (a, b) in enumerate(wins):
            for s in ('mix', 'control'):
                jobs.append({'id': f'{name}-w{k}-{s}', 'audio': os.path.join(HERE, f'{s}.m4a'),
                             'model': 'medium.en', 'clip': f'{a:.2f},{b:.2f}', 'language': 'en',
                             'word_timestamps': s == 'control'})
    json.dump(jobs, open(os.path.join(HERE, 'jobs.json'), 'w'), indent=1)
    print(len(jobs), 'jobs')

def report():
    res = json.load(open(os.path.join(HERE, 'results.json')))
    norm = lambda s: re.sub(r'[^a-z0-9$ ]', '', s.lower()).split()
    for name, wins in REGIONS:
        for k in range(len(wins)):
            m = res.get(f'{name}-w{k}-mix', {}).get('text', '?').strip()
            c = res.get(f'{name}-w{k}-control', {}).get('text', '?').strip()
            flag = 'SAME' if norm(m) == norm(c) else 'DIFF'
            print(f'{flag} {name}-w{k} {wins[k]}\n   mix: {m}\n   ctl: {c}')
    for k in range(2):
        ws = res.get(f'hookout-w{k}-control', {}).get('words', [])
        print(f'hookout-w{k} control words:', ' '.join(f"{w.get('word','').strip()}@{w.get('start',0):.2f}" for w in ws))

if __name__ == '__main__':
    {'build': build, 'report': report}[sys.argv[1]]()
