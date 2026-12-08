"""evaa-ath clip 6: the ONE SFX-masking batch (SKILL row 7a), offline, zero renders, + the word checks.

Reads SFX_EATH6 straight from the constants file (t, src, vol, dur, fade), mixes every cue onto the BARE spine audio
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
SPINE = os.path.join(BATCH, 'render-assets', 'evaa-45-cents-to-18-59-impact.mp4')
RA = os.path.join(BATCH, 'render-assets')
CONST = os.path.join(VC, 'remotion', 'src', 'constants-evaa-ath-evaa-45-cents-to-18-59-impact.ts')
DURATION = 28.067
FPS = 30
REGIONS = [
    ('cover',   [(0.0, 2.6), (0.0, 3.0)]),        # cover whoosh over "This", knock-pop in the 0.86-0.96 dip
    ('k1',      [(2.2, 5.2), (2.6, 5.6)]),        # swoosh in the 3.62-3.82 silence; settles "four hundred and eight."
    ('b1in',    [(5.2, 9.0), (5.8, 10.1)]),       # boom onto the shout (6.80); settles the OMITTED 6.80-9.18 speech
    ('b1outk2', [(8.8, 12.4), (9.4, 12.9)]),      # whoosh-4 out of B1 (10.18), punch-2 on the $8 stamp (11.30)
    ('b2',      [(11.8, 14.8), (12.4, 15.3)]),    # whoosh into B2 (13.05); settles "because I/it went to"
    ('k3',      [(14.2, 16.8), (14.6, 17.2)]),    # knock-pop before "eighteen" (15.30)
    ('clicker', [(16.6, 19.6), (17.0, 20.0)]),    # the reels' clicker under "something or another cents"; 18.18 burst
    ('lock',    [(19.4, 22.0), (19.8, 22.4)]),    # ching in the "nine | cents" dip (20.50)
    ('spike',   [(21.8, 24.4), (22.2, 24.8)]),    # whoosh on the 22.92 base cut
    ('climax',  [(23.4, 27.0), (24.0, 27.95)]),   # riser into the boom (25.63); settles the closing "amazing." tail
]

def cues():
    src = open(CONST, encoding='utf-8').read()
    body = src[src.index('export const SFX_EATH6'):]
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
    for name, wins in REGIONS:
        for k in range(len(wins)):
            ws = res.get(f'{name}-w{k}-control', {}).get('words', [])
            off = wins[k][0]
            print(f'{name}-w{k} control words:', ' '.join(f"{w.get('word','').strip()}@{w.get('start',0)+off:.2f}" for w in ws))

if __name__ == '__main__':
    {'build': build, 'report': report}[sys.argv[1]]()
