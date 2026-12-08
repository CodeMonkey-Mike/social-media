"""evaa-ath clip 6: the ONE caption verify on the FINAL render (medium.en, CPU, one whisper_jobs.py batch).

  python caption_verify.py jobs <render.mp4>   -> verify-jobs.json (whole file + 4 overlapping windows)
  python caption_verify.py report              -> diff of the captions' words vs every decode (reads verify-results.json)
"""
import difflib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CAPS = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', 'remotion', 'src', 'captionsEvaaAthOneDayDouble.ts'))
WINDOWS = [(0.0, 10.4), (6.6, 16.8), (12.8, 22.6), (18.6, 27.95)]
# spoken number words -> the caption's digits, so the diff compares words, not spellings
NUM = [
    ('eighteen dollars', '18 dollars'), ('18 dollars', '18 dollars'), ('fifty nine', '59'), ('eight dollars', '8 dollars'),
    ('$18', '18 dollars'), ('$8', '8 dollars'), ('four hundred sixty percent', '460%'), ('460 percent', '460%'),
    ('four hundred sixty percent', '460%'), ('460 percent', '460%'), ('four hundred and', '400 and'),
    ('three hundred and twenty six', '326'), ('three hundred twenty six', '326'), ('a hundred and twelve x', 'a 112x'),
    ('112 x', '112x'), ('sixty five x', '65x'), ('65 x', '65x'), ('twenty eight', '28'), ('forty five', '45'),
    ('eighteen', '18'), ('fifty nine', '59'), ('2 9', '2.9'),
]


def norm(s):
    s = s.lower()
    s = re.sub(r'<[^>]+>', ' ', s).replace('\\', '')
    s = s.replace('evaa', 'eva').replace('ava', 'eva').replace('eba', 'eva').replace('$', '')
    s = re.sub(r"[^a-z0-9.%' ]", ' ', s)
    s = re.sub(r'\.(?!\d)', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    for k, v in NUM:
        s = s.replace(k, v)
    return re.findall(r"[a-z0-9.%']+", s)


def caption_words():
    txt = open(CAPS, encoding='utf-8').read()
    hs = re.findall(r"h: '((?:[^'\\]|\\.)*)'", txt)
    return norm(' '.join(h.replace("\\'", "'") for h in hs))


def jobs(render):
    js = [{'id': 'whole', 'audio': render, 'model': 'medium.en', 'language': 'en', 'word_timestamps': True}]
    for i, (a, b) in enumerate(WINDOWS):
        js.append({'id': f'win{i}', 'audio': render, 'model': 'medium.en', 'language': 'en', 'clip': f'{a:.2f},{b:.2f}'})
    json.dump(js, open(os.path.join(HERE, 'verify-jobs.json'), 'w'), indent=1)
    print(len(js), 'jobs')


def report():
    res = json.load(open(os.path.join(HERE, 'verify-results.json')))
    cap = caption_words()
    heard = norm(res['whole']['text'])
    print('CAPTIONS:', ' '.join(cap))
    print('WHOLE   :', ' '.join(heard))
    sm = difflib.SequenceMatcher(a=cap, b=heard, autojunk=False)
    match = sum(b.size for b in sm.get_matching_blocks())
    print(f'whole-file match {match}/{len(cap)} caption words')
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != 'equal':
            print(f'  {op}: captions {cap[i1:i2]} vs heard {heard[j1:j2]}')
    for i, (a, b) in enumerate(WINDOWS):
        print(f'win{i} {a:.1f}-{b:.1f}: {res[f"win{i}"]["text"]}')


if __name__ == '__main__':
    if sys.argv[1] == 'jobs':
        jobs(os.path.abspath(sys.argv[2]))
    else:
        report()
