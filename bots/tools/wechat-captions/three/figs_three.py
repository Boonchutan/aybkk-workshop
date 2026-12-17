"""Stick figures for the '3 things' ZH reel (Boonchu 17 Dec: 'Add some stick figure animation'). Body Ready chibi style: black ink,
white halo, soft shadow, pen draw-on, Chinese labels. One small scene per caption, in a corner chosen so it avoids faces.
Scenes run on ENGLISH seconds (24 fps, 926 frames); each frame is written as a local PNG + its top-left on the 1440x2560 frame:
out/figs/kNNNN.png and out/figs/index.json {k: [file, x, y]}. Usage: figs_three.py <job dir> [--sheet t1,t2,... out.jpg]"""
import math, json, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chibi import *
from PIL import Image, ImageDraw, ImageFilter, ImageFont
B = sys.argv[1].rstrip('/') + '/'
CW, CH, FL, FPS = 560, 480, 420, 24          # local canvas, local floor y
Z = float(os.environ.get('FIGZ', '1.2'))          # drawing zoom (1.2 = 20% bigger than the design canvas); x FW/1440 for a bigger clean frame
FW = int(os.environ.get('FIGW', '1440'))          # target frame width
Q = Z * FW / 1440
POS = {k: (round(x * FW / 1440), round(y * FW / 1440)) for k, (x, y) in {'BL': (40, 1540), 'TL': (40, 370), 'TR': (728, 370), 'BR': (728, 1540), 'BRX': (648, 1647), 'BLH': (40, 1240)}.items()}
INK = (0, 0, 0, 255); HALO = (255, 255, 255, 235); GOLD = (214, 163, 92, 255); RED = (200, 45, 60, 255); LW = 11
_F = {}
def font(sz):
    if sz not in _F: _F[sz] = ImageFont.truetype(B + 'fonts/NotoSansSCwght900.ttf', sz)
    return _F[sz]
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def ease_back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def pop(t, t0, d=0.38): return min(1.025, 0.55 + 0.45 * ease_back((t - t0) / d))
def plen(pl): return sum(math.dist(a, b) for a, b in zip(pl, pl[1:]))
def reveal(lines, k):
    if k >= 1: return lines
    total = sum(plen(l) for l in lines); budget = total * cl(k); out = []
    for pl in lines:
        if budget <= 0: break
        L = plen(pl); pts = [pl[0]]; acc = 0
        for a, b in zip(pl, pl[1:]):
            d = math.dist(a, b)
            if acc + d <= budget: pts.append(b); acc += d
            else:
                r = (budget - acc) / d if d else 0; pts.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)); break
        budget -= L
        if len(pts) > 1: out.append(pts)
    return out
def loopmix(ps, t, per):
    u = (t / per) % len(ps); i = int(u); return mix(ps[i], ps[(i + 1) % len(ps)], ease(u - i))
def arrow(x0, y0, x1, y1, hd=20):
    g = math.atan2(y1 - y0, x1 - x0)
    return [[(x0, y0), (x1, y1)], [(x1 - hd * math.cos(g - 0.5), y1 - hd * math.sin(g - 0.5)), (x1, y1), (x1 - hd * math.cos(g + 0.5), y1 - hd * math.sin(g + 0.5))]]
def check(x, y, s=1.0): return [[(x - 30 * s, y), (x - 8 * s, y + 24 * s), (x + 38 * s, y - 30 * s)]]
def heart(x, y, s=1.0):
    return [[(x + 16 * s * math.sin(a) ** 3, y - s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in [i / 30 * 2 * math.pi for i in range(31)]]]
def bubble(x, y, r=40): return [circ(x, y, r), circ(x - r * 0.9, y + r * 1.25, 8), circ(x - r * 1.35, y + r * 1.75, 5)]
SC = 2.5
WAVE_A = dict(STAND, er=(14, -58), hr=(24, -70)); WAVE_B = dict(STAND, er=(16, -56), hr=(30, -62))
BEND = dict(hip=(0, -30), neck=(18, -42), el=(28, -36), hl=(34, -30), er=(26, -34), hr=(30, -26), kl=(-2, -15), fl=(-3, 0), kr=(3, -15), fr=(4, 0))
FOLD = dict(hip=(0, -30), neck=(14, -18), hc=(20, -24), el=(12, -6), hl=(10, 0), er=(14, -6), hr=(12, 0), kl=(-1, -15), fl=(-2, 0), kr=(2, -15), fr=(3, 0))
SIT = dict(hip=(0, -12), neck=(0, -39), el=(-14, -24), hl=(-18, -12), er=(14, -24), hr=(18, -12), kl=(-20, -6), fl=(6, -3), kr=(20, -6), fr=(-6, -3))
LIFT = dict(hip=(-8, -27), neck=(9, -50), el=(12, -25), hl=(13, 0), er=(15, -25), hr=(17, 0), kl=(10, -34), fl=(-6, -26), kr=(12, -31), fr=(-3, -23))   # side tuck lift: hands down, knees to chest, feet off the floor
SIT_SIDE = dict(hip=(-2, -12), neck=(2, -40), el=(10, -26), hl=(17, -14), er=(9, -25), hr=(16, -13), kl=(17, -6), fl=(-4, -3), kr=(15, -5), fr=(-6, -2))
SIDE_IN = dict(STAND_SIDE)
SIT_X = dict(hip=(0, -14), neck=(0, -42), el=(-19, -18), hl=(-24, 0), er=(19, -18), hr=(24, 0), kl=(-26, -6), fl=(9, -4), kr=(26, -6), fr=(-9, -4))     # front, cross-legged, hands on the floor
LIFT_X = dict(hip=(0, -32), neck=(0, -59), el=(-20, -27), hl=(-24, 0), er=(20, -27), hr=(24, 0), kl=(-27, -27), fl=(9, -24), kr=(27, -27), fr=(-9, -24))  # the same, lifted
P_UP = dict(hip=(-18, -6), neck=(-15, -34), el=(-2, -24), hl=(10, -16), er=(-3, -23), hr=(9, -15), kl=(14, -6), fl=(52, -6), kr=(14, -5), fr=(52, -5))       # seated, legs straight
P_DN = dict(hip=(-18, -6), neck=(8, -18), hc=(26, -30), el=(30, -10), hl=(53, -12), er=(29, -9), hr=(52, -11), kl=(14, -6), fl=(52, -6), kr=(14, -5), fr=(52, -5))
RF = []                                       # red filled shapes (the heart)
WF = []                                       # white filled shapes (empty day boxes)
SCENES = []
def scene(a, b, where):
    def d(fn): SCENES.append((a, b, where, fn)); return fn
    return d
# ---------- scenes (t = English seconds) ----------
@scene(2.0, 3.95, 'BL')      # 3 things you can do now, however new you are: a beginner waves, a big 3 pops (starts on the cut: 1.1-2.0 has no free corner)
def s_three(t):
    a = 2.0; k = t - a; L = []; T = []; G = []
    L += fig(loopmix([WAVE_A, WAVE_B], k, 0.28), 150, FL, SC * pop(t, a), 'smile')
    if k > 0.3: T.append(('3', 390, 250, int(190 * pop(t, a + 0.3, 0.3))))
    for i, t0 in enumerate((0.5, 0.8, 1.1)):
        if k > t0: G += [circ(320 + i * 70, 395, 10 * pop(t, a + t0, 0.25), n=12)]
    return L, T, G
@scene(5.04, 6.45, 'BL')     # strength needs repetition: curls with upright dumbbells, a counter (starts on the cut at clean 150)
def s_reps(t):
    a = 5.04; k = t - a; L = []; T = []
    per = 0.35; P = loopmix([dict(CURL_DN, el=(-17, -41), hl=(-23, -29), er=(17, -41), hr=(23, -29)), dict(CURL_UP, el=(-17, -41), hl=(-26, -53), er=(17, -41), hr=(26, -53))], k, per); x = 170; s_ = SC * pop(t, a)
    L += fig(P, x, FL, s_, 'strain')
    for hx, hy in (P['hl'], P['hr']):
        cx, cy = x + hx * s_, FL + hy * s_
        L += [[(cx, cy - 22), (cx, cy + 22)]] + [[(cx - 13, cy + e), (cx + 13, cy + e)] for e in (-24, -19, 19, 24)]
    n = int(k / (2 * per)) + 1
    T.append((f'×{n}', 450, 150, 84)); T.append(('重复', 450, 270, 64))
    return L, T
@scene(6.55, 8.95, 'TL')     # flexibility needs time: a slow fold going deeper, a stopwatch turning
def s_time(t):
    a = 6.55; k = t - a; L = []; T = []
    import chibi; chibi.RH = 18; s_ = SC * pop(t, a); x = 115
    L += fig(mix(P_UP, P_DN, 0.65 * ease(k / 2.0)), x, FL, s_, 'calm_r'); chibi.RH = 24
    L += [[(x + 52 * s_, FL - 6 * s_), (x + 55 * s_, FL - 19 * s_)], [(x - 40, FL + 6), (x + 165, FL + 6)]]
    cx, cy, r = 420, 210, 70
    L += [circ(cx, cy, r), [(cx - 14, cy - r - 18), (cx + 14, cy - r - 18)], [(cx, cy - r - 18), (cx, cy - r)],
          [(cx, cy), (cx + (r - 16) * math.sin(k * 2.6), cy - (r - 16) * math.cos(k * 2.6))]]
    T.append(('时间', 420, 345, 64))
    return L, T
@scene(9.05, 11.95, 'TL')    # but these you can do every day: a week of boxes ticks off
def s_days(t):
    a = 9.05; k = t - a; L = []; T = []; G = []
    x0, y0, w = 22, 150, 66
    for i in range(7):
        x = x0 + i * (w + 9)
        L += reveal([[(x, y0), (x + w, y0), (x + w, y0 + w), (x, y0 + w), (x, y0)]], cl((k - i * 0.05) / 0.3))
        if k > i * 0.05 + 0.15: WF.append([(x, y0), (x + w, y0), (x + w, y0 + w), (x, y0 + w)])
        t0 = 0.45 + i * 0.3
        if k > t0: G += reveal(check(x + w / 2 - 2, y0 + w / 2 - 2, 0.75), cl((k - t0) / 0.2))
    T.append(('每天', 280, 330, 70))
    return L, T, G
@scene(12.05, 15.90, 'TL')   # they build your yogic sense while the body changes: a sitting figure, a growing glow
def s_sense(t):
    a = 12.05; k = t - a; L = []; T = []; G = []
    L += fig(SIT, 200, FL - 20, SC * pop(t, a), 'closed')
    hx, hy = 200, FL - 20 - 64 * SC
    n = min(8, int(k / 0.35) + 1); g = 1 + 0.08 * math.sin(k * 4)
    for i in range(n):
        ang = math.radians(-160 + i * 20); r0, r1 = 74 * g, 104 * g
        G.append([(hx + r0 * math.cos(ang), hy + r0 * math.sin(ang)), (hx + r1 * math.cos(ang), hy + r1 * math.sin(ang))])
    if k > 1.2: T.append(('感知', 440, 260, int(70 * pop(t, a + 1.2, 0.3))))
    return L, T, G
@scene(16.00, 19.45, 'BR')   # 1. pull the belly in (Uddiyana Bandha): a side figure, the belly draws in, an arrow
def s_belly(t):
    a = 16.00; k = t - a; L = []; T = []; G = []
    x, f = 200, FL
    L += fig(dict(STAND_SIDE, el=(-6, -41), hl=(-5, -30), er=(-5, -42), hr=(-4, -31)), x, f, SC * pop(t, a), 'calm_r')
    u = 0.5 - 0.5 * math.cos(k * 2.4)                     # belly out -> in, again
    b = (7 - 9 * u) * SC; top, mid, bot = f - 44 * SC, f - 35 * SC, f - 28 * SC
    G.append([(x + 1 * SC, top), (x + 1 * SC + b * 0.6, (top + mid) / 2), (x + 1 * SC + b, mid), (x + 1 * SC + b * 0.6, (mid + bot) / 2), (x, bot)])
    L += arrow(x + 36 * SC, mid, x + 1 * SC + b + 9 * SC, mid, 22)
    T.append(('收腹', 430, 240, 70))
    return L, T, G
@scene(19.55, 23.95, 'TL')   # 2. control the breath, don't let it speed up with the heartbeat: a fast heart, a slow breath wave
def s_breath(t):
    a = 19.55; k = t - a; L = []; T = []; G = []
    L += fig(SIT, 130, FL - 20, SC * pop(t, a), 'closed')
    beat = 1 + 0.22 * max(0, math.sin(k * 2 * math.pi * 2.2)) ** 6
    RF.append(heart(410, 140, 3.2 * beat)[0])
    T.append(('心跳', 410, 235, 52))
    ph = k * 1.1
    pts = [(250 + i * 6, 330 - 26 * math.sin(i * 0.11 - ph)) for i in range(48)]
    G += reveal([pts], cl(k / 0.8))
    T.append(('稳住呼吸', 400, 405, 52))
    return L, T, G
@scene(24.05, 32.29, 'BR')   # 3. breathe into the back, lift the body; can't swing yet: just hold (ends at clean 966: an arm swings into TR after)
def s_lift(t):
    a = 24.05; k = t - a; L = []; T = []; G = []
    x = 300
    if k < 2.5:                                         # breathe into the back: arrows to the back ribs
        P = SIT_X; f = FL
        for s_ in (-1, 1):
            G += reveal(arrow(x + s_ * ((140 if s_ > 0 else 165) if t < 25.04 else 125), 250, x + s_ * 62, 335, 22), cl((k - 0.3) / 0.4))
        T.append(('呼吸送到后背', 280, 60, 52))
    elif k < 5.0:                                       # lift up
        u = ease((k - 2.5) / 0.8); P = mix(SIT_X, LIFT_X, u); f = FL
        if k > 2.9: G += reveal(arrow(x, FL - 4, x, FL - 46, 16), cl((k - 2.9) / 0.3))
        T.append(('提起来', 280, 60, 60))
    elif k < 7.0:                                       # try to swing: rock, not yet
        sw = math.sin((k - 5.0) * 2 * math.pi); f = FL      # two sways between planted hands, neutral at both ends (no pop)
        P = dict(LIFT_X, hip=(7 * sw, -32), kl=(-27 + 7 * sw, -27), fl=(9 + 7 * sw, -24), kr=(27 + 7 * sw, -27), fr=(-9 + 7 * sw, -24))
        L += [[(x - 95, FL), (x + 95, FL)]]
        L += [[(x + s_ * 24 * SC - 9, FL - 3), (x + s_ * 24 * SC + 9, FL - 3)] for s_ in (-1, 1)]
        L += fig(P, x, f, SC, 'strain')
        kx, ky = 27 * SC + 22, FL - 27 * SC                 # small motion arcs beside the knees, on the side the legs swing to
        if sw > 0.25: G += [circ(x + kx + 7 * SC * sw, ky, 16, -40, 40), circ(x + kx + 7 * SC * sw + 14, ky, 26, -35, 35)]
        if sw < -0.25: G += [circ(x - kx + 7 * SC * sw, ky, 16, 140, 220), circ(x - kx + 7 * SC * sw - 14, ky, 26, 145, 215)]
        T.append(('还荡不起来？', 280, 60, 52))
        return L, T, G
    else:                                               # just hold
        P = LIFT_X; f = FL
        T.append(('就先撑住', 280, 60, 60))
        G += reveal([circ(x + 175, 300, 40, -90, -90 + 360 * cl((k - 7.0) / 1.2))], 1)
    L += [[(x - 95, FL), (x + 95, FL)]]
    L += fig(P, x, f, SC * pop(t, a), 'strain' if k >= 2.5 else 'calm')
    if k >= 2.5: L += [[(x + s_ * 24 * SC - 9, FL - 3), (x + s_ * 24 * SC + 9, FL - 3)] for s_ in (-1, 1)]
    return L, T, G
@scene(34.0, 36.95, 'TR')    # hard to understand? come learn in person at AYBKK: a question, then a walk to the shala (TR from clean 1017: the bottom is all legs and feet)
def s_come(t):
    a = 34.0; k = t - a; L = []; T = []
    if k < 0.8:
        L += fig(STAND, 130, FL, SC * pop(t, a), 'o'); L += bubble(250, 150, 46); T.append(('?', 250, 150, 64))
    else:
        u = ease((k - 0.8) / 1.2); x = 130 + 170 * u
        L += fig(loopmix([RUN_A, RUN_B], k, 0.22) if u < 1 else WAVE_A, x, FL, SC, 'smile_r')
    hx, hy = 455, FL
    L += reveal([[(hx - 70, hy), (hx - 70, hy - 110), (hx, hy - 170), (hx + 70, hy - 110), (hx + 70, hy), (hx - 70, hy)],
                 [(hx - 20, hy), (hx - 20, hy - 50), (hx + 20, hy - 50), (hx + 20, hy)]], cl(k / 0.6))
    T.append(('AYBKK', hx, hy - 82, 31))
    return L, T
# ---------- render ----------
def boil(lines, key):
    rnd = random.Random(key); return [[(x + rnd.uniform(-1.0, 1.0), y + rnd.uniform(-1.0, 1.0)) for x, y in pl] for pl in lines]
def draw(L, T, G, fo=1.0, key=0):
    q = Q; zp = lambda pl: [(x * q, y * q) for x, y in pl]
    FX = [(x * q, y * q, r * q) for x, y, r in FILLS]; DX = [(x * q, y * q, r * q) for x, y, r in DOTS]
    L = [zp(pl) for pl in boil(L, key)]; G = [zp(pl) for pl in G]; RFq = [zp(pl) for pl in RF]; WFq = [zp(pl) for pl in WF]
    T = [(txt, x * q, y * q, sz * q) for txt, x, y, sz in T]
    CWq, CHq, LWq = int(CW * q), int(CH * q), max(2, round(LW * q))
    ink = Image.new('RGBA', (CWq, CHq), (0, 0, 0, 0)); d = ImageDraw.Draw(ink)
    for pl in WFq: d.polygon(pl, fill=(255, 255, 255, 225))
    for x, y, r in FX: d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
    for pl in L:
        if len(pl) > 1: d.line(pl, fill=INK, width=LWq, joint='curve')
        for p in (pl[0], pl[-1]): d.ellipse((p[0] - LWq / 2 + .5, p[1] - LWq / 2 + .5, p[0] + LWq / 2 - .5, p[1] + LWq / 2 - .5), fill=INK)
    for x, y, r in DX: d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    for pl in RFq: d.polygon(pl, fill=RED, outline=INK, width=max(2, round(6 * q)))
    gw = round((LW + 5) * q)
    for pl in G:
        if len(pl) > 1: d.line(pl, fill=GOLD, width=gw, joint='curve')
        for p in (pl[0], pl[-1]): d.ellipse((p[0] - gw / 2, p[1] - gw / 2, p[0] + gw / 2, p[1] + gw / 2), fill=GOLD)
    for txt, x, y, sz in T:
        f = font(max(10, int(sz))); bb = f.getbbox(txt); w = bb[2] - bb[0]; x = min(max(x, w / 2 + 14 * q), CWq - w / 2 - 14 * q)
        d.text((x - w / 2 - bb[0], y - (bb[1] + bb[3]) / 2), txt, font=f, fill=INK)
    if not ink.getbbox(): return None
    a = ink.getchannel('A')
    odd = lambda v: max(3, int(v) // 2 * 2 + 1)
    halo = Image.new('RGBA', (CWq, CHq), (0, 0, 0, 0)); halo.paste(HALO, mask=a.filter(ImageFilter.MaxFilter(odd(9 * q))).filter(ImageFilter.GaussianBlur(1.6 * q)))
    sh = Image.new('RGBA', (CWq, CHq), (0, 0, 0, 0)); sh.paste((0, 0, 0, 60), mask=a.filter(ImageFilter.MaxFilter(odd(13 * q))).filter(ImageFilter.GaussianBlur(6 * q)))
    out = Image.alpha_composite(Image.alpha_composite(sh, halo), ink)
    if fo < 1: out.putalpha(out.getchannel('A').point(lambda v: int(v * max(fo, 0))))
    return out
def at(t, key=0):
    FILLS.clear(); DOTS.clear(); RF.clear(); WF.clear(); BLINK[0] = (t % 3.1) < 0.13
    cur = [(a, b, w, fn) for a, b, w, fn in SCENES if a <= t < b]
    if not cur: return None, None
    a, b, w, fn = cur[0]; r = fn(t)
    nm = fn.__name__                                            # corner switches, each on a camera cut (clean frame in brackets)
    if nm == 's_lift' and t < 25.04: w = 'TL'                    # [748] BR is on the backbender's face before it
    elif nm == 's_lift' and t < 27.0: w = 'BRX'                  # [807] lower left of BR: the label clears the lying student's hip
    elif nm == 's_lift' and t >= 30.0: w = 'TR'                  # [897] BR is on the dropback's shins and the teacher's hand
    if nm == 's_days' and t >= 10.0: w = 'BLH'                   # [298] TL is on the inverted practitioner's legs and head; BL on the teacher's crown: higher, on the red mat
    if nm == 's_breath' and t < 22.0: w = 'BR'                   # [656] TL is on the standing woman's chest and chin
    L, T = r[0], r[1]; G = r[2] if len(r) > 2 else []
    lead = cl((t - a) / 0.35)
    if lead < 1:
        L = reveal(L, lead); G = reveal(G, lead)
        if lead < 0.9: FILLS.clear(); DOTS.clear(); RF.clear(); WF.clear(); T = []; G = []
    return draw(L, T, G, cl((b - t) / 0.15), key), POS[w]
if __name__ == '__main__':
    if '--sheet' in sys.argv:
        j = sys.argv.index('--sheet'); ts = [float(x) for x in sys.argv[j + 1].split(',')]; out = sys.argv[j + 2]
        cw, ch = int(CW * Q), int(CH * Q); S = Image.new('RGB', (cw * len(ts), ch), (150, 160, 170))
        for i, t in enumerate(ts):
            im, _ = at(t, int(t * 12))
            if im: S.paste(im, (i * cw, 0), im)
            ImageDraw.Draw(S).text((i * cw + 6, 6), str(t), fill=(200, 0, 0))
        S.save(out); sys.exit()
    od = B + os.environ.get('FIGOUT', 'out/figs').rstrip('/') + '/'; os.makedirs(od, exist_ok=True)
    rg = os.environ.get('FIGRANGE')            # 't0,t1' in English seconds: redraw only these frames, keep the rest of index.json
    t0, t1 = (float(x) for x in rg.split(',')) if rg else (-1, 1e9)
    idx = {int(k): v for k, v in json.load(open(od + 'index.json')).items()} if rg and os.path.exists(od + 'index.json') else {}
    for k in range(926):
        if not (t0 <= k / FPS < t1): continue
        idx.pop(k, None); fn = f'k{k:04d}.png'
        if os.path.exists(od + fn) and rg: os.remove(od + fn)
        im, p = at(k / FPS, k // 2)
        if im is None: continue
        im.save(od + fn); idx[k] = [fn, p[0], p[1]]
    json.dump({k: idx[k] for k in sorted(idx)}, open(od + 'index.json', 'w')); print('fig frames', len(idx))
