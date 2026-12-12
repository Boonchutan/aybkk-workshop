"""stickers.py: our own cartoon bull head (snorting steam) and a plum devil head, drawn with Pillow (no outside art)."""
import math
from PIL import Image, ImageDraw, ImageFilter
INK = (38, 12, 44, 255)
def _ss(draw_fn, size, t):
    S = 4; im = Image.new('RGBA', (size * S, size * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    draw_fn(d, size * S, t)
    im = im.resize((size, size), Image.LANCZOS)
    a = im.getchannel('A'); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 120), mask=a.filter(ImageFilter.GaussianBlur(size * 0.03)))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.alpha_composite(sh, (int(size * 0.015), int(size * 0.03))); out.alpha_composite(im)
    return out
def _bez(p0, p1, p2, n=24):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in (i / n for i in range(n + 1))]
def _horn(d, s, side, col, lw):
    cx = s / 2; k = side
    outer = _bez((cx + k * s * 0.17, s * 0.34), (cx + k * s * 0.47, s * 0.36), (cx + k * s * 0.46, s * 0.08))
    inner = _bez((cx + k * s * 0.44, s * 0.10), (cx + k * s * 0.42, s * 0.27), (cx + k * s * 0.17, s * 0.25))
    poly = outer + inner
    d.polygon(poly, fill=col, outline=INK, width=lw)
def bull(t, size=340):
    def draw(d, s, t):
        lw = int(s * 0.018); cx = s / 2
        for side in (-1, 1): _horn(d, s, side, (244, 236, 220, 255), lw)
        for side in (-1, 1):   # ears
            ex = cx + side * s * 0.27; d.ellipse((ex - s * 0.09, s * 0.33, ex + s * 0.09, s * 0.43), fill=(150, 72, 34, 255), outline=INK, width=lw)
        head = _bez((cx - s * 0.2, s * 0.26), (cx - s * 0.26, s * 0.55), (cx - s * 0.15, s * 0.72)) + _bez((cx + s * 0.15, s * 0.72), (cx + s * 0.26, s * 0.55), (cx + s * 0.2, s * 0.26))
        d.polygon(head, fill=(158, 78, 36, 255), outline=INK, width=lw)
        d.rounded_rectangle((cx - s * 0.2, s * 0.24, cx + s * 0.2, s * 0.36), radius=s * 0.06, fill=(158, 78, 36, 255))
        d.line(_bez((cx - s * 0.2, s * 0.26), (cx, s * 0.2), (cx + s * 0.2, s * 0.26)), fill=INK, width=lw)
        for i in range(-2, 3):  # tuft
            x = cx + i * s * 0.04; d.line([(x - s * 0.02, s * 0.24), (x + s * 0.01, s * 0.31)], fill=INK, width=int(lw * 0.8))
        for side in (-1, 1):   # angry eyes and brows
            ex = cx + side * s * 0.09; ey = s * 0.44
            d.ellipse((ex - s * 0.045, ey - s * 0.035, ex + s * 0.045, ey + s * 0.035), fill=(255, 250, 236, 255), outline=INK, width=int(lw * 0.8))
            d.ellipse((ex - s * 0.02 + side * -s * 0.01, ey - s * 0.02, ex + s * 0.02 + side * -s * 0.01, ey + s * 0.02), fill=INK)
            d.line([(ex - side * s * 0.06, ey - s * 0.035), (ex + side * s * 0.06, ey - s * 0.085)], fill=INK, width=int(lw * 1.6))
        d.ellipse((cx - s * 0.17, s * 0.57, cx + s * 0.17, s * 0.8), fill=(214, 128, 110, 255), outline=INK, width=lw)   # muzzle
        for side in (-1, 1):
            nx = cx + side * s * 0.07; d.ellipse((nx - s * 0.03, s * 0.63, nx + s * 0.03, s * 0.69), fill=(70, 20, 30, 255))
        d.arc((cx - s * 0.07, s * 0.66, cx + s * 0.07, s * 0.8), 20, 160, fill=(224, 181, 43, 255), width=int(lw * 1.6))   # gold nose ring
        # steam puffs out of the nose, looping
        for side in (-1, 1):
            for k in range(3):
                ph = (t * 1.6 + k / 3) % 1.0
                px = cx + side * (s * 0.1 + ph * s * 0.28); py = s * 0.68 + ph * s * 0.12; r = s * (0.025 + ph * 0.06)
                al = int(235 * (1 - ph) ** 0.7)
                d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255, al), outline=(38, 12, 44, al // 2), width=max(1, lw // 2))
    im = _ss(draw, size, t)
    ang = 5 * math.sin(t * 9); return im.rotate(ang, resample=Image.BICUBIC)
def devil(t, size=320):
    def draw(d, s, t):
        lw = int(s * 0.018); cx = s / 2; red = (128, 36, 96, 255)
        for side in (-1, 1):  # small curved horns
            p = _bez((cx + side * s * 0.12, s * 0.3), (cx + side * s * 0.3, s * 0.22), (cx + side * s * 0.26, s * 0.06)) + _bez((cx + side * s * 0.22, s * 0.1), (cx + side * s * 0.22, s * 0.22), (cx + side * s * 0.05, s * 0.28))
            d.polygon(p, fill=(244, 236, 220, 255), outline=INK, width=lw)
        for side in (-1, 1):  # pointy ears
            d.polygon([(cx + side * s * 0.25, s * 0.42), (cx + side * s * 0.42, s * 0.36), (cx + side * s * 0.26, s * 0.55)], fill=red, outline=INK, width=lw)
        d.ellipse((cx - s * 0.27, s * 0.22, cx + s * 0.27, s * 0.78), fill=red, outline=INK, width=lw)
        d.polygon([(cx - s * 0.12, s * 0.72), (cx + s * 0.12, s * 0.72), (cx, s * 0.9)], fill=red, outline=INK, width=lw)   # goatee chin
        d.ellipse((cx - s * 0.26, s * 0.23, cx + s * 0.26, s * 0.76), fill=red)
        bl = 1 if (t % 2.2) > 0.12 else 0.15
        for side in (-1, 1):
            ex = cx + side * s * 0.1; ey = s * 0.43
            d.ellipse((ex - s * 0.06, ey - s * 0.045 * bl, ex + s * 0.06, ey + s * 0.045 * bl), fill=(250, 214, 96, 255), outline=INK, width=int(lw * 0.8))
            if bl > 0.5: d.ellipse((ex - s * 0.015, ey - s * 0.035, ex + s * 0.015, ey + s * 0.035), fill=INK)
            d.line([(ex - side * s * 0.07, ey - s * 0.045), (ex + side * s * 0.08, ey - s * 0.1)], fill=INK, width=int(lw * 1.6))
        g = 0.5 + 0.5 * math.sin(t * 4)
        d.chord((cx - s * 0.16, s * 0.47 - g * s * 0.02, cx + s * 0.16, s * 0.7), 10, 170, fill=(40, 8, 30, 255), outline=INK, width=lw)   # grin
        for i in (-1, 1):
            tx = cx + i * s * 0.07; d.polygon([(tx - s * 0.025, s * 0.6), (tx + s * 0.025, s * 0.6), (tx, s * 0.65)], fill=(255, 250, 236, 255))
    im = _ss(draw, size, t)
    sc = 1 + 0.04 * math.sin(t * 5); im = im.resize((int(size * sc), int(size * sc)), Image.LANCZOS)
    return im
