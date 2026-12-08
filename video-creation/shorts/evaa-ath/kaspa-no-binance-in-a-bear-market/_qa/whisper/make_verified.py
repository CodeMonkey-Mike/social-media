"""evaa-ath clip 4: whisper-words.json -> whisper-words-verified.json (token fixes + omitted words patched in).

  python make_verified.py

Sources: the clip's own whisper-words.json, checked against ONE medium.en CPU decode batch of the bare spine
(words-results.json: whole file + 9 windows, all with word timestamps) and the spine RMS (_qa/build/rms.py).
  1. 'on' 'Axe' (2.28-2.80) -> on 2.28-2.40, X 2.40-2.58 (both decodes "on X"; RMS: "on" 2.28-2.36, X 2.42-2.56,
     dip 2.58-2.64 before "about"). STT fix Axe -> X (the platform).
  2. 'Casper' (2.94, 35.80) -> 'Kaspa' (both decodes "Casper"; the clip is about Kaspa).
  3. 'fronting' (4.48) KEPT: both medium decodes hear "fronting" too; the clip-plan's "fighting" is NOT confirmed.
     Captioned as spoken; flagged in needs_review.
  4. 'Just' (6.22, zero length) -> 6.04-6.22 (RMS burst 6.04-6.12).
  5. OMITTED WORD: 'it' 'doesn't' (9.16-9.84) -> it 8.96-9.14, STILL 9.14-9.34, doesn't 9.34-9.84 (both decodes:
     "it still doesn't have Binance"; RMS: 'it' 8.98-9.04, speech again from 9.20; the window decode: it 8.94,
     still 9.12, doesn't 9.32).
  6. 'nonetheless.' (16.94) -> 'nonetheless' and 'Binance' (17.60) -> 'Binance,' (clip-plan: "nonetheless Binance, in
     a bear market?").
  7. 'a' 'formal.' (24.84-25.24) -> ONE token 'FOMO.' 24.88-25.30 (clip-plan stt fix; window decode "FOMO" 24.90;
     RMS: silence 24.76-24.84 after "on", then FO 24.88-25.04 / MO 25.06-25.30, no article). 'on' ends 24.74.
  8. OMITTED WORDS 'you' 'know,' (25.36-25.68) before 'Everybody' (25.72): the whole-file decode hears "You know,";
     RMS shows two quieter syllables (-25..-36 dB) at 25.35-25.51 / 25.59-25.69. Confirmed again by the caption
     verify on the final render.
  9. 'like,' 'wow,' -> like 27.42-27.62, wow 27.70-28.10 (RMS dip 27.62-27.66; window decode wow 27.70).
 10. 'And' (31.32, zero length) -> 31.12-31.32 (RMS: "tops." ends 31.08, speech from 31.12).
 11. 'in' 'this' 'Casper.' (32.72-33.82) -> in, / lists 32.98-33.22 / Kaspa. 33.22-33.82 (clip-plan stt fix; decodes
     "list Casper" / "less Casper").
 12. 'Who' 'will' (38.58, 38.82) -> Who 38.42-38.62 (RMS: "up." ends 38.36, dip 38.38-38.40), would (both medium
     decodes "who the hell would launch").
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

# 1. on Axe -> on X
i = find('on', 2.28); words[i]['end'] = 2.40
i = find('Axe', 2.56); words[i].update(word=' X', start=2.40, end=2.58)
# 2. Casper -> Kaspa
for t in (2.94, 35.80):
    i = find('Casper', t); words[i]['word'] = ' Kaspa'
# 4. Just
i = find('Just', 6.22); words[i]['start'], words[i]['end'] = 6.04, 6.22
# 5. it still doesn't
i = find('it', 9.16); assert words[i + 1]['word'].strip() == "doesn't"
words[i]['start'], words[i]['end'] = 8.96, 9.14
words[i + 1]['start'] = 9.34
words.insert(i + 1, W('still', 9.14, 9.34, 0.9))
# 6. nonetheless Binance,
i = find('nonetheless.', 16.94); words[i]['word'] = ' nonetheless'
i = find('Binance', 17.60); words[i]['word'] = ' Binance,'
# 7. a formal -> FOMO
i = find('on', 24.60); words[i]['end'] = 24.74
i = find('a', 24.84); assert words[i + 1]['word'].strip() == 'formal.'
words[i:i + 2] = [W('FOMO.', 24.88, 25.30, 0.9)]
# 8. you know,
i = find('Everybody', 25.72)
words[i:i] = [W('you', 25.36, 25.50, 0.7), W('know,', 25.52, 25.68, 0.7)]
# 9. like / wow
i = find('like,', 27.42); words[i]['end'] = 27.62
i = find('wow,', 28.02); words[i]['start'], words[i]['end'] = 27.70, 28.10
# 10. And
i = find('And', 31.32); words[i]['start'], words[i]['end'] = 31.12, 31.32
# 11. in, lists Kaspa.
i = find('in', 32.72); words[i]['word'] = ' in,'
i = find('this', 32.98); words[i].update(word=' lists', end=33.22)
i = find('Casper.', 33.22); words[i]['word'] = ' Kaspa.'
# 12. Who / would
i = find('Who', 38.58); words[i]['start'], words[i]['end'] = 38.42, 38.62
i = find('will', 38.82); words[i]['word'] = ' would'

out = {'text': ''.join(w['word'] for w in words), 'language': src.get('language', 'en'),
       'segments': [{'start': words[0]['start'], 'end': words[-1]['end'], 'text': ''.join(w['word'] for w in words), 'words': words}]}
json.dump(out, open(os.path.join(CLIP, 'whisper-words-verified.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(out['text'])
