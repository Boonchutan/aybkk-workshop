import sys
from PIL import Image, ImageDraw
# sbs.py stills.png out.jpg y0 y1 ref1:clean1,ref2:clean2,...   (stills.png = wxcap2 --still output, frames in the same order)
st, out, y0, y1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
pairs = [tuple(map(int, p.split(':'))) for p in sys.argv[5].split(',')]
S = Image.open(st); n = len(pairs); W = int(sys.argv[6]) if len(sys.argv) > 6 else S.width // n; H = S.height
sel = [int(x) for x in sys.argv[7].split(',')] if len(sys.argv) > 7 else list(range(n))
rows = []
for i, (k, c) in enumerate(pairs):
    if i not in sel: continue
    zh = S.crop((i * W, int(y0 * H), (i + 1) * W, int(y1 * H))).resize((1440, int((y1 - y0) * 2560)), Image.LANCZOS)
    en = Image.open(f'/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/reel3/fr/ig_{k+1:04d}.jpg').crop((0, int(y0 * 2560), 1440, int(y1 * 2560)))
    for im, lab in ((en, f'EN ref {k}'), (zh, f'ZH clean {c}')):
        d = ImageDraw.Draw(im); d.rectangle([0, 0, 150, 16], fill=(0, 0, 0)); d.text((3, 2), lab, fill=(255, 255, 0))
    rows += [en, zh]
O = Image.new('RGB', (1440, sum(r.height for r in rows)))
y = 0
for r in rows: O.paste(r, (0, y)); y += r.height
O.save(out, quality=90)
