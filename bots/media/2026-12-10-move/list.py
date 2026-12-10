"""On-screen ladder list (Boonchu, 10 Dec: 'text on screen, list on the left side, arrow down (right side of my face): Repetition ->
exercise, then disappear; Repetition > non-stop -> circuit training... they will see Ashtanga does a lot').
Left column beside his face (keep x <= 225 above y 1100). Each word pops in (ease-back) when he says it, a down arrow draws first,
the sport lands in a black pill. Each list fades when the next line starts; the Ashtanga list stays to the end.
Canvas LW x LH RGBA at (0, LY). Times are reel seconds. Usage: list.py out.mov [--zh] [--frames t,t,...]"""
import sys, os, math, json, subprocess, imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FF = imageio_ffmpeg.get_ffmpeg_exe(); B = bmap.B; FPS = 24.0
LW, LH, LY = 320, 760, 530
X0, TOP, MAXW = 28, 22, 192
ZH = '--zh' in sys.argv
END = bmap.END + 1
# (appear time, fade-out time, [(item, time), ...], (result, time))
LINES = [
 (0.10, 3.40, [('Stretching', 0.20), ('Bandha', 1.32), ('Non-stop...', 2.66)], None),
 (3.66, 7.52, [('Repetition', 4.56)], ('Exercise', 6.06)),
 (7.62, 12.04, [('Repetition', 8.45), ('Weight', 9.80)], ('Weight training', 10.81)),
 (12.14, 17.44, [('Repetition', 12.92), ('Weight', 14.16), ('Non-stop', 15.16)], ('Circuit training', 16.04)),
 (17.54, 26.14, [('Repetition', 18.37), ('As hard as you can', 19.78), ('Short rest', 21.09)], ('HIIT', 22.25)),
 (26.24, 31.18, [('Repetition', 27.10), ('Body weight', 28.62)], ('Calisthenics', 29.70)),
 (31.28, 37.87, [('Repetition', 32.05), ('Body weight', 33.60), ('Flips & jumps', 34.72)], ('Gymnastics', 36.45)),
 (37.97, END, [('Repetition', 38.74), ('Body weight', 40.30), ('Breathing', 41.90), ('Stretching', 42.74), ('Bandha', 43.88), ('Non-stop', 45.20)], ('Ashtanga yoga', 46.30)),
]
ZT = {}
if ZH and os.path.exists(B + 'work/list_zh.json'): ZT = json.load(open(B + 'work/list_zh.json'))
FONT = B + 'fonts/BarlowSemiCondensed-800.ttf'; ZFONT = B + 'fonts/NotoSansSC.ttf'   # condensed: bigger words in the narrow column
_fc = {}
def font(sz):
    k = (ZH, sz)
    if k not in _fc:
        f = ImageFont.truetype(ZFONT if ZH else FONT, sz)
        if ZH: f.set_variation_by_axes([900])
        _fc[k] = f
    return _fc[k]
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_back(x):
    x = cl(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def wrap(txt, f, maxw):
    if '|' in txt: return txt.split('|')
    if f.getlength(txt) <= maxw or ZH: return [txt]      # ZH: never split a word, the font shrinks instead
    ws = txt.split(); best = None
    for k in range(1, len(ws)):
        a, b = ' '.join(ws[:k]), ' '.join(ws[k:]); m = max(f.getlength(a), f.getlength(b))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1] if best else [txt]
SZ, PSZ, LHT, ARH = 42, 42, 44, 34
if ZH: LHT = 54          # Chinese glyphs fill the whole em box: more room before the arrow
INK = (24, 22, 26, 255); HALO = (255, 255, 255, 240)
PS = {}
PX0, PMAX = 20, 192          # pill: left edge and widest text (pill right edge stays <= 228, clear of his ear)
def layout(items, result):
    """y positions for each item (top), the arrows and the pill, in canvas px."""
    f = font(SZ); y = TOP; out = []
    for i, (txt, t) in enumerate(items):
        txt = ZT.get(txt, txt); rows = wrap(txt, f, MAXW)
        if i: out.append(('arrow', y, t)); y += ARH
        isz = SZ
        while max(font(isz).getlength(r) for r in rows) > MAXW and isz > 30: isz -= 1
        out.append(('item', y, t, rows, isz)); y += LHT * len(rows)
    if result:
        txt = ZT.get(result[0], result[0]); fp = font(PSZ); rows = wrap(txt, fp, PMAX)
        ps = PSZ
        while max(font(ps).getlength(r) for r in rows) > PMAX and ps > 22: ps -= 1
        PS[result[0]] = ps
        out.append(('arrow', y, result[1])); y += ARH
        out.append(('pill', y, result[1], rows, ps)); y += int(ps * 1.25) * len(rows) + 22
    return out, y
def render(t):
    img = Image.new('RGBA', (LW, LH), (0, 0, 0, 0))
    cur = [L for L in LINES if L[0] <= t < L[1]]
    if not cur: return img
    a0, a1, items, result = cur[0]
    fade = cl((a1 - t) / 0.12) if a1 < END else 1.0
    els, _ = layout(items, result)
    ink = Image.new('RGBA', (LW, LH), (0, 0, 0, 0)); d = ImageDraw.Draw(ink)
    pill = Image.new('RGBA', (LW, LH), (0, 0, 0, 0)); dp = ImageDraw.Draw(pill)
    for e in els:
        kind, y, te = e[0], e[1], e[2]
        if kind == 'arrow':
            k = cl((t - (te - 0.22)) / 0.18)
            if k <= 0: continue
            ax = X0 + 16; y1 = y + 4 + (ARH - 10) * k
            d.line([(ax, y + 3), (ax, y1 + 1)], fill=(255, 255, 255, 255), width=10)
            if k >= 1: d.polygon([(ax - 13, y1 - 14), (ax + 13, y1 - 14), (ax, y1 + 5)], fill=(255, 255, 255, 255))
            d.line([(ax, y + 4), (ax, y1)], fill=INK, width=6)
            if k >= 1: d.polygon([(ax - 10, y1 - 12), (ax + 10, y1 - 12), (ax, y1 + 2)], fill=INK)
            continue
        if t < te: continue
        s = 0.6 + 0.4 * ease_back((t - te) / 0.32)
        rows = e[3]
        if kind == 'item':
            f = font(int(e[4] * s))
            for r, row in enumerate(rows): d.text((X0, y + r * LHT * s), row, font=f, fill=INK, stroke_width=2, stroke_fill=(255, 255, 255, 255))
        else:
            ps = e[4]; fp = font(int(ps * s)); w = max(fp.getlength(r) for r in rows); rh = int(ps * 1.25 * s)
            dp.rounded_rectangle((PX0, y, PX0 + w + 16, y + rh * len(rows) + 14), radius=12, fill=(20, 18, 22, 235))
            for r, row in enumerate(rows): dp.text((PX0 + 8, y + 4 + r * rh), row, font=fp, fill=(255, 255, 255, 255))
    al = ink.getchannel('A')
    halo = Image.new('RGBA', (LW, LH), (0, 0, 0, 0))     # v4b: no soft halo, the thin white outline is drawn with the text
    sh = Image.new('RGBA', (LW, LH), (0, 0, 0, 0)); sh.paste((0, 0, 0, 60), mask=Image.composite(al, pill.getchannel('A'), al).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4)))
    out = Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(sh, halo), ink), pill)
    if fade < 1: out.putalpha(out.getchannel('A').point(lambda v: int(v * fade)))
    return out
if __name__ == '__main__':
    out = sys.argv[1]
    if '--frames' in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        sheet = Image.new('RGB', (LW * len(ts), LH), (205, 200, 190))
        for i, t in enumerate(ts):
            im = render(t); bg = Image.new('RGBA', (LW, LH), (205, 200, 190, 255)); bg.alpha_composite(im)
            ImageDraw.Draw(bg).text((4, 4), '%.2f' % t, fill=(200, 0, 0, 255)); sheet.paste(bg.convert('RGB'), (i * LW, 0))
        sheet.save(out, quality=88); sys.exit()
    for L in LINES:
        els, h = layout(L[2], L[3])
        if h > LH - 10: raise SystemExit(f'list too tall: {h}')
    p = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{LW}x{LH}', '-r', '24', '-i', '-', '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    for n in range(bmap.NF): p.stdin.write(render(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print('frames', bmap.NF)
