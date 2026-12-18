"""Layer 3 scenes (lines 18-28, new 51.20-97.79 s, the last one held until the pyramid returns at 100.0). Prefix b_.
TOP band stage, floor TOPF. 51.20-54.20 is a pyramid window: only a small gold sparkle in RIGHT on 'inspiration'.
Story: walk to the teacher's workshop -> fly to Mysore -> a packed room -> energy fills up (battery) -> the teacher shows a new
asana (Bakasana) -> a crowd, the teacher far away, little time -> alone at home with a notebook -> the battery drains, same loop ->
shoulder pain, Kapotasana short of the heels -> the leg stops short of behind the head -> a big rock 'HARD ASANAS'."""
from drawkit import *
import math, chibi

F = TOPF
SCS = 1.85                                   # standing figure scale (about 218 px tall)


def b_gold(L): GOLD.extend(L)
def b_sc(L, cx, cy, k, ky=None):
    ky = k if ky is None else ky
    return [[(cx + (x - cx) * k, cy + (y - cy) * ky) for x, y in pl] for pl in L]
def b_rot(L, cx, cy, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return [[(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pl] for pl in L]
def b_ob(x, c1=1.1):
    x = cl(x); c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def b_e(t, a, b, c1=1.1): return b_ob((t - a) / (b - a), c1) if b > a else float(t >= a)
def b_pop(t, t0, d=0.38): return 0.0 if t < t0 else pop(t, t0, d)
def b_out(t, t1, d=0.22): return 1.0 if t < t1 else max(0.0, 1 - ease((t - t1) / d))
def b_lp(a, b, k): return a + (b - a) * k
def b_bez(p0, p1, p2, n=24):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
            for u in (i / n for i in range(n + 1))]
def b_dash(pl, dash=16, gap=14):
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
def b_tx(txt, x, y, sz, k): return [(txt, x, y, sz * k)] if k > 0.05 else []
def b_br(P, t, s, amp=2.0, hands=True):
    """Idle breathing: the upper body rises and falls by drawkit.bob (px), feet stay planted."""
    b = bob(t, amp) / s; Q = dict(P)
    for k in ['neck', 'el', 'er', 'hc'] + (['hl', 'hr'] if hands else []):
        if k in Q: Q[k] = (Q[k][0], Q[k][1] + b)
    Q['hip'] = (Q['hip'][0], Q['hip'][1] + b * 0.4)
    return Q
def b_clip(pl, cx, cy, r):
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
def b_fig(P, x, f, s, face='smile', flip=False, rot=0.0, piv=None, arch=0.0, rh=None, behind=(), brows=False):
    """chibi.fig plus: flip (face left, mirrored around x), arch (the spine drawn as a curve bulging forward), rh (head radius
    for a floor asana, where the full chibi head would hide the shape) and behind (limbs 'kl', 'kr', 'el', 'er' that pass behind the head)."""
    n1, n2 = len(FILLS), len(DOTS)
    if rh:
        o = chibi.RH; chibi.RH = rh
        try: L = fig(P, x, f, s, face, rot, piv)
        finally: chibi.RH = o
    else: L = fig(P, x, f, s, face, rot, piv)
    if brows:                                                     # worried brows (inner ends up): effort drawn kindly, never angry
        o = chibi.RH; chibi.RH = rh or o
        try: (hcx, hcy), (ux, uy) = headc(P)
        finally: chibi.RH = o
        if rot:
            px, py = piv or (0, -40); ra = math.radians(rot); c, si = math.cos(ra), math.sin(ra)
            hcx, hcy = px + (hcx - px) * c - (hcy - py) * si, py + (hcx - px) * si + (hcy - py) * c; ux, uy = ux * c - uy * si, ux * si + uy * c
        ang = math.atan2(ux, -uy)
        R = lambda qx, qy: (x + (hcx + qx * math.cos(ang) - qy * math.sin(ang)) * s, f + (hcy + qx * math.sin(ang) + qy * math.cos(ang)) * s)
        e0, e1 = (3, 13) if face.endswith('_r') else (-8, 8)
        L += [[R(e0 - 5, -9), R(e0 + 3, -13)], [R(e1 - 3, -13), R(e1 + 5, -9)]]
    if behind:
        hx, hy, hr = FILLS[n1]; idx = {'el': 1, 'er': 2, 'kl': 3, 'kr': 4}
        for j in sorted((idx[b] for b in behind), reverse=True):
            L[j:j + 1] = b_clip(L[j], hx, hy, hr + LW / 2 + 1)
    if arch:
        (ax, ay), (bx, by) = L[0][0], L[0][-1]; dx, dy = bx - ax, by - ay; ln = math.hypot(dx, dy) or 1
        c = ((ax + bx) / 2 - dy / ln * arch * s * 2, (ay + by) / 2 + dx / ln * arch * s * 2)
        L[0] = b_bez((ax, ay), c, (bx, by), 20); sh = L[0][17]
        L[1][0] = sh; L[2][0] = sh
    if flip:
        L = [[(2 * x - px, py) for px, py in pl] for pl in L]
        for i in range(n1, len(FILLS)): a, b, r = FILLS[i]; FILLS[i] = (2 * x - a, b, r)
        for i in range(n2, len(DOTS)): a, b, r = DOTS[i]; DOTS[i] = (2 * x - a, b, r)
    return L
def b_pt(P, j, x, f, s, flip=False):
    px = P[j][0] if j in P else headc(P)[0][0]; py = P[j][1] if j in P else headc(P)[0][1]
    return (x - px * s if flip else x + px * s, f + py * s)
def b_star(cx, cy, r, rot=0.0, inner=0.38):
    return [[(cx + (r if i % 2 == 0 else r * inner) * math.cos(math.radians(rot - 90 + i * 45)),
              cy + (r if i % 2 == 0 else r * inner) * math.sin(math.radians(rot - 90 + i * 45))) for i in range(9)]]
def b_spark(cx, cy, r, t, t0):
    """A gold four-point sparkle that pops and twinkles."""
    k = b_pop(t, t0)
    if k <= 0: return []
    rr = r * k * (1 + 0.1 * math.sin((t - t0) * 9)); rot = 8 * math.sin((t - t0) * 3)
    b_gold([[(cx, cy - rr * 0.62), (cx, cy + rr * 0.62)], [(cx - rr * 0.62, cy), (cx + rr * 0.62, cy)]])
    return b_star(cx, cy, rr, rot)
def b_zig(x, y, s=1.0, ph=0.0):
    """Small 'ouch' marks (kind, not scary): two short zig-zags fanning out."""
    w = 1 + 0.12 * math.sin(ph)
    z1 = [(x, y), (x - 9 * s * w, y - 7 * s), (x - 3 * s * w, y - 14 * s), (x - 12 * s * w, y - 22 * s)]
    z2 = [(x + 6 * s, y - 2 * s), (x + 9 * s * w, y - 12 * s), (x + 17 * s * w, y - 14 * s), (x + 20 * s * w, y - 24 * s)]
    return [z1, z2]
def b_ache(x, y, s=1.0, t=0.0, angs=(150, 185, 220)):
    """Short 'ache' lines radiating from a sore spot (x, y), pulsing gently."""
    k = 1 + 0.15 * math.sin(t * 8); out = []
    for a in angs:
        c, si = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append([(x + c * 16 * s, y + si * 16 * s), (x + c * (16 + 20 * k) * s, y + si * (16 + 20 * k) * s)])
    return out
def b_drop(x, y, t, t0, s=1.0):
    """One sweat drop that forms and slides down, repeating every 1.1 s."""
    if t < t0: return []
    u = ((t - t0) % 1.1) / 1.1; yy = y + 26 * ease(u); r = 7 * s * min(1, u * 4) * max(0.0, 1 - max(0, u - 0.8) * 5)
    if r < 1.2: return []
    return [[(x, yy - 2.3 * r)] + [(x + r * math.cos(math.radians(a)), yy + r * math.sin(math.radians(a))) for a in range(-30, 211, 20)] + [(x, yy - 2.3 * r)]]
def b_loop(cx, cy, rx, ry, a0=200, a1=500, k=1.0):
    a1 = a0 + (a1 - a0) * k
    pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / 40)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / 40))) for i in range(41)]
    a, b = pts[-1], pts[-3]; g = math.atan2(a[1] - b[1], a[0] - b[0])
    return [pts, [(a[0] - 18 * math.cos(g - 0.5), a[1] - 18 * math.sin(g - 0.5)), a, (a[0] - 18 * math.cos(g + 0.5), a[1] - 18 * math.sin(g + 0.5))]]
def b_rrect(x0, y0, x1, y1, r=12):
    pts = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        pts += [(cx + r * math.cos(math.radians(a + 90 * i / 6)), cy + r * math.sin(math.radians(a + 90 * i / 6))) for i in range(7)]
    return [pts + [pts[0]]]
def b_batt(cx, cy, w, h, lev, k=1.0):
    """Upright battery, centre (cx, cy), gold charge level 0..1 (gold strokes under the ink outline)."""
    if k <= 0: return []
    w, h = w * k, h * k; x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2 + 8 * k, cy + h / 2
    L = b_rrect(x0, y0, x1, y1, 14 * k) + [[(cx - w * 0.2, y0), (cx - w * 0.2, y0 - 12 * k), (cx + w * 0.2, y0 - 12 * k), (cx + w * 0.2, y0)]]
    lev = cl(lev)
    if lev > 0.01:
        bot = y1 - 17 * k; top = bot - (h - 8 * k - 34 * k) * lev; G = []; y = bot
        while y > top: G.append([(x0 + 17 * k, y), (x1 - 17 * k, y)]); y -= 9
        G.append([(x0 + 17 * k, top), (x1 - 17 * k, top)]); b_gold(G)
    return L
def b_house(cx, f, w, h, k=1.0):
    if k <= 0: return []
    x0, x1, yr, pk = cx - w / 2, cx + w / 2, f - h * 0.58, f - h
    L = [[(x0, f), (x0, yr), (x1, yr), (x1, f)], [(x0 - 16, yr + 8), (cx, pk), (x1 + 16, yr + 8)],
         [(cx - w * 0.13, f), (cx - w * 0.13, f - h * 0.3), (cx + w * 0.13, f - h * 0.3), (cx + w * 0.13, f)]]
    return b_sc(L, cx, f, k)
def b_book(cx, cy, s=1.0, rot=0.0):
    """An open notebook seen from the front: two pages meeting at a spine, two lines of notes each."""
    P = [[(-2, 4), (-30, 0), (-30, -30), (-2, -26), (-2, 4)], [(2, 4), (30, 0), (30, -30), (2, -26), (2, 4)],
         [(-24, -19), (-8, -17)], [(-24, -10), (-8, -8)], [(8, -17), (24, -19)], [(8, -8), (24, -10)]]
    L = [[(cx + x * s, cy + y * s) for x, y in pl] for pl in P]
    return b_rot(L, cx, cy, rot) if rot else L
def b_plane(cx, cy, s, ang):
    top = [(-52, -12), (36, -12)] + [(40 + 12 * math.cos(math.radians(a)), 12 * math.sin(math.radians(a))) for a in range(-90, 91, 30)] + [(36, 12), (-42, 12), (-58, -12), (-52, -12)]
    P = [top, [(-46, -12), (-60, -36), (-48, -36), (-30, -12)], [(-6, 2), (-24, 30), (-10, 30), (14, 2)]]
    L = b_rot([[(cx + x * s, cy + y * s) for x, y in pl] for pl in P], cx, cy, ang)
    a = math.radians(ang)
    for wx in (-22, -8, 6, 20):
        DOTS.append((cx + (wx * math.cos(a) + 3 * math.sin(a)) * s, cy + (wx * math.sin(a) - 3 * math.cos(a)) * s, 3.4 * s))
    return L
def b_shala(cx, f, w, h, k=1.0):
    """A plain practice hall: walls, a low roof with eaves, a door and two windows. No symbols, no people drawn on it."""
    if k <= 0: return []
    x0, x1, wt = cx - w / 2, cx + w / 2, f - h * 0.62
    L = [[(x0, f), (x0, wt), (x1, wt), (x1, f)], [(x0 - 22, wt + 6), (cx, f - h), (x1 + 22, wt + 6)],
         [(cx - 20, f), (cx - 20, f - 46), (cx + 20, f - 46), (cx + 20, f)]]
    for wx in (x0 + 26, x1 - 56): L += [[(wx, wt + 24), (wx + 30, wt + 24), (wx + 30, wt + 50), (wx, wt + 50), (wx, wt + 24)]]
    return b_sc(L, cx, f, k)
def b_rock(cx, f, w, h, ky=1.0, kx=1.0):
    """A big boulder: a lumpy mound, wide at the base, plus two cracks."""
    pts = []
    for i in range(0, 181, 6):
        a = math.radians(180 + i); r = 1 + 0.05 * math.sin(i / 180 * math.pi * 5 + 0.7) - 0.04 * math.sin(i / 180 * math.pi * 3)
        pts.append((cx + w / 2 * kx * r * math.cos(a), f + h * ky * r * math.sin(a) * (1.0 if math.sin(a) < 0 else 0)))
    pts[0] = (pts[0][0], f); pts[-1] = (pts[-1][0], f)
    cr = [[(cx - w * 0.20 * kx, f - h * 0.90 * ky), (cx - w * 0.15 * kx, f - h * 0.82 * ky), (cx - w * 0.18 * kx, f - h * 0.74 * ky)],
          [(cx + w * 0.36 * kx, f - h * 0.32 * ky), (cx + w * 0.40 * kx, f - h * 0.24 * ky), (cx + w * 0.37 * kx, f - h * 0.14 * ky)]]
    return [pts] + cr


# ---------- poses (figure units, facing right, foot base at (0, 0)) ----------
WALK_A = dict(hip=(0, -28), neck=(2, -55), el=(8, -43), hl=(13, -33), er=(-6, -43), hr=(-10, -33), kl=(5, -14), fl=(10, 0), kr=(-4, -14), fr=(-9, 0))
WALK_B = dict(hip=(0, -28), neck=(2, -55), el=(-6, -43), hl=(-10, -33), er=(8, -43), hr=(13, -33), kl=(-4, -14), fl=(-9, 0), kr=(5, -14), fr=(10, 0))
WAVE = dict(STAND_SIDE, er=(13, -50), hr=(25, -58))
CHEER_SIDE = dict(STAND_SIDE, el=(-12, -50), hl=(-24, -57), er=(13, -50), hr=(26, -57))
SLUMP = dict(hip=(0, -27), neck=(4, -52), hc=(15, -74), el=(4, -40), hl=(6, -28), er=(6, -40), hr=(8, -28), kl=(1, -14), fl=(0, 0), kr=(-1, -14), fr=(-2, 0))
SQ_SIDE = dict(hip=(-6, -16), neck=(8, -41), el=(12, -26), hl=(16, -12), er=(14, -26), hr=(18, -12), kl=(10, -14), fl=(2, 0), kr=(12, -13), fr=(4, 0))
SEAT_F = dict(hip=(0, -10), neck=(0, -44), kl=(-22, -7), fl=(4, -3), kr=(22, -7), fr=(-4, -3), el=(-14, -30), hl=(-18, -16), er=(14, -30), hr=(18, -16))
EPS_F = dict(SEAT_F, kr=(30, -50), fr=(-36, -58), el=(-14, -30), hl=(0, -36), er=(14, -30), hr=(0, -36))           # Eka Pada Sirsasana, front view
EPS_TRY = dict(SEAT_F, kr=(24, -32), fr=(26, -56), el=(4, -24), hl=(20, -32), er=(14, -34), hr=(24, -44))
EPS_TRY2 = dict(EPS_TRY, neck=(-2, -43), kr=(23, -35), fr=(24, -60), hl=(19, -35), hr=(23, -47))
KNEEL_S = dict(hip=(12, -24), neck=(12, -54), kl=(12, -2), fl=(-12, -5), kr=(10, -2), fr=(-14, -5), el=(6, -42), hl=(8, -30), er=(16, -42), hr=(18, -30))
KAPO_LEAN = dict(hip=(14, -24), neck=(-8, -48), kl=(12, -2), fl=(-12, -5), kr=(10, -2), fr=(-14, -5), el=(-10, -33), hl=(-13, -23), er=(-8, -32), hr=(-11, -22))
KAPO_LEAN2 = dict(KAPO_LEAN, neck=(-10, -47), el=(-12, -31), hl=(-14, -19), er=(-10, -30), hr=(-12, -18))
RUB = dict(STAND_SIDE, er=(10, -41), hr=(4, -51), el=(-2, -41), hl=(-4, -30))
# floor asanas: longer limbs and a head of radius RHA so the shape reads (the full chibi head hides a backbend); feet base centred
RHA = 20
KNEEL_L = dict(hip=(12, -24), neck=(12, -52), kl=(12, -2), fl=(-5, -5), kr=(10, -2), fr=(-7, -5), el=(8, -40), hl=(10, -29), er=(16, -40), hr=(18, -29))
KAPO_FULL = dict(hip=(13, -26), neck=(-16, -44), hc=(-30, -24), kl=(12, -2), fl=(-5, -5), kr=(10, -2), fr=(-7, -5), el=(-7, -28), hl=(-6, -8), er=(-5, -27), hr=(-4, -7))
KAPO_TRY = dict(hip=(13, -26), neck=(-14, -48), hc=(-30, -34), kl=(12, -2), fl=(-5, -5), kr=(10, -2), fr=(-7, -5), el=(-9, -34), hl=(-7, -21), er=(-7, -33), hr=(-5, -20))
KAPO_TRY2 = dict(KAPO_TRY, neck=(-15, -47), hc=(-31, -32), el=(-9, -32), hl=(-7, -18), er=(-7, -31), hr=(-5, -17))
SEAT_L = dict(hip=(-14, -7), neck=(-11, -46), kl=(8, -5), fl=(30, -3), kr=(7, -6), fr=(29, -4), el=(-2, -30), hl=(8, -22), er=(-1, -29), hr=(9, -21))
LBH_L = dict(SEAT_L, kr=(10, -32), fr=(13, -55), el=(0, -32), hl=(7, -35), er=(0, -44), hr=(11, -53))
LBH_L2 = dict(LBH_L, neck=(-9, -45), kr=(10, -35), fr=(12, -58), el=(1, -34), hl=(8, -38), er=(1, -46), hr=(10, -56))
LOOKUP = dict(STAND_SIDE, hc=(12, -78))
PUSH = dict(hip=(-6, -26), neck=(8, -50), hc=(15, -74), el=(19, -44), hl=(32, -44), er=(18, -42), hr=(31, -42), kl=(-10, -13), fl=(-20, 0), kr=(4, -15), fr=(3, 0))


def b_walk(t, ta, tb, xa, xb, s, stride=21.0):
    """Walk from xa to xb between ta and tb: eased travel, steps locked to the distance, blends from and back to standing."""
    k = seg(t, ta, tb); x = b_lp(xa, xb, k); u = abs(x - xa) / (stride * s)
    q = u % 2; q = q if q < 1 else 2 - q
    P = mix(WALK_A, WALK_B, ease(q))
    w = cl(min((t - ta) / 0.18, (tb - t) / 0.22)) if ta < t < tb else 0.0
    return mix(STAND_SIDE, P, w), x, -3 * abs(math.sin(math.pi * u)) * w


# ---------- 18: 'Layer three: new asanas and inspiration.' (pyramid window: a sparkle in RIGHT on 'inspiration') ----------
@scene(53.47, 54.20)
def b_s18(t):
    return b_spark(968, 482, 52, t, 53.47), []


# ---------- 19a: 'you start to go to the same teacher when he or she has workshops,' ----------
@scene(54.65, 58.80)
def b_s19(t):
    t0 = 54.65; L = reveal(floor(60, 1020), seg(t, t0, t0 + 0.25)); T = []
    s = SCS
    # the teacher by the workshop sign, facing the student, waves on 'teacher', opens the arms on 'workshop'
    wv = seg(t, 55.8, 56.1) * (1 - seg(t, 57.2, 57.5))
    P = mix(STAND_SIDE, dict(WAVE, hr=(25 + 2 * math.sin((t - 55.8) * 11), -58 - 5 * math.sin((t - 55.8) * 11))), wv)
    P = mix(P, dict(STAND_SIDE, el=(12, -50), hl=(22, -58), er=(10, -48), hr=(20, -56)), b_e(t, 57.75, 58.1) if t > 57.75 else 0)
    L += b_fig(b_br(P, t, s), 700, F, s * b_pop(t, t0 + 0.05), 'smile_r', flip=True)
    # the student walks in from the left, then a happy knee-bounce
    P, x, lift = b_walk(t, 55.0, 56.7, 140, 470, s)
    if t > 57.75:
        P = mix(P, CHEER_SIDE, b_e(t, 57.75, 58.1)); lift -= 12 * math.sin(math.pi * cl((t - 57.85) / 0.4))
    L += b_fig(b_br(P, t + 0.7, s), x, F + lift, s * b_pop(t, t0 + 0.12), 'smile_r')
    # the WORKSHOP sign
    k = b_pop(t, 57.55)
    if k:
        sg = [[(905, 395), (905, 262)]] + b_rrect(764, 196, 1046, 262, 10)
        L += b_sc(sg, 905, 395, k); T += b_tx('WORKSHOP', 905, 231, 38, k)
    return L, T


# ---------- 19b/20a: 'or you travel to Mysore, India, where Ashtanga started, to Sharathji's shala.' ----------
B_P0, B_P1, B_P2 = (275, 362), (470, 92), (690, 362)
@scene(58.80, 63.75)
def b_s20a(t):
    t0 = 58.80; L = reveal(floor(60, 1020), seg(t, t0, t0 + 0.2)); T = []
    L += b_house(115, F, 110, 120, b_pop(t, t0 + 0.02))
    kb = b_pop(t, 59.95)
    if kb:
        L += b_shala(880, F, 240, 180, kb)
        if t > 62.95: T += b_tx('SHALA', 880, 262, 32, b_pop(t, 63.0))
    # gold rays behind the hall on 'where Ashtanga started'
    kr = seg(t, 61.25, 61.7)
    if kr > 0:
        G = []
        for i in range(9):
            a = math.radians(198 + i * 18 + 3 * math.sin(t * 1.4)); r0 = 128; r1 = r0 + (24 + 5 * math.sin(t * 4 + i)) * kr
            G.append([(880 + r0 * math.cos(a), 290 + r0 * 0.78 * math.sin(a)), (880 + r1 * math.cos(a), 290 + r1 * 0.78 * math.sin(a))])
        b_gold(G)
    # the plane flies from home to Mysore along an arc, a gold dashed trail behind it, then lands into the hall
    u = seg(t, 58.95, 60.55)
    if 58.95 <= t:
        n = 40; m = max(1, int(n * u)); path = b_bez(B_P0, B_P1, B_P2, n)[:m + 1]
        tail = seg(t, 60.15, 60.55); path = path[int(len(path) * tail):]
        if len(path) > 1: b_gold(b_dash(path, 16, 16))
        if t < 60.75:
            uu = u; p = ((1 - uu) ** 2 * B_P0[0] + 2 * (1 - uu) * uu * B_P1[0] + uu * uu * B_P2[0], (1 - uu) ** 2 * B_P0[1] + 2 * (1 - uu) * uu * B_P1[1] + uu * uu * B_P2[1])
            dx = 2 * (1 - uu) * (B_P1[0] - B_P0[0]) + 2 * uu * (B_P2[0] - B_P1[0]); dy = 2 * (1 - uu) * (B_P1[1] - B_P0[1]) + 2 * uu * (B_P2[1] - B_P1[1])
            ks = b_pop(t, 58.95) * (1 - seg(t, 60.45, 60.75))
            if ks > 0.05: L += b_plane(p[0], p[1], 1.05 * ks, math.degrees(math.atan2(dy, dx)) * 0.8)
    T += b_tx('MYSORE, INDIA', 440, 225, 44, b_pop(t, 60.5))
    return L, T


# ---------- 20b: 'Hundreds of practitioners in one room.' ----------
B_ROOM = [(288, 0.72, [89 + 82 * i for i in range(12)]), (338, 0.84, [130 + 82 * i for i in range(11)]), (F, 0.95, [89 + 82 * i for i in range(12)])]
@scene(63.75, 65.95)
def b_s20b(t):
    t0 = 63.75; L = reveal(floor(40, 1040), seg(t, t0, t0 + 0.2)); i = 0
    for f, s, xs in B_ROOM:
        for x in xs:
            ti = 63.82 + i * 0.021; k = b_pop(t, ti, 0.3); i += 1
            if not k: continue
            q = osc(t - 64.55, 1.3) if t > 64.55 else 0
            P = mix(STAND, ARMS_UP, q)
            L += b_fig(b_br(P, t + i * 0.37, s, 1.4), x, f, s * k, 'smile')
    # the walls close around them on 'in one room'
    L += reveal([[(40, F), (40, 178), (1040, 178), (1040, F)]], seg(t, 64.9, 65.45))
    return L, []


# ---------- 21: 'It's inspiring and full of energy and it fills you up inside.' ----------
@scene(65.95, 69.87)
def b_s21(t):
    t0 = 65.95; L = reveal(floor(200, 880), seg(t, t0, t0 + 0.2)); T = []
    s = SCS; x = 430
    up = b_e(t, 66.3, 66.75) if t > 66.3 else 0
    P = mix(STAND, ARMS_UP, up)
    hop = -12 * math.sin(math.pi * cl((t - 67.15) / 0.42)) if 67.15 < t < 67.57 else 0
    L += b_fig(b_br(P, t, s), x, F + hop, s * b_pop(t, t0 + 0.05), 'smile' if t < 66.3 else 'o' if t < 67.1 else 'smile')
    hc = b_pt(P, 'hc', x, F + hop, s)
    # glow: a gold ring behind the head and rays on 'full of energy'
    kr = seg(t, 67.1, 67.5)
    if kr > 0:
        G = [circ(hc[0], hc[1], RH * s + 14 + 3 * math.sin(t * 6), n=36)]
        for i in range(7):
            a = math.radians(-180 + 30 * i); r0 = RH * s + 32; r1 = r0 + (20 + 8 * math.sin(t * 7 + i)) * kr
            G.append([(hc[0] + r0 * math.cos(a), hc[1] + r0 * math.sin(a)), (hc[0] + r1 * math.cos(a), hc[1] + r1 * math.sin(a))])
        b_gold([g for g in G if min(p[1] for p in g) > 168])
    L += b_spark(265, 250, 30, t, 67.45) + b_spark(600, 205, 24, t, 67.6)
    # the battery fills up on 'fills you up inside'
    kb = b_pop(t, 68.25)
    L += b_batt(700, 292, 92, 186, seg(t, 68.4, 69.5), kb)
    return L, T


# ---------- 22-23: 'You might get new asanas and see how they're done, but with so many students
#                     there's little time for a deep look at your body.' ----------
B_CROWD = [(332, 0.8, [292 + 70 * i for i in range(8)]), (F, 0.88, [257 + 70 * i for i in range(9)])]
def b_kneel(t, a, b, c, d):
    """Stand -> kneel (a..b) -> lean back into the pose (b..d via c); returns (kneel 0..1, pose 0..1)."""
    return seg(t, a, b), (b_e(t, c, d) if t > c else 0.0)
@scene(69.87, 77.44)
def b_s22(t):
    t0 = 69.87; L = reveal(floor(40, 1040), seg(t, t0, t0 + 0.2)); T = []
    z = seg(t, 72.55, 73.2)                                       # zoom out: teacher and student move apart, a crowd fills in
    # the teacher shows the new asana (sits, puts a leg behind the head: Eka Pada Sirsasana), then stands up again for the crowd
    kn, kp = b_kneel(t, 70.3, 70.6, 70.6, 71.15)
    up = seg(t, 72.45, 72.9); kn *= 1 - up; kp *= 1 - up
    P = mix(mix(STAND, SEAT_F, kn), EPS_F, kp)
    if t > 74.6:                                                  # busy: points quickly from one student to the next
        q = 0.5 + 0.5 * math.sin((t - 74.6) * 7.5)
        P = mix(P, dict(STAND, el=(-14, -48), hl=(-27, -52 + 14 * q)), seg(t, 74.6, 74.8))
    tx, ts = b_lp(760, 955, z), b_lp(b_lp(1.75, 2.0, kn), 1.2, z)
    L += b_fig(b_br(P, t, ts, hands=kp < 0.5), tx, F - 6 * kn, ts * b_pop(t, t0 + 0.05), 'calm' if kp > 0.5 else 'smile',
               rh=b_lp(RH, RHA, kn), behind=('kr',) if kp > 0 else ())
    if kp > 0.6:                                                  # the foot peeking out behind the head
        ft = b_pt(P, 'fr', tx, F - 6 * kn, ts); q = cl((kp - 0.6) / 0.4); L += [[ft, (ft[0] - 5 * ts * q, ft[1] - 9 * ts * q)]]
    kl = b_pop(t, 70.62) * b_out(t, 72.45)
    if kl > 0:
        T += b_tx('NEW ASANA', 520, 210, 42, kl)
        if t < 72.6: L += b_spark(890, 200, 26, t, 70.8)
    # the student: watches (wide eyes), leans in on 'see how they're done', later a hand up with a question
    sx, ss = b_lp(290, 115, z), b_lp(1.75, 1.3, z)
    lean = seg(t, 71.4, 71.75) * (1 - seg(t, 72.5, 72.8))
    P = mix(STAND_SIDE, dict(STAND_SIDE, hip=(1, -28), neck=(6, -54), el=(12, -44), hl=(22, -46), er=(10, -43), hr=(20, -45)), lean)
    hand = b_e(t, 75.95, 76.3) if t > 75.95 else 0
    P = mix(P, dict(STAND_SIDE, er=(13, -58), hr=(25, -66 + 2 * math.sin(t * 10))), hand)
    face = 'o_r' if 70.55 < t < 72.6 else 'calm_r' if t > 75.9 else 'smile_r'
    L += b_fig(b_br(P, t + 1.1, ss), sx, F, ss * b_pop(t, t0 + 0.1), face)
    if 71.45 < t < 72.55:                                         # a gold look line from the student to the teacher's pose
        e = b_pt(P, 'hc', sx, F, ss); kq = seg(t, 71.45, 71.8) * b_out(t, 72.3, 0.2)
        a0 = (e[0] + 52, e[1] - 4); a1 = (tx - 75, F - 95)
        b_gold(b_dash([a0, (b_lp(a0[0], a1[0], kq), b_lp(a0[1], a1[1], kq))], 12, 12))
    if t > 76.0: T += b_tx('?', sx + 70, 222, 56, b_pop(t, 76.05))
    # the crowd
    i = 0
    for f, s, xs in B_CROWD:
        for x in xs:
            ti = 72.85 + i * 0.05; k = b_pop(t, ti, 0.3); i += 1
            if k: L += b_fig(b_br(STAND_SIDE, t + i * 0.41, s, 1.4), x, f, s * k, 'smile_r')
    # little time: a stopwatch over the teacher, its hand racing
    kw = b_pop(t, 74.85)
    if kw: L += b_sc(watch(955, 206, 32, (t - 74.85) * 2.2), 955, 206, kw)
    return L, T


# ---------- 24: 'So what you learn in the workshop takes time and energy to keep exploring in your own body.' ----------
@scene(77.44, 83.39)
def b_s24(t):
    t0 = 77.44; L = reveal(mat(330, 690), seg(t, t0, t0 + 0.25)); T = []
    # reading the notebook, then putting it down and trying the new asana alone, again and again
    kn, kp = b_kneel(t, 80.55, 80.9, 80.9, 81.45)
    again = math.sin(math.pi * cl((t - 82.1) / 0.8)) if t > 82.1 else 0
    P = mix(mix(dict(STAND, el=(-12, -38), hl=(-9, -42), er=(12, -38), hr=(9, -42)), SEAT_F, kn), EPS_TRY, kp * (1 - 0.7 * again))
    if t > 81.45: P = mix(P, EPS_TRY2, 0.5 * osc(t - 81.45, 1.0) * (1 - again))
    s = b_lp(1.8, 1.95, kn); x = 520
    rot = 2.0 * math.sin((t - 81.45) * 5) if t > 81.45 else 0
    L += b_fig(b_br(P, t, s, hands=kp < 0.5), x, F - 8 - 4 * kn, s * b_pop(t, t0 + 0.05),
               'calm' if t < 80.5 else 'puff' if kp > 0.5 else 'smile', rot=rot, piv=(0, -10), rh=b_lp(RH, RHA, kn), brows=kp > 0.5)
    kb = seg(t, 80.45, 80.95)
    bx, by = b_lp(x, 280, kb), b_lp(F - 8 - 42 * 1.9, 372, kb) - 40 * math.sin(math.pi * kb)
    if t > t0 + 0.15: L += b_book(bx, by, 1.3 * b_pop(t, t0 + 0.15), rot=-8 * kb)
    # time: a clock whose hand keeps going; energy: sweat drops while exploring
    kc = b_pop(t, 79.0)
    if kc: L += b_sc(watch(880, 258, 42, (t - 79.0) / 1.6), 880, 258, kc)
    if t > 80.5: L += b_drop(x + 62, 200, t, 80.55) + b_drop(x - 60, 212, t, 81.0, 0.8)
    if t > 81.4: T += b_tx('?', x + 110, 210, 52, b_pop(t, 81.45))
    return L, T


# ---------- 25: 'So most of the time your energy drops when you go home and you go to the same pattern,' ----------
@scene(83.39, 88.14)
def b_s25(t):
    t0 = 83.39; L = reveal(floor(60, 1020), seg(t, t0, t0 + 0.2)); T = []
    s = SCS
    lev = 1 - 0.82 * seg(t, 84.65, 85.6)
    L += b_batt(150, 292, 92, 186, lev, b_pop(t, t0 + 0.02))
    sl = seg(t, 84.75, 85.35)
    P, x, lift = b_walk(t, 85.85, 86.75, 390, 680, s, 19)
    P = mix(P, dict(P, neck=(4, -52), hc=(15, -74), el=(4, -40), hl=(6, -28), er=(6, -40), hr=(8, -28)), sl)
    L += b_fig(b_br(P, t, s), x, F + lift, s * b_pop(t, t0 + 0.08), 'smile_r' if t < 84.8 else 'calm_r')
    L += b_house(915, F, 150, 165, b_pop(t, 85.85))
    if t > 86.75:
        k = seg(t, 86.8, 87.35); sp = (t - 87.35) * 60 if t > 87.35 else 0
        L += b_loop(680, 285, 132, 100, 200 + sp, 520 + sp, k)
        T += b_tx('SAME PATTERN', 360, 212, 36, b_pop(t, 87.3))
    return L, T


# ---------- 26: 'Maybe the same pain in your shoulders, Kapotasana still hard,' ----------
@scene(88.14, 92.13)
def b_s26(t):
    t0 = 88.14; L = reveal(mat(230, 640), seg(t, t0, t0 + 0.25)); T = []
    rub = seg(t, 88.75, 89.05) * (1 - seg(t, 89.9, 90.15))
    P = mix(STAND_SIDE, dict(RUB, hr=(4 + 2 * math.sin(t * 9), -51)), rub)
    kn, kp = b_kneel(t, 89.95, 90.35, 90.35, 90.9)
    P = mix(mix(P, KNEEL_S, kn), KAPO_LEAN, kp)
    if t > 90.95: P = mix(P, KAPO_LEAN2, osc(t - 90.95, 0.9) * 0.9)
    s = b_lp(1.8, 2.25, kp); x = b_lp(420, 440, kn); f = F - 8 - 12 * kn
    face = 'calm_r' if t < 88.85 else 'o_r' if kn < 0.5 else 'puff_r'
    L += b_fig(b_br(P, t, s, hands=kp < 0.5), x, f, s * b_pop(t, t0 + 0.05), face, arch=5 * kp, rh=b_lp(RH, RHA + 1, kn), brows=t > 88.85)
    hp, nk = P['hip'], P['neck']; sh = (x + (hp[0] + 0.85 * (nk[0] - hp[0])) * s, f + (hp[1] + 0.85 * (nk[1] - hp[1])) * s)
    ka = 1.2 * b_pop(t, 88.88) * abs(math.cos(math.pi * kn))
    if t > 88.85 and ka > 0.05: L += b_ache(sh[0] - 8, sh[1] + 6, ka, t, (140, 170, 200) if kn < 0.5 else (-75, -45, -15))
    if t > 90.85:
        hl = b_pt(P, 'hl', x, f, s); he = b_pt(P, 'fl', x, f, s); kq = seg(t, 90.9, 91.15)
        if kq > 0:
            b_gold([circ(he[0], he[1] - 4, 14 + 2 * math.sin(t * 8), n=18)])
            L += b_dash([(hl[0], hl[1] + 12), (b_lp(hl[0], he[0], kq), b_lp(hl[1] + 12, he[1] - 20, kq))], 8, 9)
        L += b_drop(x + 60, 215, t, 91.0, 0.9)
    T += b_tx('KAPOTASANA', 830, 215, 46, b_pop(t, 90.45))
    return L, T


# ---------- 27: 'leg behind the head still doesn't feel good.' ----------
@scene(92.13, 95.43)
def b_s27(t):
    t0 = 92.13; L = reveal(mat(250, 650), seg(t, t0, t0 + 0.25)); T = []
    s = 1.9; x = 440; f = F - 12
    up = b_e(t, 92.3, 93.0) if t > 92.3 else 0
    P = mix(SEAT_F, EPS_TRY, up)
    if t > 93.05:                                                    # tries again on 'still': a little extra pull, then it gives
        tr = math.sin(math.pi * cl((t - 93.05) / 0.7)) * 0.9 + 0.35 * osc(t - 93.75, 1.1) * seg(t, 93.75, 94.0)
        P = mix(P, EPS_TRY2, tr)
    rot = 2.5 * math.sin((t - 92.3) * 5) * up
    L += b_fig(b_br(P, t, s), x, f, s * b_pop(t, t0 + 0.05), 'calm' if t < 93.0 else 'puff', rot=rot, piv=(0, -10), rh=RHA, brows=t > 93.0)
    if t > 92.6:                                                     # where the foot is meant to go: behind the head (gold dotted arrow)
        ft = b_pt(P, 'fr', x, f, s); hc = b_pt(P, 'hc', x, f, s); kq = seg(t, 92.65, 93.15) * b_out(t, 94.9, 0.3)
        if kq > 0:
            path = b_bez((ft[0] + 14, ft[1] - 26), (hc[0] + 20, hc[1] - 178), (hc[0] - 74, hc[1] + 10), 28)
            path = path[:max(2, int(len(path) * kq))]
            g = b_dash(path, 12, 11)
            if len(path) > 2 and kq > 0.9:
                a, b = path[-1], path[-3]; ang = math.atan2(a[1] - b[1], a[0] - b[0])
                g.append([(a[0] - 16 * math.cos(ang - 0.6), a[1] - 16 * math.sin(ang - 0.6)), a, (a[0] - 16 * math.cos(ang + 0.6), a[1] - 16 * math.sin(ang + 0.6))])
            b_gold(g)
    if t > 93.65:
        kp_ = b_pt(P, 'kr', x, f, s); L += b_ache(kp_[0] + 6, kp_[1] + 10, 1.1 * b_pop(t, 93.7), t, (-25, 5, 35))
        L += b_drop(x + 80, 228, t, 93.9, 0.9)
    T += b_tx('LEG BEHIND HEAD', 820, 215, 40, b_pop(t, 92.35))
    return L, T


# ---------- 28: 'So the hard asanas are still big trouble.' (held through the pause until the pyramid at 100.0) ----------
@scene(95.43, 100.0)
def b_s28(t):
    t0 = 95.43; L = reveal(floor(60, 1020), seg(t, t0, t0 + 0.2)); T = []
    # the rock lands on 'hard' with a squash and a bounce
    kr = b_pop(t, 95.82, 0.42)
    if kr:
        sq = 1 + 0.10 * math.sin(math.pi * cl((t - 95.82) / 0.3)) if t < 96.12 else 1.0
        sh = 1.6 * math.sin(t * 40) * seg(t, 98.55, 98.7) * (1 - seg(t, 99.4, 99.7))
        L += b_rock(760 + sh, F, 380 * kr, 205 * kr, ky=1 / sq, kx=sq)
        T += b_tx('HARD', 760 + sh, 278, 44, kr) + b_tx('ASANAS', 760 + sh, 326, 44, kr)
        if 95.9 < t < 96.5:
            ki = seg(t, 95.9, 96.05) * (1 - seg(t, 96.3, 96.5))
            for sx in (-1, 1):
                bx = 760 + sx * 205
                L += b_sc([[(bx, F - 10), (bx + sx * 30, F - 18)], [(bx + sx * 4, F - 34), (bx + sx * 30, F - 52)]], bx, F, ki)
    # the student looks up at it, then walks over and pushes: it does not move
    s = SCS
    P, x, lift = b_walk(t, 97.5, 98.35, 300, 515, s, 20)
    lk = seg(t, 96.0, 96.3) * (1 - seg(t, 97.45, 97.65))
    P = mix(P, LOOKUP, lk)
    pu = b_e(t, 98.3, 98.6) if t > 98.3 else 0
    P = mix(P, PUSH, pu)
    face = 'smile_r' if t < 96.0 else 'o_r' if t < 98.35 else 'puff_r'
    L += b_fig(b_br(P, t, s, hands=pu < 0.5), x, F + lift, s * b_pop(t, t0 + 0.05), face, brows=t > 98.35)
    if t > 96.4 and t < 97.5: T += b_tx('!', x + 70, 192, 50, b_pop(t, 96.45) * b_out(t, 97.3, 0.2))
    if t > 98.6: L += b_drop(x + 55, 205, t, 98.65, 0.9)
    return L, T
