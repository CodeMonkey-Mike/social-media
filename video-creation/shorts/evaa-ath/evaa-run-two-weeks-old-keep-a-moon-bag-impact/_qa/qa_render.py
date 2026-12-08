"""evaa-ath clip 7: post-render QA on THE render (frames inside every window + handoffs, blackdetect, levels).

  python qa_render.py <render.mp4> [tag]
Writes _qa/frames[-tag]/f<N>.png and labelled contact sheets, prints blackdetect + levels. Frames are pulled one or
more frames INSIDE each window (SKILL row 7b), plus the frames either side of every handoff.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
FRAMES = [
    (0, 'cover'), (1, 'base handoff'), (2, 'base'), (16, 'base 0.53'), (17, 'pre-B1'), (18, 'B1 in'), (40, 'B1 mid'),
    (74, 'B1 last'), (75, 'base 2.50'), (79, 'pre-K1'), (80, 'K1 in'), (84, 'K1 pop'), (95, 'K1 draw'), (108, 'K1 land'),
    (112, 'K1 353X pop'), (130, 'pre-pin'), (131, 'pin in'), (135, 'pin drop'), (140, 'pin land'), (176, 'pre-sold'),
    (177, 'SOLD in'), (180, 'SOLD pop'), (192, 'K1 last'), (193, 'K1 gone'), (209, 'pre-B2'), (210, 'B2 in'),
    (214, 'B2 full'), (240, 'B2 mid'), (256, 'B2 last'), (257, 'base 8.57'), (280, 'face beat'), (292, 'pre-K2'),
    (293, 'K2 in'), (297, 'K2 pop'), (318, 'K2 hold'), (337, 'pre-row1'), (338, 'row1 in'), (345, 'row1 wipe'), (371, 'pre-row2'),
    (372, 'row2 in'), (380, 'row2 wipe'), (405, 'K2 last'), (406, 'K2 gone'), (419, 'pre-O1'), (420, 'O1 in'),
    (425, 'O1 pop'), (450, 'O1 mid'), (477, 'O1 last'), (478, 'O1 gone'), (503, 'pre-B3'), (504, 'B3 in'),
    (540, 'B3'), (580, 'B3 late'), (602, 'last'),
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
