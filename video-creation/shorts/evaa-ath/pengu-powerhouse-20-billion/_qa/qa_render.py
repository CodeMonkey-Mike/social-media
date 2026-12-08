"""evaa-ath clip 5: post-render QA on THE render (frames inside every window + handoffs, blackdetect, levels).

  python qa_render.py <render.mp4> [tag]
Writes _qa/frames[-tag]/f<N>.png and labelled contact sheets, prints blackdetect + levels. Frames are pulled one or
more frames INSIDE each window (SKILL row 7b), plus the frames either side of every handoff.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
FRAMES = [
    (0, 'cover'), (1, 'base handoff'), (15, 'base'), (29, 'pre-B1'), (31, 'B1 in'), (57, 'pre-KS'), (59, 'KS in'),
    (66, 'KS mid'), (80, 'KS late'), (81, 'B1 last'), (82, 'base'), (120, 'base'), (143, 'K1 in'), (152, 'K1 link'),
    (190, 'K1 $3B'), (225, 'K1 100X'), (236, 'K1 last'), (237, 'K1 gone'), (240, 'X post'), (259, 'pre-B2'),
    (261, 'B2 in'), (300, 'B2 mid'), (362, 'B2 last'), (363, 'B3 in'), (390, 'B3 mid'), (413, 'B3 last'),
    (414, 'base PENGU'), (430, 'base'), (448, 'K2 in'), (451, 'K2 slam'), (470, 'K2 mid'), (503, 'crown'),
    (515, 'typed'), (542, 'K2 late'), (543, 'K2 gone'), (550, 'K3 in'), (565, 'arrow'), (580, 'K3 chip'),
    (617, 'K3 late'), (618, 'K3 gone'), (621, 'K4 in'), (671, 'K4 multi'), (704, 'strike in'), (712, 'strike'),
    (718, 'K4 last'), (719, 'K4 gone'), (750, 'base'), (785, 'pre-B4'), (786, 'B4 in'), (788, 'ALT'),
    (800, 'ALT mid'), (840, 'B4'), (862, 'ripping'), (866, 'last'),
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
