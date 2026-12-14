"""Our own 'take note' sticker for the Navasana lift ZH version: 划重点 over a yellow notepad and a pencil that rocks between two
poses (A flatter, B steeper), like the English NOTED sticker. Geometry measured on the English 1440x2560 frame, drawn for a
2160x3840 frame. Writes out/stk/{big,small}_{A,B}.png (full-frame-sized placement in out/stk/pos.json)."""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
B = sys.argv[1].rstrip('/') + '/'
S = 1.5; SS = 3                       # English px -> clean px; supersampling
FONT = B + 'fonts/NotoSansSCwght900.ttf'
INK = (40, 40, 44, 255); YEL = (246, 199, 79, 255); BLU = (91, 190, 230, 255); CYAN = (70, 196, 232, 255); WOOD = (244, 196, 160, 255); WHITE = (250, 250, 250, 255)
def P(x, y): return ((x - 560) * S * SS, (y - 1350) * S * SS)          # local canvas origin at English (560, 1350)
CW, CH = int(340 * S * SS), int(320 * S * SS)
def pencil(d, ang_deg, tip=(725, 1522), L=194, w=29):
    a = math.radians(ang_deg); ux, uy = -math.cos(a), -math.sin(a)        # from eraser end toward the tip (up-left)
    end = (tip[0] - ux * L, tip[1] - uy * L)                              # the tip stays on the pad edge, the eraser end swings
    nx, ny = -uy, ux
    def pt(t, s): return P(end[0] + ux * t + nx * s, end[1] + uy * t + ny * s)
    lw = int(2.6 * S * SS); h = w / 2
    segs = [(0, 26, CYAN), (26, 40, INK), (40, 150, YEL)]
    for t0, t1, col in segs:
        d.polygon([pt(t0, -h), pt(t1, -h), pt(t1, h), pt(t0, h)], fill=col, outline=INK, width=lw)
    d.polygon([pt(150, -h), pt(L, 0), pt(150, h)], fill=WOOD, outline=INK, width=lw)
    d.polygon([pt(L - 13, -h * 13 / 44), pt(L, 0), pt(L - 13, h * 13 / 44)], fill=INK)
    d.line([pt(40, h * 0.15), pt(150, h * 0.15)], fill=(226, 172, 52, 255), width=int(3 * S * SS))
def sticker(pose):
    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); lw = int(2.6 * S * SS)
    # word
    f = ImageFont.truetype(FONT, int(64 * S * SS)); txt = '划重点'
    bb = f.getbbox(txt); tw = bb[2] - bb[0]; x0 = P(720, 0)[0] - tw / 2 - bb[0]; y0 = P(0, 1376)[1] - bb[1]
    d.text((x0, y0), txt, font=f, fill=WHITE, stroke_width=int(3.2 * S * SS), stroke_fill=INK)
    # pad
    d.rounded_rectangle([P(592, 1470), P(726, 1642)], radius=int(7 * S * SS), fill=YEL, outline=INK, width=lw)
    d.rounded_rectangle([P(592, 1470), P(726, 1500)], radius=int(7 * S * SS), fill=BLU, outline=INK, width=lw)
    d.rectangle([P(592 + 1.3, 1490), P(726 - 1.3, 1499)], fill=BLU)
    d.line([P(592, 1500), P(726, 1500)], fill=INK, width=lw)
    for k in range(7):
        y = 1520 + k * 16.6; d.line([P(607, y), P(711, y)], fill=INK, width=int(4.2 * S * SS))
    for k in range(5):
        x = 610 + k * 24.5; d.rounded_rectangle([P(x - 3.6, 1457), P(x + 3.6, 1478)], radius=int(3.6 * S * SS), fill=WHITE, outline=INK, width=int(2 * S * SS))
    pencil(d, 36 if pose == 'A' else 45)
    return im.resize((CW // SS, CH // SS), Image.LANCZOS)
pos = {}
for pose in 'AB':
    big = sticker(pose); big.save(B + f'out/stk/big_{pose}.png')
    x, y = round(560 * S), round(1350 * S); pos[f'big_{pose}'] = [x, y]
    sm = big.resize((round(big.width * 0.72), round(big.height * 0.72)), Image.LANCZOS); sm.save(B + f'out/stk/small_{pose}.png')
    # small: pad right edge stays at English x 726, word top moves from 1376 to 0.542*2560 = 1387
    xs = 726 * S - (726 - 560) * S * 0.72; ys = 1387 * S - (1376 - 1350) * S * 0.72
    pos[f'small_{pose}'] = [round(xs), round(ys)]
json.dump(pos, open(B + 'out/stk/pos.json', 'w')); print(pos)
