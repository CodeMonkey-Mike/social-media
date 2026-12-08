"""70x clip 3: post-render QA on THE render (frames inside every window + handoffs, blackdetect, levels).

  python qa_render.py <render.mp4> [tag]
Writes _qa/frames[-tag]/f<N>.png and labelled contact sheets, prints blackdetect + levels. Frames are pulled one or
more frames INSIDE each window (SKILL row 7b), plus the frames either side of every handoff.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
FRAMES = [
    (0, 'cover'), (1, 'base handoff'), (2, 'base'), (46, 'pre-B1'), (47, 'pre-B1'), (48, 'B1 in'), (59, 'B1 JOBS'),
    (62, 'B1 JOBS pop'), (90, 'B1 mid'), (104, 'GOING AWAY'), (110, 'B1 late'), (118, 'B1 last'), (119, 'base'),
    (185, 'pre-K1'), (186, 'K1 in'), (190, 'K1'), (230, 'K1 draw'), (258, 'K1 land'), (262, 'LOWER'), (271, 'crash'),
    (273, 'crash+2'), (275, 'K1 last'), (276, 'B2 in'), (277, 'B2'), (320, 'B2 mid'), (363, 'B2 last'), (364, 'base'),
    (400, 'base'), (433, 'pre-K2'), (434, 'K2+O1 in'), (440, 'K2+O1'), (470, 'K2+O1 mid'), (482, 'O1 late'),
    (483, 'O1 gone'), (494, 'CHECKED'), (520, 'K2'), (534, 'LOSERS'), (540, 'LOSERS'), (554, 'K2 last'), (555, 'K2 gone'),
    (580, 'base'), (605, 'pre-B3'), (606, 'B3 in'), (607, 'B3 flash'), (616, 'B3'), (640, 'B3 mid'), (659, 'last'),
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
