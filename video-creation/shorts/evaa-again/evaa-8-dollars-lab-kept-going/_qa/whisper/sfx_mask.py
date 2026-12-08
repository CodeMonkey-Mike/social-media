"""evaa-again clip 3: the ONE SFX-masking batch (SKILL row 7a), offline, zero renders.

Mixes the candidate cues onto the BARE spine audio exactly as Remotion does (linear gain, `dur` truncation,
optional linear tail fade), pushes the mix AND the bare spine through the same 48 kHz AAC chain the render
uses (encode-matched control), then writes one whisper_jobs.py jobs file: two STAGGERED short windows per cue
that lands within ~0.3 s of a word, on the mix and on the control, plus the opening-word check (0-3.4 s).

  python sfx_mask.py build      -> mix.m4a, control.m4a, jobs.json
  python sfx_mask.py report     -> side-by-side mix vs control per window (reads results.json)
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
BATCH = os.path.dirname(CLIP)
SPINE = os.path.join(BATCH, 'render-assets', 'evaa-8-dollars-lab-kept-going.mp4')
SFX = os.path.join(BATCH, '..', '..', 'assets', 'sfx')

# (name, t_start, file, vol, dur, fade, crest)  t_start = crest - attack_sec. Mirrors SFX_EAG3 in the constants.
CUES = [
    ('cover',   0.033, 'transition_rapid_whoosh-tight.wav', 0.12, 0.42, 0.0,  0.21),  # SHIPPED dur 0.30 fade 0.08 (timing fix after this batch)
    ('hook',    3.37,  'Boom - Big Reveal-short.wav',       0.14, 0.80, 0.35, 3.40),
    ('k1ching', 8.18,  'Cash Register-ching.wav',           0.12, 0.55, 0.25, 8.30),
    ('k1ding',  9.75,  'DING-093.wav',                      0.07, 0.45, 0.20, 9.90),
    ('o1tick',  11.98, 'accents/accent-timpani-clicker-01-a.wav', 0.10, 0.60, 0.30, 12.03),
    ('b3in',    14.67, 'transition_rapid_whoosh-tight.wav', 0.10, 0.42, 0.0,  14.85),
    ('k2shock', 18.86, 'ding/sudden-shock-tight.wav',       0.10, 0.40, 0.0,  19.15),
    ('b4in',    20.84, 'transition_rapid_whoosh-tight.wav', 0.12, 0.42, 0.0,  21.02),
    ('k3ding',  25.32, 'DING-093.wav',                      0.07, 0.40, 0.20, 25.47),
    ('riser',   26.98, 'Riser Sound Effect-2s.wav',         0.25, 2.14, 0.0,  29.00),
    ('climax',  28.97, 'Boom - Big Reveal-short.wav',       0.18, 0.90, 0.40, 29.00),
]
DURATION = 30.733

def ff(args):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)

def build():
    ins = ['-i', SPINE]
    parts = ['[0:a]aresample=48000,aformat=channel_layouts=stereo[base]']
    labels = ['[base]']
    for i, (name, t, f, vol, dur, fade, _) in enumerate(CUES, start=1):
        ins += ['-i', os.path.join(SFX, f)]
        chain = f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{dur},asetpts=N/SR/TB,volume={vol}'
        if fade:
            chain += f',afade=t=out:st={max(0.0, dur - fade):.3f}:d={fade}'
        chain += f',adelay={int(round(t * 1000))}|{int(round(t * 1000))}[c{i}]'
        parts.append(chain)
        labels.append(f'[c{i}]')
    parts.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=first[mix]')
    ff(ins + ['-filter_complex', ';'.join(parts), '-map', '[mix]', '-t', str(DURATION),
              '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', os.path.join(HERE, 'mix.m4a')])
    ff(['-i', SPINE, '-vn', '-t', str(DURATION), '-c:a', 'aac', '-b:a', '320k', '-ar', '48000',
        os.path.join(HERE, 'control.m4a')])
    jobs = []
    for name, t, f, vol, dur, fade, crest in CUES:
        for k, (a, b) in enumerate([(crest - 1.6, crest + 1.4), (crest - 1.0, crest + 2.0)]):
            a, b = max(0.0, a), min(DURATION - 0.1, b)
            for src in ('mix', 'control'):
                jobs.append({'id': f'{name}-w{k}-{src}', 'audio': os.path.join(HERE, f'{src}.m4a'),
                             'model': 'medium.en', 'clip': f'{a:.2f},{b:.2f}', 'language': 'en'})
    # opening-word check: is there a shouted "Oh" before "Look" (0.30-0.58 measures speech level)?
    for k, (a, b) in enumerate([(0.0, 3.4), (0.0, 2.4)]):
        jobs.append({'id': f'open-w{k}-control', 'audio': os.path.join(HERE, 'control.m4a'), 'model': 'medium.en',
                     'clip': f'{a:.2f},{b:.2f}', 'language': 'en', 'word_timestamps': True})
    json.dump(jobs, open(os.path.join(HERE, 'jobs.json'), 'w'), indent=1)
    print(len(jobs), 'jobs')

def report():
    res = json.load(open(os.path.join(HERE, 'results.json')))
    for name, *_ in CUES:
        for k in (0, 1):
            m = res.get(f'{name}-w{k}-mix', {}).get('text', '?').strip()
            c = res.get(f'{name}-w{k}-control', {}).get('text', '?').strip()
            flag = 'SAME' if m.lower() == c.lower() else 'DIFF'
            print(f'{flag} {name}-w{k}\n   mix: {m}\n   ctl: {c}')
    for k in (0, 1):
        r = res.get(f'open-w{k}-control', {})
        print(f'open-w{k}: {r.get("text", "?").strip()}')
        for w in r.get('words', [])[:6]:
            print('   ', w)

if __name__ == '__main__':
    {'build': build, 'report': report}[sys.argv[1]]()
