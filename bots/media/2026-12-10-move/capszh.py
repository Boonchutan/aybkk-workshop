"""Chinese burned-in captions for the move-your-body reel, same timings as work/captions.json: Noto Sans SC 900, white, soft dark shadow, one line
(the font shrinks to fit; two balanced lines only if it would get smaller than MIN). Narrow lines while the square box shows."""
import json, subprocess, sys, os, imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bmap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FF = imageio_ffmpeg.get_ffmpeg_exe(); B = bmap.B
BW, BH, SIZE, MIN, GAP = 1080, 300, 64, 46, 16
caps = [(a, b, z) for (a, b, _), z in zip(json.load(open(B + 'work/captions.json')), json.load(open(B + 'work/captions_zh_text.json')))]
json.dump(caps, open(B + 'work/captions_zh.json', 'w'), ensure_ascii=False, indent=1)
SQ = []
SQR = '--square' in sys.argv; CW = 700 if SQR else 900     # square box (v4): lines no wider than the box area
def narrow(a, b): return any(a < y and b > x for x, y in SQ)
def font(s):
    f = ImageFont.truetype(B + 'fonts/NotoSansSC.ttf', s); f.set_variation_by_axes([900]); return f
def layout(text, maxw):
    s = SIZE
    while font(s).getlength(text) > maxw and s > MIN: s -= 1
    f = font(s)
    if f.getlength(text) <= maxw: return f, [text]
    best = None
    for k in range(1, len(text)):
        a, b = text[:k], text[k:]; m = max(f.getlength(a), f.getlength(b)) - (30 if a[-1] in '，：、' else 0)
        if best is None or m < best[0]: best = (m, [a, b])
    return f, best[1]
cache = {}
def card(text, maxw):
    if (text, maxw) in cache: return cache[(text, maxw)]
    f, rows = layout(text, maxw)
    txt = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); y = 20
    for r in rows: d.text(((BW - f.getlength(r)) / 2, y), r, font=f, fill=(255, 255, 255, 255)); y += f.size + GAP + 6
    a = txt.getchannel('A')
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); sh.paste((0, 0, 0, 215), mask=a.filter(ImageFilter.MaxFilter(5))); sh = sh.filter(ImageFilter.GaussianBlur(6))
    ol = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ol.paste((0, 0, 0, 150), mask=a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)))
    out = Image.alpha_composite(Image.alpha_composite(sh, ol), txt); cache[(text, maxw)] = out; return out
blank = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)).tobytes()
p = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{BW}x{BH}', '-r', '24', '-i', '-', '-c:v', 'qtrle', B + ('work/caps_zh_sq.mov' if SQR else 'work/caps_zh.mov')], stdin=subprocess.PIPE)
for n in range(bmap.NF):
    t = n / 24.0; cur = [c for c in caps if c[0] <= t < c[1]]
    if not cur: p.stdin.write(blank); continue
    a, b, text = cur[0]; im = card(text, CW); k = min(1.0, (t - a) / 0.08)
    if k < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v, k=k: int(v * k)))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
for a, b, z in caps:
    f, rows = layout(z, CW); print('%.2f %d %s' % (a, f.size, ' / '.join(rows)))
