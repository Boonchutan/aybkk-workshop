"""4 layers reel, scenes for lines 29-48 and the tail (layer 4, the call to action), new seconds 100.0-168.67. Writer c_.
TOP band stage between the pyramid windows (100.0-103.10 and 153.29-155.90 own TOP: only the RIGHT column there).
The teacher wears round glasses (the same teacher in every scene); the student is the plain chibi."""
import sys as _sys, __main__ as _mn
if 'drawkit' not in _sys.modules and hasattr(_mn, 'SCN') and hasattr(_mn, 'render'):
    _sys.modules['drawkit'] = _mn          # run as `drawkit.py ...`: share its SCN and GOLD instead of loading a second copy
from drawkit import *
import drawkit, chibi, math

F = TOPF
SS = 1.9                      # standing figures in the TOP band (hair tips stay below the title box)
SM = 1.84                     # standing on a mat (8 px higher), arms overhead in the flows


# ---------------- helpers ----------------
def c_gold(L): drawkit.GOLD.extend(L)
def c_lp(a, b, k): return a + (b - a) * k
def c_eb(x):
    """Ease in, then out with a small (5 %) overshoot."""
    x = cl(x) ** 1.7; c1 = 1.2
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2
def c_ov(t, a, d=0.3): return 0.0 if t <= a else c_eb((t - a) / d)
def c_pop(t, t0, d=0.38): return 0.0 if t < t0 else pop(t, t0, d)
def c_out(t, t1, d=0.25): return 1.0 if t < t1 else max(0.0, 1 - ease((t - t1) / d))
def c_seq(t, keys, d=0.3):
    """keys: [(t, pose, dx[, dur]), ...]; each move starts at its t (eased, small overshoot). Returns pose, dx."""
    P, x = keys[0][1], keys[0][2]
    for k in keys[1:]:
        tk, Q, qx = k[0], k[1], k[2]; dd = k[3] if len(k) > 3 else d
        if t <= tk: break
        u = c_eb((t - tk) / dd); P = mix(P, Q, u); x = x + (qx - x) * u
    return {j: (v[0], min(v[1], 0.0)) for j, v in P.items()}, x
def c_bob(P, t, s, amp=2.0, per=2.6, joints=('neck', 'hc', 'el', 'er', 'hl', 'hr')):
    """Idle breathing: the upper body rises and falls a little (feet and planted hands stay)."""
    b = bob(t, amp, per) / s; Q = dict(P)            # a head without 'hc' follows the neck
    for j in joints:
        if j in Q: Q[j] = (Q[j][0], Q[j][1] - b)
    return Q
def c_sc(L, cx, cy, k, ky=None):
    ky = k if ky is None else ky
    return [[(cx + (x - cx) * k, cy + (y - cy) * ky) for x, y in pl] for pl in L]
def c_rot(L, cx, cy, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return [[(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pl] for pl in L]
def c_lab(T, t, t0, txt, x, y, sz=44, t1=None):
    if t < t0: return
    k = pop(t, t0, 0.32) * (c_out(t, t1, 0.22) if t1 else 1.0)
    if k > 0.05: T.append((txt, x, y, sz * k))
def c_bez(p0, p1, p2, n=24):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
            for u in (i / n for i in range(n + 1))]
def c_dash(pl, dash=16, gap=14):
    out, cur, acc, on = [], [pl[0]], 0.0, True
    for a, b in zip(pl, pl[1:]):
        d = math.dist(a, b); pos = 0.0
        while d - pos > 1e-6:
            lim = dash if on else gap; step = min(lim - acc, d - pos); pos += step; acc += step
            p = (a[0] + (b[0] - a[0]) * pos / d, a[1] + (b[1] - a[1]) * pos / d)
            if on: cur.append(p)
            if acc >= lim - 1e-6:
                if on and len(cur) > 1: out.append(cur)
                on = not on; acc = 0.0; cur = [p]
    if on and len(cur) > 1: out.append(cur)
    return out
def c_clip(pl, cx, cy, r):
    """Parts of a polyline outside the circle (cx, cy, r): a limb passing behind the head."""
    out, cur = [], []
    for a, b in zip(pl, pl[1:]):
        n = max(2, int(math.dist(a, b) / 3))
        for i in range(n + (1 if b is pl[-1] else 0)):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            if math.dist(p, (cx, cy)) > r: cur.append(p)
            elif cur:
                if len(cur) > 1: out.append(cur)
                cur = []
    if len(cur) > 1: out.append(cur)
    return out
def c_headR(P, x, f, s, rot=0.0, piv=None):
    """The head centre in canvas px and a mapper R(px, py) from head units (as chibi.fig draws the face) to canvas px."""
    (hcx, hcy), (ux, uy) = headc(P)
    if rot:
        px, py = piv or (0, -40); a = math.radians(rot); c, si = math.cos(a), math.sin(a)
        hcx, hcy = px + (hcx - px) * c - (hcy - py) * si, py + (hcx - px) * si + (hcy - py) * c
        ux, uy = ux * c - uy * si, ux * si + uy * c
    ang = math.atan2(ux, -uy)
    R = lambda qx, qy: (x + (hcx + qx * math.cos(ang) - qy * math.sin(ang)) * s, f + (hcy + qx * math.sin(ang) + qy * math.cos(ang)) * s)
    return (x + hcx * s, f + hcy * s), R
def c_cubic(p0, p1, p2, p3, n=24):
    return [tuple((1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * c + u ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3)) for u in (i / n for i in range(n + 1))]
def c_fig(P, x, f, s, face='smile', flip=False, rot=0.0, piv=None, arch=0.0, rh=None, behind=(), specs=False, brows=False, spine=None):
    """chibi.fig plus: flip (face left, mirrored around x), arch (the spine bulging forward), rh (a smaller head for a floor asana),
    behind (limbs 'kl', 'kr', 'el', 'er' that pass behind the head), specs (the teacher's round glasses), brows (kind effort brows)."""
    if s < 0.02: return []
    n1, n2 = len(FILLS), len(DOTS)
    o = chibi.RH
    if rh: chibi.RH = rh
    try:
        side = face.endswith('_r'); mood = face[:-2] if side else face
        L = fig(P, x, f, s, 'none' if specs else face, rot, piv)
        if specs or brows:
            _, R = c_headR(P, x, f, s, rot, piv)
            e0, e1 = (3, 13) if side else (-8, 8)
        if specs:                       # the teacher: round glasses, the eyes inside the lenses
            rr = 8.6; ex = (-1.5, 17.0) if side else (-10.2, 10.2); ey = -2
            L += [circ(*R(ex[0], ey), rr * s * (0.8 if side else 1), n=20), circ(*R(ex[1], ey), rr * s * (0.86 if side else 1), n=20)]
            shut = mood == 'closed' or (BLINK[0] and mood in ('smile', 'calm', 'o'))
            for e in ex:
                if shut: L.append([R(e - 4, ey), R(e, ey + 2), R(e + 4, ey)])
                else: c = R(e, ey); DOTS.append((c[0], c[1], 2.8 * s))
            mx = 8 if side else 0
            if mood in ('smile', 'closed'): L.append([R(mx - 6, 11), R(mx - 3, 14), R(mx + 3, 14), R(mx + 6, 11)])
            elif mood == 'o': L.append(circ(*R(mx, 13), 3.5 * s, n=10))
            else: L.append([R(mx - 4, 12), R(mx + 4, 12)])
        if brows: L += [[R(e0 - 5, -10), R(e0 + 3, -14)], [R(e1 - 3, -14), R(e1 + 5, -10)]]
    finally: chibi.RH = o
    if behind:
        hx, hy, hr = FILLS[n1]; idx = {'el': 1, 'er': 2, 'kl': 3, 'kr': 4}
        for j in sorted((idx[b] for b in behind), reverse=True):
            L[j:j + 1] = c_clip(L[j], hx, hy, hr + LW / 2 + 1)
    if spine:                                        # a backbend: the spine as a cubic, rising from the hip and coming down to the neck
        (ax, ay), (bx, by) = L[0][0], L[0][-1]; (c1x, c1y), (c2x, c2y) = spine
        L[0] = c_cubic((ax, ay), (ax + c1x * s, ay + c1y * s), (bx + c2x * s, by + c2y * s), (bx, by), 24); sh = L[0][20]
        L[1][0] = sh; L[2][0] = sh
    if arch:
        (ax, ay), (bx, by) = L[0][0], L[0][-1]; dx, dy = bx - ax, by - ay; ln = math.hypot(dx, dy) or 1
        c = ((ax + bx) / 2 - dy / ln * arch * s * 2, (ay + by) / 2 + dx / ln * arch * s * 2)
        L[0] = c_bez((ax, ay), c, (bx, by), 20); sh = L[0][17]
        L[1][0] = sh; L[2][0] = sh
    if flip:
        L = [[(2 * x - px, py) for px, py in pl] for pl in L]
        for i in range(n1, len(FILLS)): a, b, r = FILLS[i]; FILLS[i] = (2 * x - a, b, r)
        for i in range(n2, len(DOTS)): a, b, r = DOTS[i]; DOTS[i] = (2 * x - a, b, r)
    return L
def c_pt(P, j, x, f, s, flip=False):
    px, py = P[j] if j in P else headc(P)[0]
    return (x - px * s if flip else x + px * s, f + py * s)


# ---------------- poses (figure units, base at (0, 0), y up is negative; profile poses face right) ----------------
RHA = 20                      # head radius for floor asanas (the full chibi head would hide the shape)
SAMA = dict(hip=(0, -28), neck=(1, -55), el=(3, -42), hl=(5, -30), er=(2, -42), hr=(4, -30), kl=(2, -14), fl=(3, 0), kr=(-1, -14), fr=(-1, 0))
WALK_A = dict(hip=(0, -28), neck=(2, -55), el=(8, -43), hl=(14, -34), er=(-5, -43), hr=(-10, -35), kl=(7, -14), fl=(13, 0), kr=(-5, -14), fr=(-13, 0))
WALK_B = dict(WALK_A, el=(-5, -43), hl=(-10, -35), er=(8, -43), hr=(14, -34), kl=(-5, -14), fl=(-13, 0), kr=(7, -14), fr=(13, 0))
WAVE = dict(STAND, er=(21, -55))
HOLD = dict(STAND, el=(-15, -44), hl=(-28, -38), er=(15, -44), hr=(28, -38))           # arms out to hold hands with the neighbours
CHEER = dict(STAND, el=(-21, -60), hl=(-34, -73), er=(21, -60), hr=(34, -73))
PRAY_S = dict(SAMA, el=(10, -40), hl=(12, -48), er=(11, -40), hr=(13, -48))
UPH_S = dict(SAMA, el=(5, -63), hl=(7, -77), er=(6, -63), hr=(8, -77))                 # Urdhva Hastasana, side view
FOLD_S = dict(hip=(-3, -28), neck=(14, -16), hc=(18, 6 - 30), el=(16, -10), hl=(17, 0), er=(17, -10), hr=(18, 0), kl=(-1, -14), fl=(0, 0), kr=(-2, -14), fr=(-1, 0))
HALF_S = dict(hip=(-2, -28), neck=(22, -34), el=(18, -22), hl=(17, -11), er=(19, -22), hr=(18, -11), kl=(0, -14), fl=(0, 0), kr=(-2, -14), fr=(-1, 0))
STUCK_S = dict(hip=(-2, -28), neck=(20, -38), el=(22, -27), hl=(24, -17), er=(23, -27), hr=(25, -17), kl=(0, -14), fl=(0, 0), kr=(-2, -14), fr=(-1, 0))
LOOK_T = dict(SAMA, el=(-6, -43), hl=(4, -46), er=(10, -46), hr=(13, -52))             # teacher: one hand at the chin, watching
POINT_T = dict(SAMA, el=(-4, -42), hl=(2, -31), er=(13, -48), hr=(27, -50))
SEAT_F = dict(hip=(0, -10), neck=(0, -44), kl=(-22, -7), fl=(4, -3), kr=(22, -7), fr=(-4, -3), el=(-14, -30), hl=(-18, -16), er=(14, -30), hr=(18, -16))
UHP_S = dict(hip=(0, -28), neck=(1, -55), el=(-6, -42), hl=(-5, -31), er=(10, -43), hr=(26, -30), kl=(2, -14), fl=(3, 0), kr=(14, -27), fr=(28, -29))
SQ_S = dict(hip=(-6, -17), neck=(6, -43), el=(14, -32), hl=(24, -30), er=(13, -31), hr=(23, -29), kl=(9, -14), fl=(1, 0), kr=(8, -13), fr=(0, 0))
SLUMP_S = dict(SAMA, neck=(5, -52), hc=(16, -74), el=(6, -40), hl=(8, -29), er=(7, -40), hr=(9, -29))
TAKE_S = dict(SAMA, el=(9, -44), hl=(22, -47), er=(8, -43), hr=(21, -46))            # a hand out, taking a note
READ_S = dict(SAMA, hc=(4, -80), el=(10, -44), hl=(19, -52), er=(9, -43), hr=(18, -51))
GIVE_T = dict(SAMA, el=(10, -45), hl=(25, -49), er=(4, -42), hr=(6, -31))
THROW_B = dict(SAMA, el=(-9, -49), hl=(-20, -58), er=(6, -43), hr=(15, -40))
THROW_F = dict(SAMA, el=(12, -50), hl=(27, -55), er=(6, -43), hr=(14, -39))
LENS_T = dict(hip=(0, -28), neck=(4, -54), hc=(14, -77), el=(14, -45), hl=(27, -43), er=(5, -42), hr=(7, -31), kl=(2, -14), fl=(3, 0), kr=(-1, -14), fr=(-1, 0))
ASSIST_T = dict(hip=(0, -28), neck=(6, -54), hc=(16, -76), el=(21, -46), hl=(38, -38), er=(20, -45), hr=(37, -37), kl=(2, -14), fl=(3, 0), kr=(-2, -14), fr=(-2, 0))
ARMS_OUT = dict(STAND, el=(-20, -54), hl=(-33, -60), er=(20, -54), hr=(33, -60))   # arms out: the upper arms light gold for 'shoulders'
# Kapotasana (kneeling backbend, hands catch the heels): floor-asana proportions (longer limbs, small head), knees right, heels left
RHK = 15
KNEE_K = dict(hip=(32, -32), neck=(32, -63), kl=(32, -2), fl=(8, -6), kr=(30, -2), fr=(6, -6), el=(39, -52), hl=(42, -60), er=(40, -51), hr=(43, -59))
KAPO_MID_K = dict(hip=(35, -32), neck=(10, -48), hc=(-4, -52), kl=(32, -2), fl=(8, -6), kr=(30, -2), fr=(6, -6), el=(-2, -50), hl=(-14, -40), er=(0, -49), hr=(-12, -39))
KAPO_K = dict(hip=(32, -30), neck=(0, -22), hc=(-15, -21), kl=(32, -2), fl=(8, -6), kr=(30, -2), fr=(6, -6), el=(4, -3), hl=(9, -7), er=(5, -3), hr=(10, -7))
SPINE_K = (((0, -10), (0, 10)), ((-1, -22), (8, -16)), ((0, -28), (0, -32)))       # cubic spine handles: upright, half-way, full
# Bakasana (crow): hands on the floor, knees on the upper arms, feet off the floor; jumped into from Downward Dog
RHB = 15
DOG_K = dict(hip=(-6, -52), neck=(22, -26), hc=(33, -17), el=(26, -12), hl=(30, 0), er=(27, -12), hr=(32, 0), kl=(-18, -26), fl=(-30, 0), kr=(-17, -26), fr=(-28, 0))
DOGBENT_K = dict(hip=(-4, -46), neck=(22, -26), hc=(33, -17), el=(26, -12), hl=(30, 0), er=(27, -12), hr=(32, 0), kl=(-6, -22), fl=(-26, 0), kr=(-5, -22), fr=(-24, 0))
FLY_K = dict(hip=(4, -58), neck=(36, -36), hc=(50, -37), el=(24, -12), hl=(30, 0), er=(25, -12), hr=(32, 0), kl=(22, -40), fl=(0, -50), kr=(23, -39), fr=(1, -49))
BAKA_K = dict(hip=(4, -46), neck=(40, -34), hc=(52, -38), el=(24, -12), hl=(30, 0), er=(25, -12), hr=(32, 0), kl=(30, -25), fl=(6, -28), kr=(31, -24), fr=(7, -27))
BAKAHI_K = dict(BAKA_K, hip=(6, -51), neck=(40, -36), hc=(52, -40), kl=(30, -26), fl=(6, -33), kr=(31, -25), fr=(7, -32))
SQ_K = dict(hip=(2, -22), neck=(38, -32), hc=(51, -36), el=(24, -12), hl=(30, 0), er=(25, -12), hr=(32, 0), kl=(24, -28), fl=(10, 0), kr=(25, -27), fr=(11, 0))
# Eka Pada Sirsasana (leg behind the head), front view
RHE = 17
EPS_UP = dict(SEAT_F, kr=(26, -38), fr=(22, -60), el=(10, -32), hl=(20, -40), er=(16, -36), hr=(22, -52))
EPS = dict(SEAT_F, neck=(0, -41), kr=(30, -50), fr=(-34, -60), el=(10, -33), hl=(22, -45), er=(16, -40), hr=(26, -49))
EPS_LIFT = dict(EPS, neck=(0, -47), kr=(30, -52), fr=(-34, -65), el=(10, -36), hl=(22, -49), er=(16, -42), hr=(26, -52))
EPS_PRAY = dict(EPS_LIFT, el=(-13, -32), hl=(0, -39), er=(13, -32), hr=(0, -39))


# ---------------- props ----------------
def c_cycle(t, t0, poses, step, frac=0.72):
    """Loop through poses, one move every step seconds (eased with a small overshoot, then a short hold)."""
    if t <= t0: return poses[0]
    u = (t - t0) / step; n = len(poses) - 1; i = int(u) % n; k = u - int(u)
    P = mix(poses[i], poses[i + 1], c_eb(min(1.0, k / frac)))
    return {j: (v[0], min(v[1], 0.0)) for j, v in P.items()}
SUN = [SAMA, UPH_S, FOLD_S, HALF_S, FOLD_S, UPH_S, SAMA]
def c_walk(t, ta, tb, x0, x1, s, stride=22.0):
    """Walk from x0 to x1 (facing the way it goes when drawn with flip for x1 < x0): eased travel, steps locked to the distance."""
    k = seg(t, ta, tb); x = c_lp(x0, x1, k); u = abs(x - x0) / (stride * s)
    q = u % 2; q = q if q < 1 else 2 - q
    P = mix(WALK_A, WALK_B, ease(q))
    w = cl(min((t - ta) / 0.16, (tb - t) / 0.2)) if ta < t < tb else 0.0
    return mix(SAMA, P, w), x, -3 * abs(math.sin(math.pi * u)) * w
def c_wave(P, t, t0, arm='r', per=0.62):
    k = osc(t - t0, per); a = math.radians(22 + 36 * k); Q = dict(P)
    if arm == 'r': Q['er'] = (22, -50); Q['hr'] = (22 + 18 * math.sin(a), -50 - 18 * math.cos(a))
    else: Q['el'] = (-22, -50); Q['hl'] = (-22 - 18 * math.sin(a), -50 - 18 * math.cos(a))
    return Q
def c_spark(cx, cy, r, t, t0, k=1.0):
    """A gold four-point sparkle that pops and twinkles."""
    q = c_pop(t, t0) * k
    if q <= 0.05: return []
    rr = r * q * (1 + 0.1 * math.sin((t - t0) * 9)); rot = 8 * math.sin((t - t0) * 3)
    pts = [(cx + (rr if i % 2 == 0 else rr * 0.38) * math.cos(math.radians(rot - 90 + i * 45)), cy + (rr if i % 2 == 0 else rr * 0.38) * math.sin(math.radians(rot - 90 + i * 45))) for i in range(9)]
    c_gold([[(cx, cy - rr * 0.6), (cx, cy + rr * 0.6)], [(cx - rr * 0.6, cy), (cx + rr * 0.6, cy)]])
    return [pts]
def c_arc_arrow(cx, cy, rx, ry, a0, a1, hd=16):
    n = 28; pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    a, b = pts[-1], pts[-3]; g = math.atan2(a[1] - b[1], a[0] - b[0])
    return [pts, [(a[0] - hd * math.cos(g - 0.5), a[1] - hd * math.sin(g - 0.5)), a, (a[0] - hd * math.cos(g + 0.5), a[1] - hd * math.sin(g + 0.5))]]
def c_drop(x, y, r=10):
    """A sweat drop: a white teardrop with an ink outline, point up."""
    FILLS.append((x, y, r * 0.98))
    return [circ(x, y, r, -30, 210, n=16) + [(x, y - r * 2.1)] + [(x + r * math.cos(math.radians(-30)), y + r * math.sin(math.radians(-30)))]]
def c_knot(cx, cy, r, t, ang=90.0, loops=3):
    """What keeps you stuck: a tight coil (a looping line) centred at (cx, cy) along angle ang, twitching a little."""
    rr = r * 0.62; k = r * 0.135 * (1 + 0.06 * math.sin(t * 9)); n = loops * 2 * math.pi + math.pi; pts = []
    g = math.radians(ang); c, si = math.cos(g), math.sin(g)
    for i in range(int(loops * 22) + 12):
        u = i / (int(loops * 22) + 11) * n; ax = k * (u - n / 2) - rr * math.sin(u); ay = rr * math.cos(u)
        pts.append((cx + ax * c - ay * si, cy + ax * si + ay * c))
    return [pts]
def c_lens(hand, cen, r):
    """A magnifying lens held at hand, centred at cen."""
    g = math.atan2(hand[1] - cen[1], hand[0] - cen[0]); e = (cen[0] + r * math.cos(g), cen[1] + r * math.sin(g))
    return [circ(cen[0], cen[1], r, n=26), [hand, e]]
def c_house(cx, wall_y, w, apex, f=F, dh=92, dw=34):
    x0, x1 = cx - w / 2, cx + w / 2
    L = [[(x0, f), (x0, wall_y), (x1, wall_y), (x1, f)], [(x0 - 24, wall_y + 8), (cx, apex), (x1 + 24, wall_y + 8)]]
    if dh: L.append([(cx - dw, f), (cx - dw, f - dh), (cx + dw, f - dh), (cx + dw, f)])
    return L
def c_map(x0, y0, x1, y1):
    """A folded paper map: three panels with zig-zag edges and one winding road."""
    xa, xb = x0 + (x1 - x0) / 3, x0 + 2 * (x1 - x0) / 3; d = 12
    L = [[(x0, y0 + d), (xa, y0), (xb, y0 + d), (x1, y0), (x1, y1 - d), (xb, y1), (xa, y1 - d), (x0, y1), (x0, y0 + d)],
         [(xa, y0), (xa, y1 - d)], [(xb, y0 + d), (xb, y1)]]
    return L
def c_plane(cx, cy, s, ang):
    top = [(-52, -12), (36, -12)] + [(40 + 12 * math.cos(math.radians(a)), 12 * math.sin(math.radians(a))) for a in range(-90, 91, 30)] + [(36, 12), (-42, 12), (-58, -12), (-52, -12)]
    P = [top, [(-46, -12), (-60, -36), (-48, -36), (-30, -12)], [(-6, 2), (-24, 30), (-10, 30), (14, 2)]]
    L = c_rot([[(cx + x * s, cy + y * s) for x, y in pl] for pl in P], cx, cy, ang)
    a = math.radians(ang)
    for wx in (-22, -8, 6, 20):
        DOTS.append((cx + (wx * math.cos(a) + 3 * math.sin(a)) * s, cy + (wx * math.sin(a) - 3 * math.cos(a)) * s, 3.4 * s))
    return L
def c_pin(cx, tip_y, s=1.0):
    """A map pin: a round head that narrows to the tip at (cx, tip_y), a gold dot in the head."""
    hy = tip_y - 46 * s; r = 23 * s
    pts = [(cx, tip_y)] + [(cx + r * math.cos(math.radians(a)), hy + r * math.sin(math.radians(a))) for a in range(145, 396, 10)] + [(cx, tip_y)]
    FILLS.append((cx, hy, r * 0.95))
    c_gold([circ(cx, hy, 4 * s, n=8)])
    return [pts]
def c_clock(cx, cy, r, ang):
    L = [circ(cx, cy, r, n=36)]
    for i in range(4):
        a = math.radians(i * 90); L.append([(cx + r * 0.72 * math.cos(a), cy + r * 0.72 * math.sin(a)), (cx + r * 0.84 * math.cos(a), cy + r * 0.84 * math.sin(a))])
    a = math.radians(ang - 90); L.append([(cx, cy), (cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a))])
    DOTS.append((cx, cy, 7))
    return L
def c_cloud(cx, cy, rx, ry):
    return [[(cx + rx * (1 + 0.09 * math.cos(7 * a)) * math.cos(a), cy + ry * (1 + 0.09 * math.cos(7 * a)) * math.sin(a)) for a in (i / 70 * 2 * math.pi for i in range(71))]]
def c_target(cx, cy, r):
    return [circ(cx, cy, r, n=40), circ(cx, cy, r * 0.64, n=32), circ(cx, cy, r * 0.3, n=20)]
def c_week(t, t0, xs, cy, bw, ticks, letters=None, lsz=34, ldy=64):
    """Seven day boxes popping in from t0; ticks: {index: time} for the gold ticks. Letters by day index (drawkit.WEEK: Chinese with ZH=1)."""
    L, T = [], []
    for i, ch in enumerate(letters or drawkit.WEEK):
        ti = t0 + 0.045 * i
        if t < ti: continue
        cx = xs[i]; k = pop(t, ti, 0.3)
        L += c_sc(box(cx - bw / 2, cy - bw / 2, cx + bw / 2, cy + bw / 2), cx, cy, k)
        T.append((ch, cx, cy - ldy * k, lsz * k))
        if i in ticks and t >= ticks[i]:
            c_gold(c_sc(check(cx, cy, bw / 40), cx, cy, pop(t, ticks[i], 0.3)))
    return L, T


# ================= 29 (pyramid window, RIGHT column): 'The layer four: the one-on-one deep layer.' =================
@scene(100.0, 103.10)
def c_s29(t):
    L, T = [], []
    fl = 770; s = 1.6
    L += reveal([[(772, fl), (1046, fl)]], seg(t, 101.45, 101.75))
    if t >= 101.5:                                   # 'one': the student
        L += c_fig(c_bob(SAMA, t, s), 836, fl, s * c_pop(t, 101.5), 'smile_r')
    if t >= 102.12:                                  # 'one': the teacher, facing the student; on 'deep' a guiding hand
        P = mix(SAMA, POINT_T, c_ov(t, 102.42, 0.35))
        L += c_fig(c_bob(P, t + 0.8, s), 962, fl, s * c_pop(t, 102.12), 'smile_r', flip=True, specs=True)
    if t >= 102.5: L += c_spark(899, 560, 26, t, 102.5)
    return L, T


# ================= 30: 'regular practice at a small shala all year round, with local students' =================
C30X = (205, 320, 435)
@scene(103.44, 108.19)
def c_s30(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 103.44, 103.7))
    k = c_pop(t, 103.55)
    if k: L += c_sc([[(88, F), (88, 262)], [(552, F), (552, 262)], [(64, 272), (320, 180), (576, 272)]], 320, F, k)
    if t >= 105.08: c_lab(T, t, 105.08, 'SHALA', 320, 238, 36)
    for i, x in enumerate(C30X):                     # three students practise together (sun salutation), then wave on 'local students'
        t0 = 103.72 + 0.1 * i
        if t < t0: continue
        L += mat(x - 46, x + 46)
        P = c_cycle(t, 104.0, SUN, 0.42)
        tw = 107.28 + 0.06 * i
        if t >= tw - 0.3:
            Q = c_wave(STAND, t, tw + 0.25) if t > tw + 0.25 else STAND
            P = mix(P, Q, c_ov(t, tw - 0.3, 0.4))
        face = 'smile' if t >= tw - 0.12 else 'smile_r'
        L += c_fig(c_bob(P, t + i * 0.6, 1.12, 1.2), x, F - 8, 1.12 * c_pop(t, t0), face)
    # all year round: a wall calendar, its 12 months fill with gold
    kc = c_pop(t, 105.55)
    if kc:
        cx, cy, w, h = 830, 296, 270, 184; x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2; hb = y0 + 42
        C = box(x0, y0, x1, y1) + [[(x0, hb), (x1, hb)], [(cx - 112, y0 - 14), (cx - 112, y0 + 12)], [(cx + 112, y0 - 14), (cx + 112, y0 + 12)]]
        L += c_sc(C, cx, cy, kc)
        for j in range(12):
            px = x0 + w / 8 + (j % 4) * w / 4; py = hb + (y1 - hb) / 6 + (j // 4) * (y1 - hb) / 3
            px, py = cx + (px - cx) * kc, cy + (py - cy) * kc
            tj = 106.18 + 0.065 * j
            if t >= tj: c_gold([circ(px, py, 7 * min(1.0, pop(t, tj, 0.25)), n=10)])
            else: DOTS.append((px, py, 5 * kc))
        if t >= 106.16: c_lab(T, t, 106.16, 'ALL YEAR', cx, y0 + 22, 34)
    return L, T


# ================= 31: 'You practice five or six days a week.' =================
@scene(108.19, 110.34)
def c_s31(t):
    L, T = [], []
    X = 175
    L += reveal(mat(85, 265), seg(t, 108.19, 108.4))
    L += c_fig(c_bob(c_cycle(t, 108.4, SUN, 0.4), t, SM, 1.3), X, F - 8, SM * c_pop(t, 108.19), 'smile_r')
    ticks = {i: 108.72 + 0.075 * i for i in range(5)}; ticks[6] = 109.32       # Mon-Fri on 'five', Sunday on 'six'; Saturday rests
    Lw, Tw = c_week(t, 108.24, [400 + 94 * i for i in range(7)], 300, 76, ticks)
    L += Lw; T += Tw
    c_lab(T, t, 109.5, '5-6 DAYS A WEEK', 682, 372, 34)
    return L, T


# ================= 32: 'Teachers who have taught there many years, building a community of local Ashtanga students.' =================
C32_T = [113.52, 113.96, 114.56, 115.06]
@scene(110.34, 116.19)
def c_s32(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 110.34, 110.6))
    s_t, s_s = SS, 1.7
    hold_t = dict(STAND, el=(-15, -44), hl=(-28, -35), er=(15, -44), hr=(28, -35))
    hold_s = dict(STAND, el=(-15, -46), hl=(-28, -38), er=(15, -46), hr=(28, -38))
    sway = 2.2 * math.sin((t - 115.6) * 2.4) * seg(t, 115.6, 115.9) if t > 115.6 else 0.0
    # the teacher: waves hello, then holds hands with the students
    P = STAND
    if t > 110.62: P = mix(P, c_wave(STAND, t, 110.75), c_ov(t, 110.62, 0.3) * (1 - seg(t, 111.45, 111.7)))
    P = mix(P, hold_t, c_ov(t, 113.42, 0.35))
    L += c_fig(c_bob(P, t, s_t), 540, F, s_t * c_pop(t, 110.42), 'smile', specs=True, rot=sway, piv=(0, 0))
    c_lab(T, t, 110.6, 'TEACHER', 245, 232, 44, 111.5)
    # many years: a tree grows beside the shala path, gold fruit appear; it bows out for the community
    ko = c_out(t, 113.22, 0.3)
    if t >= 111.66 and ko > 0:
        L += c_sc(reveal([[(835, F), (835, 268)], [(835, 330), (802, 298)], [(835, 312), (868, 284)]], seg(t, 111.66, 112.2)), 835, F, ko)
        kc = c_pop(t, 112.1) * ko
        if kc > 0.05:
            L += c_sc(c_cloud(835, 240, 82, 62), 835, 300, kc)
            for j, (fx, fy) in enumerate(((800, 222), (868, 232), (826, 262), (856, 204), (810, 196))):
                tj = 112.45 + 0.13 * j
                if t >= tj: c_gold(c_sc([circ(fx, fy, 5 * min(1.0, pop(t, tj, 0.25)), n=10)], 835, 300, kc))
    c_lab(T, t, 112.28, 'MANY YEARS', 245, 232, 44, 113.22)
    # building a community: students arrive in pairs and hold hands with the teacher and each other
    xs = []
    for j, tj in enumerate(C32_T):
        if t < tj: continue
        for sd in (-1, 1):
            x = 540 + sd * (100.6 + 95.2 * j); xs.append((x, tj))
            Q = c_bob(hold_s, t + j * 0.5 + (0.3 if sd > 0 else 0), s_s, 1.4)
            L += c_fig(Q, x, F, s_s * c_pop(t, tj + 0.05 * (sd > 0)), 'smile', rot=sway, piv=(0, 0))
    joins = []
    for x, tj in xs:
        for sd in (-1, 1):
            jx = x + sd * 47.6
            if abs(jx - (540 - 53.2)) < 4 or abs(jx - (540 + 53.2)) < 4 or any(abs(jx - (x2 - sd * 47.6)) < 4 for x2, _ in xs if x2 != x):
                joins.append((jx, tj))
    for jx, tj in joins:
        if t >= tj + 0.28: c_gold([circ(jx, F - 65, 3.5 * min(1.0, pop(t, tj + 0.28, 0.25)), n=8)])
    return L, T


# ================= 33-34: 'The teacher watches how you move and breathe through the practice
#                           and helps find what keeps you stuck in one place.' =================
C33K = [(116.19, SAMA, 0), (116.42, UPH_S, 0, 0.36), (116.9, FOLD_S, 0, 0.4), (117.42, HALF_S, 0, 0.3), (117.72, UPH_S, 0, 0.42),
        (118.7, PRAY_S, 0, 0.5), (119.35, STUCK_S, 0, 0.45)]
@scene(116.19, 122.28)
def c_s33(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 116.19, 116.45)) + reveal(mat(440, 700), seg(t, 116.25, 116.5))
    SX = 575
    # the student: a short flow, a breath, then a fold that stops halfway (stuck), wobbling a little
    P, _ = c_seq(t, C33K)
    rot = 0.0
    if t > 119.8:
        rot = 2.2 * math.sin((t - 119.8) * 6.0) * seg(t, 119.8, 120.0)
    P = c_bob(P, t, SM, 1.3)
    face = 'puff_r' if t > 119.6 else 'smile_r'
    L += c_fig(P, SX, F - 8, SM * c_pop(t, 116.22), face, rot=rot, piv=(0, 0), brows=t > 119.75)
    hc = c_pt(P, 'hc', SX, F - 8, SM)
    if 117.8 <= t < 118.3:                           # move: a gold arc along the arms' sweep
        k = seg(t, 117.8, 118.05) * (1 - seg(t, 118.12, 118.3))
        c_gold(reveal(c_arc_arrow(SX + 4, F - 8 - 47 * SM, 92, 92, 52, -38), k))
    if 118.22 <= t < 119.5:                          # breathe: a gold wave out of the nose
        k = seg(t, 118.22, 118.5) * (1 - seg(t, 119.25, 119.5))
        ln = (70 + 30 * math.sin((t - 118.2) * 3.2)) * k
        c_gold(wave(hc[0] + RH * SM + 8, hc[1] + 12, hc[0] + RH * SM + 8 + ln, ph=-t * 9, amp=8, cyc=1.4 + ln / 120))
    if t > 120.25: L += c_drop(SX + 112, F - 8 - 84 * SM + 30 * ((t - 120.25) % 1.2) / 1.2, 9 * min(1.0, pop(t, 120.25)))
    c_lab(T, t, 117.46, 'MOVE', 880, 228, 44, 118.18)
    c_lab(T, t, 118.26, 'BREATHE', 880, 228, 44, 119.3)
    # the teacher: watches with a hand at the chin, then walks over with a lens and finds the knot
    if t < 119.48: Q, x, lift = c_bob(LOOK_T, t, SS), 170, 0.0
    else:
        Q, x, lift = c_walk(t, 119.48, 120.2, 170, 372, SS)
        Q = mix(Q, LENS_T, c_ov(t, 120.12, 0.35))
        Q = c_bob(Q, t, SS)
    L += c_fig(Q, x, F + lift, SS * c_pop(t, 116.3), 'calm_r' if t < 119.6 else 'smile_r', specs=True)
    if 116.64 <= t < 119.62:                         # the teacher's look: a gold dashed line that keeps moving
        k = seg(t, 116.64, 116.95) * (1 - seg(t, 119.35, 119.6))
        e = c_pt(LOOK_T, 'hc', 170, F, SS); a0 = (e[0] + 56, e[1] + 4); a1 = (SX - 40, F - 8 - 52 * SM)
        if k > 0.05: c_gold(c_dash([a0, (c_lp(a0[0], a1[0], k), c_lp(a0[1], a1[1], k))], 14, 14))
    kn = (SX - 26, F - 8 - 21 * SM)
    if t >= 120.0:                                   # the knot: ink, then gold once the teacher's lens finds it
        kk = c_pop(t, 120.0); kq = c_knot(kn[0], kn[1], 26, t)
        if t < 120.45: L += c_sc(kq, kn[0], kn[1], kk)
        else: c_gold(c_sc(kq, kn[0], kn[1], 1 + 0.12 * math.sin(math.pi * cl((t - 120.45) / 0.3))))
    if t >= 120.2:
        hand = c_pt(Q, 'hl', x, F + lift, SS)
        kl_ = min(1.0, c_pop(t, 120.2))
        L += c_sc(c_lens(hand, kn, 34), hand[0], hand[1], kl_)
    if t >= 121.24: L += c_spark(kn[0] - 30, kn[1] - 84, 20, t, 121.24)
    c_lab(T, t, 120.45, 'FOUND IT', 880, 228, 44)
    return L, T


# ================= 35: 'So you never skip past an asana that isn't complete.' =================
@scene(122.28, 125.68)
def c_s35(t):
    L, T = [], []
    st = [(40, 395), (240, 395), (240, 355), (440, 355), (440, 315), (640, 315), (640, 275), (840, 275), (840, 235), (1040, 235), (1040, 395)]
    L += reveal([st], seg(t, 122.28, 122.62)) + reveal(floor(40, 1040), seg(t, 122.28, 122.5))
    X, fl, s = 340, 355, 1.55
    keys = [(122.28, SAMA, 0), (122.86, SQ_S, 0, 0.26), (123.36, SAMA, 0, 0.3), (123.9, UHP_S, 0, 0.42)]
    P, _ = c_seq(t, keys)
    rot = 0.0
    if t > 124.3:                                    # the asana is not complete yet: a kind wobble on the standing foot
        rot = 4.5 * math.sin((t - 124.3) * 2 * math.pi * 1.1) * seg(t, 124.3, 124.6)
    P = c_bob(P, t, s, 1.2)
    face = 'puff_r' if t > 124.3 else 'smile_r'
    L += c_fig(P, X, fl, s * c_pop(t, 122.32), face, rot=rot, piv=(3, 0), brows=t > 124.3)
    # skip past: a dashed jump over the next step, crossed out
    p0, p1, p2 = (395, 300), (560, 150), (735, 262)
    kd = seg(t, 122.9, 123.3) * c_out(t, 124.0, 0.3)
    if kd > 0.02:
        path = c_bez(p0, p1, p2, 30); path = path[:max(2, int(len(path) * seg(t, 122.9, 123.3)))]
        g = c_dash(path, 14, 12)
        if seg(t, 122.9, 123.3) > 0.95:
            a, b = path[-1], path[-3]; an = math.atan2(a[1] - b[1], a[0] - b[0])
            g.append([(a[0] - 16 * math.cos(an - 0.55), a[1] - 16 * math.sin(an - 0.55)), a, (a[0] - 16 * math.cos(an + 0.55), a[1] - 16 * math.sin(an + 0.55))])
        c_gold(c_sc(g, 560, 230, c_out(t, 124.0, 0.3)))
    kx = c_pop(t, 123.2) * c_out(t, 124.0, 0.3)
    if kx > 0.05: L += c_sc([[(538, 196), (582, 240)], [(582, 196), (538, 240)]], 560, 218, kx)
    c_lab(T, t, 123.25, 'NOT YET', 840, 322, 40)
    # the asana that isn't complete: a gold bar that fills only part of the way
    kb = c_pop(t, 124.2)
    if kb:
        L += c_sc(box(66, 272, 214, 304), 140, 288, kb)
        lev = 0.68 * seg(t, 124.45, 125.15)
        if lev > 0.02: c_gold(c_sc([[(80, 288), (80 + 120 * lev, 288)]], 140, 288, kb))
    return L, T


# ================= 36: 'You always work on what you need right now.' =================
@scene(125.68, 127.96)
def c_s36(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 125.68, 125.9))
    X = 230; TX, TY, TR = 800, 282, 92; hit = 127.18
    keys = [(125.68, SAMA, 0), (126.3, THROW_B, 0, 0.36), (126.88, THROW_F, 0, 0.16), (127.4, CHEER_S, 0, 0.35)]
    P, _ = c_seq(t, keys)
    P = c_bob(P, t, SS)
    L += c_fig(P, X, F, SS * c_pop(t, 125.7), 'smile_r')
    # the target: wobbles when hit; a gold centre
    kt = c_pop(t, 125.8)
    if kt:
        wob = 1 + 0.05 * math.sin((t - hit) * 26) * math.exp(-(t - hit) * 5) if t > hit else 1.0
        L += c_sc(c_target(TX, TY, TR) + [[(TX - 40, TY + TR - 8), (TX - 62, F)], [(TX + 40, TY + TR - 8), (TX + 62, F)]], TX, F, kt)
        c_gold(c_sc([circ(TX, TY, 9 * wob, n=12)], TX, F, kt))
        L[-5:-2] = c_sc(L[-5:-2], TX, TY, wob)
    # the dart: held, thrown on an arc, stuck in the centre
    hand = c_pt(P, 'hl', X, F, SS)
    if t < 126.95:
        if t > 125.9:
            an = math.radians(-20 if t < 126.6 else -5)
            tip = (hand[0] + 40 * math.cos(an), hand[1] + 40 * math.sin(an)); tl = (hand[0] - 14 * math.cos(an), hand[1] - 14 * math.sin(an))
            fl_ = [(tl[0] - 14 * math.cos(an - 0.6), tl[1] - 14 * math.sin(an - 0.6)), tl, (tl[0] - 14 * math.cos(an + 0.6), tl[1] - 14 * math.sin(an + 0.6))]
            L += c_sc([[tl, tip], fl_], hand[0], hand[1], min(1.0, c_pop(t, 125.9)))
    else:
        u = seg(t, 126.95, hit) if t < hit else 1.0
        p0, p1, p2 = (300, 265), (560, 175), (TX - 6, TY)
        bz = lambda v: ((1 - v) ** 2 * p0[0] + 2 * (1 - v) * v * p1[0] + v * v * p2[0], (1 - v) ** 2 * p0[1] + 2 * (1 - v) * v * p1[1] + v * v * p2[1])
        tip = bz(u); bk = bz(max(0, u - 0.06)) if u > 0.06 else (tip[0] - 30, tip[1] + 8)
        an = math.atan2(tip[1] - bk[1], tip[0] - bk[0]) if u < 1 else math.radians(8)
        tail = (tip[0] - 60 * math.cos(an), tip[1] - 60 * math.sin(an))
        fl_ = [(tail[0] - 16 * math.cos(an - 0.6), tail[1] - 16 * math.sin(an - 0.6)), tail, (tail[0] - 16 * math.cos(an + 0.6), tail[1] - 16 * math.sin(an + 0.6))]
        L += [[tail, tip], fl_]
        if t > hit:                                  # gold burst on the hit
            k = seg(t, hit, hit + 0.12) * c_out(t, hit + 0.45, 0.2)
            c_gold([[(TX + (TR + 10) * math.cos(math.radians(a)), TY + (TR + 10) * math.sin(math.radians(a))),
                     (TX + (TR + 10 + 18 * k) * math.cos(math.radians(a)), TY + (TR + 10 + 18 * k) * math.sin(math.radians(a)))] for a in (-150, -30, 0, 30, 150, 180)] if k > 0.05 else [])
    c_lab(T, t, 127.46, 'RIGHT NOW', 510, 214, 44)
    return L, T
CHEER_S = dict(SAMA, el=(6, -64), hl=(14, -76), er=(-3, -64), hr=(-8, -76))


# ================= 37: 'Every day you get a reminder of what to fix, and what's already there gets better.' =================
C37D = [128.0, 129.95, 131.32]
@scene(127.96, 134.08)
def c_s37(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 127.96, 128.2))
    TXp, SXp = 140, 400
    # teacher hands a note each day
    Q = SAMA
    for d in C37D:
        if t > d + 0.3: Q = mix(Q, GIVE_T, c_ov(t, d + 0.3, 0.3) * (1 - seg(t, d + 0.85, 1.1 + d)))
    L += c_fig(c_bob(Q, t, SS), TXp, F, SS * c_pop(t, 128.0), 'smile_r', specs=True)
    # student: a bit taller each day (what's already there gets better)
    lvl = 0.0
    for j, d in enumerate(C37D): lvl = max(lvl, 0.33 * (j + 1) * c_ov(t, d + 1.2, 0.4) if t > d + 1.2 else lvl)
    lvl = min(1.0, lvl + (1 - lvl) * c_ov(t, 132.4, 0.4) if t > 132.4 else lvl)
    P = mix(SLUMP_S, SAMA, cl(lvl))
    for d in C37D:
        if t > d + 0.55: P = mix(P, READ_S, c_ov(t, d + 0.55, 0.25) * (1 - seg(t, d + 1.05, d + 1.3)))
    face = 'smile' if t > 132.5 else 'smile_r'
    L += c_fig(c_bob(P, t + 0.9, SS), SXp, F, SS * c_pop(t, 128.08), face, flip=True)
    for j, d in enumerate(C37D):                    # the note flies from the teacher's hand to the student's, then is put away
        if not (d + 0.3 <= t < d + 1.6): continue
        u = seg(t, d + 0.3, d + 0.7)
        p0 = (TXp + 27 * SS, F - 50 * SS); p2 = (SXp - 20 * SS, F - 53 * SS)
        c = (c_lp(p0[0], p2[0], u), c_lp(p0[1], p2[1], u) - 70 * math.sin(math.pi * u))
        k = min(1.0, c_pop(t, d + 0.3)) * c_out(t, d + 1.3, 0.25)
        nt = box(c[0] - 30, c[1] - 26, c[0] + 30, c[1] + 22) + [[(c[0] - 17, c[1] - 9), (c[0] + 17, c[1] - 9)], [(c[0] - 17, c[1] + 7), (c[0] + 7, c[1] + 7)]]
        L += c_sc(c_rot(nt, c[0], c[1], 14 * math.sin(math.pi * u)), c[0], c[1], k)
    # the chart: a gold bar grows each day, then a tall one on 'gets better'
    kc = c_pop(t, 128.25)
    if kc:
        L += c_sc([[(660, 226), (660, 385), (1012, 385)]], 660, 385, kc)
        hs = [(129.2, 44), (130.85, 72), (132.15, 100), (132.6, 150)]
        for j, (tb, hh) in enumerate(hs):
            if t < tb: continue
            bx = 712 + 80 * j; h = hh * min(1.0, c_ov(t, tb, 0.35))
            L += [[(bx - 24, 385), (bx - 24, 385 - h), (bx + 24, 385 - h), (bx + 24, 385)]]
            g = []; y = 377
            while y > 385 - h + 8: g.append([(bx - 13, y), (bx + 13, y)]); y -= 9
            c_gold(g)
        if t > 132.75: c_gold(reveal(arrow(700, 330, 985, 222, 22), seg(t, 132.75, 133.1)))
    for j, d in enumerate(C37D):
        c_lab(T, t, d + 0.02, 'DAY %d' % (j + 1), 836, 196, 40, (C37D[j + 1] - 0.26) if j < 2 else 133.15)
    c_lab(T, t, 133.28, 'BETTER', 836, 196, 44)
    return L, T


# ================= 38: 'You know: shoulders, back, legs.' =================
@scene(134.08, 135.62)
def c_s38(t):
    L, T = [], []
    L += reveal(floor(160, 640), seg(t, 134.08, 134.3))
    X = 400
    P = c_bob(mix(STAND, ARMS_OUT, c_ov(t, 134.12, 0.3)), t, SS, 1.5, 2.6, ('neck', 'hc'))
    Lf = c_fig(P, X, F, SS * c_pop(t, 134.1), 'smile')
    if not Lf: return L, T
    parts = []
    if t >= 134.24: parts += [[Lf[1][0], Lf[1][1]], [Lf[2][0], Lf[2][1]]]
    if t >= 134.96: parts.append(Lf[0])
    if t >= 135.26: parts += [Lf[3], Lf[4]]
    if t >= 134.24: Lf[1] = Lf[1][1:]; Lf[2] = Lf[2][1:]
    if t >= 134.96: Lf[0] = [Lf[0][0]]
    if t >= 135.26: Lf[3] = [Lf[3][0]]; Lf[4] = [Lf[4][0]]
    L += [pl for pl in Lf if len(pl) > 1]; c_gold(parts)
    c_lab(T, t, 134.24, 'SHOULDERS', 790, 222, 44)
    c_lab(T, t, 134.96, 'BACK', 790, 292, 44)
    c_lab(T, t, 135.26, 'LEGS', 790, 362, 44)
    return L, T


# ================= 39: 'So in the shala, catching your heels in Kapotasana is normal.' =================
def c_kapo_fig(P, xk, f, s, face, sp, t, rings_t=None):
    """A Kapotasana figure placed by its knees (canvas x xk), spine handles sp; gold rings at the heels from rings_t."""
    x = xk - 32 * s
    L = c_fig(P, x, f, s, face, rh=RHK, spine=sp)
    if rings_t is not None and t >= rings_t:
        k = min(1.0, pop(t, rings_t, 0.3))
        for j in ('fl',):
            hp = c_pt(P, j, x, f, s)
            c_gold([circ(hp[0] + 2, hp[1] - 3, (8 + 0.8 * math.sin(t * 7)) * s * k, n=18)])
    return L
@scene(135.62, 138.86)
def c_s39(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 135.62, 135.85)) + reveal(mat(140, 470), seg(t, 135.64, 135.9))
    u1 = c_ov(t, 136.4, 0.45); u2 = c_ov(t, 136.85, 0.45)
    P = mix(mix(KNEE_K, KAPO_MID_K, u1), KAPO_K, u2)
    P = c_bob(P, t, 2.4, 1.2, 2.6, ('neck', 'hc') if u2 > 0.5 else ('neck', 'hc', 'el', 'er', 'hl', 'hr'))
    sp = tuple(tuple(c_lp(c_lp(a[i], b[i], u1), c[i], u2) for i in range(2)) for a, b, c in zip(*SPINE_K))
    s = c_lp(1.9, 2.6, ease(seg(t, 136.4, 137.25)))
    face = 'smile_r' if t < 136.45 else 'calm_r'
    L += c_kapo_fig(P, 420, F - 8, s * min(1.0, c_pop(t, 135.66)), face, sp, t, 137.26)
    # in the shala it is normal: two more students already there
    for xk, t0 in ((735, 138.14), (975, 138.26)):
        if t >= t0:
            L += c_kapo_fig(c_bob(KAPO_K, t + xk * 0.01, 1.8, 1.0, 2.6, ('neck', 'hc')), xk, F - 2, 1.8 * c_pop(t, t0), 'calm_r', SPINE_K[2], t, t0 + 0.12)
    c_lab(T, t, 137.6, 'KAPOTASANA', 700, 212, 46)
    if t >= 138.32: c_gold(c_sc(check(908, 210, 1.7), 908, 210, pop(t, 138.32, 0.3)))
    return L, T


# ================= 40: 'You know: comfortable leg behind the head, lifting the head, no need to push.' =================
@scene(138.86, 142.95)
def c_s40(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 138.86, 139.1)) + reveal(mat(250, 510), seg(t, 138.88, 139.12))
    X, s, f = 380, 2.3, F - 8
    keys = [(138.86, SEAT_F, 0), (139.52, EPS_UP, 0, 0.4), (139.95, EPS, 0, 0.42), (140.72, EPS_LIFT, 0, 0.5), (141.72, EPS_PRAY, 0, 0.45)]
    P, _ = c_seq(t, keys)
    P = c_bob(P, t, s, 1.2, 2.8, ('neck', 'hc', 'el', 'er', 'hl', 'hr') if t > 142.1 else ('neck', 'hc'))
    face = 'closed' if t > 141.8 else 'smile'
    L += c_fig(P, X, f, s * c_pop(t, 138.9), face, rh=RHE, behind=('kr',) if t > 139.9 else ())
    if 140.72 <= t < 141.9:                          # lifting the head: a gold arrow up beside the head
        k = seg(t, 140.72, 141.0) * c_out(t, 141.6, 0.25)
        if k > 0.03: c_gold(c_sc(arrow(498, 318, 498, 222, 20), 498, 318, 1.0, k))
    if t >= 141.85:                                  # no need to push: calm, a soft gold glow either side
        k = seg(t, 141.85, 142.2); hc = c_pt(P, 'hc', X, f, s)
        for sd in (-1, 1):
            r = 78 + 3 * math.sin(t * 2.4)
            arc = circ(hc[0], hc[1] + 16, r, -32 if sd > 0 else 148, 32 if sd > 0 else 212, n=10)
            if sd < 0: arc = [(px - 22, py) for px, py in arc]
            c_gold(reveal([arc], k))
    c_lab(T, t, 139.56, 'LEG BEHIND HEAD', 790, 226, 40)
    c_lab(T, t, 139.3, 'COMFORTABLE', 790, 300, 40, 141.6)
    c_lab(T, t, 141.72, 'NO NEED TO PUSH', 790, 300, 38)
    return L, T


# ================= 41-43: 'Jump to Bakasana. It doesn't collapse, because you keep doing, teacher keeps guiding you,
#                           and you always know what you're working on.' =================
C41K = [(142.95, DOG_K, 0), (143.04, DOGBENT_K, 0, 0.17), (143.21, FLY_K, 0, 0.2), (143.42, BAKA_K, 0, 0.26),
        (145.25, SQ_K, 0, 0.26), (145.62, BAKA_K, 0, 0.26), (145.98, SQ_K, 0, 0.26), (146.32, BAKA_K, 0, 0.26), (147.32, BAKAHI_K, 0, 0.42)]
@scene(142.95, 150.20)
def c_s41(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 142.95, 143.15)) + reveal(mat(170, 500), seg(t, 142.95, 143.15))
    s = 2.4; x = 380 - 30 * s; f = F - 8
    P, _ = c_seq(t, C41K)
    rot = 0.0
    if 144.35 < t < 145.2: rot = 2.6 * math.sin((t - 144.35) * 15) * math.exp(-(t - 144.35) * 5.5) * seg(t, 144.35, 144.42)
    P = c_bob(P, t, s, 1.0, 2.6, ('neck', 'hc'))
    face = 'calm_r' if t < 143.3 else 'smile_r'
    L += c_fig(P, x, f, s * c_pop(t, 142.97), face, rh=RHB, rot=rot, piv=(31, 0))
    c_lab(T, t, 143.5, 'BAKASANA', 910, 215, 42, 148.3)
    c_lab(T, t, 144.82, 'STEADY', 870, 290, 40, 146.4)
    if 144.95 <= t < 146.7: c_gold(c_sc(check(1004, 287, 1.4), 1004, 287, pop(t, 144.95, 0.3) * c_out(t, 146.4, 0.22)))
    kr = c_pop(t, 145.18) * c_out(t, 146.5, 0.25)  # keep doing: a gold repeat arrow
    if kr > 0.03:
        a0 = (t - 145.18) * 260
        c_gold(c_sc(c_arc_arrow(318, 208, 30, 30, a0, a0 + 290, 15), 318, 208, kr))
    # the teacher arrives and guides: a gold dashed line from the hand to the hips; the hips lift
    if t >= 146.58:
        Q = mix(SAMA, POINT_T, c_ov(t, 146.95, 0.35))
        L += c_fig(c_bob(Q, t, SS), 706, F, SS * c_pop(t, 146.58), 'smile_r', flip=True, specs=True)
        if 147.0 <= t < 148.2:
            h = c_pt(POINT_T, 'hr', 706, F, SS, flip=True); hp = c_pt(BAKAHI_K, 'hip', x, f, s)
            path = c_bez((h[0] - 14, h[1] - 4), (550, 170), (hp[0] + 20, hp[1] - 22), 30)
            path = path[int(len(path) * seg(t, 147.8, 148.15)):max(2, int(len(path) * seg(t, 147.0, 147.42)))]
            if len(path) > 1: c_gold(c_dash(path, 14, 12))
    # and you always know what you're working on: a thought bubble with a target
    if t >= 148.3:
        hc = c_pt(P, 'hc', x, f, s)
        for j, (dx, dy, r) in enumerate(((40, -36, 5), (56, -50, 7))):
            k = min(1.0, pop(t, 148.3 + 0.08 * j, 0.25))
            L.append(circ(hc[0] + dx, hc[1] + dy, r * k, n=10)); FILLS.append((hc[0] + dx, hc[1] + dy, r * k))
        k = c_pop(t, 148.46)
        if k:                                        # a thought bubble: the asana you are working on
            cx, cy = 512, 204
            L += c_sc(c_cloud(cx, cy, 138, 42), cx, cy, k)
            for dx_ in (-75, 0, 75): FILLS.append((cx + dx_ * k, cy, 36 * k))
            T.append(('BAKASANA', cx, cy + 3, 34 * k))
    return L, T


# ================= 44: 'So the hard stuff stops looking impossible.' =================
@scene(150.20, 153.29)
def c_s44(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 150.2, 150.42))
    X = 215
    LOOKUP = dict(STAND, hc=(5, -81))
    keys = [(150.2, STAND, 0), (151.55, LOOKUP, 0, 0.3), (152.1, STAND, 0, 0.3), (152.45, CHEER, 0, 0.3)]
    P, _ = c_seq(t, keys)
    hop = -9 * math.sin(math.pi * cl((t - 152.52) / 0.36)) if 152.52 < t < 152.88 else 0.0
    face = 'o' if 151.55 <= t < 152.1 else 'smile'
    L += c_fig(c_bob(P, t, SS), X, F + hop, SS * c_pop(t, 150.22), face)
    # the word: IMPOSSIBLE; IM is struck out in gold and drops away; POSSIBLE moves to the middle (ZH=1: drawkit.IMP full, strike, keep)
    W_ALL, W_IM, W_P = drawkit.IMP
    sz = 48; fnt = drawkit.tfont(sz, W_ALL); w_im = fnt.getlength(W_IM); w_all = fnt.getlength(W_ALL); w_p = fnt.getlength(W_P)
    cx, cy = 660, 290; left = cx - w_all / 2
    k = c_pop(t, 151.75)
    if k:
        xim = left + w_im / 2; xp = left + w_all - w_p / 2
        xp = c_lp(xp, cx, c_ov(t, 152.6, 0.4))
        kim = c_out(t, 152.4, 0.28); dy = 46 * ease(seg(t, 152.4, 152.68))
        if kim > 0.05: T.append((W_IM, cx + (xim - cx) * k, cy + dy, sz * k * kim))
        T.append((W_P, cx + (xp - cx) * k, cy, sz * k))
        if t >= 152.15:
            ks = seg(t, 152.15, 152.33) * kim
            x0, x1 = xim - w_im / 2 - 10, xim + w_im / 2 + (0 if drawkit.ZH else 10)     # ZH: a 10 px overhang past 不 touches 可
            c_gold(c_sc(reveal([[(x0, cy + 22 + dy), (x1, cy - 34 + dy)]], ks), xim, cy + dy, 1.0))
        if t >= 152.75:
            L += c_spark(cx - w_p / 2 - 34, cy - 40, 22, t, 152.75) + c_spark(cx + w_p / 2 + 30, cy - 46, 26, t, 152.85)
    return L, T


# ================= 46: 'Search for a shala in your area, and go at least three to four times a week.' =================
@scene(156.13, 161.14)
def c_s46(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 156.13, 156.35))
    km = c_pop(t, 156.15)
    if km: L += c_sc(c_map(52, 222, 372, 384), 212, 384, km)
    kh = c_pop(t, 156.3)                             # your home on the map
    if kh: L += c_sc(c_house(100, 340, 52, 318, 368, 17, 8), 100, 368, kh)
    # the student searches the map with a lens, then turns to the week
    SX = 470
    Q = mix(SAMA, LENS_T, c_ov(t, 156.2, 0.3) * (1 - seg(t, 157.12, 157.4)))
    Q = mix(Q, STAND, c_ov(t, 158.74, 0.32))
    if t > 160.5: Q = mix(Q, CHEER, c_ov(t, 160.5, 0.32))
    face = 'smile' if t > 158.9 else 'smile_r'
    L += c_fig(c_bob(Q, t, SS), SX, F, SS * c_pop(t, 156.17), face, flip=True)
    kl_ = (seg(t, 156.25, 156.45)) * (1 - seg(t, 157.12, 157.32))
    if kl_ > 0.03:
        u = (t - 156.3) * 2 * math.pi / 0.9
        lc = (308 + 22 * math.sin(u), 296 - 14 * math.sin(2 * u))
        hand = c_pt(Q, 'hl', SX, F, SS, flip=True)
        L += c_sc(c_lens(hand, lc, 34), hand[0], hand[1], kl_)
    if t >= 157.2:                                   # 'shala': a pin drops above a little shala
        L += c_sc(c_house(214, 340, 52, 318, 368, 17, 8), 214, 368, min(1.0, pop(t, 157.3, 0.3)))
        yd = c_lp(232, 306, ease_back(cl((t - 157.2) / 0.32)))
        L += c_pin(214, yd, 0.85)
    if t >= 157.9:                                   # 'in your area': a gold dashed ring round home and shala
        e = [(157 + 98 * math.cos(a), 330 + 44 * math.sin(a)) for a in (i / 60 * 2 * math.pi + t * 0.6 for i in range(61))]
        c_gold(c_dash(reveal([e], seg(t, 157.9, 158.3))[0] if seg(t, 157.9, 158.3) > 0.02 else e[:2], 14, 12))
    ticks = {0: 159.8, 1: 159.9, 2: 160.0, 3: 160.24}
    if t >= 158.8:
        Lw, Tw = c_week(t, 158.8, [586 + 72 * i for i in range(7)], 306, 56, ticks, ldy=52)
        L += Lw; T += Tw
    c_lab(T, t, 160.44, '3-4 TIMES A WEEK', 802, 374, 34)
    return L, T


# ================= 47: 'Being consistent gives a knowledgeable teacher the time to help you.' =================
C47K = [(161.14, SAMA, 0), (161.28, UPH_S, 0, 0.34), (161.68, FOLD_S, 0, 0.36), (162.1, UPH_S, 0, 0.36), (162.52, FOLD_S, 0, 0.36),
        (162.94, UPH_S, 0, 0.36), (163.36, STUCK_S, 0, 0.4), (164.6, FOLD_S, 0, 0.5)]
@scene(161.14, 165.49)
def c_s47(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 161.14, 161.36)) + reveal(mat(290, 520), seg(t, 161.16, 161.4))
    SX = 400
    P, _ = c_seq(t, C47K)
    face = 'smile_r'
    L += c_fig(c_bob(P, t, SM, 1.3), SX, F - 8, SM * c_pop(t, 161.16), face)
    # consistent: a streak of days filling with gold
    ko = c_out(t, 163.3, 0.28)
    if ko > 0.03:
        for i in range(7):
            ti = 161.3 + 0.17 * i; cx = 620 + 62 * i
            if t < ti - 0.2: continue
            k = min(1.0, pop(t, ti - 0.2, 0.3)) * ko
            L.append(circ(cx, 330, 19 * k, n=20))
            if t >= ti: c_gold([circ(cx, 330, 6 * k * min(1.0, pop(t, ti, 0.25)), n=10)])
        c_lab(T, t, 161.54, 'CONSISTENT', 806, 262, 42, 163.3)
    # the teacher: arrives, then comes over and helps the fold go deeper
    if t >= 162.86:
        Q, x, lift = c_walk(t, 163.85, 164.5, 150, 300, SS)
        Q = mix(Q, ASSIST_T, c_ov(t, 164.42, 0.35))
        L += c_fig(c_bob(Q, t, SS), x, F + lift, SS * c_pop(t, 162.86), 'smile_r', specs=True)
    # the time: a clock whose gold hand sweeps round
    kc = c_pop(t, 163.62)
    if kc:
        cx, cy, r = 820, 282, 86
        ang = 360 * seg(t, 163.75, 165.35)
        L += c_sc(c_clock(cx, cy, r, ang), cx, cy, kc)
        if ang > 4: c_gold(c_sc([circ(cx, cy, r * 0.42, -90, ang - 90, n=max(4, int(ang / 8)))], cx, cy, kc))
    if t >= 164.75: L += c_spark(SX + 40, 262, 22, t, 164.75)
    return L, T


# ================= 48 + tail: 'Otherwise come to Bangkok.' (held to the end, aybkk.net is another layer) =================
@scene(165.49, 168.75)
def c_s48(t):
    L, T = [], []
    L += reveal(floor(40, 1040), seg(t, 165.49, 165.7))
    kh = c_pop(t, 165.92)
    if kh:
        L += c_sc(c_house(895, 262, 230, 178, F, 76, 32), 895, F, kh)
        if t >= 166.0: T.append(('AYBKK', 895, 296, 34 * min(1.0, pop(t, 166.0, 0.3)) * kh))
    # the plane: in from the left on an arc, a gold dashed trail, lands and parks
    q0, q1, q2, q3 = (112, 300), (220, 170), (330, 342), (430, F - 34)
    u = seg(t, 165.55, 166.62)
    if t >= 165.5:
        n = 40; path = c_cubic(q0, q1, q2, q3, n)[:max(2, int(n * u) + 1)]
        tail = seg(t, 166.7, 167.2); path = path[int(len(path) * tail):]
        if len(path) > 1: c_gold(c_dash(path, 16, 16))
        if u < 1:
            p = c_cubic(q0, q1, q2, q3, 1)[0] if u <= 0 else c_cubic(q0, q1, q2, q3, 200)[int(u * 200)]
            pb = c_cubic(q0, q1, q2, q3, 200)[min(200, int(u * 200) + 3)]; pa = c_cubic(q0, q1, q2, q3, 200)[max(0, int(u * 200) - 3)]
            ang = math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0])) * 0.7
        else:
            p = (q3[0] + 18 * ease(seg(t, 166.62, 166.95)), q3[1]); ang = 0.0
        L += c_plane(p[0], p[1], 1.0 * c_pop(t, 165.5), ang)
    c_lab(T, t, 166.64, 'BANGKOK', 250, 208, 44)
    # the teacher welcomes; the student steps out of the plane and waves back
    if t >= 165.95:
        Q = c_wave(STAND, t, 166.2, 'l') if t > 166.2 else STAND
        Q = mix(STAND, Q, c_ov(t, 166.12, 0.3))
        L += c_fig(c_bob(Q, t, SS), 668, F, SS * c_pop(t, 165.95), 'smile', specs=True)
    if t >= 166.98:
        Q = mix(STAND, c_wave(STAND, t, 167.4, 'r'), c_ov(t, 167.25, 0.3))
        L += c_fig(c_bob(Q, t + 1.1, 1.75), 548, F, 1.75 * c_pop(t, 166.98), 'smile')
    return L, T
