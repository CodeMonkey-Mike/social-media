# Tiles named stills into one labelled contact sheet (QA only).
import sys
from PIL import Image, ImageDraw, ImageFont
d, out, *frames = sys.argv[1:]
w, h = 360, 640
sheet = Image.new('RGB', (w * len(frames), h + 40), (40, 40, 40))
try:
    font = ImageFont.truetype('arial.ttf', 26)
except Exception:
    font = ImageFont.load_default()
for k, n in enumerate(frames):
    im = Image.open(f'{d}/f{int(n):03d}.png').convert('RGB').resize((w, h))
    sheet.paste(im, (k * w, 40))
    ImageDraw.Draw(sheet).text((k * w + 8, 6), f'frame {n}', fill=(255, 255, 0), font=font)
sheet.save(out)
