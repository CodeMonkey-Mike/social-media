# Re-implements CostAlertSystemShort.tsx's caption timing (whole frames) on the generated captions file and checks it.
import re, sys
src = open(sys.argv[1], encoding='utf-8').read()
FPS = 30
wins = [tuple(map(int, m)) for m in re.findall(r'\[(\d+), (\d+)\]', src.split('export const CAPTION_WINDOWS_F')[1].split(';')[0])]
caps = [(float(t), ' '.join(h.replace("\\'", "'").split()), float(e)) for t, h, e in re.findall(r"\{ t:\s*([\d.]+), h: '((?:[^'\\]|\\.)*)', e:\s*([\d.]+) \}", src)]
SEAMS_HIT = [102, 524]; HIT_QUIET = 6; HOLD = round(1.3 * FPS)
spans = [(0, 102), (102, 473), (473, 524), (524, 793)]
def win(f): return next((w for w in wins if w[0] <= f < w[1]), None)
def after_hit(f):
    for a in SEAMS_HIT:
        if a <= f < a + HIT_QUIET: return a + HIT_QUIET
    return f
bad = 0
for k, (t, h, e) in enumerate(caps):
    f = round(t * FPS); show = after_hit(f); ef = round(e * FPS)
    nxt = round(caps[k + 1][0] * FPS) if k + 1 < len(caps) else 10**9
    own = win(f); end = min(nxt, max(f + HOLD, ef), own[1])
    sp = next(s for s in spans if s[0] <= f < s[1])
    crosses = end > sp[1]
    shown = end - show
    flag = ' CROSSES-SEAM' if crosses else (' SHORT' if shown < 9 else '')
    bad += bool(flag)
    print(f'{k:2d} {h!r:22} f {f:3d} show {show:3d} end {end:3d} ({shown:2d} f) span {sp}{flag}')
print('windows', wins, '| groups', len(caps), '| flagged', bad)
