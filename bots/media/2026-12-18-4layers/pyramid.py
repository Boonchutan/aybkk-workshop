"""The 4-layer pyramid from Boonchu's script (widest on top: 1 Sweat & stretch ... 4 The 1-on-1 deep layer), in the TOP band of the
1080x1030 drawing canvas. Bars drop in on 'There are 4 layers', layer 4 lights on 'layer four' (a small happy beginner pops beside it),
layer 2 on 'stuck in layer two' (a small stuck figure). Each layer heading shows the pyramid with that layer lit; at 'you can be in this
layer even as a beginner' layer 4 lights and the beginner hops in. Lit bar = black with white text (his list pill style); the others
white, dimmed when another is lit. Barlow Semi Condensed 800 (his on-screen list font). Usage: pyramid.py out.mov | --sheet t,.. out.jpg
ZH=1 (drawkit.ZH): the bar names from work/zh_final.json 'pyramid' in Noto Sans SC 900 at FSZ, each fitted inside its bar (pyr_zh.mov)."""
import sys, os, math, subprocess, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drawkit as K
from chibi import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = K.B; CW, CH = K.CW, K.CH; FPS = 24.0
LAB = ['Sweat & stretch', 'Breath & bandha', 'New asanas & inspiration', 'The 1-on-1 deep layer']
WID = [860, 730, 600, 470]; BH, GAP, Y0 = 56, 6, 163; CX = 470; FX_ = 985      # bars shifted left: the right side is free for the little figures
FS = 38; FSZ = 36; PADZ = 34
_PF = {}
def pfont(sz):
    if sz not in _PF:
        if K.ZH: _PF[sz] = ImageFont.truetype(B + 'fonts/NotoSansSC.ttf', sz); _PF[sz].set_variation_by_axes([900])
        else: _PF[sz] = ImageFont.truetype(B + 'fonts/BarlowSemiCondensed-800.ttf', sz)
    return _PF[sz]
FSI = [FS] * 4
if K.ZH:
    LAB = json.load(open(B + 'work/zh_final.json'))['pyramid']
    for i in range(4):
        FSI[i] = FSZ
        while pfont(FSI[i]).getlength(f'{i + 1}   {LAB[i]}') > WID[i] - 2 * PADZ: FSI[i] -= 1
# windows: (t0, t1, mode)
WIN = [(0.0, 9.73, 'intro'), (10.02, 12.36, 1), (27.36, 29.90, 2), (51.20, 54.20, 3), (100.0, 103.42, 4), (153.29, 155.90, 'cta')]
# Boonchu 18 Dec: 'dont reveal the layers until i say its name'. A layer's name shows only from the moment he says it (word times, v1 timeline
# like WIN); before that its bar is an empty numbered shape. The heading windows run a little longer so each new name stays up about 1.2 s.
NAME_T = [11.10, 28.35, 52.20, 101.45]
def lit_at(t, mode):
    if mode == 'intro':
        if 4.10 <= t < 6.70: return 4
        if 6.70 <= t < 9.73: return 2
        return None
    if mode == 'cta': return 4
    return mode
def render(t):
    cur = [w for w in WIN if w[0] <= t < w[1]]
    img = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    if not cur: return img
    t0, t1, mode = cur[0]; lit = lit_at(t, mode)
    d = ImageDraw.Draw(img)
    K.FILLS.clear(); K.DOTS.clear(); K.BLINK[0] = (t % 3.1) < 0.13
    for i in range(4):
        st = (0.30 + 0.22 * i) if mode == 'intro' else 0.0          # drop-in on 'layers' (new 0.46)
        k = K.cl((t - t0 - st) / 0.32) if mode == 'intro' else K.cl((t - t0) / 0.22)
        if k <= 0: continue
        s = 0.6 + 0.4 * K.ease_back(k); a = K.cl(k * 1.6)
        w, h = WID[i] * s, BH * s; cx = CX; cy = Y0 + i * (BH + GAP) + BH / 2
        on = lit == i + 1; dim = lit is not None and not on
        fill = (20, 18, 22, int(245 * a)) if on else (255, 255, 255, int((150 if dim else 225) * a))
        txtc = (255, 255, 255, int(255 * a)) if on else (24, 22, 26, int((120 if dim else 255) * a))
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=int(12 * s), fill=fill)
        f = pfont(FSI[i]) if s > 0.97 else pfont(max(10, int(FSI[i] * s)))
        num = f'{i + 1}'; full = f'{num}   {LAB[i]}'; bb = f.getbbox(full); ty = cy - (bb[1] + bb[3]) / 2
        rv = K.cl((t - NAME_T[i]) / 0.3)                         # 0 before he says the name, 1 once it is said
        xf = cx - f.getlength(full) / 2; xn = cx - f.getlength(num) / 2
        d.text((xn + (xf - xn) * K.ease(K.cl(rv * 2)), ty), num, font=f, fill=txtc)    # the number slides left first,
        rn = K.cl((rv - 0.5) / 0.5)                                                         # then the name fades in beside it
        if rn > 0:
            nc = txtc[:3] + (int(txtc[3] * rn),)
            d.text((xf + f.getlength(num + '   '), ty), LAB[i], font=f, fill=nc)
    figs = []
    if mode == 'intro' and t >= 3.08:            # 'A beginner can be in layer four': a small happy figure beside bar 4
        P = mix(STAND, ARMS_UP, K.osc(t - 3.2, 1.2)) if t < 6.7 else STAND
        figs += fig(P, FX_, Y0 + 3 * (BH + GAP) + BH + K.bob(t, 1.5), 1.0 * K.pop(t, 3.08), 'smile')
    if mode == 'intro' and 5.0 <= t:             # 'an advanced student can be stuck in layer two'
        x = FX_; f_ = Y0 + 1 * (BH + GAP) + BH
        figs += fig(STAND, x + (2.5 * math.sin(t * 22) if 6.1 < t < 7.6 else 0), f_, 1.0 * K.pop(t, 5.0), 'strain' if t > 6.1 else 'calm')
        if t > 6.1:
            for j in (-1, 1): figs += [[(x + j * 34, f_ - 70), (x + j * 46, f_ - 82)], [(x + j * 38, f_ - 52), (x + j * 52, f_ - 56)]]
    if mode == 'cta' and t >= 155.3:             # 'even as a beginner': the beginner hops onto bar 4
        u = K.cl((t - 155.3) / 0.45); yy = Y0 + 3 * (BH + GAP) + BH - 60 * math.sin(math.pi * u)      # a happy hop beside layer 4
        figs += fig(TUCK if 0 < u < 1 else ARMS_UP, FX_, yy, 1.2 * K.pop(t, 155.3), 'smile')
    if figs:
        ink = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); di = ImageDraw.Draw(ink); LW = 8
        for x, y, r in K.FILLS: di.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
        for pl in figs:
            if len(pl) > 1: di.line(pl, fill=K.INKC, width=LW, joint='curve')
            for p in (pl[0], pl[-1]): di.ellipse((p[0] - LW / 2, p[1] - LW / 2, p[0] + LW / 2, p[1] + LW / 2), fill=K.INKC)
        for x, y, r in K.DOTS: di.ellipse((x - r, y - r, x + r, y + r), fill=K.INKC)
        al = ink.getchannel('A'); halo = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); halo.paste(K.HALO, mask=al.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.5)))
        img = Image.alpha_composite(img, Image.alpha_composite(halo, ink))
    al = img.getchannel('A'); sh = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); sh.paste((0, 0, 0, 70), mask=al.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7)))
    out = Image.alpha_composite(sh, img)
    fo = min(1.0, (t1 - t) / 0.15)
    if fo < 1: out.putalpha(out.getchannel('A').point(lambda v: int(v * max(fo, 0))))
    return out
if __name__ == '__main__':
    if '--sheet' in sys.argv:
        j = sys.argv.index('--sheet'); ts = [float(v) for v in sys.argv[j + 1].split(',')]; outp = sys.argv[j + 2]
        tiles = []
        for tm in ts:
            base = K.bgframe(tm) if '--bg' in sys.argv else Image.new('RGBA', (1080, 1920), (205, 212, 214, 255))
            base.alpha_composite(render(tm)); ImageDraw.Draw(base).text((10, 10), '%.2f' % tm, fill=(220, 0, 0, 255))
            tiles.append(base.crop((0, 0, 1080, 1100)).convert('RGB').resize((432, 440)))
        cols = 5; S = Image.new('RGB', (432 * cols, 440 * ((len(tiles) + cols - 1) // cols)))
        for i, t_ in enumerate(tiles): S.paste(t_, ((i % cols) * 432, (i // cols) * 440))
        S.save(outp, quality=86); sys.exit()
    outp = sys.argv[1]; blank = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)).tobytes()
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{CW}x{CH}', '-r', '24', '-i', '-', '-c:v', 'qtrle', outp], stdin=subprocess.PIPE)
    for n in range(K.NF):
        t = K.warp(n / FPS); p.stdin.write(render(t).tobytes() if any(a <= t < b for a, b, _ in WIN) else blank)
    p.stdin.close(); p.wait(); print('frames', K.NF)
