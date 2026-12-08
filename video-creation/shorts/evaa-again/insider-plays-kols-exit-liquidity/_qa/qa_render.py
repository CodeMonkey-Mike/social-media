"""evaa-again clip 5: post-render QA on THE render (frames inside every window + handoffs, blackdetect, levels).

  python qa_render.py <render.mp4>
Writes _qa/frames/f<N>.png and _qa/frames/sheet-<k>.png (labelled contact sheets), prints blackdetect + levels.
Frames are pulled one or more frames INSIDE each window (SKILL row 7b), plus the frames either side of every handoff.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'frames')
os.makedirs(OUT, exist_ok=True)
FPS = 30
FRAMES = [
    (0, 'cover'), (1, 'base handoff'), (20, 'base 0.67'), (36, 'chip 10M'), (70, 'chip 20M'), (98, 'chip 60M'),
    (112, 'chips 3.73'), (119, 'chips out'),
    (122, 'B1 in'), (150, 'B1 mid'), (170, 'B1 late'), (175, 'base after B1'),
    (200, 'base 6.67'), (243, 'B2 in'), (270, 'B2 mid'), (300, 'B2 late'),
    (306, 'ring snap'), (330, 'ring cell'), (372, 'ring widen'), (400, 'ring row'), (437, 'ring pre-check'),
    (442, 'check pop'), (460, 'check hold'), (466, 'ring out'),
    (499, 'box 1'), (516, 'box 2'), (532, 'box 3'), (547, 'box 4'), (562, 'box5 + tag'), (590, 'tag hold'),
    (606, 'boxes out'), (611, 'gap'), (616, 'B4 in'), (650, 'B4 mid'), (688, 'B4 late'), (692, 'gap'),
    (698, 'bait drop'), (708, 'bait landing'), (730, 'bait bob'), (744, 'BAIT tag'), (770, 'bait hold'), (786, 'bait out'),
    (790, 'gap'), (797, 'B5 in'), (805, 'RUG'), (812, 'yank'), (820, 'EXIT'), (830, 'LIQUIDITY'), (850, 'runner'),
    (862, 'into door'), (876, 'last'),
]

def main(src):
    for f, _ in FRAMES:
        dst = os.path.join(OUT, f'f{f:04d}.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'select=eq(n' + chr(92) + f',{f})', '-vsync', '0', '-frames:v', '1', dst], check=True)
    per = 8
    for k in range(0, len(FRAMES), per):
        chunk = FRAMES[k:k + per]
        sheet = Image.new('RGB', (270 * 4, 520 * 2), (30, 30, 30))
        d = ImageDraw.Draw(sheet)
        for i, (f, lab) in enumerate(chunk):
            im = Image.open(os.path.join(OUT, f'f{f:04d}.png')).convert('RGB').resize((270, 480))
            x, y = (i % 4) * 270, (i // 4) * 520
            sheet.paste(im, (x, y + 40))
            d.text((x + 4, y + 6), f'f{f} t={f / FPS:.2f} {lab}', fill=(255, 255, 0))
        sheet.save(os.path.join(OUT, f'sheet-{k // per}.png'))
    print('frames + sheets in', OUT)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-vf', 'blackdetect=d=0.1:pix_th=0.10', '-an', '-f', 'null', 'NUL'],
                       capture_output=True, text=True)
    bl = [l for l in r.stderr.splitlines() if 'black_start' in l]
    print('blackdetect:', bl if bl else 'none')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-vn', '-af', 'volumedetect', '-f', 'null', 'NUL'],
                       capture_output=True, text=True)
    print('levels:', [l.split('] ')[-1] for l in r.stderr.splitlines() if 'mean_volume' in l or 'max_volume' in l])
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-vn', '-af', 'ebur128=framelog=quiet', '-f', 'null', 'NUL'],
                       capture_output=True, text=True)
    print('loudness:', [l.strip() for l in r.stderr.splitlines() if l.strip().startswith(('I:', 'LRA:', 'Peak:'))])

if __name__ == '__main__':
    main(sys.argv[1])
