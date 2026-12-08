"""evaa-again clip 3: whisper-words.json -> whisper-words-verified.json (token fixes only; times kept).

  python make_verified.py [--oh START END]

  'Ava.' (5.32-5.88) -> 'EVAA.'  clip-plan stt_caption_fixes "Eva / Ava / a bar" -> EVAA (~194.2, clip 3).
  --oh S E : insert the shouted opening "Oh!" (S-E s) before "Look" and start "Look" at E. Used as --oh 0.30 0.96:
             the SFX-masking batch's two opening decodes of the encode-matched control both hear it ("OOOOH look at
             that man" / "oooooh look at that man", look at 0.96-1.06); 0.30-0.58 measures -15.4 dB (speech level).
             A missing word can never be a PHRASE_CORRECTION, so it is patched into the verified words.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
src = json.load(open(os.path.join(CLIP, 'whisper-words.json'), encoding='utf-8'))

n_fixed = 0
for seg in src['segments']:
    for w in seg['words']:
        if w['word'].strip() == 'Ava.' and abs(w['start'] - 5.32) < 0.05:
            w['word'] = ' EVAA.'; n_fixed += 1
assert n_fixed == 1, n_fixed

if '--oh' in sys.argv:
    i = sys.argv.index('--oh')
    s, e = float(sys.argv[i + 1]), float(sys.argv[i + 2])
    first = src['segments'][0]
    assert first['words'][0]['word'].strip() == 'Look'
    # the clip's pass stretched "Look" over the shout (0.58-1.10, p 0.03); both opening decodes of the encode-matched
    # control put "look" at ~0.96-1.06, so "Look" starts where the shout ends
    first['words'][0]['start'] = e
    first['words'].insert(0, {'word': ' Oh!', 'start': s, 'end': e, 'probability': 1.0})
    first['start'] = min(first['start'], s)

src['text'] = ''.join(w['word'] for seg in src['segments'] for w in seg['words'])
json.dump(src, open(os.path.join(CLIP, 'whisper-words-verified.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote whisper-words-verified.json:', src['text'][:120])
