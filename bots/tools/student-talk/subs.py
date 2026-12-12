"""subs.py plan.json out.mov [--frames t,t,...]: bottom band 1080x620 RGBA placed at y BY of the 1080x1920 frame.
Chinese line(s) big (Noto Sans SC 900), English smaller under it (Montserrat 800), both white with a black edge and soft shadow.
Name tag (honey pill, oxblood text) when a speaker starts. Times are output seconds."""
import json, sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
W, H, BY = 1080, 620, 1230; FPS = 30
P = json.load(open(sys.argv[1]))
_f = {}
def font(kind, sz):
    k = (kind, sz)
    if k not in _f:
        if kind == 'zh': f = ImageFont.truetype(B + 'fonts/NotoSansSC.ttf', sz); f.set_variation_by_axes([900])
        elif kind == 'en': f = ImageFont.truetype(B + 'fonts/Montserrat.ttf', sz); f.set_variation_by_axes([800])
        else: f = ImageFont.truetype(B + 'fonts/Montserrat.ttf', sz); f.set_variation_by_axes([700])
        _f[k] = f
    return _f[k]
ZS, ES, MAXW = 78, 40, 990
def fit(text, kind, sz, minsz):
    while sz > minsz and max(font(kind, sz).getlength(l) for l in text.split('\n')) > MAXW: sz -= 1
    return font(kind, sz)
def wrap_en(t, f):
    if '\n' in t or f.getlength(t) <= MAXW: return t.split('\n')
    ws = t.split(); best = None
    for k in range(1, len(ws)):
        a, b = ' '.join(ws[:k]), ' '.join(ws[k:]); m = max(f.getlength(a), f.getlength(b))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]
cache = {}
def card(zh, en):
    if (zh, en) in cache: return cache[(zh, en)]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    fz = fit(zh, 'zh', ZS, 48); zl = zh.split('\n') if zh else []
    fe = font('en', ES); el = wrap_en(en, fe) if en else []
    if el and max(fe.getlength(l) for l in el) > MAXW: fe = fit('\n'.join(el), 'en', ES, 28)
    zh_h = len(zl) * int(fz.size * 1.22); en_h = len(el) * int(fe.size * 1.25)
    y = 300 - (zh_h + 14 + en_h) // 2 if el else 300 - zh_h // 2      # block centred on band y 300 (frame y 1530)
    for l in zl:
        d.text(((W - fz.getlength(l)) / 2, y), l, font=fz, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(15, 12, 14, 255)); y += int(fz.size * 1.22)
    y += 14
    for l in el:
        d.text(((W - fe.getlength(l)) / 2, y), l, font=fe, fill=(255, 246, 228, 255), stroke_width=3, stroke_fill=(15, 12, 14, 255)); y += int(fe.size * 1.25)
    a = img.getchannel('A'); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 120), mask=a.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(8)))
    out = Image.alpha_composite(sh, img); cache[(zh, en)] = out; return out
def tag(name, place, k):
    f1 = font('tag', 40); f2 = font('zh', 30)
    w1 = f1.getlength(name); w2 = f2.getlength(place) if place else 0
    pw = int(w1 + (w2 + 26 if place else 0) + 48); ph = 66
    im = Image.new('RGBA', (pw + 20, ph + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 10 + pw, 10 + ph), radius=33, fill=(214, 163, 92, 245))
    d.text((34, 10 + (ph - 46) / 2), name, font=f1, fill=(95, 28, 35, 255))
    if place: d.text((34 + w1 + 22, 10 + (ph - 40) / 2), place, font=f2, fill=(95, 28, 35, 235))
    s = 0.6 + 0.4 * min(1, k)        # pop in
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
def render(t):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for n in P.get('names', []):
        if n['t0'] <= t < n['t1']:
            k = (t - n['t0']) / 0.25; fo = min(1, (n['t1'] - t) / 0.2)
            im = tag(n['name'], n.get('place', ''), k)
            if fo < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * fo)))
            img.alpha_composite(im, (int(n.get('x', 40)), 40))
    for s in P['subs']:
        if s['t0'] <= t < s['t1']:
            img.alpha_composite(card(s['zh'], s.get('en', '')))
    return img
if __name__ == '__main__':
    out = sys.argv[2]
    if '--frames' in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        S = Image.new('RGB', (W // 2 * len(ts), H // 2), (90, 80, 70))
        for i, t in enumerate(ts):
            bg = Image.new('RGBA', (W, H), (120, 105, 90, 255)); bg.alpha_composite(render(t)); S.paste(bg.convert('RGB').resize((W // 2, H // 2)), (i * W // 2, 0))
        S.save(out, quality=88); sys.exit()
    N = round(P['duration'] * FPS)
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(render(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('frames', N)
