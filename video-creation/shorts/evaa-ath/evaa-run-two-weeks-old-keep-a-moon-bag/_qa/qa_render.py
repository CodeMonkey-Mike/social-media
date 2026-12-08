"""evaa-ath clip 2: post-render QA on THE render (frames inside every window + handoffs, blackdetect, levels).

  python qa_render.py <render.mp4> [tag]
Writes _qa/frames[-tag]/f<N>.png and labelled contact sheets, prints blackdetect + levels. Frames are pulled one or
more frames INSIDE each window (SKILL row 7b), plus the frames either side of every handoff.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
FRAMES = [
    (0, 'cover'), (1, 'base handoff'), (2, 'base'), (22, 'K1 in'), (40, 'K1 evaa'), (99, 'K1 lab'), (150, 'K1 late'),
    (161, 'K1 gone'), (164, 'pre-B1'), (166, 'B1 in'), (200, 'B1 mid'), (257, 'B1 late'), (259, 'B1 out'),
    (277, 'K2 in'), (285, 'K2'), (320, 'K2 mid'), (334, 'K2 late'), (336, 'K2 gone'), (340, 'LAB page'),
    (488, 'pre-B2'), (490, 'B2 in'), (494, 'B2 blast'), (500, 'B2 stamp'), (520, 'B2'), (560, 'B2 holy'),
    (586, 'B2 late'), (588, 'B2 out'), (724, 'O1 in'), (740, 'O1'), (775, 'O1 late'), (783, 'O1 gone'),
    (814, 'K3 in'), (860, 'K3 may'), (900, 'K3 june'), (935, 'K3 july'), (990, 'K3 long'), (1038, 'K3 last'),
    (1039, 'K3->B3'), (1040, 'B3 in'), (1100, 'B3 mid'), (1137, 'B3 last'), (1138, 'base 11/14'), (1200, 'base 11/14'),
    (1240, 'K4 in'), (1250, 'K4'), (1266, 'K4 repop'), (1278, 'K4 late'), (1280, 'K4 gone'), (1282, 'K5 in'),
    (1310, 'K5 count'), (1336, 'K5 land'), (1352, 'K5 last'), (1353, 'K5->B4'), (1354, 'B4 in'), (1420, 'B4 mid'),
    (1471, 'B4 last'), (1472, 'B4->B5'), (1473, 'B5'), (1530, 'B5 late'), (1542, 'B5 out'), (1612, 'K6 in'),
    (1640, 'K6'), (1660, 'K6 line2'), (1698, 'K6 late'), (1701, 'K6 gone'), (1780, 'base'), (1784, 'pre-B6'),
    (1785, 'B6 in'), (1786, 'B6'), (1840, 'B6 mid'), (1878, 'B6 past video'), (1887, 'last'),
]

def main(src, tag=''):
    out = os.path.join(HERE, 'frames' + (f'-{tag}' if tag else ''))
    os.makedirs(out, exist_ok=True)
    sel = '+'.join(f'eq(n\,{f})' for f, _ in FRAMES)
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
