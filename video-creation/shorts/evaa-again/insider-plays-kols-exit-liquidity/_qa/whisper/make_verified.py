"""evaa-again clip 5: whisper-words.json -> whisper-words-verified.json (token fixes only; times kept).

  python make_verified.py

Fixes, all from clip-plan.json stt_caption_fixes (clip 5), verified against THIS clip's own words:
  'DJ' (11.12-11.28)  -> 'degen'   "a hundred acts on a DJ and play" -> "a 100x on a degen play"
  'DJ' (28.56-28.88)  -> 'degen'   "on some D jump play" -> "on some degen play"
  'eggs' (27.32-27.48) + 'and' (27.48-27.60) -> ONE token 'exit' (27.32-27.60)
                                   "eggs of liquidity" -> "exit liquidity" (a merge, never a longer run)
  '100X' (10.14) stays one token; the montserrat preset lowercases it on screen ("100x").
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
src = json.load(open(os.path.join(CLIP, 'whisper-words.json'), encoding='utf-8'))

n_dj = n_exit = 0
for seg in src['segments']:
    ws = seg['words']
    i = 0
    while i < len(ws):
        w = ws[i]
        tok = w['word'].strip()
        if tok == 'DJ' and (abs(w['start'] - 11.12) < 0.05 or abs(w['start'] - 28.56) < 0.05):
            w['word'] = ' degen'; n_dj += 1
        if tok == 'eggs' and abs(w['start'] - 27.32) < 0.05 and i + 1 < len(ws) and ws[i + 1]['word'].strip() == 'and':
            w['word'] = ' exit'; w['end'] = ws[i + 1]['end']
            w['probability'] = min(w.get('probability', 1), ws[i + 1].get('probability', 1))
            del ws[i + 1]; n_exit += 1
        i += 1
assert n_dj == 2 and n_exit == 1, (n_dj, n_exit)
for seg in src['segments']:
    seg['text'] = ''.join(w['word'] for w in seg['words'])
src['text'] = ''.join(w['word'] for seg in src['segments'] for w in seg['words'])
json.dump(src, open(os.path.join(CLIP, 'whisper-words-verified.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote whisper-words-verified.json:', src['text'])
