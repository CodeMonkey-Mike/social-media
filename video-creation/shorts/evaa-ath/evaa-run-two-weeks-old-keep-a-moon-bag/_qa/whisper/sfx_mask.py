"""evaa-ath clip 2: the ONE SFX-masking batch (SKILL row 7a), offline, zero renders, + the word checks.

Reads SFX_EAT2 straight from the constants file (t, src, vol, dur, fade), mixes every cue onto the BARE spine audio
exactly as Remotion does (Sequence from round(t*fps), dur truncation, optional linear tail fade), pushes the mix AND the
bare spine through the same 48 kHz AAC chain the render uses (encode-matched control), then writes ONE whisper_jobs.py
jobs file: STAGGERED short windows per cue region on the mix and on the control (control windows carry word
timestamps, so the same batch settles the plan's "words to check by ear"), plus one whole-file control decode.

  python sfx_mask.py build      -> mix.m4a, control.m4a, jobs.json
  python sfx_mask.py report     -> side-by-side mix vs control per window (reads results.json)
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
BATCH = os.path.dirname(CLIP)
VC = os.path.abspath(os.path.join(BATCH, '..', '..'))
SPINE = os.path.join(BATCH, 'render-assets', 'evaa-run-two-weeks-old-keep-a-moon-bag.mp4')
RA = os.path.join(BATCH, 'render-assets')
CONST = os.path.join(VC, 'remotion', 'src', 'constants-evaa-ath-evaa-run-two-weeks-old-keep-a-moon-bag.ts')
DURATION = 62.93
FPS = 30
REGIONS = [
    ('cover',  [(0.0, 2.6), (0.0, 3.2)]),
    ('k1lab',  [(2.0, 4.8), (2.4, 5.3)]),
    ('hook',   [(4.2, 7.4), (4.7, 8.0)]),
    ('k2',     [(8.2, 11.2), (8.6, 11.3)]),
    ('b2',     [(15.0, 18.0), (15.5, 19.9)]),
    ('boom',   [(22.6, 25.8), (23.2, 26.2)]),
    ('months', [(27.6, 31.5), (28.2, 31.4)]),
    ('b3',     [(33.4, 36.8), (34.0, 37.2)]),
    ('k4',     [(40.2, 42.8), (40.6, 43.0)]),
    ('k5b4',   [(43.0, 46.4), (45.0, 49.4)]),
    ('b5',     [(47.8, 51.4), (48.3, 50.6)]),
    ('k6',     [(52.6, 55.4), (53.2, 55.6)]),
    ('climax', [(56.6, 60.6), (57.4, 61.4), (58.6, 62.9)]),
]

def cues():
    src = open(CONST, encoding='utf-8').read()
    body = src[src.index('export const SFX_EAT2'):]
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
    jobs = [{'id': 'whole-control', 'audio': os.path.join(HERE, 'control.m4a'), 'model': 'medium.en',
             'language': 'en', 'word_timestamps': True}]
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

if __name__ == '__main__':
    {'build': build, 'report': report}[sys.argv[1]]()
