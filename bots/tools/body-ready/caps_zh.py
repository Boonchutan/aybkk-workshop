"""Chinese captions for the Body Ready reel: same timing and look as caps.py (work/captions.json), text from work/zh.json
({caps:[{i, zh}]}, '/' = row break), Noto Sans SC Black at 1.13 x the English size, centred on the text without trailing
punctuation, same lift over the chest box. Output work/caps_zh.mov (1080x500 at CAPY)."""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
TL = json.load(open(B + 'work/tl.json')); FPS = TL['fps']; NF = TL['nf']
BW, BH, SIZE, GAP, MAXW = 1080, 500, 74, 14, 740
BOXF = set()
for _b in json.load(open(B + 'work/boxes.json')): BOXF.update(range(_b['f0'], _b['f0'] + _b['n']))
FORCE_UP = ('how students use', 'good range')
EN = json.load(open(B + 'work/captions.json')); ZH = {c['i']: c['zh'] for c in json.load(open(B + 'work/zh.json'))['caps']}
assert set(ZH) == set(range(len(EN))), 'zh.json must have one Chinese chunk per English caption'
FP = B + 'fonts/noto-sans-sc-900.ttf'; TRAIL = '，。、；：？！'
from fontTools.ttLib import TTFont        # a cut-down font draws nothing for missing characters: stop instead
_z = json.load(open(B + 'work/zh.json')); _cm = TTFont(FP).getBestCmap()
_miss = sorted({ch for ch in ''.join(c['zh'] for c in _z['caps']) + ''.join(_z['labels'].values()) + _z['title'] if ch not in '/ ' and ord(ch) not in _cm})
if _miss: raise SystemExit('font lacks: ' + ''.join(_miss))
def body(r): return r.rstrip(TRAIL)
cache = {}
def card(text, up, maxw=MAXW):
    if (text, up, maxw) in cache: return cache[(text, up, maxw)]
    rr = [r.strip() for r in text.split('/') if r.strip()]
    sz = SIZE
    while max(ImageFont.truetype(FP, sz).getlength(body(r)) for r in rr) > maxw: sz -= 2
    f = ImageFont.truetype(FP, sz)
    txt = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
    y = (20 if up else 300) + (SIZE - sz) // 2
    for r in rr:
        x = (BW - f.getlength(body(r))) / 2; d.text((x, y - f.getbbox('国')[1] + 6), r, font=f, fill=(255, 255, 255, 255)); y += sz + GAP
    a = txt.getchannel('A')
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); sh.paste((0, 0, 0, 215), mask=a.filter(ImageFilter.MaxFilter(5))); sh = sh.filter(ImageFilter.GaussianBlur(6))
    ol = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ol.paste((0, 0, 0, 150), mask=a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)))
    out = Image.alpha_composite(Image.alpha_composite(sh, ol), txt); cache[(text, up, maxw)] = out; return out
blank = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)).tobytes()
p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{BW}x{BH}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', B + 'work/caps_zh.mov'], stdin=subprocess.PIPE)
for n in range(NF):
    t = n / FPS; cur = [(k, c) for k, c in enumerate(EN) if c[0] <= t < c[1]]
    if cur:
        k, c = cur[0]
        up = c[3] != 'come' and (any(int(c[0] * FPS) <= f < int(c[1] * FPS) for f in BOXF) or ' '.join(c[2].split()).lower().startswith(FORCE_UP))
        p.stdin.write(card(ZH[k], up, 560 if c[3] == 'come' else MAXW).tobytes())   # the come line sits on the 600 px box
    else: p.stdin.write(blank)
p.stdin.close(); p.wait(); print('zh caps frames', NF)
