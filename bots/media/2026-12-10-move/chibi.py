"""Big-head, short-limb stick figures (Boonchu, 10 Dec 2026: 'Stick figure big head and short arms and legs').
A pose is a dict of joints in figure units, foot base at (0, 0), y up is negative: hip, neck, el, hl (left elbow, hand), er, hr, kl, fl, kr, fr.
The head (radius RH) sits on the neck along the hip->neck line; shoulders are at 85% of the torso. Poses blend with mix()."""
import math
RH = 24
def circ(cx, cy, r, a0=0, a1=360, n=None):
    n = n or max(10, int(abs(a1 - a0) / 10))
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def mix(a, b, k):
    a, b = dict(a), dict(b)
    if 'hc' in a or 'hc' in b:                     # blend head positions even when only one pose fixes its head
        a.setdefault('hc', headc(a)[0]); b.setdefault('hc', headc(b)[0])
    return {j: (a[j][0] + (b[j][0] - a[j][0]) * k, a[j][1] + (b[j][1] - a[j][1]) * k) for j in a}
def headc(P):
    if 'hc' in P:
        nx, ny = P['neck']; cx, cy = P['hc']; d = math.hypot(cx - nx, cy - ny) or 1
        return (cx, cy), ((cx - nx) / d, (cy - ny) / d)
    hx, hy = P['hip']; nx, ny = P['neck']; d = math.hypot(nx - hx, ny - hy) or 1
    return (nx + (nx - hx) / d * (RH + 1), ny + (ny - hy) / d * (RH + 1)), ((nx - hx) / d, (ny - hy) / d)
FILLS, DOTS = [], []          # per frame: white head discs and filled ink dots (eyes), drawn by the renderer
BLINK = [False]
def fig(P, x, f, s=1.0, face='smile', rot=0.0, piv=None):
    """Lines for pose P placed with its foot base at (x, f), scale s; rot degrees around piv (figure units) for flips.
    Also queues the white head fill and the eye dots (FILLS, DOTS). Two hair strands sit on top of the head."""
    (hcx, hcy), (ux, uy) = headc(P)
    Q = dict(P); Q['hc'] = (hcx, hcy)
    if rot:
        px, py = piv or (0, -40); a = math.radians(rot); c, si = math.cos(a), math.sin(a)
        Q = {k: (px + (vx - px) * c - (vy - py) * si, py + (vx - px) * si + (vy - py) * c) for k, (vx, vy) in Q.items()}
        ux, uy = ux * c - uy * si, ux * si + uy * c
    T = lambda p: (x + p[0] * s, f + p[1] * s)
    hp, nk = Q['hip'], Q['neck']; sh = (hp[0] + (nk[0] - hp[0]) * 0.85, hp[1] + (nk[1] - hp[1]) * 0.85)
    hc = Q['hc']; H = T(hc)
    FILLS.append((H[0], H[1], RH * s))
    out = [[T(hp), T(nk)],
           [T(sh), T(Q['el']), T(Q['hl'])], [T(sh), T(Q['er']), T(Q['hr'])],
           [T(hp), T(Q['kl']), T(Q['fl'])], [T(hp), T(Q['kr']), T(Q['fr'])],
           circ(H[0], H[1], RH * s)]
    ang = math.atan2(ux, -uy)
    R = lambda px, py: T((hc[0] + px * math.cos(ang) - py * math.sin(ang), hc[1] + px * math.sin(ang) + py * math.cos(ang)))
    # two hair strands on the crown
    out.append([R(-5, -RH + 1), R(-8, -RH - 7), R(-13, -RH - 11)])
    out.append([R(4, -RH + 1), R(5, -RH - 8), R(1, -RH - 14)])
    side = face.endswith('_r')
    fc = face[:-2] if side else face
    eyes = (3, 13) if side else (-8, 8)
    shut = fc == 'closed' or (BLINK[0] and fc in ('smile', 'calm', 'o', 'puff'))
    if fc in ('smile', 'puff', 'calm', 'strain', 'o') and not shut:
        for e in eyes: c = R(e, -3); DOTS.append((c[0], c[1], 3.0 * s))
    if shut:
        for e in eyes: out.append([R(e - 4, -3), R(e, -1), R(e + 4, -3)])
    mx = 8 if side else 0
    if fc == 'smile': out.append([R(mx - 6, 7), R(mx - 3, 10), R(mx + 3, 10), R(mx + 6, 7)])
    if fc in ('puff', 'o'): out.append(circ(*R(mx, 10), 3.5 * s, n=10))
    if fc in ('calm', 'closed'): out.append([R(mx - 4, 9), R(mx + 4, 9)])
    if fc == 'strain':
        out += [[R(eyes[0] - 5, -11), R(eyes[0] + 3, -8)], [R(eyes[1] - 3, -8), R(eyes[1] + 5, -11)], [R(mx - 6, 9), R(mx - 2, 7), R(mx + 2, 9), R(mx + 6, 7)]]
    return out
# ---------- poses (figure units) ----------
STAND = dict(hip=(0, -28), neck=(0, -55), el=(-11, -42), hl=(-15, -31), er=(11, -42), hr=(15, -31), kl=(-5, -14), fl=(-8, 0), kr=(5, -14), fr=(8, 0))
STAND_SIDE = dict(hip=(0, -28), neck=(1, -55), el=(9, -45), hl=(21, -45), er=(7, -44), hr=(19, -44), kl=(2, -14), fl=(3, 0), kr=(-1, -14), fr=(-1, 0))
SQUAT = dict(hip=(-12, -15), neck=(4, -40), el=(12, -27), hl=(26, -25), er=(10, -26), hr=(24, -24), kl=(10, -14), fl=(0, 0), kr=(7, -13), fr=(-3, 0))
CURL_DN = dict(STAND, el=(-13, -40), hl=(-15, -28), er=(13, -40), hr=(15, -28))
CURL_UP = dict(STAND, el=(-13, -40), hl=(-17, -52), er=(13, -40), hr=(17, -52))
ARMS_UP = dict(STAND, el=(-14, -58), hl=(-27, -64), er=(14, -58), hr=(27, -64))
RUN_A = dict(hip=(0, -27), neck=(5, -54), el=(14, -44), hl=(22, -52), er=(-6, -44), hr=(-12, -36), kl=(9, -18), fl=(5, -5), kr=(-6, -13), fr=(-16, -6))
RUN_B = dict(hip=(0, -27), neck=(5, -54), el=(-6, -44), hl=(-12, -36), er=(14, -44), hr=(22, -52), kl=(-6, -13), fl=(-16, -6), kr=(9, -18), fr=(5, -5))
PLANK = dict(hip=(-16, -15), neck=(12, -24), el=(6, -11), hl=(5, 0), er=(7, -11), hr=(7, 0), kl=(-30, -8), fl=(-44, 0), kr=(-30, -8), fr=(-44, 0))
PUSH_DN = dict(hip=(-16, -9), neck=(12, -12), el=(-4, -8), hl=(5, 0), er=(-3, -8), hr=(7, 0), kl=(-30, -5), fl=(-44, 0), kr=(-30, -5), fr=(-44, 0))
PLANK = dict(PLANK, hc=(36, -32)); PUSH_DN = dict(PUSH_DN, hc=(32, -27))   # QA v1: the big head rests on the mat, never below it
TUCK = dict(hip=(0, -30), neck=(0, -56), el=(10, -46), hl=(14, -36), er=(10, -46), hr=(14, -36), kl=(14, -40), fl=(6, -28), kr=(14, -40), fr=(6, -28))
DOG = dict(hip=(-6, -46), neck=(14, -22), hc=(30, -30), el=(20, -11), hl=(25, 0), er=(21, -11), hr=(27, 0), kl=(-16, -23), fl=(-26, 0), kr=(-15, -23), fr=(-24, 0))
HALF = dict(hip=(0, -28), neck=(24, -32), el=(16, -22), hl=(14, -12), er=(17, -22), hr=(15, -12), kl=(1, -14), fl=(0, 0), kr=(-1, -14), fr=(-2, 0))
STAR = dict(hip=(0, -30), neck=(0, -57), el=(-14, -58), hl=(-27, -64), er=(14, -58), hr=(27, -64), kl=(-10, -17), fl=(-18, -5), kr=(10, -17), fr=(18, -5))
HAND = dict(hip=(0, -58), neck=(0, -34), hc=(0, -24), el=(-10, -14), hl=(-14, 0), er=(10, -14), hr=(14, 0), kl=(-4, -72), fl=(-6, -86), kr=(4, -72), fr=(6, -86))
REST = dict(hip=(-4, -26), neck=(6, -50), el=(12, -36), hl=(10, -22), er=(13, -36), hr=(12, -22), kl=(6, -13), fl=(2, 0), kr=(2, -13), fr=(-4, 0))
