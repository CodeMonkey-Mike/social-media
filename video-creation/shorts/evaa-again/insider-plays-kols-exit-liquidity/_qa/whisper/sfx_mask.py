"""evaa-again clip 5: the ONE SFX-masking batch (SKILL row 7a), offline, zero renders.

Mixes the candidate cues onto the BARE spine audio exactly as Remotion does (linear gain, `dur` truncation,
optional linear tail fade), pushes the mix AND the bare spine through the same 48 kHz AAC chain the render
uses (encode-matched control), then writes one whisper_jobs.py jobs file: two STAGGERED short windows per cue
(every cue here lands within ~0.3 s of a spoken word: speech is continuous), on the mix and on the control.

  python sfx_mask.py build      -> mix.m4a, control.m4a, jobs.json
  python sfx_mask.py report     -> side-by-side mix vs control per window (reads results.json)
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
BATCH = os.path.dirname(CLIP)
SPINE = os.path.join(BATCH, 'render-assets', 'insider-plays-kols-exit-liquidity.mp4')
SFX = os.path.join(BATCH, '..', '..', 'assets', 'sfx')

# (name, t_start, file, vol, dur, fade, crest)  t_start = crest - attack_sec. Mirrors SFX_EAG5 in the constants.
CUES = [
    ('cover',  0.033, 'transition_rapid_whoosh-tight.wav', 0.10, 0.30, 0.08, 0.21),
    ('chip1',  0.72,  'kinetic-text/pop-1.mp3',            0.12, 0.55, 0.10, 1.12),
    ('chip2',  1.82,  'kinetic-text/pop-1.mp3',            0.12, 0.55, 0.10, 2.22),
    ('chip3',  2.76,  'kinetic-text/pop-1.mp3',            0.12, 0.55, 0.10, 3.16),
    ('b1wh',   3.84,  'transition_rapid_whoosh-tight.wav', 0.11, 0.42, 0.0,  4.02),
    ('b1kick', 3.80,  'Impacts/Kick_Impact_01-short.wav',  0.14, 0.45, 0.20, 3.99),
    ('b2boing',7.48,  'kinetic-text/cartoon-accent.mp3',   0.08, 0.75, 0.15, 8.04),  # MASKED 'Right,' in both windows:
    #   SHIPPED as transition_rapid_whoosh-tight t 7.80 vol 0.10 dur 0.36 fade 0.10 (crest 7.98, in the gap)
    ('ring',   10.14, 'kinetic-text/knock-pop.wav',        0.18, 0.35, 0.10, 10.14),
    ('check',  14.53, 'DING-093.wav',                      0.08, 0.45, 0.20, 14.68),
    ('box1',   16.18, 'kinetic-text/pop-1.mp3',            0.10, 0.55, 0.10, 16.58),
    ('instag', 18.66, 'kinetic-text/knock-pop.wav',        0.16, 0.35, 0.10, 18.66),
    ('b4wh',   20.26, 'transition_rapid_whoosh-tight.wav', 0.11, 0.42, 0.0,  20.44),
    ('bait',   23.06, 'kinetic-text/whoosh-4.mp3',         0.10, 0.60, 0.15, 23.40),
    ('baittag',24.30, 'kinetic-text/pop-1.mp3',            0.12, 0.55, 0.10, 24.70),
    ('riser',  24.50, 'Riser Sound Effect-2s.wav',         0.22, 2.10, 0.0,  26.52),
    ('climax', 26.38, 'Impacts/Impact_Hit_01-2-short.wav', 0.16, 0.55, 0.25, 26.52),
    ('exitbm', 27.27, 'Boom - Big Reveal-short.wav',       0.12, 0.80, 0.40, 27.30),
]
DURATION = 29.233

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

if __name__ == '__main__':
    {'build': build, 'report': report}[sys.argv[1]]()
