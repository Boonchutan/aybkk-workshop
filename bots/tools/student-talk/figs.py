"""figs.py plan.json out.mov [--frames t,...]: stick-figure scenes in the top band (1080x600 at frame y 0, over the ceiling).
Big-head chibi figures (chibi.py), black ink, white halo, smooth per-frame motion, ease-back pop-in, blinking (house style from the
'move your body' reel). plan['figs'] = [{t0, t1, scene, ...params}], times in output seconds."""
import json, sys, os, math, subprocess, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chibi import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
W, H = 1080, 600; FPS = 30; LW = 11; FL = 520; SC = 2.5
INKC = (24, 22, 26, 255); HALO = (255, 255, 255, 235)
_f = {}
def font(sz, zh=True):
    k = (sz, zh)
    if k not in _f:
        f = ImageFont.truetype(B + ('fonts/NotoSansSC.ttf' if zh else 'fonts/Montserrat.ttf'), sz); f.set_variation_by_axes([900 if zh else 800]); _f[k] = f
    return _f[k]
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def ease_back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def pop(t, t0=0.0, d=0.38): return min(1.03, max(0.0, 0.5 + 0.5 * ease_back((t - t0) / d))) if t >= t0 else 0.0
def osc(t, per): return 0.5 - 0.5 * math.cos(2 * math.pi * t / per)
def loopmix(poses, t, per):
    u = (t / per) % len(poses); i = int(u); k = ease(u - i); return mix(poses[i], poses[(i + 1) % len(poses)], k)
# ---- props (lists of polylines, centred at (x, y), size s) ----
def house(x, y, s):
    w, h = 90 * s, 70 * s
    return [[(x - w / 2, y), (x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)],
            [(x - w / 2 - 12 * s, y - h + 4 * s), (x, y - h - 52 * s), (x + w / 2 + 12 * s, y - h + 4 * s)],
            [(x - 14 * s, y), (x - 14 * s, y - 36 * s), (x + 14 * s, y - 36 * s), (x + 14 * s, y)]]
def heart(x, y, s):
    pts = [(x + 16 * s * math.sin(a) ** 3, y - (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * s) for a in [i * math.pi / 20 for i in range(41)]]
    return [pts]
def bowl(x, y, s, t):
    L = [circ(x, y - 10 * s, 34 * s, 0, 180), [(x - 34 * s, y - 10 * s), (x + 34 * s, y - 10 * s)], [(x + 10 * s, y - 20 * s), (x + 44 * s, y - 64 * s)], [(x + 20 * s, y - 18 * s), (x + 56 * s, y - 56 * s)]]
    for i in (-14, 0, 14):
        L.append([(x + i * s + 5 * s * math.sin(t * 6 + i + k * 0.8), y - 26 * s - k * 9 * s) for k in range(5)])
    return L
def cup(x, y, s, t):
    L = [[(x - 22 * s, y - 52 * s), (x - 18 * s, y), (x + 18 * s, y), (x + 22 * s, y - 52 * s)], circ(x + 28 * s, y - 28 * s, 11 * s, -90, 90)]
    for i in (-7, 7):
        L.append([(x + i * s + 4 * s * math.sin(t * 5 + i + k), y - 60 * s - k * 9 * s) for k in range(4)])
    return L
def shirt(x, y, s):
    return [[(x - 18 * s, y), (x - 18 * s, y - 50 * s), (x - 34 * s, y - 40 * s), (x - 44 * s, y - 56 * s), (x - 20 * s, y - 72 * s), (x - 8 * s, y - 64 * s),
             (x + 8 * s, y - 64 * s), (x + 20 * s, y - 72 * s), (x + 44 * s, y - 56 * s), (x + 34 * s, y - 40 * s), (x + 18 * s, y - 50 * s), (x + 18 * s, y), (x - 18 * s, y)]]
def sun(x, y, s, t):
    L = [circ(x, y, 26 * s)]
    for i in range(8):
        a = i * math.pi / 4 + t * 0.6; r1, r2 = 36 * s, (50 + 4 * math.sin(t * 6 + i)) * s
        L.append([(x + r1 * math.cos(a), y + r1 * math.sin(a)), (x + r2 * math.cos(a), y + r2 * math.sin(a))])
    return L
def drops(x, y, s, t, n=3):
    L = []
    for i in range(n):
        u = ((t * 1.4 + i / n) % 1); dx = (-30 + 30 * i) * s; yy = y + u * 40 * s
        L.append(circ(x + dx, yy, 5 * s, 0, 360, 8)); L.append([(x + dx - 5 * s, yy), (x + dx, yy - 12 * s), (x + dx + 5 * s, yy)])
    return L
def sparkle(x, y, s, t, ph=0):
    k = 0.6 + 0.4 * osc(t + ph, 0.8); r = 16 * s * k
    return [[(x - r, y), (x + r, y)], [(x, y - r), (x, y + r)], [(x - r * .6, y - r * .6), (x + r * .6, y + r * .6)], [(x - r * .6, y + r * .6), (x + r * .6, y - r * .6)]]
def puff(x, y, s, t):
    L = []
    for i in range(3):
        u = (t * 1.5 + i / 3) % 1; L.append(circ(x + (i - 1) * 16 * s, y - u * 50 * s, (8 + 10 * u) * s, 0, 360, 14))
    return L
def bang(x, y, s):
    return [[(x, y - 60 * s), (x, y - 18 * s)], circ(x, y, 4 * s, 0, 360, 8)]
def plane(x, y, s):
    return [[(x - 50 * s, y), (x + 50 * s, y)], [(x - 6 * s, y), (x - 26 * s, y - 34 * s)], [(x - 6 * s, y), (x - 26 * s, y + 34 * s)], [(x - 46 * s, y), (x - 54 * s, y - 16 * s)]]
FLEX = dict(STAND, el=(-26, -47), hl=(-25, -64), er=(26, -47), hr=(25, -64))
WAVE_A = dict(STAND, er=(14, -58), hr=(24, -70)); WAVE_B = dict(STAND, er=(16, -56), hr=(30, -62))
POINT = dict(STAND, er=(14, -46), hr=(30, -48))
BENT = dict(HALF, hl=(16, -6), hr=(17, -6))
# ---- scenes: return (lines, texts[(txt, x, y, size, zh)]) ----
def sc_hi(t, p):
    L = []
    for i, x in enumerate((300, 540, 780)):
        P = loopmix([WAVE_A, WAVE_B], t + i * 0.2, 0.25); L += fig(P, x, FL, SC * pop(t, i * 0.12), 'smile')
    return L, [(p.get('text', ''), 540, 120, 64, True)] if p.get('text') else []
def sc_shout(t, p):
    j = abs(math.sin(t * 7)) * 30
    L = fig(loopmix([ARMS_UP, STAR], t, 0.14), 540, FL - j, SC * 1.1 * pop(t), 'o')
    L += bang(700, 260, 2.2) + bang(760, 260, 2.2)
    return L, [(p.get('text', ''), 540, 110, 70, True)]
def sc_tired(t, p):
    T = p['t1'] - p['t0']; L = []; tx = []
    if t < T * 0.55:
        x = 260 + t / (T * 0.55) * 320; P = loopmix([RUN_A, RUN_B], t, 0.16); L += fig(P, x, FL, SC * pop(t), 'strain')
        L += fig(loopmix([RUN_A, RUN_B], t + 0.08, 0.14), 820, FL, SC * 0.9 * pop(t, 0.1), 'smile')
    else:
        u = t - T * 0.55; L += fig(mix(STAND, BENT, ease(u / 0.4)), 580, FL, SC, 'strain'); L += drops(640, 230, 1.6, u)
        L += fig(STAND, 860, FL, SC * 0.9, 'smile')
    for s in p.get('labels', []):
        if t >= s[1]: tx.append((s[0], s[2], s[3], 54, True))
    return L, tx
def sc_home(t, p):
    L = house(720, FL, 2.3 * pop(t, 0.1)) + heart(720, FL - 330, 1.8 * pop(t, 0.5))
    L += fig(POINT, 380, FL, SC * pop(t), 'smile')
    return L, [(p.get('text', ''), 720, 90, 60, True)]
def sc_easy(t, p):
    k = ease((t % 2.2) / 0.9) if (t % 2.2) < 1.6 else 1 - ease(((t % 2.2) - 1.6) / 0.6)
    L = fig(mix(STAND, HAND, k), 540, FL, SC * pop(t), 'smile')
    for i in range(3):
        yy = 250 + i * 60; L.append([(700 + 40 * j + 10 * math.sin(t * 6 + j + i), yy + 8 * math.sin(j * 1.6 + t * 4)) for j in range(5)])
    return L, [(p.get('text', ''), 860, 130, 60, True)] if p.get('text') else []
def sc_count(t, p):
    seq = p.get('seq', ['1', '2', '1?']); step = (p['t1'] - p['t0']) / len(seq); i = min(len(seq) - 1, int(t / step))
    L = fig(dict(STAND, er=(14, -58), hr=(20, -72)), 460, FL, SC * pop(t), 'o' if '?' in seq[i] else 'smile')
    return L, [(seq[i], 680, 220, 120, False)]
def sc_energy(t, p):
    L = []
    for i, x in enumerate((280, 540, 800)):
        L += fig(loopmix([ARMS_UP, STAR], t + i * 0.3, 0.5), x, FL - 14 * osc(t + i * .2, 0.6), SC * 0.85 * pop(t, i * 0.1), 'smile')
        L += sparkle(x + 90, 160 + 30 * i % 60, 1.6, t, i)
    return L, [(p.get('text', ''), 540, 80, 56, True)] if p.get('text') else []
def sc_food(t, p):
    L = fig(loopmix([STAND, dict(STAND, hip=(0, -30), neck=(0, -57))], t, 0.5), 200, FL, SC * pop(t), 'smile'); tx = []
    items = p.get('items', [])
    for j, (kind, tt, label) in enumerate(items):
        if t < tt: continue
        x = 400 + j * 175; k = pop(t, tt); y = FL - 40
        if kind == 'food': L += bowl(x, y, 1.5 * k, t)
        if kind == 'coffee': L += cup(x, y, 1.6 * k, t)
        if kind == 'clothes': L += shirt(x, y, 1.6 * k)
        if kind == 'warm': L += sun(x, y - 150, 1.6 * k, t)
        if label: tx.append((label, x, y - 210 if kind != 'warm' else y - 300, 46, True))
    return L, tx
def sc_flex(t, p):
    who = int(t / 0.9) % 2; L = []
    for i, x in enumerate((340, 740)):
        big = who == i; P = FLEX if big else STAND
        L += fig(P, x, FL - (16 * abs(math.sin(t * 9)) if big else 0), SC * (1.08 if big else 0.92) * pop(t, i * 0.1), 'strain' if big else 'o')
    return L, [(p.get('text', ''), 540, 90, 60, True)] if p.get('text') else []
def sc_angry(t, p):
    L = fig(dict(STAND, el=(-14, -32), hl=(-6, -28), er=(14, -32), hr=(6, -28)), 540, FL, SC * pop(t), 'strain') + puff(540, 200, 1.6, t)
    return L, [(p.get('text', ''), 760, 160, 72, True)] if p.get('text') else []
def sc_strong(t, p):
    L = fig(FLEX, 540, FL, SC * 1.05 * pop(t), 'smile')
    for sx in (-1, 1):
        cx = 540 + sx * 40 * SC * 0.5; L.append(circ(cx, FL - 125, 26 + 6 * osc(t, 0.5), 200 if sx < 0 else -20, 340 if sx < 0 else 120))
    L += sparkle(380, 200, 1.4, t) + sparkle(700, 160, 1.4, t, 0.4)
    return L, [(p.get('text', ''), 540, 90, 60, True)] if p.get('text') else []
def sc_welcome(t, p):
    L = []
    for i, x in enumerate((260, 460, 660)):
        L += fig(loopmix([WAVE_A, WAVE_B], t + i * 0.15, 0.25), x, FL, SC * 0.9 * pop(t, i * 0.1), 'smile')
    px = 760 + 260 * ((t * 0.25) % 1.2) - 100; L += plane(px, 200 - 40 * ((t * 0.25) % 1.2), 1.6)
    return L, [(p.get('text', ''), 540, 80, 62, True)] if p.get('text') else []
SCENES = {k[3:]: v for k, v in globals().items() if k.startswith('sc_')}
def plen(pl): return sum(math.dist(a, b) for a, b in zip(pl, pl[1:]))
def render(tg, P):
    FILLS.clear(); DOTS.clear(); BLINK[0] = (tg % 3.1) < 0.13
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cur = [f for f in P.get('figs', []) if f['t0'] <= tg < f['t1']]
    if not cur: return img
    f = cur[0]; t = tg - f['t0']
    lines, texts = SCENES[f['scene']](t, f)
    ink = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ink)
    for x, y, r in FILLS: d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
    for pl in lines:
        if len(pl) > 1: d.line(pl, fill=INKC, width=LW, joint='curve')
        for q in (pl[0], pl[-1]): d.ellipse((q[0] - LW / 2 + .5, q[1] - LW / 2 + .5, q[0] + LW / 2 - .5, q[1] + LW / 2 - .5), fill=INKC)
    for x, y, r in DOTS: d.ellipse((x - r, y - r, x + r, y + r), fill=INKC)
    for txt, x, y, sz, zh in texts:
        if not txt: continue
        fo = font(sz, zh); w = fo.getlength(txt); x = min(max(x, w / 2 + 24), W - w / 2 - 24)
        d.text((x - w / 2, y - sz * 0.6), txt, font=fo, fill=INKC)
    a = ink.getchannel('A')
    halo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); halo.paste(HALO, mask=a.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(2)))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 70), mask=a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(7)))
    out = Image.alpha_composite(Image.alpha_composite(sh, halo), ink)
    fo = min(1.0, (f['t1'] - tg) / 0.12)
    if fo < 1: out.putalpha(out.getchannel('A').point(lambda v: int(v * max(fo, 0))))
    return out
if __name__ == '__main__':
    P = json.load(open(sys.argv[1])); out = sys.argv[2]
    if '--frames' in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        cols = 4; rows = (len(ts) + cols - 1) // cols; S = Image.new('RGB', (W // 2 * cols, H // 2 * rows), (150, 120, 90))
        for i, t in enumerate(ts):
            bg = Image.new('RGBA', (W, H), (170, 140, 105, 255)); bg.alpha_composite(render(t, P)); ImageDraw.Draw(bg).text((6, 6), '%.2f' % t, fill=(255, 0, 0, 255))
            S.paste(bg.convert('RGB').resize((W // 2, H // 2)), ((i % cols) * W // 2, (i // cols) * H // 2))
        S.save(out, quality=88); sys.exit()
    N = round(P['duration'] * FPS)
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(render(i / FPS, P).tobytes())
    p.stdin.close(); p.wait(); print('frames', N)
