"""evaa-ath clip 2: whisper-words.json -> whisper-words-verified.json (token fixes + OMITTED words patched in).

  python make_verified.py

Sources: the clip's own whisper-words.json, checked against the ONE medium.en CPU decode batch of the bare spine
(results.json: the whole-file control decode + the 27 staggered control windows, all with word timestamps) and the RMS
profile of the spine (rms.py).
  1. "Ava" (0.72, 35.36) -> EVAA (clip-plan stt fix; every decode hears "Ava").
  2. lab -> $LAB at 3.28 / 12.06 (house cashtag for the token; the canonical ("353x","on","lab") rule does 44.88).
  3. "building" (21.34) -> "billions": EVERY decode hears "building" (whole file + windows); the clip plan's line is
     "this went into the billions and it came back down" (LAB's June peaks on the chart). Captioned to the plan's
     word, FLAGGED in needs_review.
  4. "To ask" (27.04-27.54) -> "That's" (whole-file decode: "That's" 26.94-27.48; clip plan).
  5. 353X / 85X -> 353x / 85x (montserrat lowercases anyway).
  6. OMITTED "That's a," (31.38-31.78): the JSON jumps "July." (31.34) -> "That's" (31.96) over speech-level audio
     (-29..-34 dB 31.38-31.74, a dip at 31.82-31.86); the whole-file decode hears "That's a, that's a long time".
  7. OMITTED "right?" after "November" (40.66-41.02): both k4 windows hear "November, right? So that's two weeks";
     RMS speech 40.66-41.02, dip 41.06 ("So"). "November." trimmed to 40.20-40.64, "So" from 41.08.
  8. OMITTED "right?" after "last time" (53.72-53.96): both k6 windows hear "right? Try"; RMS speech to 53.94, dip
     53.98-54.02, "Try" onset 54.06. "last" 53.42-53.56, "time," 53.56-53.70, "Try" 54.06-54.24.
  9. OMITTED "right? This is like," (58.44-59.46): the JSON jumps "anyway." (58.42) -> "We're" (59.56) over speech at
     -34..-40 dB (58.44-58.72, 58.84-58.88, 59.04-59.12, 59.24-59.44); all three climax windows hear "anyway, right?
     This is like the ...". "We're" onset moved to 59.64 (silence 59.48-59.62, speech from 59.64). The windows hear the
     next words as "the bread/burn/bird of/a bear market"; the JSON, the whole-file decode ("So we're in the bear
     market") and the clip plan hear "we're in a bear market": captioned "we're in a", FLAGGED in needs_review.
 10. ONSETS: "Holy" (18.70) -> 18.28 (RMS speech from 18.28 after the -71 dB dip at 18.26).
 11. SENTENCE STOP (token text only): "Lambos," -> "Lambos." so "I think goes to seven billion" opens its own group.
Kept AS SAID (every decode agrees): "if EVAA goes to, ends up doing the $LAB" (his restart), "I think goes to seven
billion", "but it's time we sold a lot" (47.86-49.04; flagged in needs_review for the reading, not the words).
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

# 1. "Ava" -> EVAA (clip-plan stt fix; both occurrences)
retok('Ava', 0.72, 'EVAA')
retok('Ava', 35.36, 'EVAA')
# 2. the token, not the English word: lab -> $LAB (house cashtag; the canonical ("353x","on","lab") rule does the third)
retok('lab,', 3.28, '$LAB,')
retok('lab.', 12.06, '$LAB.')
# 3. "into the building" -> "into the billions" (clip plan + context: the LAB chart's June peaks)
retok('building', 21.34, 'billions')
# 4. "To ask the full month" -> "That's the full month" (clip plan)
i = find('To', 27.04); assert words[i + 1]['word'].strip() == 'ask'
words[i:i + 2] = [W("That's", 27.04, 27.54, 0.8)]
# 5. multipliers lower-case x (montserrat lowercases anyway; keeps the NNx merge shape)
retok('353X', 43.38, '353x')
retok('85X,', 47.18, '85x,')

# 6. omitted "That's a,"
i = find("That's", 31.96)
words[i:i] = [W("That's", 31.38, 31.62, 0.8), W('a,', 31.62, 31.78, 0.8)]
# 7. omitted "right?" after November
i = find('November.', 40.20); words[i]['end'] = 40.64
words[i + 1:i + 1] = [W('right?', 40.66, 41.02, 0.8)]
i = find('So', 41.06); words[i]['start'] = 41.08
# 8. omitted "right?" after "last time"
i = find('last', 53.42); words[i]['end'] = 53.56
i = find('time.', 53.64); words[i]['start'], words[i]['end'], words[i]['word'] = 53.56, 53.70, ' time,'
words[i + 1:i + 1] = [W('right?', 53.72, 53.96, 0.8)]
i = find('Try', 53.84); words[i]['start'] = 54.06
# 9. omitted "right? This is like," before "We're"
i = find("We're", 59.56); words[i]['start'] = 59.64
words[i:i] = [W('right?', 58.44, 58.72, 0.8), W('This', 58.84, 58.94, 0.8), W('is', 59.02, 59.14, 0.8), W('like,', 59.22, 59.46, 0.8)]
# 10. onset
i = find('Holy', 18.70); words[i]['start'] = 18.28
# 11. sentence stop
i = find('Lambos,', 8.18); words[i]['word'] = ' Lambos.'

out = {'text': ''.join(w['word'] for w in words), 'language': src.get('language', 'en'),
       'segments': [{'start': words[0]['start'], 'end': words[-1]['end'], 'text': ''.join(w['word'] for w in words), 'words': words}]}
json.dump(out, open(os.path.join(CLIP, 'whisper-words-verified.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote whisper-words-verified.json:', out['text'])
