"""evaa-ath clip 5: the ONE caption verify on the FINAL render (medium.en, CPU, one whisper_jobs.py batch).

  python caption_verify.py jobs <render.mp4>   -> verify-jobs.json (whole file + 6 overlapping windows)
  python caption_verify.py report              -> diff of the captions' words vs every decode (reads verify-results.json)
"""
import difflib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CAPS = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', 'remotion', 'src', 'captionsEvaaAthPenguPowerhouse.ts'))
WINDOWS = [(0.0, 5.6), (4.4, 10.0), (8.8, 14.4), (13.2, 18.8), (17.6, 23.2), (22.0, 28.8)]

def norm(s):
    s = s.lower().replace('$', '')
    s = re.sub(r'<[^>]+>', ' ', s)
    s = s.replace('pingu', 'pengu').replace('pangu', 'pengu').replace('pangoo', 'pengu').replace('pengoo', 'pengu')
    s = s.replace("it'll", 'it will').replace('gonna', 'going to').replace('cyclotop', 'cycle top')
    s = s.replace('100 x', '100x').replace('a hundred x', '100x')
    return re.findall(r"[a-z0-9']+", s)

def caption_words():
    out = []
    for line in open(CAPS, encoding='utf-8'):
        m = re.match(r"\s*\{ t:\s*[\d.]+, h: '(.*)' \},\s*$", line)
        if m:
            out.append(m.group(1).replace("\\'", "'"))
    return norm(' '.join(out))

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
