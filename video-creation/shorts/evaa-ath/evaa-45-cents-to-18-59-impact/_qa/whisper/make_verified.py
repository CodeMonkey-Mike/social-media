"""evaa-ath clip 6: whisper-words.json -> whisper-words-verified.json (token fixes, omitted speech, onsets).

  python make_verified.py

Sources: the clip's own whisper-words.json, the RMS profile of the spine (rms.py, 20 ms hops) and the ONE medium.en
CPU decode batch (sfx_mask.py: staggered control windows of the bare spine with word timestamps, results.json).
  1. "Ava." (0.54) -> EVAA. (clip-plan stt fix; the coin is EVAA).
  2. "four hundred and eight." (2.90-3.62): every control decode hears "four hundred and eight" then "four hundred
     sixty percent" (a misread he corrects at once). Captioned "400 and..." then "460%.": the cut-off "eight." is
     dropped so "408" never appears on screen (clip-plan rule).
  3. "God," end -> 6.08 (the dip 6.08-6.18) and the zero-length "dude." (6.78) -> 6.22-6.60 (RMS speech 6.20-6.60; the
     control decode puts it at 6.40-6.68).
  4. OMITTED SPEECH 6.80-9.18 (the JSON jumps from "dude." to "Holy" over his loudest speech, -12 to -25 dB):
     6.84-7.96 a sustained wordless shout (control + mix both decode "Ooh.") -> " Ooh!";
     8.28-9.08 the first, cut-off "Holy gua-" (control "Holy gra-" at 8.20-8.98; RMS speech 8.28-8.80 + 8.88-9.08,
     dip 9.10-9.14) -> " Holy..." (the restart shown, the half word dropped); then the JSON's own
     "Holy guacamole." 9.18-10.06 (window 9.4-12.9 hears "...oly" at 9.40, "guacamole" 9.52-10.02).
  5. "eight" (11.24) -> "8", 11.16-11.44 (control "$8" 11.16-11.52; "to" ends 11.16).
  6. "Right." (13.10-13.12, near zero length) -> 12.80-13.00 (control "right" ~12.66-12.90; RMS speech 12.84-12.92, dip
     13.02-13.06).
  7. "because I went to" (14.38): every decode hears "I"; the clip plan reads "because it went to" (the line is about
     the price), captioned "it" and listed in needs_review.
  8. "eighteen" (15.14) -> "18", onset 15.34 (RMS silence 15.26-15.32); "like" end -> 15.12.
     "and" (16.38-17.04) -> 16.60-16.98 (RMS: near silence 16.22-16.58, speech 16.60-16.90).
  9. "Eighteen" (18.54) -> "18"; "fifty nine" (19.82-20.62) -> one token "59" from the "fifty" onset 19.80.
 10. CLOSING (found by the caption verify on the final render): the JSON's "amazing." 26.36-27.72 covers a shout plus a
     repeated "this is"; the masking-batch control (24.0-27.95: "This is... OOOOOOOO This is amazing!", amazing 27.24)
     and the render's whole-file decode ("This is This is amazing", amazing 27.20) agree that "amazing" starts ~27.2.
     "amazing." -> 27.18-27.72, so the caption "this is" holds until the word lands (the repeat collapses into it).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
src = json.load(open(os.path.join(CLIP, 'whisper-words.json'), encoding='utf-8'))
words = [dict(w) for seg in src['segments'] for w in seg['words']]


def find(tok, t, tol=0.05):
    hits = [i for i, w in enumerate(words) if w['word'].strip() == tok and abs(w['start'] - t) < tol]
    assert len(hits) == 1, (tok, t, hits)
    return hits[0]


def retok(tok, t, new, start=None, end=None):
    i = find(tok, t)
    words[i]['word'] = ' ' + new
    if start is not None:
        words[i]['start'] = start
    if end is not None:
        words[i]['end'] = end
    return i


def merge(first_tok, t, n, new, start=None):
    i = find(first_tok, t)
    words[i]['word'], words[i]['end'] = ' ' + new, words[i + n - 1]['end']
    if start is not None:
        words[i]['start'] = start
    del words[i + 1:i + n]


# 1
retok('Ava.', 0.54, 'EVAA.')
# 2
i = find('eight.', 3.38); del words[i]
retok('and', 3.24, 'and...', end=3.62)
merge('four', 2.90, 2, '400')
merge('Four', 3.80, 4, '460%.')
# 3
retok('God,', 5.72, 'God,', end=6.08)
retok('dude.', 6.78, 'dude.', start=6.22, end=6.60)
# 4
i = find('dude.', 6.22)
words[i + 1:i + 1] = [
    {'word': ' Ooh!', 'start': 6.84, 'end': 7.96, 'probability': 0.25},
    {'word': ' Holy...', 'start': 8.28, 'end': 9.08, 'probability': 0.98},
]
# 5
retok('to', 11.04, 'to', end=11.16)
retok('eight', 11.24, '8', start=11.16, end=11.44)
# 6
retok('yesterday.', 12.32, 'yesterday.', end=12.74)
retok('Right.', 13.10, 'Right.', start=12.80, end=13.00)
# 7
retok('I', 14.38, 'it')
# 8
retok('like', 14.88, 'like', end=15.12)
retok('eighteen', 15.14, '18', start=15.34)
retok('and', 16.38, 'and', start=16.60, end=16.98)
# 9
retok('Eighteen', 18.54, '18')
retok('and', 19.44, 'and', end=19.78)
merge('fifty', 19.82, 2, '59', start=19.80)
# 10
retok('amazing.', 26.36, 'amazing.', start=27.18)

# sanity: monotonic, no overlaps
for a, b in zip(words, words[1:]):
    assert a['start'] <= a['end'] <= b['start'] + 1e-6, (a, b)

out = {'text': ''.join(w['word'] for w in words), 'language': src.get('language', 'en'),
       'segments': [{'start': words[0]['start'], 'end': words[-1]['end'], 'text': ''.join(w['word'] for w in words), 'words': words}]}
json.dump(out, open(os.path.join(CLIP, 'whisper-words-verified.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote whisper-words-verified.json:', out['text'])
