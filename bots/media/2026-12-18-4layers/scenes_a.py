"""4 layers reel, scenes for lines 0-17 (intro, layer 1 sweat & stretch, layer 2 breath & bandha), new seconds 0.0-51.20.
Writer a_. TOP band scenes run between the pyramid windows; line 1 also uses the LEFT and RIGHT columns."""
import sys as _sys, __main__ as _mn
if 'drawkit' not in _sys.modules and hasattr(_mn, 'SCN') and hasattr(_mn, 'render'):
    _sys.modules['drawkit'] = _mn          # run as `drawkit.py ...`: share its SCN and GOLD instead of loading a second copy
from drawkit import *
import drawkit, math

F = TOPF
SS = 1.90                     # standing figures in the TOP band (hair tips stay below the title box)

# ---------------- poses (figure units, base at (0, 0), y up is negative; profile poses face right) ----------------
SAMA = dict(hip=(0, -28), neck=(1, -55), el=(3, -42), hl=(5, -30), er=(2, -42), hr=(4, -30), kl=(2, -14), fl=(3, 0), kr=(-1, -14), fr=(-1, 0))
WALK_A = dict(hip=(0, -28), neck=(2, -55), el=(8, -43), hl=(14, -34), er=(-5, -43), hr=(-10, -35), kl=(7, -14), fl=(13, 0), kr=(-5, -14), fr=(-13, 0))
WALK_B = dict(WALK_A, el=(-5, -43), hl=(-10, -35), er=(8, -43), hr=(14, -34), kl=(-5, -14), fl=(-13, 0), kr=(7, -14), fr=(13, 0))
WAVE = dict(STAND, er=(21, -55))
SPLIT = dict(hip=(0, -7), neck=(0, -34), el=(-14, -32), hl=(-28, -37), er=(14, -32), hr=(28, -37), kl=(-24, -4), fl=(-47, -2), kr=(24, -4), fr=(47, -2))
LUNGE = dict(hip=(-2, -18), neck=(2, -45), el=(-12, -50), hl=(-24, -60), er=(18, -48), hr=(30, -58), kl=(-22, -8), fl=(-42, -2), kr=(20, -20), fr=(22, 0))
TWL = dict(hip=(0, -28), neck=(-1, -55), el=(-10, -44), hl=(-22, -47), er=(-15, -47), hr=(-28, -48), kl=(-6, -14), fl=(-10, 0), kr=(6, -14), fr=(10, 0))
TWIST = dict(hip=(0, -28), neck=(1, -55), el=(10, -44), hl=(22, -47), er=(15, -47), hr=(28, -48), kl=(-6, -14), fl=(-10, 0), kr=(6, -14), fr=(10, 0))
BACK = dict(hip=(9, -27), neck=(-2, -50), hc=(-27, -62), el=(0, -62), hl=(-4, -76), er=(2, -62), hr=(-1, -76), kl=(11, -14), fl=(2, 0), kr=(10, -14), fr=(0, 0))
UPDOG = dict(hip=(-16, -9), neck=(6, -27), hc=(21, -47), el=(3, -12), hl=(5, 0), er=(4, -12), hr=(7, 0), kl=(-30, -4), fl=(-44, 0), kr=(-30, -4), fr=(-44, 0))
DOG2 = dict(hip=(-8, -52), neck=(12, -28), hc=(30, -30), el=(20, -13), hl=(25, 0), er=(21, -13), hr=(27, 0), kl=(-18, -26), fl=(-30, 0), kr=(-17, -26), fr=(-28, 0))
CROUCH = dict(hip=(-6, -40), neck=(13, -26), hc=(30, -30), el=(20, -13), hl=(25, 0), er=(21, -13), hr=(27, 0), kl=(-4, -22), fl=(-20, -2), kr=(-3, -22), fr=(-18, -2))
LOTUS2 = dict(hip=(0, -8), neck=(0, -35), el=(-16, -21), hl=(-24, -8), er=(16, -21), hr=(24, -8), kl=(-26, -4), fl=(8, -10), kr=(26, -4), fr=(-8, -10))
TUCK2 = dict(hip=(0, -16), neck=(2, -43), el=(12, -34), hl=(19, -27), er=(11, -33), hr=(18, -26), kl=(13, -26), fl=(4, -12), kr=(12, -25), fr=(3, -11))
LIFTF = dict(hip=(0, -15), neck=(0, -42), el=(-21, -28), hl=(-27, 0), er=(21, -28), hr=(27, 0), kl=(-23, -12), fl=(8, -17), kr=(23, -12), fr=(-8, -17))
TRI = dict(hip=(0, -28), neck=(20, -45), el=(9, -52), hl=(2, -62), er=(25, -31), hr=(31, -20), kl=(-15, -14), fl=(-30, 0), kr=(15, -14), fr=(30, 0))
WAR2 = dict(hip=(0, -24), neck=(0, -51), el=(-13, -46), hl=(-27, -46), er=(13, -46), hr=(27, -46), kl=(-15, -12), fl=(-30, 0), kr=(20, -24), fr=(24, 0))
UHP = dict(hip=(0, -28), neck=(-1, -55), el=(-14, -47), hl=(-27, -46), er=(17, -40), hr=(31, -33), kl=(-2, -14), fl=(-3, 0), kr=(16, -30), fr=(32, -32))
SHRUG = dict(STAND, neck=(0, -57), hc=(-4, -82), el=(-20, -46), hl=(-31, -55), er=(20, -46), hr=(31, -55))
LOTUS = dict(hip=(0, -10), neck=(0, -37), el=(-15, -23), hl=(-23, -11), er=(15, -23), hr=(23, -11), kl=(-25, -6), fl=(8, -13), kr=(25, -6), fr=(-8, -13))
ARMSF = dict(SAMA, el=(14, -47), hl=(26, -56), er=(13, -46), hr=(25, -55))
BELLY = dict(SAMA, el=(5, -39), hl=(10, -31), er=(6, -38), hr=(11, -29))
PEER = dict(hip=(-2, -28), neck=(8, -53), hc=(23, -73), el=(17, -43), hl=(28, -41), er=(15, -44), hr=(27, -42), kl=(4, -14), fl=(1, 0), kr=(-1, -14), fr=(-5, 0))
POINT = dict(STAND, er=(14, -48), hr=(28, -52))

# ---------------- helpers ----------------
def a_wave(t, t0, per=0.6):
    k = osc(t - t0, per); a = math.radians(15 + 30 * k)
    return dict(WAVE, hr=(21 + 15 * math.sin(a), -55 - 15 * math.cos(a)))

def a_walk(t, ta, tb, x0, x1, s):
    """Profile walk to the right from x0 to x1 between ta and tb; the stance foot stays planted, the swing foot lifts."""
    u = ease((t - ta) / (tb - ta)); x = x0 + (x1 - x0) * u
    ph = abs(x - x0) / (26 * s); i2 = int(ph); k = ph - i2
    A, Bp = (WALK_A, WALK_B) if i2 % 2 == 0 else (WALK_B, WALK_A)
    P = mix(A, Bp, k); sw = 'fr' if i2 % 2 == 0 else 'fl'
    P[sw] = (P[sw][0], P[sw][1] - 5 * math.sin(math.pi * k)); P['hip'] = (P['hip'][0], P['hip'][1] - 1.2 * math.sin(math.pi * k))
    P = mix(SAMA, P, seg(t, ta, ta + 0.14))
    return mix(P, SAMA, seg(t, tb - 0.16, tb)), x

def a_eb(x):
    """Ease in, then out with a small (5 %) overshoot; the speed never spikes (peak about 2x the average)."""
    x = cl(x) ** 1.7; c1 = 1.2
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2

def a_ov(t, a, d=0.3):
    """0 before a, eased to 1 over d seconds with a small overshoot."""
    return 0.0 if t <= a else a_eb((t - a) / d)

def a_seq(t, keys, d=0.3):
    """keys: [(t, pose, dx), ...]; each move starts at its t and takes d s (eased, small overshoot). Returns pose, dx."""
    P, x = keys[0][1], keys[0][2]
    for k in keys[1:]:
        tk, Q, qx = k[0], k[1], k[2]; dd = k[3] if len(k) > 3 else d
        if t <= tk: break
        u = a_eb((t - tk) / dd); P = mix(P, Q, u); x = x + (qx - x) * u
    return {j: (v[0], min(v[1], 0.0)) for j, v in P.items()}, x      # the overshoot never pushes a foot or hand through the floor

def a_bob(P, t, s, amp=2.0, per=2.6, joints=('neck', 'hc', 'el', 'er', 'hl', 'hr')):
    """Idle breathing: the upper body rises and falls a little (feet and planted hands stay)."""
    b = bob(t, amp, per) / s; Q = dict(P)
    if 'hc' not in Q and 'hc' in joints: Q['hc'] = headc(P)[0]
    for j in joints:
        if j in Q: Q[j] = (Q[j][0], Q[j][1] - b)
    return Q

def a_sc(lines, cx, cy, k):
    return [[(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pl] for pl in lines]

def a_lab(T, t, t0, txt, x, y, sz=44):
    if t >= t0: T.append((txt, x, y, sz * pop(t, t0, 0.32)))

def a_drop(x, y, r=11):
    """A sweat drop: a white teardrop with an ink outline, point up."""
    FILLS.append((x, y, r * 0.98))
    return [circ(x, y, r, -30, 210, n=16) + [(x, y - r * 2.1)] + [(x + r * math.cos(math.radians(-30)), y + r * math.sin(math.radians(-30)))]]

def a_sweat(t, t0, cx, cy, hr, rate=0.08, life=0.6):
    """Sweat drops thrown off the head edge and falling on smooth arcs (kept low so they never reach the title)."""
    out = []
    if t < t0: return out
    m = int((t - t0) / rate) + 1
    for i in range(max(0, m - 10), m):
        ts = t0 + i * rate; age = t - ts
        if age < 0 or age > life: continue
        j = (i * 53) % 10; a = math.radians(-162 + j * 9 if j < 5 else -62 + (j - 5) * 9)
        v = 210 + (i * 37) % 70
        x = cx + math.cos(a) * (hr + 8 + v * age); y = cy + math.sin(a) * (hr + 8 + v * age) + 450 * age * age
        out += a_drop(x, y, 14 * (1 - 0.3 * age / life))
    return out

def a_arrow_arc(cx, cy, rx, ry, a0, a1, hd=16):
    n = 26; pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    a, b = pts[-1], pts[-3]; g = math.atan2(a[1] - b[1], a[0] - b[0])
    return [pts, [(a[0] - hd * math.cos(g - 0.5), a[1] - hd * math.sin(g - 0.5)), a, (a[0] - hd * math.cos(g + 0.5), a[1] - hd * math.sin(g + 0.5))]]

def a_sun(cx, cy, r, t):
    out = [circ(cx, cy, r, n=24)]
    for i in range(8):
        a = math.radians(i * 45 + t * 40)
        out.append([(cx + (r + 9) * math.cos(a), cy + (r + 9) * math.sin(a)), (cx + (r + 20) * math.cos(a), cy + (r + 20) * math.sin(a))])
    return out

def a_qmark(T, t, t0, x, y, sz=72):
    if t >= t0: T.append(('?', x, y + 2 * math.sin((t - t0) * 5), sz * pop(t, t0, 0.32)))

def a_house(x0, y0, w, h, roof=60, dw=70, dh=95):
    """A small studio: walls from (x0, y0) to (x0 + w, y0 + h) with a roof above y0 and a door."""
    dx = x0 + w / 2 - dw / 2
    return [[(x0, y0 + h), (x0, y0), (x0 + w / 2, y0 - roof), (x0 + w, y0), (x0 + w, y0 + h)],
            [(dx, y0 + h), (dx, y0 + h - dh), (dx + dw, y0 + h - dh), (dx + dw, y0 + h)]]

def a_laptop(cx, by, w=210, h=135):
    x0, x1 = cx - w / 2, cx + w / 2
    return [[(x0, by - 14), (x0, by - 14 - h), (x1, by - 14 - h), (x1, by - 14), (x0, by - 14)],
            [(x0 - 22, by), (x1 + 22, by), (x1, by - 14)], [(x0 - 22, by), (x0, by - 14)]]

def a_play(cx, cy, r=26):
    return [[(cx - r * 0.55, cy - r), (cx + r * 0.9, cy), (cx - r * 0.55, cy + r), (cx - r * 0.55, cy - r)]]

def a_snail(x, f, s, t):
    """A friendly snail, head to the right; feelers sway gently."""
    w = 2 * math.sin(t * 3.0)
    P = lambda px, py: (x + px * s, f + py * s)
    shell = [P(-4 + 26 * (1 - i / 60) * math.cos(i / 60 * 4.2 * math.pi) * 0.92, -30 + 26 * (1 - i / 60) * math.sin(i / 60 * 4.2 * math.pi) * 0.92) for i in range(61)]
    body = [P(-42, -2), P(-20, -4), P(10, -4), P(30, -8), P(38, -20), P(40, -30), P(32, -34), P(24, -26), P(22, -12)]
    out = [[P(-46, 0), P(32, 0)], body, shell, [P(34, -32), P(36 + w, -52)], [P(30, -33), P(26 + w, -52)]]
    for e in (P(36 + w, -52), P(26 + w, -52)): DOTS.append((e[0], e[1], 5.5 * s / 1.3))
    return out

def a_feather(cx, cy, s, rot):
    """A feather: an outlined vane round a quill, a notch on each side."""
    g = math.radians(rot); c, si = math.cos(g), math.sin(g)
    R = lambda px, py: (cx + (px * c - py * si) * s, cy + (px * si + py * c) * s)
    vane = [R(0, 22), R(-11, 12), R(-14, -6), R(-9, -24), R(0, -36), R(8, -24), R(12, -6), R(10, 12), R(0, 22)]
    return [vane, [R(0, 40), R(0, 22), R(0, -26)], [R(-12, 2), R(-5, -2)], [R(11, -10), R(5, -13)]]

def a_battery(x0, y0, w, h, n, k):
    out = [[(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h), (x0, y0)], [(x0 + w + 9, y0 + h * 0.32), (x0 + w + 9, y0 + h * 0.68)]]
    g = []
    bw = (w - 20) / n
    for i in range(n):
        if k * n > i + 0.15:
            bx = x0 + 10 + bw * (i + 0.5); g.append([(bx, y0 + 14), (bx, y0 + h - 14)])
    return out, g

# ================= line 1 (LEFT + RIGHT, pyramid window): a beginner can be in layer 4, an advanced student stuck in layer 2 =================
def a_badge(cx, cy, n, t, t0):
    k = pop(t, t0, 0.34); drawkit.GOLD.append(circ(cx, cy, 36 * k, n=28))
    return [(str(n), cx, cy + 2, 50 * k)]

@scene(2.98, 7.39)
def a_l1(t):
    L, T = [], []
    # LEFT: the beginner (simple standing, a wave), layer 4 badge on "four"
    xl, fl, s = 150, 790, 1.85
    P = STAND
    if t > 3.25:
        P = mix(STAND, a_wave(t, 3.25, 0.7), a_ov(t, 3.25, 0.3))
    L += [[(xl - 70, fl), (xl + 70, fl)]]
    L += fig(a_bob(P, t, s), xl, fl, s * pop(t, 2.98), 'smile')
    a_lab(T, t, 3.08, 'BEGINNER', xl, 500, 34)
    if t > 4.21: T += a_badge(xl, 872, 4, t, 4.21)
    # RIGHT: the advanced student (an easy side split, arms out), layer 2 badge on "two"
    if t > 5.0:
        xr, fr_ = 905, 790
        L += [[(xr - 105, fr_), (xr + 105, fr_)]]
        L += fig(a_bob(SPLIT, t, 1.75), xr, fr_, 1.75 * pop(t, 5.0), 'smile')
        a_lab(T, t, 5.0, 'ADVANCED', xr, 500, 34)
        if t > 6.84: T += a_badge(xr, 872, 2, t, 6.84)
    return L, T

# ================= line 4: this is where everyone begins Ashtanga =================
@scene(12.38, 14.62)
def a_begin(t):
    L, T = [], []
    mats = [(240, 12.38), (540, 12.70), (840, 12.95)]
    for i, (mx, t0) in enumerate(mats):
        k = seg(t, t0 - 0.05, t0 + 0.2)
        if k > 0.03: L += reveal(mat(mx - 95, mx + 95), k)
        if t < t0: continue
        # walk on from the back of the mat, face us, wave; on "begins" everyone raises the arms together
        tw, te = t0 + 0.04, t0 + 0.66
        if t < te:
            P, x = a_walk(t, tw, te, mx - 85, mx, SS)
            L += fig(P, x, F, SS * pop(t, t0), 'smile_r')
            continue
        P = mix(SAMA, STAND, a_ov(t, te, 0.25)); tu = max(13.35 + 0.08 * i, te + 0.05)
        if t > te + 0.18: P = mix(P, a_wave(t, te + 0.18), a_ov(t, te + 0.18, 0.25))
        if t > tu: P = mix(P, ARMS_UP, a_ov(t, tu, 0.35))
        L += fig(a_bob(P, t + i * 0.7, SS), mx, F, SS, 'smile' if t > te + 0.1 else 'smile_r')
    return L, T

# ================= line 5: you go to drop-in classes, or follow YouTube =================
@scene(14.62, 17.67)
def a_dropin(t):
    L, T = [], []
    hx, hy, hw, hh = 290, 245, 230, 150            # studio: walls x 290-520, y 245-395, roof apex y 190, door top y 300
    L += floor(40, 545)
    if t >= 14.9:
        L += a_sc(a_house(hx, hy, hw, hh, 55), hx + hw / 2, F, pop(t, 14.9))
        a_lab(T, t, 15.0, 'DROP-IN', hx + hw / 2, hy + 24, 34)
    # the student walks to the studio door and goes in
    door = hx + hw / 2; s = SS
    if t < 14.8: P = SAMA; x = 150
    else: P, x = a_walk(t, 14.8, 15.95, 150, door, SS)
    if t < 16.15:                    # smaller as it walks in through the door, then gone inside
        k = 0.42 + 0.58 * (1 - seg(x, hx - 70, hx + 20)) if t < 15.95 else 0.42 * (1 - seg(t, 15.95, 16.15))
        if k > 0.03: L += fig(P, x, F, s * pop(t, 14.62) * k, 'smile_r')
    a_lab(T, t, 16.04, 'OR', 588, 300, 44)
    # YouTube: a laptop playing a class, a second student copies the little teacher on the screen
    if t >= 16.4:
        cx, by = 770, F
        L += a_sc(a_laptop(cx, by), cx, by - 80, pop(t, 16.4))
        L += [[(cx - 130, F), (cx + 268, F)]]
        if t < 16.85: L += a_sc(a_play(cx, by - 82), cx, by - 82, pop(t, 16.4))
        else:
            k = osc(t - 16.85, 1.1); m = mix(STAND, ARMS_UP, k)
            L += fig(m, cx, by - 20, 0.84 * pop(t, 16.85), 'smile')
        k2 = osc(t - 17.0, 1.1) if t > 17.0 else 0.0
        P2 = a_bob(mix(STAND, ARMS_UP, k2), t, 1.75)
        L += fig(P2, 975, F, 1.75 * pop(t, 16.6), 'smile')
    return L, T

# ================= lines 6-8: stretch, twist, bend back, sun salutations, jump and lift; you sweat a lot =================
FLOWK = [(17.67, SAMA, 0), (17.9, LUNGE, 0, 0.36), (18.52, TWL, 0, 0.26), (18.78, TWIST, 0, 0.34), (19.1, BACK, 0, 0.42),
         (19.68, ARMS_UP, 0, 0.32), (20.0, HALF, 0, 0.3), (20.3, PLANK, 13, 0.25), (20.53, UPDOG, 13, 0.25), (20.76, DOG2, -9, 0.26),
         (21.02, CROUCH, -9, 0.12), (21.13, TUCK2, 2, 0.2), (21.5, LOTUS2, 2, 0.16), (21.8, LIFTF, 2, 0.3), (22.9, LOTUS2, 2, 0.26)]
@scene(17.67, 23.24)
def a_flow(t):
    L, T = [], []
    X = 340; sc = SS
    L += reveal(mat(X - 150, X + 175), seg(t, 17.67, 17.9))
    P, dx = a_seq(t, FLOWK)
    face = 'smile_r'
    if 18.52 <= t < 19.1: face = 'smile'
    if 19.75 <= t < 20.05 or t >= 21.5: face = 'smile'
    if t >= 21.8: face = 'puff'
    lift = 0.0
    if 21.13 <= t < 21.5:            # the jump: up in the air and down to sit
        lift = -23 * math.sin(math.pi * seg(t, 21.13, 21.5) ** 0.85)
    if 21.8 <= t < 22.95:            # the lift holds, with a small smooth tremble
        tr = 0.8 * math.sin(t * 2 * math.pi * 6.5) * seg(t, 22.3, 22.45)
        P = dict(P); P['hip'] = (P['hip'][0], P['hip'][1] + tr)
        for j in ('kl', 'fl', 'kr', 'fr', 'neck'): P[j] = (P[j][0], P[j][1] + tr)
    planted = 20.34 <= t < 21.13 or 21.8 <= t < 22.95
    P = a_bob(P, t, sc, 1.5, 2.6, ('neck', 'hc', 'el', 'er') if planted else ('neck', 'hc', 'el', 'er', 'hl', 'hr'))
    x = X + dx * sc; f = F + lift
    L += fig(P, x, f, sc * pop(t, 17.67), face)
    if 18.78 <= t < 19.15:           # twist: a gold turn arrow round the waist
        drawkit.GOLD.extend(reveal(a_arrow_arc(x, f - 34 * sc, 52, 15, 160, 400), seg(t, 18.8, 19.05)))
    if 19.25 <= t < 19.8:            # bend back: a gold arc along the back
        k = seg(t, 19.25, 19.5) * (1 - seg(t, 19.66, 19.8))
        drawkit.GOLD.extend(reveal(a_arrow_arc(x + 10 * sc, f - 40 * sc, 46, 52, 40, -150), k))
    if 21.13 <= t < 21.6:            # jump: air lines under the feet
        k = seg(t, 21.15, 21.25) * (1 - seg(t, 21.42, 21.55))
        if k > 0.05: L += [[(x + (2 + 12 * i) * sc - 12 * sc, F - 18), (x + (2 + 12 * i) * sc - 12 * sc, F - 18 - 22 * k)] for i in (0, 1, 2)]
    if 21.9 <= t < 22.95:            # lift: gold lift lines under the crossed legs
        k = seg(t, 21.9, 22.1) * (1 - seg(t, 22.8, 22.95))
        drawkit.GOLD.extend([[(x + dd * sc, F - 14), (x + dd * sc, F - 14 - 12 * k)] for dd in (-12, 0, 12)])
    LX, LY = 830, 232
    labs = [(17.96, 'STRETCH'), (18.63, 'TWIST'), (19.15, 'BEND BACK'), (19.95, 'SUN SALUTATION'), (21.58, 'JUMP'), (21.98, 'LIFT')]
    cur = None
    for tk, txt in labs:
        if t >= tk: cur = (tk, txt)
    if cur and t < 22.44:
        a_lab(T, t, cur[0], cur[1], LX if cur[1] != 'SUN SALUTATION' else 820, LY, 44)
        if cur[1] == 'SUN SALUTATION':
            drawkit.GOLD.extend(a_sc(a_sun(820, 322, 18, t), 820, 322, pop(t, cur[0])))
    if t >= 22.44:                   # you sweat a lot
        hc, _ = headc(P); hx, hy = x + hc[0] * sc, f + hc[1] * sc
        L += a_sweat(t, 22.44, hx, hy, RH * sc, rate=0.075)
    return L, T

# ================= line 9: you learn the shapes, but many things might still be difficult =================
@scene(23.24, 27.36)
def a_shapes(t):
    L, T = [], []
    X = 330
    L += reveal(mat(X - 150, X + 150), seg(t, 23.24, 23.45))
    keys = [(23.24, STAND, 0), (23.6, TRI, 0, 0.42), (24.14, WAR2, 0, 0.4), (24.7, STAND, 0, 0.32), (25.0, UHP, 0, 0.42), (26.75, STAND, 0, 0.4)]
    P, dx = a_seq(t, keys)
    face = 'smile'
    if 24.14 <= t < 24.7: face = 'smile_r'
    rot = 0.0
    if 25.2 <= t < 26.8:             # the hard one: a kind wobble on the standing foot
        k = seg(t, 25.2, 25.45) * (1 - seg(t, 26.55, 26.8))
        rot = 7 * k * math.sin((t - 25.2) * 2 * math.pi * 1.4); face = 'puff'
        P = dict(P, hl=(P['hl'][0] - 3 * k * math.sin((t - 25.2) * 8.8), P['hl'][1] - 5 * k * math.cos((t - 25.2) * 8.8)))
    P = a_bob(P, t, SS, 1.5)
    L += fig(P, X + dx * SS, F, SS * pop(t, 23.24), face, rot=rot, piv=(-3, 0))
    if 25.55 <= t < 26.7: L += a_drop(X + 78, F - 92 * SS + 40 * seg(t, 25.55, 26.7), 12 * min(1.0, pop(t, 25.55)))
    # checklist: shape, shape, then a question mark for the hard one
    for i, (tk, cx) in enumerate([(24.0, 630), (24.55, 760)]):
        if t >= tk: L += a_sc(check(cx, 262, 2.1), cx, 262, pop(t, tk))
    if t >= 25.55:
        drawkit.GOLD.extend(a_sc([circ(890, 262, 34, n=24)], 890, 262, pop(t, 25.55)))
    a_qmark(T, t, 25.6, 890, 262, 62)
    a_lab(T, t, 24.11, 'SHAPES', 760, 345, 38)
    return L, T

# ================= line 11: you might buy 10 classes, or drop in at your local studio once a week =================
@scene(29.92, 35.02)
def a_card(t):
    L, T = [], []
    X = 175
    L += reveal(floor(X - 100, X + 100), seg(t, 29.92, 30.1))
    # the student holds up a 10-class card, then points at the week
    P = STAND
    if t >= 30.51: P = mix(P, dict(STAND, er=(16, -50), hr=(30, -60)), a_ov(t, 30.51, 0.3))
    if t >= 31.6: P = mix(P, POINT, a_ov(t, 31.6, 0.3))
    if t >= 34.2: P = mix(P, dict(STAND, er=(16, -59), hr=(24, -72)), a_ov(t, 34.2, 0.3))
    L += fig(a_bob(P, t, SS), X, F, SS * pop(t, 29.92), 'smile')
    # 10-class card
    out = seg(t, 31.51, 31.85)
    if t >= 30.51 and out < 0.98:
        cx, cy = 420, 282; k = pop(t, 30.51) * (1 - out)
        card = box(cx - 150, cy - 88, cx + 150, cy + 88)
        holes = []
        for i in range(10):
            if t >= 30.74 + 0.045 * i:
                hx = cx - 104 + (i % 5) * 52; hy = cy + 8 + (i // 5) * 46
                holes.append(circ(hx, hy, 9 * min(1.0, pop(t, 30.74 + 0.045 * i, 0.2)), n=12))
        L += a_sc(card + holes, cx, cy, k)
        if t >= 30.6: T.append(('10 CLASSES', cx, cy + (-56) * k, 36 * k * min(1.0, pop(t, 30.6, 0.3) / 1.0)))
    # the week, one day ticked
    if t >= 32.01:
        days = drawkit.WEEK            # 'MTWTFSS', or the Chinese weekdays by index (ZH=1)
        for i, ch in enumerate(days):
            t0 = 32.01 + 0.05 * i
            if t < t0: continue
            cx = 400 + i * 94; cy = 300; k = pop(t, t0, 0.3)
            L += a_sc(box(cx - 38, cy - 38, cx + 38, cy + 38), cx, cy, k)
            T.append((ch, cx, cy - 64 * k, 34 * k))
        if t >= 34.08:
            cx = 400 + 5 * 94
            drawkit.GOLD.extend(a_sc(check(cx, 300, 1.9), cx, 300, pop(t, 34.08)))
            a_lab(T, t, 34.2, 'ONCE A WEEK', 680, 372, 34)
    return L, T

# ================= lines 12-15: learn to breathe; sweat less, less tired; bandha; movement lighter =================
BREK = [(35.02, SAMA, 0), (39.6, BELLY, 0, 0.4), (41.92, SQUAT, 0, 0.26), (42.17, TUCK2, 4, 0.32), (42.92, SQUAT, 4, 0.26), (43.18, ARMS_UP, 4, 0.42)]
@scene(35.02, 44.03)
def a_breath(t):
    L, T = [], []
    X = 300; sc = SS
    L += reveal(mat(X - 150, X + 170), seg(t, 35.02, 35.25))
    if t < 39.6:                     # breathing: the arms float up on the inhale and down on the exhale
        br = (osc(t - 35.3, 2.2) if t > 35.3 else 0.0) * (1 - seg(t, 39.2, 39.6))
        P = mix(SAMA, ARMSF, br); dx = 0
    else:
        br = 0.0; P, dx = a_seq(t, BREK)
    face = 'smile' if t >= 43.2 else 'smile_r'
    air = 41.95 <= t < 43.2
    lift = 0.0
    if air:                          # a slow, floaty hop: up, hover, soft landing
        lift = -24 * seg(t, 42.17, 42.45) * (1 - seg(t, 42.8, 43.0)) - 3 * math.sin((t - 42.45) * 7) * seg(t, 42.45, 42.55) * (1 - seg(t, 42.75, 42.8))
    P = a_bob(P, t, sc, 1.3)
    x = X + dx * sc; f = F + lift
    L += fig(P, x, f, sc * pop(t, 35.02), face)
    hc, _ = headc(P); hx, hy = x + hc[0] * sc, f + hc[1] * sc
    # gold breath: a wave that flows out of the nose on the exhale and in on the inhale
    if 35.15 <= t < 39.7:
        k = seg(t, 35.15, 35.5) * (1 - seg(t, 39.4, 39.7))
        ln = (80 + 70 * (1 - br)) * k
        ph = (t - 35.3) * 2 * math.pi / 2.2
        drawkit.GOLD.extend(wave(hx + RH * sc + 6, hy + 10, hx + RH * sc + 6 + ln, ph=-ph * 3, amp=8, cyc=1.6 + ln / 120))
    LX, LY = 830, 232
    if t < 36.94: a_lab(T, t, 36.1, 'BREATHE', LX, LY, 44)
    elif t < 38.19:                  # sweat: three drops, then "less": only one small one is left
        if t >= 37.67: a_lab(T, t, 37.67, 'LESS SWEAT', LX, LY, 44)
        for i, dxp in enumerate((-58, 0, 58)):
            if t < 36.94 + 0.07 * i: continue
            k = min(1.0, pop(t, 36.94 + 0.07 * i))
            k *= (1 - seg(t, 37.67, 37.95)) if i != 1 else (1 - 0.35 * seg(t, 37.67, 37.95))
            if k > 0.05: L += a_drop(LX + dxp, 330 - (8 if i == 1 else 0), 17 * k)
    elif t < 39.38:
        a_lab(T, t, 38.41, 'LESS TIRED', LX, LY, 44)
        bl, bg = a_battery(770, 300, 110, 54, 4, seg(t, 38.25, 38.9))
        L += a_sc(bl, 825, 327, pop(t, 38.19)); drawkit.GOLD.extend(a_sc(bg, 825, 327, pop(t, 38.19)))
    elif t < 41.95:
        a_lab(T, t, 41.0, 'BANDHA', LX, LY, 44)
    else:
        a_lab(T, t, 43.2, 'LIGHTER', 845, LY, 44)
    # bandha: a gold ring at the lower belly, softly squeezing
    if 40.0 <= t < 43.3:
        k = pop(t, 40.0) * (1 - seg(t, 43.05, 43.3))
        bp = (x + (P['hip'][0] * 0.75 + P['neck'][0] * 0.25 + 13) * sc, f + (P['hip'][1] * 0.75 + P['neck'][1] * 0.25) * sc)
        r = (27 + 4 * math.sin(t * 6.5)) * k
        drawkit.GOLD.append(circ(bp[0], bp[1], r, n=22)); DOTS.append((bp[0], bp[1], 6 * k))
    # lighter: gold lift lines under the feet while it hovers, and a feather drifting down
    if 42.25 <= t < 43.0:
        k = seg(t, 42.25, 42.4) * (1 - seg(t, 42.85, 43.0))
        drawkit.GOLD.extend([[(x + dd * sc, F - 6), (x + dd * sc, F - 6 - 22 * k)] for dd in (-10, 2, 14)])
    if t >= 42.3:
        u = t - 42.3
        drawkit.GOLD.extend(a_feather(600 + 22 * math.sin(u * 2.4), 238 + 30 * u, 1.7 * min(1.0, pop(t, 42.3)), 20 + 25 * math.sin(u * 2.4)))
    return L, T

# ================= lines 16-17: feels like yoga, but still slow; find your own mistakes; might not know how to fix them =================
@scene(44.03, 51.20)
def a_yoga(t):
    L, T = [], []
    X = 270; S0 = 2.25
    L += reveal(floor(X - 150, X + 760), seg(t, 44.03, 44.3))
    if t < 46.81:                     # it feels like yoga: seated, calm, a soft gold glow on both sides
        P = a_bob(LOTUS, t, S0, 1.6, 3.0)
        L += fig(P, X, F, S0 * pop(t, 44.03), 'closed')
        if t >= 44.4:
            k = seg(t, 44.4, 44.8) * (1 - seg(t, 46.5, 46.8)); hy = F - 62 * S0
            for i in range(2):
                r = 72 + 22 * i + 4 * math.sin(t * 2.4 + i)
                drawkit.GOLD.extend(reveal([circ(X, hy, r, 145, 215, n=10)], k) + reveal([circ(X, hy, r, -35, 35, n=10)], k))
        if t < 45.63: a_lab(T, t, 44.95, 'YOGA', 560, 232, 48)
    elif t < 49.32:                   # stand up, then look for the mistakes with a lens
        u = ease((t - 46.81) / 0.34); sc = S0 + (SS - S0) * u
        P = mix(LOTUS, STAND, u)
        if t >= 47.15:               # lean in like a detective and scan with the lens
            v = t - 47.15; sw = 4 * math.sin(v * 2.6)
            Q = dict(PEER, hl=(28 + sw, -41), hr=(27 + sw, -42), el=(17 + sw * 0.4, -43), er=(15 + sw * 0.4, -44))
            P = mix(STAND, Q, a_ov(t, 47.15, 0.4))
        P = a_bob(P, t, sc, 1.3)
        L += fig(P, X, F, sc, 'smile_r' if t >= 47.25 else 'smile')
        if t >= 47.3:
            hx, hy = X + P['hl'][0] * sc, F + P['hl'][1] * sc
            g = math.radians(55); r = 30; cx, cy = hx + (r + 20) * math.cos(g), hy + (r + 20) * math.sin(g)
            k = pop(t, 47.3)
            L += a_sc([circ(cx, cy, r, n=26), [(hx, hy), (cx - r * math.cos(g), cy - r * math.sin(g))]], hx, hy, k)
            drawkit.GOLD.extend(a_sc([circ(cx, cy, r * 0.55, 200, 255, n=6)], hx, hy, k))
        a_lab(T, t, 47.6, 'ON YOUR OWN', 650, 232, 42)
    else:                             # and you might not know how to fix them: a kind shrug
        P = a_bob(mix(PEER, SHRUG, a_ov(t, 49.32, 0.45)), t, SS, 1.3)
        L += fig(P, X, F, SS, 'o')
        a_qmark(T, t, 50.0, X + 108, 212, 76)
        a_lab(T, t, 50.45, 'HOW TO FIX?', 650, 232, 42)
    if t >= 45.63:                    # but it's still slow: a snail
        sx = 545 + 30 * (t - 45.63)
        L += a_snail(sx, F, 1.6 * pop(t, 45.63), t)
        if t < 46.81: a_lab(T, t, 46.3, 'SLOW', sx + 4, 270, 44)
    return L, T
