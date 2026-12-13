"""Stick figures for the Body Ready reel: chibi figures (big head, short limbs, 2 hair strands), black ink, white halo, soft shadow,
pen draw-on, poses that move. Canvas 1080x1000 overlaid at (0, CY): the top band (local y 0-290) is the car ceiling above his head,
the side columns (x < 320, x > 760, local y 300-950) are free beside his head. Scenes are set in WAV seconds and mapped to the reel
with work/tl.json; hidden while a full-screen cutaway is up (work/pieces.json).
Usage: figs.py out.mov [--range i0 i1] | figs.py sheet.jpg --frames w1,w2,... (WAV seconds, no hiding)"""
import math, json, os, sys, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chibi import *
from PIL import Image, ImageDraw, ImageFilter, ImageFont
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
W, H, CY, FPS, LW = 1080, 1000, 110, 24, 11
INK = (24, 22, 26, 255); HALO = (255, 255, 255, 235); GOLD = (214, 163, 92, 255); RED = (126, 38, 46, 255)
_F = {}
ZH = '--zh' in sys.argv; ZHL = json.load(open(B + 'work/zh.json'))['labels'] if ZH else {}   # Chinese labels (work/zh.json)
def cjk(s): return any('\u3000' <= ch <= '\u9fff' or '\uff00' <= ch <= '\uffef' for ch in s)
def font(sz, zh=False):
    if (sz, zh) not in _F:
        if zh: f = ImageFont.truetype(B + 'fonts/noto-sans-sc-900.ttf', sz)
        else: f = ImageFont.truetype(B + 'fonts/Montserrat.ttf', sz); f.set_variation_by_axes([800])
        _F[(sz, zh)] = f
    return _F[(sz, zh)]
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
def arrow(x0, y0, x1, y1, hd=18):
    g = math.atan2(y1 - y0, x1 - x0)
    return [[(x0, y0), (x1, y1)], [(x1 - hd * math.cos(g - 0.5), y1 - hd * math.sin(g - 0.5)), (x1, y1), (x1 - hd * math.cos(g + 0.5), y1 - hd * math.sin(g + 0.5))]]
def check(x, y, s=1.0): return [[(x - 30 * s, y), (x - 8 * s, y + 24 * s), (x + 38 * s, y - 30 * s)]]
def heart(x, y, s=1.0):
    return [[(x + 16 * s * math.sin(a) ** 3, y - s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in [i / 30 * 2 * math.pi for i in range(31)]]]
def bubble(x, y, r=34): return [circ(x, y, r), circ(x - r * 0.9, y + r * 1.25, 7), circ(x - r * 1.35, y + r * 1.75, 4)]
TF = 225                                   # top band floor (local y)
# ---- poses ----
TREE = dict(hip=(0, -30), neck=(0, -57), el=(-10, -66), hl=(-2, -80), er=(10, -66), hr=(2, -80), kl=(-2, -15), fl=(-3, 0), kr=(14, -24), fr=(2, -26))
LEAN = dict(hip=(-14, -16), neck=(16, -24), hc=(40, -30), el=(14, -11), hl=(18, 0), er=(15, -11), hr=(20, 0), kl=(-28, -8), fl=(-42, 0), kr=(-28, -8), fr=(-42, 0))
BEND = dict(hip=(0, -30), neck=(18, -42), el=(28, -36), hl=(34, -30), er=(26, -34), hr=(30, -26), kl=(-2, -15), fl=(-3, 0), kr=(3, -15), fr=(4, 0))
WAR = dict(hip=(0, -26), neck=(0, -54), el=(-18, -48), hl=(-34, -48), er=(18, -48), hr=(34, -48), kl=(-16, -16), fl=(-26, 0), kr=(14, -14), fr=(26, 0))
SC = 2.15
SCENES = []
DROP = {'s_stamina', 's_years', 's_worry', 's_range', 's_weight'}   # those lines are full-screen class footage (or only a short face flash)
def scene(a, b):
    def d(fn): SCENES.append((a, b, fn)); return fn
    return d
# ---------- scenes (t = WAV seconds, local = t - a) ----------
@scene(4.40, 7.55)        # teach asana / teach how you use your body: the figure moves its arms and legs, motion marks
def s_use(t):
    a = 4.40; k = t - a; L = []; T = []
    P = loopmix([STAND, ARMS_UP, WAR, STAND], k, 0.55) if k > 1.0 else STAND
    L += fig(P, 540, TF, SC * pop(t, a), 'smile')
    if k > 1.0:
        L += reveal(arrow(430, 120, 470, 80), cl((k - 1.0) / 0.3)) + reveal(arrow(650, 120, 610, 80), cl((k - 1.0) / 0.3))
        L += reveal(arrow(470, 250, 500, 220), cl((k - 1.3) / 0.3)) + reveal(arrow(610, 250, 580, 220), cl((k - 1.3) / 0.3))
    return L, T
@scene(8.80, 11.10)       # people see yoga in different ways: three figures, three thoughts
def s_see(t):
    a = 8.80; L = []; T = []
    for i, (x, sym, t0) in enumerate(((250, '?', 9.5), (540, '!', 9.9), (830, '♥', 10.3))):
        L += fig(STAND if i != 1 else ARMS_UP, x, TF, SC * 0.9 * pop(t, a + i * 0.15), 'smile')
        if t >= t0:
            bx = x + 95; L += reveal(bubble(bx, 70), cl((t - t0) / 0.25))
            if sym == '♥': L += heart(bx, 66, 1.15)
            else: T.append((sym, bx, 72, 44))
    return L, T
@scene(11.20, 16.45)      # the Ashtanga method is a tool: a big wrench
def s_tool(t):
    a = 11.20; k = t - a; L = []; T = []
    ph = 0.5 + 0.5 * math.sin(k * 5)
    P = dict(STAND, er=(16, -44), hr=(26, -56 + 6 * ph))
    L += fig(P, 470, TF, SC * pop(t, a), 'smile')
    hx, hy = 470 + 26 * SC, TF + (-56 + 6 * ph) * SC
    wr = [[(hx - 10, hy + 40), (hx + 70, hy - 70)], circ(hx + 82, hy - 86, 24, 40, 330)]
    L += reveal(wr, cl((t - 13.40) / 0.35))
    if t >= 13.40: T.append(('TOOL', 760, 120, 60))
    return L, T
@scene(17.40, 24.10)      # led classes test the stamina, vinyasa non-stop: running figure, drops, stopwatch
def s_stamina(t):
    a = 17.40; k = t - a; L = []; T = []
    L += fig(loopmix([RUN_A, RUN_B], k, 0.22), 450, TF, SC * pop(t, a), 'strain')
    o = (k * 2) % 1
    L += [circ(560, 60 + o * 50, 5, n=8), circ(585, 40 + o * 40, 4, n=8)]
    L += [circ(760, 140, 52), [(760, 140), (760 + 40 * math.cos(k * 6 - 1.57), 140 + 40 * math.sin(k * 6 - 1.57))], [(748, 80), (772, 80)], [(760, 80), (760, 88)]]
    if t >= 22.40: T.append(('NON-STOP', 760, 245, 50))
    return L, T
@scene(23.95, 28.45)      # the rest of the week, I guide how they use the body: a teacher's hand on a student in a lean
def s_guide(t):
    a = 23.95; k = t - a; L = []; T = []
    L += fig(LEAN, 600, TF, SC * pop(t, a), 'calm_r')
    TP = dict(STAND, el=(16, -44), hl=(30, -40), er=(14, -42), hr=(26, -36))
    L += fig(TP, 380, TF, SC * pop(t, a + 0.2), 'smile_r')
    if k > 0.6: L += reveal(arrow(600 - 20 * SC, TF - 40 * SC + 6 * math.sin(k * 4), 600 - 6 * SC, TF - 22 * SC), cl((k - 0.6) / 0.3))
    return L, T
PARTS = [('ARMS', 32.80), ('CORE', 33.42), ('LEGS', 33.88), ('HIPS', 34.44), ('HEAD', 36.00)]
@scene(32.40, 36.75)      # the arms, the core, the legs, the hips, where the head goes: one big figure, each part lights up
def s_parts(t):
    a = 32.40; L = []; T = []; G = []
    s = 2.05; x0, f0 = 930, 500          # top-right column beside his head (x 780-1080), label above it
    P = WAR
    L += fig(P, x0, f0, s * pop(t, a, 0.45), 'smile')
    TT = lambda p: (x0 + p[0] * s, f0 + p[1] * s)
    hp, nk = P['hip'], P['neck']; sh = (hp[0] + (nk[0] - hp[0]) * 0.85, hp[1] + (nk[1] - hp[1]) * 0.85)
    hc, _ = headc(P)
    cur = None
    for name, t0 in PARTS:
        if t >= t0: cur = name
    if cur:
        if cur == 'ARMS': G += [[TT(sh), TT(P['el']), TT(P['hl'])], [TT(sh), TT(P['er']), TT(P['hr'])]]
        if cur == 'CORE': G += [[TT(hp), TT(sh)]]
        if cur == 'LEGS': G += [[TT(hp), TT(P['kl']), TT(P['fl'])], [TT(hp), TT(P['kr']), TT(P['fr'])]]
        if cur == 'HIPS': c = TT(hp); G += [circ(c[0], c[1], 34)]
        if cur == 'HEAD': c = TT(hc); G += [circ(c[0], c[1], RH * s + 14)]
        t0 = dict(PARTS)[cur]; T.append((cur, 930, 120, int(84 * pop(t, t0, 0.3))))
    return L, T, G
@scene(40.00, 42.75)      # 14 years: calendar pages flip to 14
def s_years(t):
    a = 40.00; k = t - a; L = []; T = []
    x, y, w, h = 470, 40, 170, 190
    L += [[(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], [(x, y + 45), (x + w, y + 45)], [(x + 40, y - 14), (x + 40, y + 12)], [(x + w - 40, y - 14), (x + w - 40, y + 12)]]
    n = min(14, int(cl((t - a) / max(0.01, 41.9 - a)) * 14) + 1)
    T.append((str(n), x + w / 2, y + 125, 84))
    if t >= 41.9: T.append(('YEARS', x + w + 140, y + 120, 54))
    L += fig(STAND, 330, TF, SC * pop(t, a), 'smile_r')
    return L, T
@scene(50.45, 57.55)      # can or can't do the asana: a wobbly handstand, then a shrug
def s_worry(t):
    a = 50.45; k = t - a; L = []; T = []
    wob = 6 * math.sin(k * 3.2)
    if t < 55.4: L += fig(mix(STAND, BEND, 0.5 + 0.5 * math.sin(k * 2.6)), 480 + wob, TF, SC * pop(t, a), 'strain_r')
    else:
        SHRUG = dict(STAND, el=(-16, -46), hl=(-24, -54), er=(16, -46), hr=(24, -54))
        L += fig(SHRUG, 480, TF, SC * pop(t, 55.4), 'smile')
    if t >= 55.45: T.append(('CAN?', 720, 110, 52))
    if t >= 56.10: T.append(("CAN'T?", 720, 190, 52))
    return L, T
@scene(59.60, 62.75)      # range of motion: one arm sweeps a dotted arc
def s_range(t):
    a = 59.60; k = t - a; L = []; T = []
    u = 0.5 - 0.5 * math.cos(k * 2.4)
    ang = -150 + 150 * u
    hx, hy = 30 * math.cos(math.radians(ang)) + 11, -44 + 30 * math.sin(math.radians(ang))
    P = dict(STAND, er=(11 + 14 * math.cos(math.radians(ang)), -44 + 14 * math.sin(math.radians(ang))), hr=(hx, hy))
    x0 = 470
    L += fig(P, x0, TF, SC * pop(t, a), 'calm')
    cx, cy = x0 + 11 * SC, TF - 44 * SC
    for i in range(0, 150, 12):
        L.append(circ(cx + 34 * SC * math.cos(math.radians(-150 + i)), cy + 34 * SC * math.sin(math.radians(-150 + i)), 3, n=6))
    if t >= 61.70: T.append(('RANGE', 800, 150, 58))
    return L, T
@scene(63.00, 67.25)      # build strength with more body weight in that range: a lean forward, weight arrows
def s_weight(t):
    a = 63.00; k = t - a; L = []; T = []
    u = 0.5 - 0.5 * math.cos(k * 2.2)
    P = mix(PLANK, LEAN, u)
    L += fig(P, 470, TF, SC * pop(t, a), 'strain_r' if u > 0.5 else 'calm_r')
    if t >= 65.30:
        for dx in (-22, 22):
            L += reveal(arrow(560 + dx, 20, 560 + dx, 95), cl((t - 65.3) / 0.3))
        T.append(('BODY WEIGHT', 860, 150, 46))
    return L, T
@scene(68.45, 71.20)      # the body is ready: a little jump and a big check
def s_ready(t):
    a = 68.45; k = t - a; L = []; T = []
    j = max(0, math.sin(cl((t - 70.6) / 0.5) * math.pi)) * 12
    L += fig(ARMS_UP if t > 70.6 else STAND, 450, TF - j, SC * pop(t, a), 'smile')
    if t >= 70.75: L += reveal(check(700, 130, 2.6), cl((t - 70.75) / 0.25)); T.append(('READY', 870, 215, 56))
    return L, T
HEAD_ST = dict(hip=(0, -52), neck=(0, -26), hc=(0, -14), el=(-14, -10), hl=(-6, 0), er=(14, -10), hr=(6, 0), kl=(-3, -70), fl=(-4, -88), kr=(3, -70), fr=(4, -88))
FORE = dict(hip=(0, -56), neck=(0, -32), hc=(4, -20), el=(-12, -6), hl=(4, 0), er=(12, -6), hr=(16, 0), kl=(-4, -74), fl=(-6, -92), kr=(4, -74), fr=(6, -92))
@scene(79.80, 84.35)      # over time, many similar asanas without starting over: three inversions on rising steps, an arrow forward
def s_similar(t):
    a = 79.80; L = []; T = []
    L += reveal([[(150, TF), (800, TF)]], (t - a) / 0.5)
    for x, P, t0 in zip((250, 475, 700), (WAR, STAR, ARMS_UP), (80.94, 81.26, 81.88)):
        if t >= t0: L += fig(P, x, TF, SC * 0.85 * pop(t, t0), "smile")
    if t >= 82.4: L += reveal(arrow(830, 150, 1010, 150, 28), cl((t - 82.4) / 0.35))
    return L, T
def s_come(t, a):         # come practice with us at AYBKK (t = seconds into the come segment)
    L = []; T = []
    L += fig(loopmix([WAVE_A, WAVE_B], t, 0.28), 230, TF + 120, SC * 1.15 * pop(t, 0), 'smile')
    L += fig(loopmix([ARMS_UP, STAND], t + 0.3, 0.6), 850, TF + 120, SC * 1.15 * pop(t, 0.15), 'smile')
    if t >= 0.9: T.append(('AYBKK', 540, 190, int(96 * pop(t, 0.9, 0.3))))
    return L, T
WAVE_A = dict(STAND, er=(14, -58), hr=(24, -70)); WAVE_B = dict(STAND, er=(16, -56), hr=(30, -62))
# ---------- render ----------
def boil(lines, key):
    rnd = random.Random(key); return [[(x + rnd.uniform(-1.0, 1.0), y + rnd.uniform(-1.0, 1.0)) for x, y in pl] for pl in lines]
def draw(L, T, G, fo=1.0, key=0):
    FX = list(FILLS); DX = list(DOTS)
    ink = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ink)
    for x, y, r in FX: d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
    for pl in boil(L, key):
        if len(pl) > 1: d.line(pl, fill=INK, width=LW, joint='curve')
        for p in (pl[0], pl[-1]): d.ellipse((p[0] - LW / 2 + .5, p[1] - LW / 2 + .5, p[0] + LW / 2 - .5, p[1] + LW / 2 - .5), fill=INK)
    for x, y, r in DX: d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    for pl in G:
        if len(pl) > 1: d.line(pl, fill=GOLD, width=LW + 7, joint='curve')
        for p in (pl[0], pl[-1]): d.ellipse((p[0] - (LW + 7) / 2, p[1] - (LW + 7) / 2, p[0] + (LW + 7) / 2, p[1] + (LW + 7) / 2), fill=GOLD)
    for txt, x, y, sz in T:
        txt = ZHL.get(txt, txt); z = cjk(txt); sz = int(sz * 1.13) if z else sz
        f = font(max(10, sz), z); w = f.getlength(txt); x = min(max(x, w / 2 + 16), W - w / 2 - 16)
        d.text((x - w / 2, y - sz * 0.62), txt, font=f, fill=INK)
    bb = ink.getbbox()
    if not bb: return ink
    a = ink.getchannel('A')
    halo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); halo.paste(HALO, mask=a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.6)))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 60), mask=a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(6)))
    out = Image.alpha_composite(Image.alpha_composite(sh, halo), ink)
    if fo < 1: out.putalpha(out.getchannel('A').point(lambda v: int(v * max(fo, 0))))
    return out
def at_wav(w, key=0):
    FILLS.clear(); DOTS.clear(); BLINK[0] = (w % 3.1) < 0.13
    cur = [(a, b, fn) for a, b, fn in SCENES if a <= w < b and fn.__name__ not in DROP]
    if not cur: return Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a, b, fn = cur[0]; r = fn(w)
    L, T = r[0], r[1]; G = r[2] if len(r) > 2 else []
    lead = cl((w - a) / 0.35)
    if lead < 1: L = reveal(L, lead)
    return draw(L, T, G, cl((b - w) / 0.12), key)
def at_come(t, key=0):
    FILLS.clear(); DOTS.clear(); BLINK[0] = (t % 3.1) < 0.13
    L, T = s_come(t, 0); return draw(reveal(L, cl(t / 0.35)), T, [], 1.0, key)
if __name__ == '__main__':
    out = sys.argv[1]
    if '--frames' in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        cols = 4; rows = (len(ts) + cols - 1) // cols; sw, sh = W // 3, H // 3
        S = Image.new('RGB', (sw * cols, sh * rows), (190, 180, 170))
        for i, t in enumerate(ts):
            bg = Image.new('RGBA', (W, H), (190, 180, 170, 255)); bg.alpha_composite(at_come(t - 100) if t >= 100 else at_wav(t))
            ImageDraw.Draw(bg).text((8, 8), '%.2f' % t, fill=(200, 0, 0, 255)); S.paste(bg.convert('RGB').resize((sw, sh)), ((i % cols) * sw, (i // cols) * sh))
        S.save(out, quality=88); sys.exit()
    TL = json.load(open(B + 'work/tl.json')); PC = json.load(open(B + 'work/pieces.json'))
    hide = [(p['f0'], p['f0'] + p['n']) for p in PC if p['kind'].startswith('full') or p['kind'] == 'hook']
    NF = TL['nf']; i0, i1 = 0, NF
    if '--range' in sys.argv: j = sys.argv.index('--range'); i0, i1 = int(sys.argv[j + 1]), int(sys.argv[j + 2])
    def f2w(f):
        for s in TL['segs']:
            if s['f0'] <= f < s['f0'] + s['n']: return s['wa'] + (f - s['f0']) / FPS
        return None
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    blank = Image.new('RGBA', (W, H), (0, 0, 0, 0)).tobytes()
    for f in range(i0, i1):
        if any(a <= f < b for a, b in hide): p.stdin.write(blank); continue
        if f >= TL['come']['f0']: im = at_come((f - TL['come']['f0']) / FPS, f // 2)
        else:
            w = f2w(f); im = at_wav(w, f // 2) if w is not None else None
        p.stdin.write(im.tobytes() if im is not None else blank)
    p.stdin.close(); p.wait(); print('frames', i1 - i0)
