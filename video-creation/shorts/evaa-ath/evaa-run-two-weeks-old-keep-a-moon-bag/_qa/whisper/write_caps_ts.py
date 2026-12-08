"""evaa-ath clip 2: wrap the canonical captions-body.ts (build_captions.py output, never hand-edited) with the header
and write remotion/src/captionsEvaaAthRunTwoWeeks.ts.   python write_caps_ts.py"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', 'remotion', 'src', 'captionsEvaaAthRunTwoWeeks.ts'))
body = open(os.path.join(HERE, 'captions-body.ts'), encoding='utf-8').read()
hdr = open(os.path.join(HERE, 'caps_header.txt'), encoding='utf-8').read().rstrip('\n') + '\n'
open(OUT, 'w', encoding='utf-8').write(hdr + body)
print('wrote', OUT)
