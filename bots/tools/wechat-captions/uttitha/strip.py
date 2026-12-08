import sys
from PIL import Image, ImageDraw
# strip.py framedir out.jpg y0 y1 scale f1,f2,...   (ref frame numbers, 0-based)
d, out, y0, y1, sc = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
fs = [int(x) for x in sys.argv[6].split(',')]
tiles = []
for f in fs:
    im = Image.open(f'{d}/ig_{f+1:04d}.jpg'); W, H = im.size
    c = im.crop((0, int(y0*H), W, int(y1*H)))
    c = c.resize((int(c.width*sc), int(c.height*sc)), Image.LANCZOS)
    dr = ImageDraw.Draw(c); dr.rectangle([0,0,110,16], fill=(0,0,0)); dr.text((3,2), f'ref {f} {f/24:.3f}s', fill=(255,255,0))
    tiles.append(c)
S = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles)))
y = 0
for t in tiles: S.paste(t, (0, y)); y += t.height
S.save(out, quality=90)
