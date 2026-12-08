import json, re, difflib
r = json.load(open('_qa/whisper/results-capverify.json', encoding='utf-8'))['final-whole']
heard = [re.sub(r"[^a-z0-9.'-]", "", w['word'].lower()).strip('.') for w in r.get('words', [])]
heard = [h for h in heard if h]
ctoks = []
for line in open('../../../remotion/src/captionsEvaaAgainAiSkiSlope.ts', encoding='utf-8'):
    if "h: '" not in line:
        continue
    h = line.split("h: '", 1)[1].rsplit("' }", 1)[0].replace("\'", "'")
    h = re.sub(r"<[^>]+>", "", h)
    ctoks += [t for t in (re.sub(r"[^a-z0-9.'-]", "", x.lower()).strip('.') for x in h.split()) if t]
def expand(ts):
    out = []
    for t in ts:
        if t == '7.5x': out += ['seven', 'and', 'a', 'half', 'times']
        elif t == 'mind-boggling': out += ['mind', 'boggling']
        else: out.append(t)
    return out
ct, ht = expand(ctoks), expand(heard)
sm = difflib.SequenceMatcher(None, ct, ht)
print('caption tokens', len(ct), 'render tokens', len(ht), 'ratio %.3f' % sm.ratio())
diffs = [(op, ct[a1:a2], ht[b1:b2]) for op, a1, a2, b1, b2 in sm.get_opcodes() if op != 'equal']
for d in diffs: print(d)
print('DIFFS', len(diffs))
