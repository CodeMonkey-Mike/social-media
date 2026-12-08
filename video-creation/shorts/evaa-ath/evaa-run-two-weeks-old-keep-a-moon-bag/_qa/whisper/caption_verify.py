"""evaa-ath clip 2: the ONE caption verify on the FINAL render (medium.en, CPU, one whisper_jobs.py batch).

  python caption_verify.py jobs <render.mp4>   -> verify-jobs.json (whole file + 6 overlapping windows)
  python caption_verify.py report              -> diff of the captions' words vs every decode (reads verify-results.json)
"""
import difflib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CAPS = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', 'remotion', 'src', 'captionsEvaaAthRunTwoWeeks.ts'))
WINDOWS = [(0.0, 11.4), (10.4, 21.8), (20.8, 32.2), (31.2, 42.6), (41.6, 53.0), (52.0, 62.9)]

def norm(s):
    s = s.lower()
    s = re.sub(r'<[^>]+>', ' ', s)
    s = s.replace('$lab', 'lab').replace('evaa', 'eva').replace('ava', 'eva').replace('eva', 'eva')
    s = s.replace('353x', '353 x').replace('85x', '85 x').replace('353 x', '353x').replace('85 x', '85x')
    s = s.replace('$7', '7').replace('seven', '7').replace('fourteenth', '14th').replace('two', '2')
    return re.findall(r"[a-z0-9']+", s)

def caption_words():
    txt = open(CAPS, encoding='utf-8').read()
    return norm(' '.join(re.findall(r"h: '((?:[^'\\]|\\.)*)'", txt)).replace("\\'", "'"))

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
