"""evaa-ath clip 4: the ONE SFX-masking batch (SKILL row 7a), offline, zero renders.

Reads SFX_EATH4 straight from the constants file (t, src, vol, dur, fade), mixes every cue onto the BARE spine audio
exactly as Remotion does (linear gain, `dur` truncation, optional linear tail fade), pushes the mix AND the bare spine
through the same 48 kHz AAC chain the render uses (encode-matched control), then writes one whisper_jobs.py jobs file:
STAGGERED short windows per cue region (every cue here lands within ~0.3 s of a word), on the mix and on the control.

  python sfx_mask.py build      -> mix.m4a, control.m4a, jobs.json
  python sfx_mask.py report     -> side-by-side mix vs control per window (reads results.json)
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
BATCH = os.path.dirname(CLIP)
VC = os.path.abspath(os.path.join(BATCH, '..', '..'))
SPINE = os.path.join(BATCH, 'render-assets', 'kaspa-no-binance-in-a-bear-market.mp4')
SFX = os.path.join(VC, 'assets')
CONST = os.path.join(VC, 'remotion', 'src', 'constants-evaa-ath-kaspa-no-binance-in-a-bear-market.ts')
DURATION = 45.56
FPS = 30
# (region, [windows]) - two or three staggered windows per region of cues
REGIONS = [
    ('cover',  [(0.0, 2.3), (0.0, 2.9)]),
    ('hook',   [(1.5, 4.1), (2.0, 4.7)]),
    ('k1pop',  [(6.0, 8.6), (6.5, 9.0)]),
    ('k1kick', [(7.9, 10.6), (8.4, 11.1)]),
    ('k2',     [(13.2, 15.8), (13.7, 16.4)]),
    ('b3',     [(16.2, 19.1), (16.8, 19.2)]),
    ('fomo',   [(23.6, 26.3), (24.2, 26.9)]),
    ('b4',     [(26.4, 29.1), (27.0, 29.7)]),
    ('b5',     [(30.0, 32.6), (30.6, 33.2)]),
    ('k5',     [(34.3, 37.0), (34.9, 37.6)]),
    ('o1',     [(37.2, 39.8), (37.8, 40.5)]),
    ('climax', [(40.6, 43.3), (41.3, 44.1), (41.9, 44.6)]),
]

def cues():
    src = open(CONST, encoding='utf-8').read()
    body = src[src.index('export const SFX_EATH4'):]
    out = []
    for m in re.finditer(r"\{\s*t:\s*([\d.]+),\s*src:\s*staticFile\('([^']+)'\),\s*vol:\s*([\d.]+),\s*dur:\s*([\d.]+)(?:,\s*fade:\s*([\d.]+))?", body):
        t, f, vol, dur, fade = float(m.group(1)), m.group(2), float(m.group(3)), float(m.group(4)), float(m.group(5) or 0)
        # Remotion: Sequence from round(t*fps), durationInFrames round(dur*fps); fade over the last `fade` s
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
