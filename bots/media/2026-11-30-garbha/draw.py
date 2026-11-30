"""Hand-drawn stick-figure animation for the Garbha reel. Canvas 1080x260 RGBA, placed above his head (y CANVY).
Lines draw on like a pen, figures move between key poses, everything updates on twos (12 drawings a second) with a
small line boil, like drawn animation. INK=black (white halo) or white (dark shadow).
Usage: python3 -I draw.py out.mov [--ink black|white] [--frames a,b,c --png prefix]"""
import math, subprocess, sys, random, os, imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2o
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FF = imageio_ffmpeg.get_ffmpeg_exe()
G = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/garbha/'
W, H, FL = 1080, 300, 232
SCL, FLN = 0.85, 275
FPS = 24000 / 1001
INK = sys.argv[sys.argv.index('--ink') + 1] if '--ink' in sys.argv else 'black'
LW = 7
FONT = ImageFont.truetype(G + 'fonts/Montserrat.ttf', 40); FONT.set_variation_by_axes([800])

# ---------- geometry helpers ----------
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def lerp(a, b, k): return a + (b - a) * k
def lp(p, q, k): return (lerp(p[0], q[0], k), lerp(p[1], q[1], k))
def circ(cx, cy, r, a0=0, a1=360, n=None):
    n = n or max(8, int(abs(a1 - a0) / 12))
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def ell(cx, cy, rx, ry, a0=0, a1=360, n=40):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def rot(lines, cx, cy, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return [[(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pl] for pl in lines]
def mv(lines, dx, dy): return [[(x + dx, y + dy) for x, y in pl] for pl in lines]
def sc(lines, cx, cy, k): return [[(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pl] for pl in lines]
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
                r = (budget - acc) / d if d else 0; pts.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)); acc = budget; break
        budget -= L
        if len(pts) > 1: out.append(pts)
    return out
def curve(pts, n=12):
    """Catmull-Rom through pts."""
    if len(pts) < 3: return list(pts)
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            t = j / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(pts[-1]); return out

# ---------- marks ----------
def qmark(cx, cy, s=1.0): return [circ(cx, cy - 20 * s, 15 * s, 200, 400, 14) + [(cx, cy + 4 * s)], circ(cx, cy + 22 * s, 2.5 * s, n=8)]
def bang(cx, cy, s=1.0): return [[(cx, cy - 34 * s), (cx, cy + 8 * s)], circ(cx, cy + 22 * s, 2.5 * s, n=8)]
def star(cx, cy, r):
    pts = []
    for i in range(11):
        a = math.radians(-90 + 36 * i); rr = r if i % 2 == 0 else r * 0.45; pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return [pts]
def burst(cx, cy, r0, r1, n=8, a0=0):
    return [[(cx + r0 * math.cos(math.radians(a0 + 360 * i / n)), cy + r0 * math.sin(math.radians(a0 + 360 * i / n))),
             (cx + r1 * math.cos(math.radians(a0 + 360 * i / n)), cy + r1 * math.sin(math.radians(a0 + 360 * i / n)))] for i in range(n)]
def heart(cx, cy, s=1.0, broken=0.0):
    pts = [(cx + s * 16 * math.sin(t) ** 3 * 2.1, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 2.1)
           for t in [2 * math.pi * i / 60 for i in range(61)]]
    out = [pts]
    if broken > 0: out += reveal([[(cx + 2 * s, cy - 22 * s), (cx - 8 * s, cy - 6 * s), (cx + 6 * s, cy + 6 * s), (cx - 4 * s, cy + 20 * s), (cx + 2 * s, cy + 30 * s)]], broken)
    return out
def mat(x0, x1, y=FL, h=8): return [[(x0, y), (x1, y)], [(x0 + 4, y - h), (x1 - 4, y - h)]]
def floor(x0, x1, y=FL): return [[(x0, y), (x1, y)]]
def bubble(cx, cy, w, h, tail=(-1, 1)):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2; r = min(16, h / 2)
    p = circ(x0 + r, y0 + r, r, 180, 270, 6) + circ(x1 - r, y0 + r, r, 270, 360, 6) + circ(x1 - r, y1 - r, r, 0, 90, 6)
    tx = cx + tail[0] * w * 0.18
    p += [(tx + 14, y1), (tx + tail[0] * 6, y1 + 22 * tail[1]), (tx - 4, y1)] + circ(x0 + r, y1 - r, r, 90, 180, 6) + [(x0, y0 + r)]
    return [p]
def squiggle(cx, cy, r, turns=3, seed=1):
    rnd = random.Random(seed); pts = []
    for i in range(turns * 24 + 1):
        a = 2 * math.pi * i / 24; rr = r * (0.6 + 0.4 * rnd.random()); pts.append((cx + rr * math.cos(a) + rnd.uniform(-6, 6), cy + 0.7 * rr * math.sin(a)))
    return [curve(pts[::2], 6)]
def wave(x0, y, x1, amp=6, n=2): k = 30; return [[(x0 + (x1 - x0) * i / k, y + amp * math.sin(i / k * n * 2 * math.pi)) for i in range(k + 1)]]

# ---------- figures ----------
def stand(x, f=FL, s=1.0, arms='down', eyes=None, lean=0.0, wave_t=0.0):
    hip = (x + lean * 8 * s, f - 58 * s); neck = (x + lean * 24 * s, f - 104 * s); hd = (neck[0] + lean * 6 * s, neck[1] - 18 * s)
    out = [circ(hd[0], hd[1], 16 * s), [neck, hip], [(x - 18 * s, f), hip, (x + 18 * s, f)]]
    sh = (neck[0], neck[1] + 10 * s)
    A = {'down': [(-20, 44), (20, 44)], 'up': [(-30, -42), (30, -42)], 'hips': [(-26, 22), (26, 22)],
         'present': [(-22, 44), (44, -6)], 'cross': None, 'thumb': [(-20, 44), (34, -10)]}
    if arms == 'cross':
        out += [[(sh[0] - 24 * s, sh[1] + 18 * s), (sh[0] + 22 * s, sh[1] + 24 * s)], [(sh[0] + 24 * s, sh[1] + 16 * s), (sh[0] - 22 * s, sh[1] + 26 * s)],
                [sh, (sh[0] - 24 * s, sh[1] + 18 * s)], [sh, (sh[0] + 24 * s, sh[1] + 16 * s)]]
    elif arms == 'wave':
        w = math.sin(wave_t * 9) * 14
        out += [[(sh[0] - 30 * s - w * s, sh[1] - 42 * s), sh, (sh[0] + 30 * s + w * s, sh[1] - 42 * s)]]
    else:
        (lx, ly), (rx, ry) = A[arms]; out += [[(sh[0] + lx * s, sh[1] + ly * s), sh, (sh[0] + rx * s, sh[1] + ry * s)]]
        if arms == 'thumb': out += [[(sh[0] + 34 * s, sh[1] - 10 * s), (sh[0] + 34 * s, sh[1] - 24 * s)]]
    if eyes == 'x':
        for ex in (-6, 6):
            out += [[(hd[0] + (ex - 3) * s, hd[1] - 5 * s), (hd[0] + (ex + 3) * s, hd[1] + 1 * s)], [(hd[0] + (ex + 3) * s, hd[1] - 5 * s), (hd[0] + (ex - 3) * s, hd[1] + 1 * s)]]
    elif eyes == 'dot':
        out += [circ(hd[0] - 6 * s, hd[1] - 2 * s, 1.5 * s, n=6), circ(hd[0] + 6 * s, hd[1] - 2 * s, 1.5 * s, n=6)]
    elif eyes == 'brow':
        out += [[(hd[0] - 10 * s, hd[1] - 9 * s), (hd[0] - 2 * s, hd[1] - 6 * s)], [(hd[0] + 2 * s, hd[1] - 9 * s), (hd[0] + 10 * s, hd[1] - 12 * s)],
                circ(hd[0] - 6 * s, hd[1] - 1 * s, 1.5 * s, n=6), circ(hd[0] + 6 * s, hd[1] - 1 * s, 1.5 * s, n=6), [(hd[0] - 5 * s, hd[1] + 8 * s), (hd[0] + 5 * s, hd[1] + 8 * s)]]
    return out

def seated_front(x, f=FL, s=1.0, fold=0.0, thread=0.0, lift=0.0):
    """Front view. fold 0 = legs wide on the floor, 1 = lotus. thread 0 = hands on knees, 1 = arms through legs, hands at ears.
    lift > 0 raises the body over the hands (kukkutasana), < 0 not used."""
    y = f - lift * s
    hip = (x, y - 14 * s); kneeY = y - lerp(8, 10, fold) * s - thread * 34 * s
    kL = (x - lerp(62, 44, fold) * s, kneeY); kR = (x + lerp(62, 44, fold) * s, kneeY)
    fL = lp((x - 98 * s, y - 2 * s), (x + 22 * s, kneeY - 6 * s), fold); fR = lp((x + 98 * s, y - 2 * s), (x - 22 * s, kneeY - 6 * s), fold)
    neck = (x, y - 70 * s - thread * 6 * s); hd = (x, neck[1] - 18 * s)
    out = [circ(hd[0], hd[1], 16 * s), [neck, hip], [kL, hip, kR], [kL, fL], [kR, fR]]
    shL, shR = (x - 6 * s, neck[1] + 10 * s), (x + 6 * s, neck[1] + 10 * s)
    if lift > 0.5:
        hL, hR = (x - 26 * s, f), (x + 26 * s, f)
        eL, eR = lp(shL, hL, 0.5), lp(shR, hR, 0.5); eL = (eL[0] - 6 * s, eL[1]); eR = (eR[0] + 6 * s, eR[1])
    else:
        hL = lp((kL[0] + 6 * s, kL[1] - 4 * s), (x - 14 * s, hd[1] + 2 * s), thread); hR = lp((kR[0] - 6 * s, kR[1] - 4 * s), (x + 14 * s, hd[1] + 2 * s), thread)
        eL = lp((x - 30 * s, y - 40 * s), (x - 30 * s, kneeY + 18 * s), thread); eR = lp((x + 30 * s, y - 40 * s), (x + 30 * s, kneeY + 18 * s), thread)
    out += [[shL, eL, hL], [shR, eR, hR]]
    return out

def kukku(x, f=FL, s=1.0, lift=0.0):
    """Front view kukkutasana. lift 0 = sitting on the floor, 1 = up on the hands."""
    up = lift * 34 * s; y = f - up
    hip = (x, y - 16 * s); kL, kR = (x - 44 * s, y - 30 * s), (x + 44 * s, y - 30 * s)
    fL, fR = (x + 18 * s, y - 36 * s), (x - 18 * s, y - 36 * s)
    neck = (x, y - 78 * s); hd = (x, neck[1] - 18 * s)
    hL, hR = (x - 26 * s, f), (x + 26 * s, f)
    eL = (x - 34 * s, lerp(f - 26 * s, (neck[1] + f) / 2 + 8 * s, lift)); eR = (x + 34 * s, eL[1])
    return [circ(hd[0], hd[1], 16 * s), [neck, hip], [kL, hip, kR], [kL, fL], [kR, fR],
            [(x - 6 * s, neck[1] + 10 * s), eL, hL], [(x + 6 * s, neck[1] + 10 * s), eR, hR]]

def gball(cx, cy, s=1.0, ang=0.0, shell=0.0, eye=False):
    """Side view Garbha ball facing right, centre (cx, cy), radius about 38*s. ang rotates it (negative = rolls back)."""
    P = lambda x, y: (cx + x * s, cy + y * s)
    out = [circ(cx + 16 * s, cy - 36 * s, 14 * s),
           curve([P(4, -22), P(-14, -16), P(-26, 0), P(-24, 18), P(-10, 30)], 6),
           [P(-10, 30), P(26, -4), P(2, 18)],
           [P(6, -16), P(18, 10), P(25, -28)]]
    if eye: out += [circ(cx + 21 * s, cy - 39 * s, 1.6 * s, n=6)]
    if shell > 0:
        dome = curve([P(6, -34), P(-18, -30), P(-38, -10), P(-40, 14), P(-30, 34), P(-14, 40)], 6)
        cells = [[P(-14, -22), P(-26, -6), P(-18, 10), P(-4, 4)], [P(-26, -6), P(-36, 10)], [P(-18, 10), P(-24, 28), P(-12, 36)], [P(-24, 28), P(-34, 26)]]
        out += reveal([dome] + cells, shell)
    return rot(out, cx, cy, ang)

def gfront(x, f=FL, s=1.0):
    """Front view Garbha ball sitting on the floor at x: knees wide by the face, hands at the ears, feet crossed."""
    P = lambda a, b: (x + a * s, f + b * s)
    return [circ(x, f - 60 * s, 13 * s),
            curve([P(-12, -2), P(-30, -24), P(-34, -50)], 5), curve([P(12, -2), P(30, -24), P(34, -50)], 5),
            [P(-34, -50), P(10, -28)], [P(34, -50), P(-10, -28)],
            [P(-8, -8), P(-12, -60)], [P(8, -8), P(12, -60)], circ(x, f - 6 * s, 12 * s, 20, 160, 8)]

def wheel(x, f=FL, k=0.0, s=1.0):
    lyi = {'hd': (-62, -12), 'nk': (-44, -8), 'md': (-14, -8), 'hp': (14, -7), 'kn': (44, -7), 'ft': (74, -4), 'el': (-28, -5), 'hn': (-10, -4)}
    arc = {'hd': (-42, -40), 'nk': (-28, -58), 'md': (-6, -76), 'hp': (18, -70), 'kn': (42, -40), 'ft': (48, 0), 'el': (-40, -30), 'hn': (-50, 0)}
    J = {n: (x + lerp(lyi[n][0], arc[n][0], k) * s, f + lerp(lyi[n][1], arc[n][1], k) * s) for n in lyi}
    return [circ(J['hd'][0], J['hd'][1], 14 * s), curve([J['nk'], J['md'], J['hp']], 8), [J['hp'], J['kn'], J['ft']], [J['nk'], J['el'], J['hn']]]

def legbehind(x, f=FL, k=0.0, s=1.0):
    hip = (x, f - 6 * s); neck = (x + 4 * s, f - 68 * s); hd = (x + 8 * s, f - 86 * s)
    a = math.radians(lerp(0, 205, k)); kn = (hip[0] + 42 * s * math.cos(-a * 0.62), hip[1] + 42 * s * math.sin(-a * 0.62))
    ft = (x + lerp(80, -26, k) * s, f + lerp(-6, -100, k) * s)
    if k > 0: kn = lp((x + 40 * s, f - 6 * s), (x + 30 * s, f - 74 * s), k)
    return [circ(hd[0], hd[1], 14 * s), [neck, hip], [hip, (x + 40 * s, f - 6 * s), (x + 80 * s, f - 6 * s)], [hip, kn, ft],
            [(neck[0], neck[1] + 10 * s), (x + 30 * s, f - 30 * s), (x + 52 * s, f - 10 * s)]]

def tumbler(cx, f=FL, ang=0.0, s=1.0, crack=0.0, band=0.0):
    R = 38 * s; a = math.radians(ang); bx = cx - R * a; c = (bx, f - R)
    out = [circ(c[0], c[1], R, -50, 230), circ(c[0], c[1] - R - 12 * s, 20 * s, 0, 360),
           circ(c[0] - 7 * s, c[1] - R - 15 * s, 1.8 * s, n=6), circ(c[0] + 7 * s, c[1] - R - 15 * s, 1.8 * s, n=6),
           circ(c[0], c[1] - R - 9 * s, 7 * s, 30, 150, 8)]
    if crack > 0: out += reveal([[(c[0] - 26 * s, c[1] - 18 * s), (c[0] - 12 * s, c[1] - 4 * s), (c[0] - 18 * s, c[1] + 8 * s), (c[0] - 2 * s, c[1] + 18 * s), (c[0] + 4 * s, c[1] + 34 * s)]], crack)
    if band > 0:
        bxx, byy = c[0] + 10 * s, c[1] - R - 22 * s
        out += reveal([[(bxx - 12 * s, byy - 4 * s), (bxx + 10 * s, byy - 10 * s), (bxx + 13 * s, byy - 2 * s), (bxx - 9 * s, byy + 4 * s), (bxx - 12 * s, byy - 4 * s)],
                       [(bxx - 6 * s, byy - 9 * s), (bxx + 6 * s, byy + 3 * s)], [(bxx + 6 * s, byy - 9 * s), (bxx - 6 * s, byy + 3 * s)]], band)
    return rot(out, bx, f, ang)

# ---------- scenes: (t0, t1, fn(t) -> (lines, texts)) ----------
SC = []
def scene(t0, t1):
    def deco(fn): SC.append((t0, t1, fn)); return fn
    return deco
X0 = 540

@scene(-9.0, -8.0)            # (teaser covers this line now)
def s_devastate(t):
    L = reveal(mat(420, 660), seg(t, 0.15, 0.45))
    fall = seg(t, 0.95, 1.35)
    fig = stand(560, eyes='x' if fall > 0.9 else 'dot', arms='down')
    fig = rot(fig, 560 - 18, FL - 8, -88 * fall) if fall > 0 else fig
    L += reveal(fig, seg(t, 0.2, 0.75))
    bolt = [[(610, 40), (578, 95), (602, 98), (562, 160), (586, 162), (548, 205)]]
    if 0.55 < t < 1.6: L += reveal(bolt, seg(t, 0.55, 0.8))
    if t > 1.0: L += burst(548, 205, 14, 30, 8) if t < 1.6 else []
    if t > 1.4:
        for i in range(3):
            a = (t * 220 + i * 120) % 360; L += star(470 + 40 * math.cos(math.radians(a)), FL - 40 + 10 * math.sin(math.radians(a)), 8)
    return L, []

@scene(3.30, 4.65)            # You think backbend?
def s_backbend(t):
    L = reveal(floor(380, 700), seg(t, 3.3, 3.45)) + reveal(wheel(540, k=0), seg(t, 3.3, 3.6)) if t < 3.6 else floor(380, 700) + wheel(540, k=seg(t, 3.55, 4.1))
    if t > 4.1: L += reveal(qmark(660, 120, 1.3), seg(t, 4.1, 4.3))
    return L, []

@scene(4.70, 7.05)            # Leg behind the head?  No.
def s_legbehind(t):
    L = reveal(floor(380, 700) + legbehind(500, k=0), seg(t, 4.7, 4.95)) if t < 4.95 else floor(380, 700) + legbehind(500, k=seg(t, 4.95, 5.6))
    if 5.65 < t < 6.4: L += reveal(qmark(660, 120, 1.3), seg(t, 5.65, 5.85))
    if t > 6.4: L += reveal([[(410, 70), (670, 230)], [(670, 70), (410, 230)]], seg(t, 6.42, 6.68))
    return L, []

@scene(7.05, 13.25)           # Garbha Pindasana, Lotus, Padmasana, arms through the legs like a pretzel
def s_lotus(t):
    fold = seg(t, 9.0, 9.9); thread = seg(t, 10.85, 11.9)
    L = reveal(mat(400, 680) + seated_front(540, s=1.05, fold=fold, thread=thread), seg(t, 7.05, 7.8))
    if t > 9.9 and t < 10.8: L += reveal([r for r in burst(540, FL - 30, 70, 82, 10, 9) if max(p[1] for p in r) < FL - 6], seg(t, 9.9, 10.1))
    if t > 12.3:
        pz = [circ(-20, -6, 22, 50, 340, 18), circ(20, -6, 22, 200, 490, 18), [(-6, 14), (16, 34)], [(6, 14), (-16, 34)]]
        pz = mv(sc(pz, 0, 0, 1.25), 760, 150)
        L += reveal(pz, seg(t, 12.3, 12.75))
    return L, []

@scene(13.30, 16.50)          # then roll in the circle like you have a turtle's back
def s_roll(t):
    k = (t - 13.4); ang = -62 * math.sin(max(0, k) * math.pi / 0.95) ** 2 if k > 0 else 0
    cx = 560 + ang * 0.5
    L = reveal(floor(360, 720), seg(t, 13.3, 13.5))
    L += reveal(gball(cx, FL - 40, 1.25, ang, shell=seg(t, 15.6, 16.15), eye=True), seg(t, 13.3, 13.65))
    if t > 14.3:
        a = circ(560, FL - 50, 92, 170, 370, 26); tip = a[-1]
        L += reveal([a, [tip, (tip[0] - 4, tip[1] - 20)], [tip, (tip[0] - 20, tip[1] + 2)]], seg(t, 14.3, 14.9))
    return L, []

@scene(20.80, 22.45)          # A real fan favorite.
def s_fans(t):
    L = []
    for i, x in enumerate((420, 540, 660)):
        L += reveal(stand(x, s=0.85, arms='wave', wave_t=t + i * 0.4, eyes='dot'), seg(t, 20.8 + 0.12 * i, 21.2 + 0.12 * i))
    for i, x in enumerate((470, 600, 720)):
        y = 120 - ((t - 21.2 - 0.25 * i) * 90) if t > 21.2 + 0.25 * i else None
        if y is not None and y > 82: L += heart(x, y, 0.55)
    return L, []

@scene(22.60, 25.30)          # It's not very difficult, it's just annoying.
def s_annoy(t):
    ang = -40 * math.sin(max(0, t - 22.8) * math.pi / 0.9) ** 2
    L = reveal(floor(380, 700), seg(t, 22.6, 22.75)) + reveal(gball(540 + ang * 0.45, FL - 40, 1.2, ang, eye=True), seg(t, 22.6, 22.95))
    if t > 24.45:
        L += reveal(squiggle(610, 95, 30, 3, seed=4), seg(t, 24.45, 24.85))
        for i, x in enumerate((660, 690)):
            L += reveal([[(x, 120 - i * 6), (x + 10, 104 - i * 6), (x + 2, 94 - i * 6), (x + 12, 80 - i * 6)]], seg(t, 24.6 + 0.1 * i, 24.85 + 0.1 * i))
    return L, []

@scene(25.40, 28.40)          # One split second wrong and you are a mess.
def s_mess(t):
    L = reveal(floor(380, 700), seg(t, 25.4, 25.55))
    if t < 27.85:
        wob = 0 if t < 26.6 else 18 * math.sin((t - 26.6) * 22) * (1 - seg(t, 26.6, 27.85) * 0.3)
        L += reveal(gball(540, FL - 40, 1.2, -20 + wob, eye=True), seg(t, 25.4, 25.75))
        if t > 26.7: L += reveal(bang(640, 115, 1.1), seg(t, 26.7, 26.85))
    else:
        L += reveal(squiggle(540, FL - 50, 60, 5, seed=9), seg(t, 27.85, 28.15)) + [circ(578, FL - 106, 13)]
    return L, []

@scene(28.45, 31.05)          # You fall off balance and get stuck on your side.
def s_side(t):
    tip = seg(t, 29.15, 29.6)
    fig = gfront(540, s=1.25); fig = rot(fig, 540 - 40, FL, -88 * tip)
    if t > 29.9: fig = rot(fig, 500, FL - 20, 4 * math.sin(t * 30))
    L = reveal(floor(380, 700), seg(t, 28.45, 28.6)) + reveal(fig, seg(t, 28.45, 28.85))
    if t > 29.9:
        L += [[(560 + 6 * i, FL - 66 - 10 * i), (572 + 6 * i, FL - 76 - 10 * i)] for i in range(2)] if int(t * 12) % 2 == 0 else [[(590, FL - 80), (604, FL - 92)]]
        L += reveal([[(452, FL - 104), (446, FL - 92), (452, FL - 86), (458, FL - 92), (452, FL - 104)]], seg(t, 30.0, 30.2))
    return L, []

@scene(31.10, 33.16)          # You bang your head into the wall
def s_wall(t):
    wall = [[(420, 78), (420, FL)]] + [[(380, 84 + 34 * i), (420, 84 + 34 * i)] for i in range(5)] + [[(395 + 12 * (i % 2), 84 + 34 * i), (395 + 12 * (i % 2), 118 + 34 * i)] for i in range(4)]
    ang = -95 * seg(t, 31.5, 31.95)
    cx = 600 + ang * 1.05
    L = reveal(floor(380, 720) + wall, seg(t, 31.1, 31.35)) + reveal(gball(cx, FL - 40, 1.2, ang, eye=True), seg(t, 31.1, 31.4))
    if t > 31.95:
        L += reveal(burst(442, FL - 70, 12, 30, 9), seg(t, 31.95, 32.05))
        for i in range(3):
            a = (t * 260 + i * 120) % 360; L += star(470 + 34 * math.cos(math.radians(a)), FL - 110 + 8 * math.sin(math.radians(a)), 8)
    return L, []

@scene(33.20, 46.80)          # (the real destruction happens in the led class like this) domino: tips over, rolls into the next ... sorry, sorry ... stuck on your side
def s_domino(t):
    xs = [300, 445, 590, 735]; T = [37.84, 39.07, 40.73, 41.55]
    L = reveal(floor(240, 850) + sum((mat(x - 50, x + 50, h=6) for x in [300, 445, 590, 735]), []), seg(t, 33.2, 33.6)); texts = []
    for i, x in enumerate(xs):
        tip = seg(t, T[i], T[i] + 0.45)
        fig = gfront(x, s=1.1)
        if tip > 0: fig = rot(fig, x + 36, FL, 86 * tip)
        if t > 44.85: fig = rot(fig, x + 40, FL - 20, 3 * math.sin(t * 28 + i))
        L += reveal(fig, seg(t, 33.5 + 0.25 * i, 33.9 + 0.25 * i))
    if t > 43.6 and t < 44.85:
        for j, (bx, tt) in enumerate(((390, 43.62), (650, 44.12))):
            if t > tt: L += bubble(bx, 110, 150, 56, (1 if j == 0 else -1, 0.6)); texts.append(('sorry!', bx, 114))
    if t > 44.9:
        for i, x in enumerate(xs):
            if int(t * 12 + i) % 2 == 0: L += [[(x + 76, FL - 50), (x + 90, FL - 62)]]
    return L, texts

@scene(54.70, 60.95)          # Too little push, back on the butt, up again ...
def s_kukku(t):
    def lift_at(t):
        ups = [(55.0, 55.4, 55.85, 56.05), (56.95, 57.35, 58.15, 58.35), (59.95, 60.3, 60.95, 61)]
        v = 0.0
        for a, b, c, d in ups:
            if a <= t < b: v = 0.75 * seg(t, a, b)
            elif b <= t < c: v = 0.75 + 0.05 * math.sin((t - b) * 25)
            elif c <= t < d: v = 0.75 * (1 - seg(t, c, d))
        return v
    lift = lift_at(t)
    L = reveal(mat(400, 680), seg(t, 54.7, 54.85)) + reveal(kukku(540, s=1.15, lift=lift), seg(t, 54.7, 55.0))
    for c in (56.05, 58.35):
        if c <= t < c + 0.45: L += [[(470, FL - 4), (440, FL - 14)], [(610, FL - 4), (640, FL - 14)], [(480, FL + 0), (450, FL + 0)], [(600, FL), (630, FL)]]
    if t > 60.1: L += reveal([[(650, 150), (650, 70)], [(632, 90), (650, 70), (668, 90)]] + qmark(700, 110, 1.0), seg(t, 60.1, 60.35))
    return L, []

@scene(61.05, 64.30)          # Now you look like a broken roly-poly toy.
def s_tumbler(t):
    ang = 22 * math.sin((t - 61.05) * 5.2)
    L = reveal(floor(400, 680), seg(t, 61.05, 61.2)) + reveal(tumbler(540, ang=ang, s=1.15, crack=seg(t, 62.0, 62.35), band=seg(t, 62.5, 62.8)), seg(t, 61.05, 61.4))
    return L, []

@scene(65.60, 67.15)          # Why not push harder?
def s_push(t):
    L = reveal(mat(400, 680) + kukku(540, s=1.15, lift=0.75), seg(t, 65.6, 65.9))
    if t > 66.1: L += reveal([[(660, 180), (660, 72)], [(638, 94), (660, 72), (682, 94)], [(690, 180), (690, 96)], [(672, 116), (690, 96), (708, 116)]], seg(t, 66.1, 66.4))
    return L, []

@scene(67.25, 70.85)          # Because you don't want to end up cutting your eyebrows on the floor.
def s_faceplant(t):
    tip = seg(t, 69.6, 70.2)
    fig = kukku(540, s=1.15, lift=0.75 * (1 - tip * 0.3))
    fig = rot(fig, 540, FL, 0) if tip == 0 else rot(mv(fig, 0, 0), 540, FL, 0)
    if tip > 0:
        fig = rot(fig, 540, FL, 0); fig = [[(x, y + (FL - y) * 0 ) for x, y in pl] for pl in fig]
        fig = rot(fig, 566, FL, 70 * tip)
    L = reveal(mat(400, 680), seg(t, 67.25, 67.4)) + reveal(fig, seg(t, 67.25, 67.55))
    if 68.4 < t < 69.6: L += reveal(qmark(680, 110, 1.0), seg(t, 68.4, 68.6))
    if t > 70.2:
        L += reveal(burst(640, FL - 20, 10, 26, 8), seg(t, 70.2, 70.3)) + [[(626, FL - 40), (650, FL - 52)], [(632, FL - 54), (644, FL - 38)]]
    return L, []

@scene(76.15, 78.05)          # The core coordination
def s_core(t):
    L = reveal(stand(540, arms='hips', eyes='dot'), seg(t, 76.15, 76.5))
    if t > 76.55:
        k = ((t - 76.55) * 1.4) % 1.0
        L += reveal([ell(540, FL - 62, 42, 12, 200, 340, 20)], seg(t, 76.55, 76.8)) + [ell(540, FL - 62, 46 + 14 * k, 13 + 4 * k, 200, 340, 20)]
        L += [ell(540, FL - 62, 42, 12, 20, 160, 16)]
    return L, []

@scene(78.10, 79.85)          # the deeper padmasana
def s_padma(t):
    L = reveal(mat(400, 680) + seated_front(540, s=1.05, fold=1.0), seg(t, 78.1, 78.5))
    if t > 78.6:
        L += reveal([r for r in burst(540, FL - 24, 74, 88, 12, 7) if max(p[1] for p in r) < FL - 6], seg(t, 78.6, 78.85))
        for i, (x, y) in enumerate(((430, 110), (650, 100), (690, 170))): L += reveal(star(x, y, 9), seg(t, 78.8 + 0.1 * i, 79.0 + 0.1 * i))
    return L, []

@scene(79.90, 83.45)          # best of all, the movement comes from the breathing rhythm
def s_breath(t):
    ph = (t - 80.0) / 2.4; ang = -38 * (0.5 - 0.5 * math.cos(2 * math.pi * max(0, ph)))
    L = reveal(floor(380, 700), seg(t, 79.9, 80.05)) + reveal(gball(540 + ang * 0.45, FL - 40, 1.2, ang, eye=True), seg(t, 79.9, 80.25))
    if t > 81.0:
        k = (t * 1.2) % 1.0
        for i in range(3):
            r = 30 + 18 * ((k + i / 3) % 1.0)
            L += [circ(600, FL - 110, r, -40, 40, 8)]
    return L, []

@scene(83.50, 86.80)          # and the rolling with your bandha control
def s_bandha(t):
    ang = -55 * math.sin(max(0, t - 83.6) * math.pi / 1.1) ** 2; cx = 540 + ang * 0.5
    fig = gball(cx, FL - 40, 1.2, ang, eye=True)
    L = reveal(floor(380, 700), seg(t, 83.5, 83.65)) + reveal(fig, seg(t, 83.5, 83.85))
    if t > 85.0:
        bx, by = rot([[(cx - 4, FL - 34)]], cx, FL - 40, ang)[0][0]
        for i in range(2):
            r = 6 + 10 * (((t - 85.0) * 1.6 + i * 0.5) % 1.0); L += [circ(bx, by, r, n=12)]
    return L, []

@scene(87.00, 89.35)          # Now I'm making this sound good, right?
def s_good(t):
    L = reveal(stand(540, arms='thumb', eyes='dot'), seg(t, 87.0, 87.4))
    if t > 87.6:
        for i, (x, y) in enumerate(((620, 90), (460, 100), (640, 150))): L += reveal(star(x, y, 10 + 2 * math.sin(t * 9 + i)), seg(t, 87.6 + 0.12 * i, 87.8 + 0.12 * i))
    return L, []

@scene(89.40, 91.25)          # But you're still not convinced.
def s_cross(t):
    L = reveal(stand(540, arms='cross', eyes='brow'), seg(t, 89.4, 89.8))
    if t > 90.0: L += reveal(qmark(630, 112, 1.1), seg(t, 90.0, 90.2))
    return L, []

@scene(91.30, 92.75)          # Love it or hate it?
def s_hearts(t):
    L = reveal(heart(450, 120, 1.3), seg(t, 91.35, 91.75))
    L += reveal(heart(630, 120, 1.3, broken=seg(t, 92.15, 92.4)), seg(t, 91.95, 92.3)) if t > 91.95 else []
    return L, []

@scene(92.80, 94.70)          # Tell me in the comments.
def s_comment(t):
    L = reveal(bubble(540, 140, 230, 100, (-1, 1)), seg(t, 92.8, 93.15))
    if t > 93.2:
        n = 1 + int((t - 93.2) * 4) % 3
        for i in range(n): L += [circ(495 + 45 * i, 140, 7, n=10)]
    return L, []

# ---------- render ----------
def boil(lines, key):
    rnd = random.Random(key); return [[(x + rnd.uniform(-1.1, 1.1), y + rnd.uniform(-1.1, 1.1)) for x, y in pl] for pl in lines]
INKC = (24, 22, 26, 255) if INK == 'black' else (255, 255, 255, 255)
HALO = (255, 255, 255, 235) if INK == 'black' else (0, 0, 0, 200)
def render(t):
    tn = t; t = m2o.n2o(tn)
    tq = m2o.n2o(math.floor(tn * 12) / 12) + 0.001
    cur = [(t0, t1, fn) for t0, t1, fn in SC if t0 <= t < t1]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if not cur: return img
    t0, t1, fn = cur[0]
    lines, texts = fn(min(tq, t1 - 0.001))
    lines = [[(540 + (x - 540) * SCL, FLN + (y - FL) * SCL) for x, y in pl] for pl in lines]
    texts = [(tx, 540 + (x - 540) * SCL, FLN + (y - FL) * SCL) for tx, x, y in texts]
    lines = boil(lines, int(tn * 12))
    ink = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ink)
    for pl in lines:
        if len(pl) > 1: d.line(pl, fill=INKC, width=LW, joint='curve')
        for p in (pl[0], pl[-1]): d.ellipse((p[0] - LW / 2 + .5, p[1] - LW / 2 + .5, p[0] + LW / 2 - .5, p[1] + LW / 2 - .5), fill=INKC)
    for txt, x, y in texts:
        w = FONT.getlength(txt); d.text((x - w / 2, y - 22), txt, font=FONT, fill=INKC)
    a = ink.getchannel('A')
    if INK == 'black':
        halo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); halo.paste(HALO, mask=a.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.6)))
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 70), mask=a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5)))
        out = Image.alpha_composite(Image.alpha_composite(sh, halo), ink)
    else:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste(HALO, mask=a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(5)))
        out = Image.alpha_composite(sh, ink)
    fo = min(1.0, (t1 - t) / 0.12)
    if fo < 1: out.putalpha(out.getchannel('A').point(lambda v: int(v * max(fo, 0))))
    return out

if __name__ == '__main__':
    out = sys.argv[1]
    if '--frames' in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        for t in ts: render(t).save(out + '_%.2f.png' % t)
        sys.exit()
    N = sum(m2o.frn)
    p = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', '24000/1001', '-i', '-',
                          '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    blank = Image.new('RGBA', (W, H), (0, 0, 0, 0)).tobytes(); last = None
    for n in range(N):
        t = n / FPS
        to = m2o.n2o(t)
        if not any(t0 <= to < t1 for t0, t1, _ in SC): p.stdin.write(blank); continue
        p.stdin.write(render(t).tobytes())
    p.stdin.close(); p.wait(); print('scenes', len(SC), 'frames', N)
