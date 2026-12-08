"""evaa-ath clip 3: whisper-words.json -> whisper-words-verified.json (token fixes + the omitted words patched in).

  python make_verified.py

Sources: the clip's own whisper-words.json, checked against ONE medium.en CPU decode batch of the bare spine
(words-results.json: whole file + windows 0-4.6, 7.0-10.6, 21.8-25.7, 27.4-31.05, all with word timestamps).
  1. 'a' 'bar' (1.90-2.74)   -> ONE token 'EVAA' (both decodes: "Ava" 1.82/1.84; clip-plan stt fix Ava -> EVAA).
  2. 'man.' (4.44-4.44, zero length) -> 3.88-4.26 (both decodes: man 3.72-4.26/4.28; 4.24-4.36 measures -46..-60 dB).
  3. OMITTED WORDS: the JSON jumps 'idea' (8.02) -> 'Like' (9.70) though 8.02-9.70 measures speech level (-15..-31 dB).
     Both decodes hear "that it was gonna be": that 8.06-8.52, it 8.52-8.82, was 8.82-9.06, gonna 9.06-9.26,
     be 9.26-9.54 (window decode). 'Like' moved to start at 9.56 (both decodes 9.54/9.56).
  4. 'sons' (17.36) -> 'tons' (clip-plan stt fix "signs of dry powder" -> tons).
  5. 'in' 'to' (20.46-21.04) -> ONE token 'into' (both decodes: "into").
  6. 'able' (22.84-23.08) -> 'EVAA' (both decodes: "Ava"; clip-plan stt fix).
  7. 'million' (30.76-31.04) -> 'millions' (the clip-plan's line "you're in the millions"; NOTE both decodes hear
     "million" and 30.84-31.08 shows no sibilant energy (3.5-10 kHz share 0.00-0.01 vs 0.82-0.87 on the s of "So",
     23.10): Mike may have swallowed the s. Captioned to the title's word, flagged in needs_review.)
  8. SENTENCE STOPS (token text only, times kept), so the caption groups break where he does: 'months' -> 'months.'
     (12.94), 'powder' (17.36) -> 'powder.' (the restatement "tons of dry powder" starts a new group), 'EVAA' (23.08)
     -> 'EVAA.' and 'other' (25.60) -> 'other.' (the window decode 21.8-25.7 punctuates both).
  9. 'I' 'Rotated' (19.16-19.82, 19.82-20.46) -> I 19.18-19.46, Rotated 19.54-20.46: the spine dips to -41/-44 dB at
     19.14-19.18 (then | I) and to -62 dB at 19.50 (I | rotated), speech again from 19.54 (decode: I 19.02-19.33,
     Rotated 19.72).
 10. ONSETS of the counted words, moved to the measured speech onsets (the clip's pass runs ~0.1-0.15 s late here; the
     graphics K1/K2/K4 land on these): '$80' 5.46 -> 5.40 (dip -37 dB at 5.36); '350x' 10.98 -> 10.82 (dip -56 at
     10.78); second '350x' 13.70 -> 13.56 (dip -50 at 13.52); 'three' 28.46 -> 28.32 (silence -60..-64 at 28.20-28.28,
     'like' ends 28.22); 'four' 28.78 -> 28.84 (gap -55 at 28.68-28.80); 'or' 29.00-29.14; 'five' 29.42 -> 29.28 (gap
     -55 at 29.16-29.24, decode five 29.34); 'millions' 30.76 -> 30.70 (decode 'the' 30.50-30.62, level rises 30.74).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
src = json.load(open(os.path.join(CLIP, 'whisper-words.json'), encoding='utf-8'))
words = [w for seg in src['segments'] for w in seg['words']]

def find(tok, t, tol=0.05):
    hits = [i for i, w in enumerate(words) if w['word'].strip() == tok and abs(w['start'] - t) < tol]
    assert len(hits) == 1, (tok, t, hits)
    return hits[0]

def W(tok, s, e, p=1.0):
    return {'word': ' ' + tok, 'start': s, 'end': e, 'probability': p}

# 1. 'a bar' -> EVAA
i = find('a', 1.90); assert words[i + 1]['word'].strip() == 'bar'
words[i:i + 2] = [W('EVAA', 1.90, 2.74, 0.9)]
# 2. zero-length 'man.'
i = find('man.', 4.44); words[i]['start'], words[i]['end'] = 3.88, 4.26
# 3. omitted words
i = find('idea', 7.70); assert words[i + 1]['word'].strip() == 'Like'
words[i + 1]['start'] = 9.56
words[i + 1:i + 1] = [W('that', 8.06, 8.52), W('it', 8.52, 8.82), W('was', 8.82, 9.06), W('gonna', 9.06, 9.26), W('be', 9.26, 9.54)]
# 4. sons -> tons
i = find('sons', 17.36); words[i]['word'] = ' tons'
# 5. in to -> into
i = find('in', 20.46); assert words[i + 1]['word'].strip() == 'to'
words[i:i + 2] = [W('into', 20.46, 21.04, 0.9)]
# 6. able -> EVAA
i = find('able', 22.84); words[i]['word'] = ' EVAA'
# 7. million -> millions
i = find('million', 30.76); words[i]['word'] = ' millions'
# 9. I / Rotated onsets
i = find('I', 19.16); assert words[i + 1]['word'].strip() == 'Rotated'
words[i]['start'], words[i]['end'], words[i + 1]['start'] = 19.18, 19.46, 19.54
# 10. measured onsets (each word's predecessor end is clipped to the new onset)
for tok, t, new_s in (('$80', 5.46, 5.40), ('350x', 10.98, 10.82), ('350x', 13.70, 13.56), ('three', 28.46, 28.32),
                      ('four', 28.78, 28.84), ('or', 29.18, 29.00), ('five', 29.42, 29.28), ('millions', 30.76, 30.70)):
    i = find(tok, t); words[i]['start'] = new_s
    words[i - 1]['end'] = min(words[i - 1]['end'], new_s)
i = find('like', 28.10); words[i]['end'] = 28.22
i = find('four', 28.84); words[i]['end'] = 29.00
i = find('or', 29.00); words[i]['end'] = 29.14
# 8. sentence stops
for tok, t in (('months', 12.52), ('powder', 16.80), ('EVAA', 22.84), ('other', 25.26)):
    i = find(tok, t); words[i]['word'] = words[i]['word'] + '.'

out = {'text': ''.join(w['word'] for w in words), 'language': src.get('language', 'en'),
       'segments': [{'start': words[0]['start'], 'end': words[-1]['end'], 'text': ''.join(w['word'] for w in words), 'words': words}]}
json.dump(out, open(os.path.join(CLIP, 'whisper-words-verified.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote whisper-words-verified.json:', out['text'])
