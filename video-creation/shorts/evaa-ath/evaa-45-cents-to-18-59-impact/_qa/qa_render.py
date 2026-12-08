"""evaa-ath clip 6: post-render QA on THE render (frames inside every window + handoffs, blackdetect, levels).

  python qa_render.py <render.mp4> [tag]
Writes _qa/frames[-tag]/f<N>.png and labelled contact sheets, prints blackdetect + levels. Frames are pulled one or
more frames INSIDE each window (SKILL row 7b), plus the frames either side of every handoff.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
FRAMES = [
    (0, 'cover'), (1, 'base handoff'), (2, 'base'), (26, 'pre-K0'), (27, 'K0 in'), (33, 'K0 pulse'), (50, 'K0 pulse2'),
    (71, 'K0 last'), (72, 'K0 gone'), (113, 'pre-K1'), (114, 'K1 in'), (124, 'K1 full'), (140, 'K1 hold'), (150, 'K1 out'),
    (152, 'K1 last'), (153, 'base 5.10'), (203, 'pre-B1'), (204, 'B1 in'), (240, 'B1 mid'), (280, 'B1 holy'),
    (305, 'B1 last'), (306, 'base 10.20'), (317, 'pre-K2'), (318, 'K2 in'), (330, 'K2 dots'), (335, 'K2 stamp'),
    (340, 'K2 $8'), (346, 'K2 chip'), (360, 'K2 full'), (388, 'K2 last'), (389, 'K2 gone'), (391, 'pre-B2'),
    (392, 'B2 in'), (420, 'B2 mid'), (458, 'B2 last'), (459, 'K3 in'), (465, 'K3 pop'), (500, 'K3 pre-spin'),
    (512, 'spin'), (545, 'spin join'), (593, 'pre-lock1'), (594, 'lock1'), (600, 'd2 spin'), (606, 'lock2'),
    (614, 'flash'), (631, 'repop'), (643, 'K3 last'), (644, 'K3 gone'), (688, 'spike cut'), (720, 'base 24.0'),
    (728, 'pre-O1'), (729, 'O1 in'), (735, 'O1'), (750, 'O1 mid'), (767, 'O1 last'), (768, 'base 25.60'),
    (769, 'B3 in'), (800, 'B3'), (841, 'last'),
]


def main(src, tag=''):
    out = os.path.join(HERE, 'frames' + (f'-{tag}' if tag else ''))
    os.makedirs(out, exist_ok=True)
    sel = '+'.join(f'eq(n\\,{f})' for f, _ in FRAMES)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f'select={sel}', '-vsync', '0',
                    os.path.join(out, 'tmp-%03d.png')], check=True)
    for i, (f, _) in enumerate(FRAMES, start=1):
        os.replace(os.path.join(out, f'tmp-{i:03d}.png'), os.path.join(out, f'f{f:04d}.png'))
    per = 10
    for k in range(0, len(FRAMES), per):
        chunk = FRAMES[k:k + per]
        sheet = Image.new('RGB', (216 * 5, (384 + 30) * 2), (30, 30, 30))
        d = ImageDraw.Draw(sheet)
        for i, (f, lab) in enumerate(chunk):
            im = Image.open(os.path.join(out, f'f{f:04d}.png')).convert('RGB').resize((216, 384))
            x, y = (i % 5) * 216, (i // 5) * 414
            sheet.paste(im, (x, y + 30))
            d.text((x + 4, y + 6), f'f{f} {f / FPS:.2f} {lab}', fill=(255, 255, 0))
        sheet.save(os.path.join(out, f'sheet-{k // per}.png'))
    print('frames + sheets in', out)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-vf', 'blackdetect=d=0.1:pix_th=0.10', '-an', '-f', 'null', 'NUL'],
                       capture_output=True, text=True)
    bl = [l for l in r.stderr.splitlines() if 'black_start' in l]
    print('blackdetect:', bl if bl else 'none')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-vn', '-af', 'volumedetect', '-f', 'null', 'NUL'],
                       capture_output=True, text=True)
    print('levels:', [l.split('] ')[-1] for l in r.stderr.splitlines() if 'mean_volume' in l or 'max_volume' in l])
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', 'NUL'],
                       capture_output=True, text=True)
    print('loudness:', [l.strip() for l in r.stderr.splitlines()[-12:] if 'I:' in l or 'Peak:' in l or 'LRA:' in l])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '')
