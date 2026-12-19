"""Stick-figure kit for the 4 layers reel (Boonchu's standing orders: chibi figures with a big head and short limbs, 2 hair strands,
black ink 11 px with a thin white halo and soft shadow, white head, blinking dot eyes; SMOOTH motion on every frame (no line boil, not
on twos), eased moves with a small overshoot, an idle breathing bob, pop-in with a little bounce; big when there is room).
CANVAS = the top 1080x1030 of the 1080x1920 frame, overlaid at (0, 0). ZONES (canvas pixels):
  TITLE  y 60-150 (never draw)            TOP  x 20-1060, y 160-405 (main stage, floor about y 395)
  FACE   x 290-730, y 405-1030 (never)    LEFT x 20-280, y 420-1020    RIGHT x 740-1065, y 420-1020
  The chest box (B-roll) sits below y 1040; nothing is drawn there.
PYRAMID windows (the 4-layer pyramid owns TOP; scenes may use LEFT/RIGHT only): see PYR below (new seconds).
Scenes: modules scenes_*.py import * from drawkit and decorate functions with @scene(t0, t1). t = new (edited) seconds.
A scene returns (lines, texts): lines = list of polylines in canvas px; texts = (text, cx, cy, size_px). chibi.fig() queues head fills and
eye dots. Usage: drawkit.py out.mov  |  drawkit.py --sheet t1,t2,... out.jpg [--bg]  (--bg composites over work/aroll_video.mp4)
ZH=1 in the environment = Chinese mode (draw_zh.mov): every label goes through work/zh_final.json labels in Noto Sans SC 900, kept on its
centre, no wider than the English label at that size and out of TITLE and FACE; week boxes take WEEK[index]; c_s44 uses IMP."""
import math, subprocess, sys, os, importlib, glob, io, json
sys.modules.setdefault('drawkit', sys.modules[__name__])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chibi import *
import chibi, bmap
from PIL import Image, ImageDraw, ImageFilter, ImageFont
B = bmap.B; FPS = 24.0
CW, CH = 1080, 1030; LW = 11
TOPF = 395                       # floor line in the TOP band
PYR = [(0.0, 9.73), (10.02, 12.36), (27.36, 29.90), (51.20, 54.20), (100.0, 103.42), (153.29, 155.90)]
# Scenes, labels and the pyramid are timed on the v1 cut (work/cut_v1.json). Later cuts only removed pauses (v2: breath before 'The layer
# four'; v4: his reach to the camera before 'Layer two' and 'The layer four'), so a frame maps back to v1 through talk time. The one scene
# that spans a cut (the HARD ASANAS rock, v1 95.43-100.0) plays a bit faster instead of skipping frames.
import json as _json
_C1 = _json.load(open(B + 'work/cut_v1.json')); _S1 = []; _acc = 0
for (_a, _b), _n in zip(_C1['keep'], _C1['frames']): _S1.append((_a, _a + _n / FPS, _acc / FPS / bmap.SP, _n / FPS / bmap.SP)); _acc += _n
END1 = round(_acc / bmap.SP) / FPS
def m2n1(t):
    for a, b, s, d in _S1:
        if t < a: return s
        if t <= b: return s + (t - a) / bmap.SP
    return END1
def n2m1(tn):
    for a, b, s, d in _S1:
        if tn < s + d: return a + max(0.0, tn - s) * bmap.SP
    return _S1[-1][1]
WX0, WX1 = 95.43, 100.0
NB0, NB1 = bmap.m2n(n2m1(WX0)), bmap.m2n(n2m1(WX1))
def warp(tn):
    if tn >= bmap.END: return tn + (END1 - bmap.END)
    if NB0 <= tn < NB1: return WX0 + (tn - NB0) * (WX1 - WX0) / (NB1 - NB0)
    return m2n1(bmap.n2m(tn))
EXTRA = 1.5                      # the video runs EXTRA s past the last word (aybkk.net on screen)
NF = bmap.NF + round(EXTRA * FPS)
FONT = B + 'fonts/Montserrat.ttf'
ZH = os.environ.get('ZH') == '1'
if ZH:
    _Z = json.load(open(B + 'work/zh_final.json'))
    LABELS, WEEK, IMP = _Z['labels'], _Z['weekdays'], (_Z['impossible']['full'], _Z['impossible']['strike'], _Z['impossible']['keep'])
else:
    LABELS, WEEK, IMP = {}, 'MTWTFSS', ('IMPOSSIBLE', 'IM', 'POSSIBLE')
_F = {}
def font(sz, cjk=False):
    if (sz, cjk) not in _F:
        f = ImageFont.truetype(B + 'fonts/NotoSansSC.ttf' if cjk else FONT, sz); f.set_variation_by_axes([900 if cjk else 800]); _F[(sz, cjk)] = f
    return _F[(sz, cjk)]
def iscjk(s): return any(ord(c) >= 0x2e80 for c in s)
def tfont(sz, txt): return font(sz, iscjk(txt))
TRAIL = {'？': 0.52, '！': 0.52}  # Noto Sans SC sets these in the left half of the cell: centre such a label on its ink
def inkw(f, txt): return f.getlength(txt) - TRAIL.get(txt[-1], 0) * f.size
NOGO = ((0, 60, 1080, 150), (290, 405, 730, 1030))      # TITLE and FACE: never ink
FITK = {'ALL YEAR': 0.75, 'HARD': 0.88, 'ASANAS': 0.88}  # labels inside a drawn shape (calendar header band, the two lines on the rock): CJK is taller than caps
ZHDY = {'SHALA': -6,             # 道场 sits 4 px lower than SHALA did: on the roof base line (b_s20a) and in the students' hair (c_s30)
        '3-4 TIMES A WEEK': -5}  # 每周3-4次 is taller than the caps: unlifted its ink touched the floor line (c_s46); -5 leaves 5 px (English 3)
def zh_text(d, txt, x, y, sz):
    """Chinese mode: a label on its centre (x, y); CJK sits with its em box centred where the Montserrat caps were (baseline y + 0.385 size)."""
    zt = LABELS.get(txt, txt)
    if not iscjk(zt):
        f = font(int(sz)); d.text((x - f.getlength(zt) / 2, y - f.size * 0.6), zt, font=f, fill=INKC); return
    lim = font(int(sz)).getlength(txt) if txt in LABELS else 1e9
    s = int(sz * FITK.get(txt, 1.0)); y += ZHDY.get(txt, 0)
    while True:
        f = font(s, True); w = inkw(f, zt); bx = (x - w / 2 - 6, y - 0.5 * s - 6, x + w / 2 + 6, y + 0.5 * s + 6)
        if s <= 6 or (w <= lim and not any(bx[0] < c and bx[2] > a and bx[1] < e and bx[3] > b for a, b, c, e in NOGO)): break
        s -= 1
    d.text((x - w / 2, y + 0.385 * s), zt, font=f, fill=INKC, anchor='ls')
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def osc(t, per): return 0.5 - 0.5 * math.cos(2 * math.pi * t / per)
def ease_back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def pop(t, t0, d=0.38): return min(1.025, 0.55 + 0.45 * ease_back((t - t0) / d))      # scale factor for a pop-in with a little bounce
def bob(t, amp=2.0, per=2.6): return amp * math.sin(2 * math.pi * t / per)            # idle breathing bob (px)
def plen(pl): return sum(math.dist(a, b) for a, b in zip(pl, pl[1:]))
def reveal(lines, k):
    """Pen draw-on: the first k (0..1) of the total stroke length."""
    if k >= 1: return lines
    total = sum(plen(l) for l in lines); budget = total * cl(k); out = []
    for pl in lines:
        if budget <= 0: break
        Ln = plen(pl); pts = [pl[0]]; acc = 0
        for a, b in zip(pl, pl[1:]):
            d = math.dist(a, b)
            if acc + d <= budget: pts.append(b); acc += d
            else:
                r = (budget - acc) / d if d else 0; pts.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)); acc = budget; break
        budget -= Ln
        if len(pts) > 1: out.append(pts)
    return out
def floor(x0, x1, y=TOPF): return [[(x0, y), (x1, y)]]
def mat(x0, x1, y=TOPF): return [[(x0, y), (x1, y)], [(x0 + 5, y - 8), (x1 - 5, y - 8)]]
def at(P, j, x, f, s): return (x + P[j][0] * s, f + P[j][1] * s)
def arrow(x0, y0, x1, y1, hd=16):
    g = math.atan2(y1 - y0, x1 - x0)
    return [[(x0, y0), (x1, y1)], [(x1 - hd * math.cos(g - 0.5), y1 - hd * math.sin(g - 0.5)), (x1, y1), (x1 - hd * math.cos(g + 0.5), y1 - hd * math.sin(g + 0.5))]]
def wave(x0, y, x1, ph=0.0, amp=7, cyc=2.5):
    return [[(x0 + (x1 - x0) * i / 24, y + amp * math.sin(i / 24 * cyc * 2 * math.pi + ph)) for i in range(25)]]
def drops(x, y, k, n=2):
    o = (k * 30) % 30
    return [circ(x + 16 * i, y - 12 * i + o * (0.5 - 0.1 * i), 4, n=8) for i in range(n)]
def watch(cx, cy, r=24, k=0.0):
    a = -90 + 360 * k
    return [circ(cx, cy, r), [(cx, cy), (cx + r * 0.7 * math.cos(math.radians(a)), cy + r * 0.7 * math.sin(math.radians(a)))], [(cx - 6, cy - r - 8), (cx + 6, cy - r - 8)], [(cx, cy - r - 8), (cx, cy - r)]]
def box(x0, y0, x1, y1): return [[(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]]
def check(cx, cy, s=1.0): return [[(cx - 12 * s, cy), (cx - 3 * s, cy + 10 * s), (cx + 14 * s, cy - 12 * s)]]
GOLD = []                        # per frame: gold strokes (accents), same format as lines; scenes append to drawkit.GOLD
SCN = []
def scene(t0, t1):
    def deco(fn): SCN.append((t0, t1, fn)); return fn
    return deco
INKC = (24, 22, 26, 255); HALO = (255, 255, 255, 235); GOLDC = (214, 163, 92, 255)
def load():
    for p in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scenes_*.py'))):
        importlib.import_module(os.path.basename(p)[:-3])
def render(tn):
    tn = warp(tn)
    FILLS.clear(); DOTS.clear(); GOLD.clear(); BLINK[0] = (tn % 3.1) < 0.13
    img = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    cur = [(a, b, f) for a, b, f in SCN if a <= tn < b]
    if not cur: return img
    lines, texts, fos = [], [], []
    for a, b, fn in cur:
        r = fn(min(max(tn, a), b - 0.001)); lines += r[0]; texts += r[1]
    ink = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(ink)
    for x, y, r in FILLS: d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
    for pl in GOLD:
        if len(pl) > 1: d.line(pl, fill=GOLDC, width=LW + 3, joint='curve')
        for p in (pl[0], pl[-1]): d.ellipse((p[0] - (LW + 3) / 2, p[1] - (LW + 3) / 2, p[0] + (LW + 3) / 2, p[1] + (LW + 3) / 2), fill=GOLDC)
    for pl in lines:
        if len(pl) > 1: d.line(pl, fill=INKC, width=LW, joint='curve')
        for p in (pl[0], pl[-1]): d.ellipse((p[0] - LW / 2 + .5, p[1] - LW / 2 + .5, p[0] + LW / 2 - .5, p[1] + LW / 2 - .5), fill=INKC)
    for x, y, r in DOTS: d.ellipse((x - r, y - r, x + r, y + r), fill=INKC)
    for txt, x, y, sz in texts:
        if ZH: zh_text(d, txt, x, y, sz); continue
        f = font(int(sz)); w = f.getlength(txt); d.text((x - w / 2, y - f.size * 0.6), txt, font=f, fill=INKC)
    a = ink.getchannel('A')
    halo = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); halo.paste(HALO, mask=a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.8)))
    sh = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); sh.paste((0, 0, 0, 60), mask=a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(6)))
    out = Image.alpha_composite(Image.alpha_composite(sh, halo), ink)
    fo = min([min(1.0, (b - tn) / 0.12) for a, b, f in cur])
    if fo < 1: out.putalpha(out.getchannel('A').point(lambda v: int(v * max(fo, 0))))
    return out
def bgframe(tn):
    n = min(bmap.NF - 1, int(round(tn * FPS)))
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', B + 'work/aroll_video.mp4', '-vf', f"select='eq(n,{n})'", '-vsync', '0', '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(p)).convert('RGBA') if p else Image.new('RGBA', (1080, 1920), (190, 200, 205, 255))
if __name__ == '__main__':
    load()
    if '--sheet' in sys.argv:
        j = sys.argv.index('--sheet'); ts = [float(v) for v in sys.argv[j + 1].split(',')]; out = sys.argv[j + 2]; bg = '--bg' in sys.argv
        tiles = []
        for tm in ts:
            im = render(tm); base = bgframe(tm) if bg else Image.new('RGBA', (1080, 1920), (205, 212, 214, 255))
            base.alpha_composite(im, (0, 0)); d = ImageDraw.Draw(base)
            if not bg:
                for z in ((20, 160, 1060, 405), (20, 420, 280, 1020), (740, 420, 1065, 1020)): d.rectangle(z, outline=(120, 160, 120, 255), width=2)
                d.rectangle((290, 405, 730, 1030), outline=(200, 80, 80, 255), width=2)
            d.text((10, 10), '%.2f' % tm, fill=(220, 0, 0, 255)); tiles.append(base.crop((0, 0, 1080, 1100)).convert('RGB').resize((432, 440)))
        cols = 5; rows = (len(tiles) + cols - 1) // cols; S = Image.new('RGB', (432 * cols, 440 * rows), (30, 30, 30))
        for i, t_ in enumerate(tiles): S.paste(t_, ((i % cols) * 432, (i // cols) * 440))
        S.save(out, quality=86); sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{CW}x{CH}', '-r', '24', '-i', '-', '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    blank = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)).tobytes()
    for n in range(NF):
        tn = n / FPS; p.stdin.write(render(tn).tobytes() if any(a <= warp(tn) < b for a, b, f in SCN) else blank)
    p.stdin.close(); p.wait(); print('frames', NF)
