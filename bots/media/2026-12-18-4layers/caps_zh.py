"""Chinese burned-in captions for the 4 layers reel: caps.py's look (white, the same soft dark shadow and outline, centred, 1080x300 overlaid
at CAPY, at most 2 rows within 700 px) in Noto Sans SC 900 at 66 px. Times are work/captions.json's, one Chinese caption per English entry
(same index) from work/zh_final.json; rows break at the | marks; a caption shrinks only if a row is still wider than 700 px.
Does not touch caps.py's outputs. Output work/caps_zh.mov. Usage: caps_zh.py [--list]
Env (defaults = the v4 look above): CAPSIZE, CAPGAP, CAPMAXW, CAPSOUT. English v5 look (caps.py 60 px, max 860 px, under the chin):
CAPSIZE=60 CAPGAP=22 CAPMAXW=860 CAPSOUT=zh/caps_zh_v5.mov"""
import json, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bmap, drawkit
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = bmap.B; FPS = 24.0
BW, BH = 1080, 300
SIZE, GAP, MAXW = (int(os.environ.get(k, d)) for k, d in (('CAPSIZE', 66), ('CAPGAP', 24), ('CAPMAXW', 700)))
OUT = B + os.environ.get('CAPSOUT', 'work/caps_zh.mov')
EN = json.load(open(B + 'work/captions.json')); ZC = json.load(open(B + 'work/zh_final.json'))['captions']
assert len(ZC) == len(EN) and all(z['i'] == i for i, z in enumerate(ZC))
caps = [(a, b, z['zh']) for (a, b, _), z in zip(EN, ZC)]
def font(s):
    f = ImageFont.truetype(B + 'fonts/NotoSansSC.ttf', s); f.set_variation_by_axes([900]); return f
f = font(SIZE)
def layout(text):
    rr = text.split('|'); s = SIZE
    while max(font(s).getlength(r) for r in rr) > MAXW: s -= 1
    return (f if s == SIZE else font(s)), rr
cache = {}
def card(text):
    if text in cache: return cache[text]
    txt = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); y = 20
    ff, rr = layout(text)
    for r in rr: d.text(((BW - ff.getlength(r)) / 2, y), r, font=ff, fill=(255, 255, 255, 255)); y += SIZE + GAP
    a = txt.getchannel('A')
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); sh.paste((0, 0, 0, 215), mask=a.filter(ImageFilter.MaxFilter(5))); sh = sh.filter(ImageFilter.GaussianBlur(6))
    ol = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ol.paste((0, 0, 0, 150), mask=a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)))
    out = Image.alpha_composite(Image.alpha_composite(sh, ol), txt); cache[text] = out; return out
if '--list' in sys.argv:
    for i, (a, b, z) in enumerate(caps):
        ff, rr = layout(z); print('%3d %7.2f-%7.2f %2d px %4d px  %s' % (i, a, b, ff.size, max(ff.getlength(r) for r in rr), ' / '.join(rr)))
    sys.exit()
blank = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)).tobytes()
p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{BW}x{BH}', '-r', '24', '-i', '-', '-c:v', 'qtrle', OUT], stdin=subprocess.PIPE)
for n in range(drawkit.NF):
    t = n / FPS; cur = [c for c in caps if c[0] <= t < c[1]]
    if not cur: p.stdin.write(blank); continue
    a, b, text = cur[0]; im = card(text); k = min(1.0, (t - a) / 0.08)
    if k < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v, k=k: int(v * k)))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
print('caps', len(caps))
