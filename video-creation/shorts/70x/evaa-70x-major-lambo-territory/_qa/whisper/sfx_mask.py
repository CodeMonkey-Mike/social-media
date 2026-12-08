"""70x clip 1: the ONE SFX-masking batch (SKILL row 7a), offline, zero renders.

Reads SFX_SX1 straight from the constants file (t, src, vol, dur, fade), mixes every cue onto the BARE spine audio
exactly as Remotion does (Sequence from round(t*fps), linear gain, `dur` truncation, optional linear tail fade), pushes
the mix AND the bare spine through the same 48 kHz AAC chain the render uses (encode-matched control), then writes one
whisper_jobs.py jobs file: STAGGERED short windows per cue region, on the mix and on the control. The control windows
also give the stage-2 read of "dividend" vs "dividends" (11.78-12.04) before the captions are built.

  python sfx_mask.py build      -> mix.m4a, control.m4a, jobs.json
  python sfx_mask.py report     -> side-by-side mix vs control per window (reads results.json)
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
BATCH = os.path.dirname(CLIP)
VC = os.path.abspath(os.path.join(BATCH, '..', '..'))
SPINE = os.path.join(BATCH, 'render-assets', 'evaa-70x-major-lambo-territory.mp4')
SFX = os.path.join(VC, 'assets')
CONST = os.path.join(VC, 'remotion', 'src', 'constants-70x-evaa-70x-major-lambo-territory.ts')
DURATION = 31.267
FPS = 30
REGIONS = [
    ('cover',  [(0.0, 2.6), (0.0, 3.1)]),
    ('hook',   [(0.6, 3.4), (1.0, 3.9)]),
    ('b2',     [(2.4, 5.4), (2.9, 5.9)]),
    ('k1',     [(7.0, 10.2), (7.6, 10.9)]),
    ('b3',     [(9.8, 12.6), (10.4, 13.0)]),
    ('rug',    [(12.0, 15.2), (12.6, 15.9)]),
    ('b4',     [(19.0, 22.0), (19.6, 22.5)]),
    ('k3',     [(22.0, 25.0), (22.6, 25.4)]),
    ('riser',  [(24.6, 27.4), (25.2, 27.5)]),
    ('climax', [(26.6, 30.0), (27.0, 30.4)]),
    ('end',    [(29.0, 31.2), (29.5, 31.2)]),
]

def cues():
    src = open(CONST, encoding='utf-8').read()
    body = src[src.index('export const SFX_SX1'):]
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
    print(len(cs), 'cues:', [(round(c[0], 3), os.path.basename(c[1]), c[2], round(c[3], 3), c[4]) for c in cs])
    ins = ['-i', SPINE]
    parts = ['[0:a]aresample=48000,aformat=channel_layouts=stereo[base]']
    labels = ['[base]']
    for i, (t, f, vol, dur, fade) in enumerate(cs, start=1):
        ins += ['-i', os.path.join(SFX, f)]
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
                             'model': 'medium.en', 'clip': f'{a:.2f},{b:.2f}', 'language': 'en'})
    jobs.append({'id': 'whole-control', 'audio': os.path.join(HERE, 'control.m4a'), 'model': 'medium.en',
                 'language': 'en', 'word_timestamps': True})
    json.dump(jobs, open(os.path.join(HERE, 'jobs.json'), 'w'), indent=1)
    print(len(jobs), 'jobs')

def report():
    res = json.load(open(os.path.join(HERE, 'results-masking.json')))   # the ONE batch, run on the 12-cue mix
    norm = lambda s: re.sub(r'[^a-z0-9$ ]', '', s.lower()).split()
    for name, wins in REGIONS:
        for k in range(len(wins)):
            m = res.get(f'{name}-w{k}-mix', {}).get('text', '?').strip()
            c = res.get(f'{name}-w{k}-control', {}).get('text', '?').strip()
            flag = 'SAME' if norm(m) == norm(c) else 'DIFF'
            print(f'{flag} {name}-w{k} {wins[k]}\n   mix: {m}\n   ctl: {c}')

if __name__ == '__main__':
    {'build': build, 'report': report}[sys.argv[1]]()
