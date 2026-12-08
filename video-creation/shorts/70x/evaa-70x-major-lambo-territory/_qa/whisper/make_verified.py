"""70x clip 1: whisper-words.json -> whisper-words-verified.json (token merges, same-count fixes, and ONE inserted word the
JSON omitted, each backed by the decodes named below). Run from anywhere; paths are relative to this file.

  0.70-1.32    "accumulating."    -> "accumulating" 0.70-1.16 + INSERTED "and" 1.16-1.32 (the clip's JSON OMITTED it: the
               masking batch's 4 control windows + the whole-file control decode all read "accumulating and look", the
               whole-file words put "and" at 1.16-1.34 (p 0.52); the envelope holds -40 dB speech-breath at 1.10-1.32, not
               a pause; 2 tokens over the original 2-token span, nothing invented beyond the heard word)
  2.66-3.02    "Ava."             -> "evaa."    (STT garble of the coin, BROLL-PLAN transcript notes)
  6.48-6.68    "D" "-Gen"         -> "degen"    (token MERGE)
  11.34-11.78  "D" "-Gen"         -> "degen"    (token MERGE)
  12.66-12.88  "rub"              -> "rug"      (STT garble; "going to rug tomorrow")
  22.24-22.54  "you" "just"(0-len) -> "you" 22.24-22.38, "just" 22.38-22.54 (same tokens, the zero-length "just" given
               the 22.38-22.54 envelope dip between the two syllable bursts; the restart "you just, you're" ships as spoken)
  27.70-28.54  CLIMAX line: see CLIMAX below. DECIDED 'asis': every control decode (climax-w0, climax-w1, whole) and the
               climax-w1 mix read "So let's talk in major Lambo territory"; none supports the clip plan's hoped
               "So we're talking", so the caption ships as heard and the line is in needs_review.
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.abspath(os.path.join(HERE, '..', '..'))
# CLIMAX = 'asis' keeps "So let's talk in major Lambo territory." (the clip's own JSON);
# CLIMAX = 'talking' rewrites the same 4-token run "So let's talk in" -> "So we're talking" (3 tokens, same span).
CLIMAX = sys.argv[1] if len(sys.argv) > 1 else 'asis'

d = json.load(open(os.path.join(CLIP, 'whisper-words.json'), encoding='utf-8'))
out = copy.deepcopy(d)
for seg in out['segments']:
    ws = seg.get('words', [])
    new, i = [], 0
    while i < len(ws):
        w = ws[i]; tok = w['word'].strip()
        nxt = ws[i + 1]['word'].strip() if i + 1 < len(ws) else ''
        if tok == 'accumulating.' and abs(w['start'] - 0.70) < 0.05:
            new.append({**w, 'word': ' accumulating', 'end': 1.16})
            new.append({'word': ' and', 'start': 1.16, 'end': 1.32, 'probability': 0.52}); i += 1; continue
        if tok == 'Ava.' and abs(w['start'] - 2.66) < 0.05:
            new.append({**w, 'word': ' evaa.'}); i += 1; continue
        if tok == 'D' and nxt == '-Gen' and (abs(w['start'] - 6.48) < 0.05 or abs(w['start'] - 11.34) < 0.05):
            new.append({**w, 'word': ' degen', 'end': ws[i + 1]['end']}); i += 2; continue
        if tok == 'rub' and abs(w['start'] - 12.66) < 0.05:
            new.append({**w, 'word': ' rug'}); i += 1; continue
        if tok == 'you' and nxt == 'just' and abs(w['start'] - 22.24) < 0.05:
            new.append({**w, 'end': 22.38})
            new.append({**ws[i + 1], 'start': 22.38, 'end': 22.54}); i += 2; continue
        if CLIMAX == 'talking' and tok == 'So' and abs(w['start'] - 27.70) < 0.05 \
                and [x['word'].strip() for x in ws[i:i + 4]] == ['So', "let's", 'talk', 'in']:
            a, b, c, e = ws[i:i + 4]
            new.append({**a})
            new.append({**b, 'word': " we're"})
            new.append({**c, 'word': ' talking', 'end': e['end']}); i += 4; continue
        new.append(w); i += 1
    seg['words'] = new
json.dump(out, open(os.path.join(CLIP, 'whisper-words-verified.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote whisper-words-verified.json (CLIMAX=%s)' % CLIMAX)
