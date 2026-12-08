"""evaa-ath clip 5: whisper-words.json -> whisper-words-verified.json (token fixes + sentence stops; nothing omitted).

  python make_verified.py

Sources: the clip's own whisper-words.json, checked against ONE medium.en CPU decode batch of the bare spine
(results.json: the whole file with word timestamps + 26 staggered control windows). The whole-file decode carries every
word the clip JSON has (no omitted speech: the JSON's word stream has no gap > 0.15 s and the decode adds nothing but
an "a" before the last word, see 6).
  1. 'any' 'mini' (21.88-22.34) -> ONE token 'many' (21.88-22.34). Every decode hears "any many multipliers" (whole
     file, both control windows over 19.8-22.6): a slip, "any... many". The clip plan's fix "mini" -> "many"; the
     extra "any" is dropped for readability (captions skill: readability wins; a token cannot be deleted by a
     PHRASE_CORRECTION, so it is done here).
  2. 'all' (26.20) -> 'alt' (clip-plan stt fix "all season" -> "alt season"; every decode hears "all season", the t is
     swallowed before the s; flagged in needs_review because K5 prints ALT SEASON).
  3. 'I' (13.80) -> starts 13.88: the spine measures -47..-94 dB over 13.60-13.86 and speech from 13.88 (whole-file
     decode: I 13.88). 'powerhouse.' ends 13.66 (decode) instead of 13.78.
  4. SENTENCE STOPS (token text only, times kept), so the caption groups break where he does: '100x' (7.46) ->
     '100x.', 'man' (11.68) -> 'man.', 'Pepe' (16.72) -> 'Pepe.', 'there' (17.86) -> 'there.', 'meme' (20.68) ->
     'meme.', 'scenario' (25.78) -> 'scenario.' (the whole-file decode punctuates 100x, man, Pepe, there, meme the same
     way; "scenario." keeps "alt season" off the screen until he says it at 26.20).
  6. 'million' (19.66) -> 'million.' and 'season' (26.62) -> 'season.' (stops, same reason as 4: "it's 280 million. |
     It's a meme." and "alt season. | I think Pengu..."; the whole-file decode punctuates both the same way).
  7. 'up' 'there.' (17.66-18.10) -> ONE token 'up there.' so "it'll be up there." stays one 3-token group instead of
     flashing "there." alone for 0.24 s.
  5. KEPT AS THE CLIP JSON HAS THEM (decodes split, see needs_review): 'with potential for the Pepe' (15.66-17.18; the
     whole file + 3 windows hear "with potential for the Pepe", 2 windows "we'll potentially look for the Pepe", the
     clip plan guessed "will potentially flip Pepe"); 'ripping.' (28.72; the clip JSON and the clip plan's long
     transcript say "ripping", the whole-file decode hears "be a ripper").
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

# 1. any mini -> many
i = find('any', 21.88); assert words[i + 1]['word'].strip() == 'mini'
words[i:i + 2] = [W('many', 21.88, 22.34, 0.9)]
# 2. all -> alt
i = find('all', 26.20); words[i]['word'] = ' alt'
# 3. 'I' onset
i = find('I', 13.80); words[i]['start'] = 13.88
i = find('powerhouse.', 13.36); words[i]['end'] = 13.66
# 4. sentence stops
for tok, t in (('100x', 7.46), ('man', 11.68), ('Pepe', 16.72), ('there', 17.86), ('meme', 20.68), ('scenario', 25.78)):
    i = find(tok, t); words[i]['word'] = words[i]['word'] + '.'

# 6. more stops
for tok, t in (('million', 19.66), ('season', 26.62)):
    i = find(tok, t); words[i]['word'] = words[i]['word'] + '.'
# 7. up there. -> one token
i = find('up', 17.66); assert words[i + 1]['word'].strip() == 'there.'
words[i:i + 2] = [W('up there.', 17.66, 18.10, 0.95)]

out = {'text': ''.join(w['word'] for w in words), 'language': src.get('language', 'en'),
       'segments': [{'start': words[0]['start'], 'end': words[-1]['end'], 'text': ''.join(w['word'] for w in words), 'words': words}]}
json.dump(out, open(os.path.join(CLIP, 'whisper-words-verified.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote whisper-words-verified.json:', out['text'])
