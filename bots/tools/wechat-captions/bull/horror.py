"""horror.py: kids-horror caption look. Text in a playful Chinese font, slime fill with a dark outline, drips that grow
from the bottom of the strokes after the caption pops in, a little wobble per character."""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
FONTS = {'kuaile': B + 'fonts/ZCOOLKuaiLe-Regular.ttf', 'huangyou': B + 'fonts/ZCOOLQingKeHuangYou-Regular.ttf'}
STY = {
    'slime': dict(top=(178, 240, 92), bot=(58, 170, 84), line=(38, 12, 44), drip=True),
    'teal': dict(top=(120, 236, 214), bot=(20, 150, 140), line=(38, 12, 44), drip=True),
    'blood': dict(top=(240, 70, 70), bot=(150, 10, 24), line=(30, 6, 10), drip=True),
    'bone': dict(top=(255, 252, 240), bot=(222, 214, 196), line=(38, 12, 44), drip=True),
    'gold': dict(top=(250, 214, 96), bot=(206, 150, 30), line=(38, 12, 44), drip=True),
}
_fc = {}
def font(kind, sz):
    k = (kind, sz)
    if k not in _fc: _fc[k] = ImageFont.truetype(FONTS[kind], sz)
    return _fc[k]
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def text_mask(lines, kind, sz, gap, t, seed, wob, skip=''):
    """mask of the text with a tiny per-character wobble (rotation + bob), lines centred."""
    f = font(kind, sz); lh = int(sz * gap)
    widths = [sum(f.getlength(c) for c in l) for l in lines]
    W = int(max(widths) + sz * 1.2); H = int(lh * len(lines) + sz * 1.6)
    M = Image.new('L', (W, H), 0)
    rnd = random.Random(seed)
    for li, l in enumerate(lines):
        x = (W - widths[li]) / 2; y = sz * 0.3 + li * lh
        for ci, c in enumerate(l):
            cw = f.getlength(c); ph = rnd.random() * 6.28
            ang = wob * 6 * math.sin(t * 5.0 + ph) + rnd.uniform(-4, 4)
            dy = wob * sz * 0.03 * math.sin(t * 6.3 + ph * 1.7)
            g = Image.new('L', (int(cw + sz * 0.6), int(sz * 1.6)), 0)
            if c not in skip: ImageDraw.Draw(g).text((sz * 0.3, sz * 0.15), c, font=f, fill=255)
            g = g.rotate(ang, resample=Image.BICUBIC, center=(g.width / 2, g.height * 0.55))
            M.paste(255, (int(x - sz * 0.3), int(y + dy)), g)
            x += cw
    return M
def drips(M, sz, t, seed, n_per=0.9):
    """drip shapes hanging from bottom edges of the mask; length grows with t."""
    a = np.array(M) > 127
    H, W = a.shape
    bottom = a[:-1] & ~a[1:]
    ys, xs = np.nonzero(bottom)
    D = Image.new('L', (W, H + int(sz * 1.2)), 0); d = ImageDraw.Draw(D)
    if not len(xs): return D
    rnd = random.Random(seed * 7 + 3)
    # pick drip roots: lowest bottom edges first, spread out
    order = np.argsort(-ys); picked = []
    want = max(2, int(W / sz * n_per))
    for k in order:
        x, y = int(xs[k]), int(ys[k])
        if y < H * 0.25: continue
        if all(abs(x - px) > sz * 0.55 for px, _ in picked):
            picked.append((x, y))
        if len(picked) >= want * 2: break
    rnd.shuffle(picked); picked = picked[:want]
    for i, (x, y) in enumerate(picked):
        L = sz * rnd.uniform(0.18, 0.75); w = sz * rnd.uniform(0.07, 0.12)
        st = rnd.uniform(0.0, 0.35); g = ease((t - st) / 0.9) * 0.85 + 0.15 * min(1, max(0, t - st) / 4)
        ln = L * g
        if ln < 2: continue
        # tapered neck + round bulb
        d.polygon([(x - w * 0.75, y - 2), (x + w * 0.75, y - 2), (x + w * 0.42, y + ln), (x - w * 0.42, y + ln)], fill=255)
        r = w * 0.62; d.ellipse((x - r, y + ln - r, x + r, y + ln + r), fill=255)
        d.ellipse((x - w * 1.1, y - w * 0.7, x + w * 1.1, y + w * 0.5), fill=255)
    return D
def caption(text, sz=110, kind='kuaile', style='slime', t=1.0, seed=1, gap=1.18, wob=1.0, pop=True):
    lines = text.split('\n')
    s = STY[style]
    M = text_mask(lines, kind, sz, gap, t, seed, wob)
    bb = M.getbbox() or (0, 0, 1, 1); cyt = (bb[1] + bb[3]) / 2 + 20
    if s['drip']:
        D = drips(text_mask(lines, kind, sz, gap, t, seed, wob, skip='…·⋯') if any(c in text for c in '…·⋯') else M, sz, t, seed)
        M2 = Image.new('L', D.size, 0); M2.paste(M, (0, 0)); M = ImageChops.lighter(M2, D)
    W, H = M.size; ow = max(4, int(sz * 0.085))
    outline = M.filter(ImageFilter.MaxFilter(2 * ow + 1))
    shadow = outline.filter(ImageFilter.GaussianBlur(sz * 0.08))
    grad = Image.new('RGB', (1, H)); top, bot = s['top'], s['bot']
    for y in range(H):
        k = min(1, y / max(1, H * 0.7)); grad.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    grad = grad.resize((W, H))
    img = Image.new('RGBA', (W + 40, H + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 150)); img.paste(sh, (14, 22), shadow)
    img.paste(Image.new('RGBA', (W, H), s['line'] + (255,)), (20, 20), outline)
    fill = grad.convert('RGBA'); img.paste(fill, (20, 20), M)
    # glossy highlight on the upper part of strokes
    hl = M.filter(ImageFilter.MinFilter(max(3, ow // 2 * 2 + 1)))
    hl = ImageChops.multiply(hl, Image.linear_gradient('L').resize((W, H)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: max(0, v - 150) * 1.4))
    img.paste(Image.new('RGBA', (W, H), (255, 255, 255, 110)), (20, 20), hl)
    if not pop: return img, cyt
    if pop:
        k = ease(t / 0.18); sc = 0.55 + 0.45 * k + 0.08 * math.sin(min(1, t / 0.35) * math.pi)
        img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.LANCZOS); cyt *= sc
    return img, cyt
