"""evaa-again clip 3: post-render QA on THE render (frames inside every window + handoffs, blackdetect, levels).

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
# (frame, label)
FRAMES = [
    (0, 'cover'), (1, 'base handoff'), (60, 'base 2.0'),
    (101, 'pre-B1'), (104, 'B1 in'), (150, 'B1 mid'), (178, 'B1 out'),
    (250, 'pre-K1'), (252, 'K1 in'), (265, 'K1 arrow'), (299, 'K1 repop'), (320, 'K1 late'),
    (359, 'O1 in'), (390, 'O1 mid'), (419, 'O1 late'),
    (447, 'B3 in'), (452, 'LabTag in'), (490, 'B3+tag'), (525, 'B3 late'),
    (576, 'K2 in'), (600, 'K2 mid'), (628, 'K2 late'), (630, 'gap'),
    (633, 'B4 in'), (660, 'B4 g1'), (690, 'B4 g2'), (722, 'B4 g3'), (733, 'B4 late'),
    (766, 'K3 in'), (790, 'K3 $2B'), (820, 'K3 $3B'), (855, 'K3 $4B'), (869, 'K3 last'),
    (870, 'B5 in'), (885, 'B5 $5B'), (900, 'B5 $6B'), (912, 'B5 $7B'), (921, 'last'),
]

def main(src):
    for f, _ in FRAMES:
        dst = os.path.join(OUT, f'f{f:04d}.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f'select=eq(n\\,{f})', '-frames:v', '1', dst], check=True)
    per = 8
    for k in range(0, len(FRAMES), per):
        chunk = FRAMES[k:k + per]
        sheet = Image.new('RGB', (270 * 4, 480 * 2 + 40 * 2), (30, 30, 30))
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

if __name__ == '__main__':
    main(sys.argv[1])
