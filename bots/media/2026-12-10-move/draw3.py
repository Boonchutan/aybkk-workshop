"""Big-head stick figures for the 'move your body with repetition' reel. Canvas 1080x300 RGBA, overlaid at CANVY (between the title and
his hair). One scene per line; the same little figure starts each line just repeating a move, then the line's extra thing arrives
(weights, non-stop, rest, body weight, flips, breath/stretch/bandha). Pen draw-on, poses on twos, small line boil, black ink, white halo.
Times are NEW (edited) seconds. Usage: draw3.py out.mov [--frames t1,t2,...]"""
import math, subprocess, sys, random, os, imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chibi import *
import bmap, oldmap
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1080, 300; FL = 272; FPS = 24.0; LW = 10; SC = 1.95; FX = 400
# Boonchu: bigger figures when there is room. Scenes are laid out on the old 1080x300 grid, then scaled by K around (FX, FL) into
# the real canvas CW x CH (floor at FLR, figure x at FXR).
K = 1.30; CW, CH = 1080, 330; FLR, FXR = 318, 330
FONT = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/bvid/fonts/Montserrat.ttf'
ZFONT = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/bvid/fonts/NotoSansSC.ttf'
ZH = '--zh' in sys.argv
ZMAP = {'EXERCISE': '运动', 'WEIGHT TRAINING': '重量训练', 'CIRCUIT TRAINING': '循环训练', 'HIIT': 'HIIT', 'CALISTHENICS': '自重训练',
        'GYMNASTICS': '体操', 'ASHTANGA YOGA': '阿斯汤加瑜伽', 'AYBKK': 'AYBKK', 'REST': '休息', 'BANDHA': '班达'}
if ZH and os.path.exists(bmap.B + 'work/zh_final.json'):       # labels from the reviewed translation
    import json as _j; ZMAP.update(_j.load(open(bmap.B + 'work/zh_final.json'))['labels'])
NOLAB = {'EXERCISE', 'WEIGHT TRAINING', 'CIRCUIT TRAINING', 'HIIT', 'CALISTHENICS', 'GYMNASTICS', 'ASHTANGA YOGA', 'REST', 'BANDHA'}   # list version: the on-screen list names them
FONTS = {}
def font(sz):
    k = ('zh' if ZH else 'en', sz)
    if k not in FONTS:
        f = ImageFont.truetype(ZFONT if ZH else FONT, sz); f.set_variation_by_axes([900 if ZH else 800]); FONTS[k] = f
    return FONTS[k]
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def osc(t, per): return 0.5 - 0.5 * math.cos(2 * math.pi * t / per)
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
                r = (budget - acc) / d if d else 0; pts.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)); acc = budget; break
        budget -= L
        if len(pts) > 1: out.append(pts)
    return out
def floor(x0, x1, y=FL): return [[(x0, y), (x1, y)]]
def mat(x0, x1, y=FL): return [[(x0, y), (x1, y)], [(x0 + 5, y - 8), (x1 - 5, y - 8)]]
def at(P, j, x, f, s=SC): return (x + P[j][0] * s, f + P[j][1] * s)
def dumbbell(p, s=1.0):
    x, y = p; return [[(x - 11 * s, y), (x + 11 * s, y)], [(x - 11 * s, y - 9 * s), (x - 11 * s, y + 9 * s)], [(x + 11 * s, y - 9 * s), (x + 11 * s, y + 9 * s)]]
def loop(cx, cy, rx, ry, a0=200, a1=500):
    pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / 40)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / 40))) for i in range(41)]
    a, b = pts[-1], pts[-3]; g = math.atan2(a[1] - b[1], a[0] - b[0])
    return [pts, [(a[0] - 16 * math.cos(g - 0.5), a[1] - 16 * math.sin(g - 0.5)), a, (a[0] - 16 * math.cos(g + 0.5), a[1] - 16 * math.sin(g + 0.5))]]
def watch(cx, cy, r=24, k=0.0):
    a = -90 + 360 * k
    return [circ(cx, cy, r), [(cx, cy), (cx + r * 0.7 * math.cos(math.radians(a)), cy + r * 0.7 * math.sin(math.radians(a)))], [(cx - 6, cy - r - 8), (cx + 6, cy - r - 8)], [(cx, cy - r - 8), (cx, cy - r)]]
def drops(x, y, k):
    o = (k * 30) % 30
    return [circ(x, y + o * 0.5, 3, n=8), circ(x + 16, y - 12 + o * 0.4, 3, n=8)]
def motion(x, y, n=3, dx=14, h=40):
    return [[(x - i * dx, y - h / 2 + i * 6), (x - i * dx, y + h / 2 - i * 6)] for i in range(n)]
def wave(x0, y, x1, ph=0.0, amp=7):
    return [[(x0 + (x1 - x0) * i / 24, y + amp * math.sin(i / 24 * 2.5 * 2 * math.pi + ph)) for i in range(25)]]
SCN = []
def scene(t0, t1):
    def deco(fn): SCN.append((t0, t1, fn)); return fn
    return deco
LX, LY, LS = 760, 150, 46            # label: centre x, y, size
def bounce(t, t0, face='smile'):     # the base 'move with repetition': little knee bends, counted
    k = osc(t - t0, 0.9)
    return mix(STAND, dict(STAND, hip=(0, -24), neck=(0, -51), kl=(-7, -12), kr=(7, -12), el=(-12, -38), hl=(-17, -28), er=(12, -38), hr=(17, -28)), k)
def count(t, t0, per=0.9, x=FX + 110, y=60):
    n = int((t - t0) / per) + 1
    return [(str(min(n, 9)), x, y, 34)]
def intro(t, t0):
    return reveal(floor(FX - 150, FX + 150), seg(t, t0, t0 + 0.2))

@scene(0.0, 4.26)            # Move your body with repetition is exercise.
def s1(t):
    t0 = 0.62; L = intro(t, t0); T = []
    P = mix(STAND_SIDE, SQUAT, osc(t - 1.0, 1.1)) if t > 1.0 else STAND_SIDE
    L += fig(P, FX, FL, SC * pop(t, 0.64), 'puff_r' if t > 1.0 else 'smile_r')
    if t > 1.5: T += count(t, 1.0, 1.1)
    if t > 3.2: T += [('EXERCISE', LX, LY, LS)]
    return L, T

@scene(4.26, 8.98)           # ... with weight, it's weight training.
def s2(t):
    t0 = 4.26; L = intro(t, t0); T = []
    w = t > 6.95; P = mix(CURL_DN, CURL_UP, osc(t - t0 - 0.5, 1.0 if w else 0.8))
    L += fig(P, FX, FL, SC * pop(t, t0 + 0.05), 'strain' if w else 'smile')
    if w: L += reveal(dumbbell(at(P, 'hl', FX, FL)) + dumbbell(at(P, 'hr', FX, FL)), seg(t, 6.95, 7.25))
    if t > t0 + 0.9: T += count(t, t0 + 0.5, 1.0 if w else 0.8)
    if t > 7.95: T += [('WEIGHT TRAINING', LX, LY, LS - 4)]
    return L, T

@scene(8.98, 14.53)          # ... with weight, non-stop, circuit training.
def s3(t):
    t0 = 8.98; L = intro(t, t0); T = []
    if t < 12.05:
        P = mix(CURL_DN, CURL_UP, osc(t - t0 - 0.4, 0.9)); L += fig(P, FX, FL, SC * pop(t, t0 + 0.05), 'strain')
        if t > 11.25: L += reveal(dumbbell(at(P, 'hl', FX, FL)) + dumbbell(at(P, 'hr', FX, FL)), seg(t, 11.25, 11.5))
    else:
        k = ((t - 12.05) / 0.42) % 2; P = mix(RUN_A, RUN_B, ease(k if k < 1 else 2 - k))
        L += fig(P, FX, FL, SC, 'puff_r') + reveal(loop(FX, FL - 115, 175, 120, 295, 590), seg(t, 12.05, 12.5)) + motion(FX - 70, FL - 60)
    if t > 13.2: T += [('CIRCUIT TRAINING', LX + 30, LY, LS - 6)]
    return L, T

@scene(14.53, 22.75)         # ... as hard as you can with short rest, it's high intensity interval training, HIIT.
def s4(t):
    t0 = 14.53; L = intro(t, t0); T = []
    if t < 16.95: P = bounce(t, t0); face = 'smile'; ph = 0
    elif t < 18.25 or t > 19.25:
        ph = (t - 16.95) / 0.45; k = ph % 1; P = mix(SQUAT_F, STAR, ease(k * 2) if k < 0.5 else ease(2 - k * 2)); face = 'strain'
        L += drops(FX + 70, FL - 190, t)
    else:
        P = REST; face = 'o'; ph = 0; L += reveal(watch(FX + 150, FL - 160, 26, (t - 18.25) / 1.0), seg(t, 18.25, 18.45))
        T += [('REST', FX + 150, FL - 95, 30)]
    lift = -14 * math.sin(math.pi * ((t - 16.95) / 0.45 % 1)) if (16.95 <= t < 18.25 or t > 19.25) else 0
    L += fig(P, FX, FL + lift, SC * 0.93 * pop(t, t0 + 0.05), face)
    if t > 19.45: T += [('HIIT', LX, LY, LS + 10)]
    return L, T

@scene(22.75, 27.86)         # ... with your body weight is calisthenics.
def s5(t):
    t0 = 22.75; L = intro(t, t0); T = []
    if t < 25.6: P = bounce(t, t0); L += fig(P, FX, FL, SC * pop(t, t0 + 0.05), 'smile')
    else:
        k = osc(t - 25.6, 0.9); P = mix(PLANK, PUSH_DN, k); L += fig(P, FX + 40, FL, SC, 'strain_r')
        T += count(t, 25.6, 0.9, FX + 150, 70)
    if t > 26.85: T += [('CALISTHENICS', LX + 20, LY, LS - 4)]
    return L, T

@scene(27.86, 34.67)         # ... with your body weight with flips and jumps, it's gymnastics.
def s6(t):
    SC = 1.95 * 0.92
    t0 = 27.86; L = intro(t, t0); T = []
    if t < 30.6: P = bounce(t, t0); L += fig(P, FX, FL, SC * pop(t, t0 + 0.05), 'smile')
    elif t < 31.7: k = osc(t - 30.6, 0.9); L += fig(mix(PLANK, PUSH_DN, k), FX + 40, FL, SC, 'strain_r')
    elif t < 31.9:
        q = ease((t - 31.7) / 0.2); P0 = mix(PLANK, PUSH_DN, osc(31.7 - 30.6, 0.9)); L += fig(mix(P0, SQUAT_F, q), FX + 40 * (1 - q), FL, SC, 'smile')
    else:
        u = (t - 31.9) % 1.3
        if u < 0.85:
            k = u / 0.85; h = -70 * math.sin(math.pi * k); P = mix(SQUAT_F, TUCK, ease(min(1, k * 3))) if k < 0.85 else mix(TUCK, STAND, ease((k - 0.85) / 0.15))
            L += fig(P, FX, FL + h, SC, 'smile', rot=-360 * k, piv=(0, -45))
        else: L += fig(STAR, FX, FL, SC, 'smile')
    if t > 33.6: T += [('GYMNASTICS', LX, LY, LS - 2)]
    return L, T

FLOW = [HALF, PLANK, PUSH_DN, DOG, HALF, ARMS_UP, HALF]
def offx(Q): return 40 if Q in (PLANK, PUSH_DN, DOG) else 0
@scene(34.67, 44.40)         # ... with breathing, with stretching, with bandha, non-stop, it's Ashtanga yoga.
def s7(t):
    t0 = 34.67; T = []
    L = reveal(mat(FX - 120, FX + 140), seg(t, t0, t0 + 0.25))
    x = FX - 10
    if t < 36.9: P = bounce(t, t0); face = 'smile'
    elif t < 38.55: P = mix(PLANK, PUSH_DN, osc(t - 36.9, 0.9)); face = 'strain_r'; x = FX + 30
    elif t < 39.55: P = mix(STAND, ARMS_UP, osc(t - 38.55, 1.6)); face = 'closed'
    elif t < 40.7: P = mix(STAND_SIDE, HALF, seg(t, 39.55, 40.0)); face = 'calm_r'
    elif t < 41.8: P = HALF; face = 'calm_r'
    else:
        u = ((t - 41.8) / 0.7) % (len(FLOW) - 1); i = int(u); k = ease(u - i); P = mix(FLOW[i], FLOW[i + 1], k)
        face = 'calm_r'; x = FX - 10 + offx(FLOW[i]) + (offx(FLOW[i + 1]) - offx(FLOW[i])) * k
    L += fig(P, x, FL - 8, SC * pop(t, t0 + 0.05), face)
    hc, _ = headc(P)
    if t > 38.55: L += reveal(wave(x + hc[0] * SC + 60, FL - 8 + hc[1] * SC + 10, x + hc[0] * SC + 170, ph=t * 5), seg(t, 38.55, 38.85))
    if 40.7 < t: 
        bp = (x + (P['hip'][0] * 0.7 + P['neck'][0] * 0.3) * SC, FL - 8 + (P['hip'][1] * 0.7 + P['neck'][1] * 0.3 + 9) * SC)
        r = 13 + 5 * math.sin(t * 8); L += [circ(bp[0], bp[1], r, n=16)]; DOTS.append((bp[0], bp[1], 5))
        if t < 41.8: T += [('BANDHA', bp[0] - 120, bp[1] - 10, 26)]
    if t > 41.8: L += reveal(loop(FX + 10, FL - 110, 190, 118), seg(t, 41.8, 42.2))
    if t > 43.2: T += [('ASHTANGA YOGA', LX + 40, LY - 10, LS - 6)]
    return L, T

@scene(44.40, 99.0)          # Come try at AYBKK.
def s8(t):
    t0 = 44.40; T = []
    L = reveal(mat(FX - 260, FX + 260), seg(t, t0, t0 + 0.2))
    for i, dx in enumerate((-160, 0, 160)):
        P = mix(STAND, ARMS_UP, osc(t - t0 - 0.15 * i, 0.8)) if t > t0 + 0.5 else STAND
        L += fig(P, FX + dx, FL - 8, 1.45 * pop(t, t0 + 0.05 + 0.1 * i), 'smile')
    if t > 45.0: T += [('AYBKK', LX + 60, LY - 10, LS + 14)]
    return L, T

HOOKFLOW = [HALF, PLANK, PUSH_DN, DOG, HALF, ARMS_UP, HALF]
def hook_scene(t):                  # hook: 'with stretching, with bandha, non-stop...' (no label: the payoff comes at the end)
    T = []; L = reveal(mat(FX - 120, FX + 140), seg(t, -0.25, -0.01)); x = FX - 10
    if t < 0.22: P = STAND_SIDE; face = 'smile_r'
    elif t < 1.37: P = mix(STAND_SIDE, HALF, ease_back((t - 0.22) / 0.5)); face = 'calm_r'
    elif t < 2.46: P = HALF; face = 'calm_r'
    else:
        u = ((t - 2.46) / 0.62) % (len(HOOKFLOW) - 1); i = int(u); k = ease(u - i); P = mix(HOOKFLOW[i], HOOKFLOW[i + 1], k); face = 'calm_r'
        x = FX - 10 + offx(HOOKFLOW[i]) + (offx(HOOKFLOW[i + 1]) - offx(HOOKFLOW[i])) * k
    L += fig(P, x, FL - 8, SC * pop(t, -0.4), face)
    if 1.37 <= t:
        bp = (x + (P['hip'][0] * 0.7 + P['neck'][0] * 0.3) * SC, FL - 8 + (P['hip'][1] * 0.7 + P['neck'][1] * 0.3 + 9) * SC)
        r = 13 + 5 * math.sin(t * 8); L += [circ(bp[0], bp[1], r, n=16)]; DOTS.append((bp[0], bp[1], 5))
        if t < 2.46: T += [('BANDHA', bp[0] - 120, bp[1] - 10, 26)]
    if t > 2.46: L += reveal(loop(FX + 10, FL - 110, 190, 118), seg(t, 2.46, 2.8))
    return L, T
SQUAT_F = dict(hip=(0, -17), neck=(0, -43), el=(-14, -32), hl=(-20, -22), er=(14, -32), hr=(20, -22), kl=(-14, -12), fl=(-10, 0), kr=(14, -12), fr=(10, 0))
INKC = (24, 22, 26, 255); HALO = (255, 255, 255, 235)
def boil(lines, key):
    rnd = random.Random(key); return [[(x + rnd.uniform(-1.1, 1.1), y + rnd.uniform(-1.1, 1.1)) for x, y in pl] for pl in lines]
def render(tn):
    FILLS.clear(); DOTS.clear(); BLINK[0] = (tn % 3.1) < 0.13
    img = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    if tn < bmap.H0:
        t0, t1, fn, tb = 0.0, bmap.H0, hook_scene, tn
    else:
        tb = oldmap.m2n(bmap.n2m(tn)) - oldmap.H0; cur = [(a, b, f) for a, b, f in SCN if a <= tb < b]
        if not cur: return img
        t0, t1, fn = cur[0]
    lines, texts = fn(min(max(tb, t0), t1 - 0.001))
    TR = lambda x, y: (FXR + (x - FX) * K, FLR + (y - FL) * K)
    lines = [[TR(*p) for p in pl] for pl in lines]
    fills = [(*TR(x, y), r * K) for x, y, r in FILLS]; dots = [(*TR(x, y), r * K) for x, y, r in DOTS]
    texts = [(tx, *TR(x, y), sz * 1.12) for tx, x, y, sz in texts]
    W, H = CW, CH; LWK = round(LW * 1.12)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ink = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ink)
    for x, y, r in fills: d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
    for pl in lines:
        if len(pl) > 1: d.line(pl, fill=INKC, width=LWK, joint='curve')
        for p in (pl[0], pl[-1]): d.ellipse((p[0] - LWK / 2 + .5, p[1] - LWK / 2 + .5, p[0] + LWK / 2 - .5, p[1] + LWK / 2 - .5), fill=INKC)
    for x, y, r in dots: d.ellipse((x - r, y - r, x + r, y + r), fill=INKC)
    if '--nolabels' in sys.argv: texts = [x for x in texts if x[0] not in NOLAB]
    for txt, x, y, sz in texts:
        if ZH: txt = ZMAP.get(txt, txt)
        f = font(int(sz * (1.15 if ZH else 1.0))); w = f.getlength(txt)
        x = min(max(x, w / 2 + 16), W - w / 2 - 16); d.text((x - w / 2, y - f.size * 0.6), txt, font=f, fill=INKC)
    a = ink.getchannel('A')
    halo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); halo.paste(HALO, mask=a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.8)))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 60), mask=a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(6)))
    out = Image.alpha_composite(Image.alpha_composite(sh, halo), ink)
    fo = min(1.0, (t1 - tb) / 0.1)
    if fo < 1 and t1 < 90: out.putalpha(out.getchannel('A').point(lambda v: int(v * max(fo, 0))))
    return out
if __name__ == '__main__':
    out = sys.argv[1]
    if '--frames' in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        tiles = [render(tm) for tm in ts]; cols = 4; rows = (len(tiles) + cols - 1) // cols
        W, H = CW, CH; sheet = Image.new('RGB', (W * cols // 2, H * rows // 2), (214, 208, 196))
        for i, (tm, im) in enumerate(zip(ts, tiles)):
            bg = Image.new('RGBA', (W, H), (214, 208, 196, 255)); bg.alpha_composite(im); ImageDraw.Draw(bg).text((8, 4), '%.2f' % tm, fill=(200, 0, 0, 255))
            sheet.paste(bg.convert('RGB').resize((W // 2, H // 2)), ((i % cols) * W // 2, (i // cols) * H // 2))
        sheet.save(out, quality=88); sys.exit()
    p = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{CW}x{CH}', '-r', '24', '-i', '-', '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    for n in range(bmap.NF): p.stdin.write(render(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print('frames', bmap.NF)
