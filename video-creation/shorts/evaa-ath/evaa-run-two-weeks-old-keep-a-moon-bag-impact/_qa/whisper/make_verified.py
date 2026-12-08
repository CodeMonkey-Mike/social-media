"""evaa-ath clip 7: whisper-words.json -> whisper-words-verified.json (token fixes + onsets from the decode batch).

  python make_verified.py

Sources: the clip's own whisper-words.json, checked against the ONE medium.en CPU decode batch of the bare spine
(results.json: the whole-file control decode + 15 staggered control windows, word timestamps on) and the RMS profile of
the spine (rms.py, 20 ms hops).
  1. 353X / 85X -> 353x / 85x (montserrat lowercases anyway; the canonical ("353x","on","lab") rule makes $LAB).
  2. "353x" onset 0.78 -> 0.60 (RMS: the "that | three" dip 0.52-0.62, speech from 0.62; whole-file decode 0.58), so
     the caption lands with the hook cut (0.600). "that" ends 0.50, "353x" ends 1.94 (the dip at 1.90-1.94), "on" 1.96.
  3. "85x," onset 4.56 -> 4.41 (RMS: silence 4.35-4.39, speech from 4.41; whole-file decode 4.38). "an" ends 4.36.
  4. "but it's not we sold a lot" -> "but it's TIME we sold a lot": the clip JSON's "not" (p 0.44, 20 ms long) is heard
     as "time" by all four pinsold windows (mix + control: "but it's time we sold a lot") and by the whole-file decode
     ("but at the time we sold a lot"). RMS: "but it's" 5.31-5.47, the /t/ closure 5.49-5.57, "time we" 5.59-5.81.
     Captioned "it's time" (5 of 6 decodes hear "it's"); FLAGGED in needs_review for the reading (same words clip 2
     captioned).
  5. "lesson," (10.56-10.84, clip JSON p 0.97) -> "last time,": NO decode in the batch hears "lesson" (whole file "last
     one", control windows "last time" / "last one"; clip 2's decodes of the same audio split lesson x2 / last time /
     last one / last year / last night). Captioned "last time" like clip 2 (batch consistency, the idiomatic reading);
     FLAGGED in needs_review. "that" 10.32-10.46, "last" 10.46-10.66, "time," 10.70-10.86 (RMS dip 10.66-10.72).
  6. "like," -> "like..." (token text only, a sentence stop) and "we're" onset 17.12 -> 16.86 (RMS: "like" ends 16.62,
     silence 16.64-16.84, speech from 16.86; whole-file decode 16.84): "this is like..." and "we're in a bear market"
     become two captions, the second landing with the climax cut (16.800).
NOT patched: the 13.58-13.88 energy after "much." is an "um" (whole-file decode "Um," 13.88; no control window hears a
word there); the caption cleanup drops fillers. Every other word: the clip JSON as is (the decodes agree).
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

def retok(tok, t, new):
    i = find(tok, t); words[i]['word'] = ' ' + new; return i

# 1 + 2
i = find('that', 0.46); words[i]['end'] = 0.50
i = retok('353X', 0.78, '353x'); words[i]['start'], words[i]['end'] = 0.60, 1.94
i = find('on', 2.04); words[i]['start'] = 1.96
# 1 + 3
i = find('an', 4.30); words[i]['end'] = 4.36
i = retok('85X,', 4.56, '85x,'); words[i]['start'] = 4.41
# 4
i = find("it's", 5.52); words[i]['end'] = 5.57
i = retok('not', 5.70, 'time'); words[i]['start'], words[i]['end'] = 5.59, 5.72
# 5
i = find('that', 10.32); words[i]['end'] = 10.46
i = find('lesson,', 10.56)
words[i:i + 1] = [W('last', 10.46, 10.66, 0.5), W('time,', 10.70, 10.86, 0.5)]
# 6
i = find('like,', 16.54); words[i]['word'], words[i]['end'] = ' like...', 16.62
i = find("we're", 17.12); words[i]['start'] = 16.86

out = {'text': ''.join(w['word'] for w in words), 'language': src.get('language', 'en'),
       'segments': [{'start': words[0]['start'], 'end': words[-1]['end'], 'text': ''.join(w['word'] for w in words), 'words': words}]}
json.dump(out, open(os.path.join(CLIP, 'whisper-words-verified.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote whisper-words-verified.json:', out['text'])
