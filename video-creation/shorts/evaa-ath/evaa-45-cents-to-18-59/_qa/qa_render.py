"""evaa-ath clip 1: post-render QA on THE render (frames inside every window + handoffs, blackdetect, levels).

  python qa_render.py <render.mp4> [tag]
Writes _qa/frames[-tag]/f<N>.png and labelled contact sheets, prints blackdetect + levels. Frames are pulled one or
more frames INSIDE each window (SKILL row 7b), plus the frames either side of every handoff.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
FRAMES = [
    (0, 'cover'), (1, 'base handoff'), (2, 'base'), (60, 'base bubble'), (64, 'pre-B1'), (65, 'B1 in'), (90, 'B1 mid'),
    (110, 'B1 last'), (111, 'base 3.70'), (148, 'CMC cut'), (160, 'base CMC'), (202, 'pre-K1'), (203, 'K1 in'),
    (210, 'K1'), (262, 'pre-stamp'), (263, 'K1 stamp'), (270, 'K1 $2.9M'), (320, 'K1 last'), (321, 'K1 gone'),
    (323, 'pre-B3'), (325, 'B3 in'), (340, 'B3 idle'), (360, 'B3 run1'), (380, 'B3 hold'), (400, 'B3 run2'),
    (416, 'B3 last'), (417, 'B3 gone'), (419, 'K2 in'), (440, 'K2 count'), (463, 'K2 land'), (480, 'K2'),
    (511, 'K2 last'), (512, 'K2 gone'), (513, 'pre-B4'), (514, 'B4 in'), (550, 'B4 mid'), (584, 'B4 last'),
    (585, 'base 19.5'), (674, 'pre-K3'), (676, 'K3 in'), (690, 'K3'), (710, 'K3 last'), (711, 'K3 gone'),
    (713, 'B5 in'), (716, 'B5'), (760, 'B5 mid'), (809, 'B5 last'), (810, 'base 27'), (843, 'K4 in'), (855, 'K4'),
    (882, 'K4 repop'), (895, 'K4 last'), (896, 'K4 gone'), (898, 'B6 in'), (930, 'B6 mid'), (957, 'B6 last'),
    (958, 'base'), (960, 'K5 in'), (990, 'K5 45c'), (1038, 'K5 repop'), (1073, 'K5 arrow'), (1092, 'tooltip in'),
    (1110, 'K5 count'), (1150, 'K5 count'), (1164, 'K5 land'), (1170, 'K5 + tooltip'), (1194, 'K5 flash'),
    (1220, 'K5 late'), (1235, 'K5 last'), (1236, 'B7 in'), (1238, 'B7'), (1290, 'B7 mid'), (1337, 'B7 last'),
    (1338, 'base 44.6'), (1341, 'O1 in'), (1350, 'O1'), (1380, 'O1 mid'), (1419, 'last'),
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
