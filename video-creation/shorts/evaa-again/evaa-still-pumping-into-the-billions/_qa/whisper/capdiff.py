"""Caption tokens (the shipped captions TS) vs medium.en on the FINAL render (and vs the encode-matched control)."""
import json, re, difflib, sys
def heard(path, key):
    r = json.load(open(path, encoding='utf-8'))[key]
    return [h for h in (re.sub(r"[^a-z0-9.'-]", "", w['word'].lower()).strip('.') for w in r.get('words', [])) if h], r
ctoks = []
for line in open('../../../remotion/src/captionsEvaaAgainStillPumping.ts', encoding='utf-8'):
    if "h: '" not in line: continue
    h = line.split("h: '", 1)[1].rsplit("' }", 1)[0].replace("\'", "'")
    h = re.sub(r"<[^>]+>", "", h)
    ctoks += [t for t in (re.sub(r"[^a-z0-9.'-]", "", x.lower()).strip('.') for x in h.split()) if t]
def expand(ts):
    out = []
    for t in ts:
        if t == '20x': out += ['20', 'x']
        elif t == 'evaa': out += ['ava']
        elif t == '2.9': out += ['2.9']
        else: out.append(t)
    return out
for label, path, key in [('FINAL', '_qa/whisper/results-capverify.json', 'final-whole'), ('CONTROL', '_qa/whisper/results-timing.json', 'control-whole')]:
    ht, r = heard(path, key)
    ct, ht = expand(ctoks), [x for x in ht]
    sm = difflib.SequenceMatcher(None, ct, ht)
    diffs = [(op, ct[a1:a2], ht[b1:b2]) for op, a1, a2, b1, b2 in sm.get_opcodes() if op != 'equal']
    print(f"{label}: caption tokens {len(ct)} heard {len(ht)} ratio {sm.ratio():.3f} DIFFS {len(diffs)}")
    for d in diffs: print("   ", d)
    if label == 'FINAL': print("    text:", r['text'].strip())
