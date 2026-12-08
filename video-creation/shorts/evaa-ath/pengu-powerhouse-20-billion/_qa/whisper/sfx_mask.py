"""evaa-ath clip 5: the ONE SFX-masking batch (SKILL row 7a), offline, zero renders, plus the word-source decode.

Reads SFX_EATH5 straight from the constants file (t, src, vol, dur, fade), mixes every cue onto the BARE spine audio
exactly as Remotion does (frame-rounded start + duration, linear gain, optional linear tail fade), pushes the mix AND
the bare spine through the same 48 kHz AAC chain the render uses (encode-matched control), then writes ONE
whisper_jobs.py jobs file: STAGGERED short windows per cue region (every cue here lands within ~0.3 s of a word), on
the mix and on the control, plus ONE whole-file word-timestamp decode of the spine (the caption word-source check; the
control windows double as the in-doubt phrase decodes: "for the Pepe" 16.5, "any mini multipliers" 22.0, "our cycle
top scenario, all season" 25.0).

  python sfx_mask.py build      -> mix.m4a, control.m4a, jobs.json
  python sfx_mask.py report     -> side-by-side mix vs control per window (reads results.json)
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
BATCH = os.path.dirname(CLIP)
VC = os.path.abspath(os.path.join(BATCH, '..', '..'))
SPINE = os.path.join(BATCH, 'render-assets', 'pengu-powerhouse-20-billion.mp4')
SFX = os.path.join(VC, 'assets')
CONST = os.path.join(VC, 'remotion', 'src', 'constants-evaa-ath-pengu-powerhouse-20-billion.ts')
DURATION = 28.88
FPS = 30
REGIONS = [
    ('cover',  [(0.0, 2.4), (0.0, 3.0)]),
    ('hook',   [(0.4, 3.4), (1.2, 4.0)]),
    ('k1',     [(3.8, 6.9), (4.3, 7.2)]),
    ('k1b',    [(6.0, 8.6), (6.6, 9.2)]),
    ('b3cut',  [(10.6, 13.0), (11.2, 13.6)]),
    ('kick',   [(12.4, 14.8), (13.0, 15.3)]),
    ('k2boom', [(14.2, 16.4), (14.6, 17.0)]),
    ('crown',  [(15.4, 18.2), (15.9, 18.6)]),
    ('k3',     [(18.0, 20.6), (18.6, 21.0)]),
    ('k4',     [(19.8, 22.2), (20.3, 22.6)]),
    ('strike', [(22.2, 24.6), (22.8, 25.0)]),
    ('riser',  [(23.9, 26.3), (24.5, 26.8)]),
    ('climax', [(25.4, 27.8), (26.0, 28.5)]),
]

def cues():
    src = open(CONST, encoding='utf-8').read()
    body = src[src.index('export const SFX_EATH5'):]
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
    jobs = [{'id': 'spine-whole', 'audio': SPINE, 'model': 'medium.en', 'language': 'en', 'word_timestamps': True}]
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
    print('WHOLE:', res['spine-whole']['text'])
    for name, wins in REGIONS:
        for k in range(len(wins)):
            m = res.get(f'{name}-w{k}-mix', {}).get('text', '?').strip()
            c = res.get(f'{name}-w{k}-control', {}).get('text', '?').strip()
            flag = 'SAME' if norm(m) == norm(c) else 'DIFF'
            print(f'{flag} {name}-w{k} {wins[k]}\n   mix: {m}\n   ctl: {c}')

if __name__ == '__main__':
    {'build': build, 'report': report}[sys.argv[1]]()
