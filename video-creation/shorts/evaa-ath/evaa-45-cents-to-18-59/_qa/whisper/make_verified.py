"""evaa-ath clip 1: whisper-words.json -> whisper-words-verified.json (token fixes, restarts, onsets).

  python make_verified.py

Sources: the clip's own whisper-words.json, the RMS profile of the spine (rms.py, 20 ms hops) and the ONE medium.en
CPU decode batch of the bare spine (sfx_mask.py: the whole-file control decode + staggered control windows with word
timestamps).
  1. "Ava." (0.54) -> EVAA. (clip-plan stt fix; the coin is EVAA).
  2. "2" + ".9" (8.76-9.76) -> one token "2.9" (clip-plan stt fix "2.9 million").
  3. "four hundred and eight." (2.90-3.56): see EIGHT below (settled by the decode batch).
  4. "man." onset: RMS has the dip at 39.37-39.43 and speech 39.45-39.73, silence from 39.75; the JSON's
     "cents," 39.02-39.48 / "man." 39.72-39.82 is late. "cents," -> 39.02-39.38, "man." -> 39.44-39.74.
  6. NUMBERS as digits (readability; the spoken words, merged into one token over the same span):
     "four hundred and..." -> "400 and..."; "Four hundred sixty percent." -> "460%."; "three hundred and twenty six"
     -> "326"; "a hundred and twelve X" -> "a 112x" (the SPOKEN caption is the only place 112x appears, per the
     clip-plan callout); "sixty five X." -> "65x." (the builder's NNx merge read "sixty 5x."); "twenty eight cents"
     -> "28 cents" (x2); "forty five cents" -> "45 cents" (x2); "eighteen dollars and fifty nine cents," -> "18 dollars
     and 59 cents," (kept as said, digits only).
  5. RESTARTS dropped for readability (captions are not 1:1 with audio): the first "If you're" (32.96-33.40) and the
     first "this is going to," (45.62-46.38). The kept "if you're buying" / "this is going to keep going" carry the line.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
src = json.load(open(os.path.join(CLIP, 'whisper-words.json'), encoding='utf-8'))
words = [w for seg in src['segments'] for w in seg['words']]

# EIGHT: what the decode batch heard for the 3.38-3.56 token. 'and...' = caption "four hundred and..." (never 408).
EIGHT = 'and...'

def find(tok, t, tol=0.05):
    hits = [i for i, w in enumerate(words) if w['word'].strip() == tok and abs(w['start'] - t) < tol]
    assert len(hits) == 1, (tok, t, hits)
    return hits[0]

def retok(tok, t, new):
    i = find(tok, t); words[i]['word'] = ' ' + new; return i

# 1
retok('Ava.', 0.54, 'EVAA.')
# 2
i = find('2', 8.76); assert words[i + 1]['word'].strip() == '.9'
words[i]['word'], words[i]['end'] = ' 2.9', words[i + 1]['end']
del words[i + 1]
# 3
if EIGHT == 'and...':
    # "four hundred and eight." -> "four hundred and..." : the cut-off token is dropped, "and" carries the ellipsis
    i = find('eight.', 3.38); del words[i]
    i = find('and', 3.24); words[i]['word'] = ' and...'; words[i]['end'] = 3.56
# 4
i = find('cents,', 39.02); words[i]['end'] = 39.38
i = find('man.', 39.72); words[i]['start'], words[i]['end'] = 39.44, 39.74
# 5
i = find('If', 32.96); assert words[i + 1]['word'].strip() == "you're"
del words[i:i + 2]
i = find('if', 33.40); words[i]['word'] = ' If'
i = find('this', 45.62)
assert [w['word'].strip() for w in words[i:i + 4]] == ['this', 'is', 'going', 'to']
del words[i:i + 4]

# 6
def merge(first_tok, t, n, new):
    i = find(first_tok, t)
    words[i]['word'], words[i]['end'] = ' ' + new, words[i + n - 1]['end']
    del words[i + 1:i + n]
if EIGHT == 'and...':
    merge('four', 2.90, 2, '400')
merge('Four', 3.78, 4, '460%.')
merge('three', 13.94, 5, '326')
merge('hundred', 20.74, 4, '112x')
merge('sixty', 22.54, 3, '65x.')
merge('twenty', 28.12, 2, '28')
merge('Twenty', 29.36, 2, '28')
merge('forty', 31.98, 2, '45')
merge('forty', 34.56, 2, '45')
retok('eighteen', 36.34, '18')
merge('fifty', 38.16, 2, '59')

out = {'text': ''.join(w['word'] for w in words), 'language': src.get('language', 'en'),
       'segments': [{'start': words[0]['start'], 'end': words[-1]['end'], 'text': ''.join(w['word'] for w in words), 'words': words}]}
json.dump(out, open(os.path.join(CLIP, 'whisper-words-verified.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote whisper-words-verified.json:', out['text'])
