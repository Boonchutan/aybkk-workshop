"""Burned-in captions: Montserrat ExtraBold 66 px, lowercase, white, soft dark shadow, max 2 rows, quick fade in.
Output work/caps.mov (1080x300 RGBA qtrle), overlaid at y CAPY=1370. Times are output seconds (garbha cut)."""
import json, subprocess, sys, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FF = imageio_ffmpeg.get_ffmpeg_exe()
G = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/garbha/'
ZH = '--zh' in sys.argv
FONT = G + ('fonts/NotoSansSC.ttf' if ZH else 'fonts/Montserrat.ttf')
BW, BH, SIZE, GAP, MAXW = 1080, 300, (62 if ZH else 66), 18, 800
FPS = 24000 / 1001
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import m2o; N = sum(m2o.frn)
src = G + ('work/captions_zh.json' if ZH else 'work/captions.json')
f = ImageFont.truetype(FONT, SIZE)
try: f.set_variation_by_axes([900 if ZH else 800])
except Exception: pass
def low(t): return t if ZH else ' '.join(w if ((w.isupper() and len(w) > 1) or w.strip('"').startswith("I'") or w.strip('"') == 'I') else w.lower() for w in t.split())
caps = [(a, b, low(t)) for a, b, t in json.load(open(src))]
def rows(text):
    if f.getlength(text) <= MAXW: return [text]
    if ZH:
        best = None
        for k in range(1, len(text)):
            a, b = text[:k], text[k:]; m = max(f.getlength(a), f.getlength(b))
            if best is None or m < best[0]: best = (m, [a, b])
        return best[1]
    ws = text.split(); best = None
    for k in range(1, len(ws)):
        a, b = ' '.join(ws[:k]), ' '.join(ws[k:]); m = max(f.getlength(a), f.getlength(b))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]
cache = {}
def card(text):
    if text in cache: return cache[text]
    txt = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); y = 20
    for r in rows(text):
        d.text(((BW - f.getlength(r)) / 2, y), r, font=f, fill=(255, 255, 255, 255)); y += SIZE + GAP
    a = txt.getchannel('A')
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); sh.paste((0, 0, 0, 215), mask=a.filter(ImageFilter.MaxFilter(5))); sh = sh.filter(ImageFilter.GaussianBlur(6))
    ol = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ol.paste((0, 0, 0, 150), mask=a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)))
    out = Image.alpha_composite(Image.alpha_composite(sh, ol), txt); cache[text] = out; return out
blank = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)).tobytes()
out = G + ('work/caps_zh.mov' if ZH else 'work/caps.mov')
p = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{BW}x{BH}', '-r', '24000/1001', '-i', '-',
                      '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
for n in range(N):
    t = n / FPS; cur = [c for c in caps if c[0] <= t < c[1]]
    if not cur: p.stdin.write(blank); continue
    a, b, text = cur[0]; im = card(text); k = min(1.0, (t - a) / 0.08)
    if k < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v, k=k: int(v * k)))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
print('caps', len(caps), 'two-row:', sum(1 for c in caps if len(rows(c[2])) > 1), 'too wide:', [c[2] for c in caps if len(rows(c[2])) > 2 or max(f.getlength(r) for r in rows(c[2])) > 1040])
