"""evaa-ath clip 4: post-render QA on THE render (frames inside every window + handoffs, blackdetect, levels).

  python qa_render.py <render.mp4> [tag]
Writes _qa/frames[-tag]/f<N>.png and labelled contact sheets, prints blackdetect + levels. Frames are pulled one or
more frames INSIDE each window (SKILL row 7b), plus the frames either side of every handoff.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
FRAMES = [
    (0, 'cover'), (1, 'base handoff'), (30, 'base'), (71, 'pre-B1'), (72, 'B1 in'), (75, 'X slam'), (92, 'coin'),
    (112, 'bubbles'), (130, '999+'), (163, 'B1 last'), (164, 'base'), (214, 'pre-K1'), (215, 'K1 in'), (240, 'K1 dots'),
    (290, 'K1 typing'), (312, 'K1 landed'), (323, 'K1 last'), (324, 'K1 gone'), (384, 'pre-K1b'), (385, 'K1b in'),
    (410, 'K1b'), (423, 'K1b last'), (424, 'gap'), (428, 'K2 in'), (452, 'K2 fair'), (512, 'K2 last'), (513, 'K2 gone'),
    (524, 'pre-B3'), (525, 'B3 in'), (570, 'B3 mid'), (613, 'B3 last'), (614, 'base'), (639, 'K3 in'), (690, 'K3'),
    (714, 'K3 last'), (715, 'K3 gone'), (746, 'K4 in'), (752, 'FOMO'), (788, 'K4 last'), (789, 'K4 gone'),
    (829, 'pre-B4'), (830, 'B4 in'), (880, 'B4 mid'), (932, 'B4 last'), (933, 'B5 hard'), (980, 'B5 mid'),
    (1027, 'B5 last'), (1028, 'base'), (1057, 'K5 in'), (1065, 'click'), (1090, 'K5'), (1128, 'push'), (1150, 'K5 last'),
    (1151, 'bare'), (1152, 'O1 in'), (1170, 'O1'), (1208, 'O1 bear'), (1218, 'O1 last'), (1219, 'O1 gone'),
    (1270, 'pre-B6'), (1271, 'B6 in'), (1320, 'B6 mid'), (1366, 'last'),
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
