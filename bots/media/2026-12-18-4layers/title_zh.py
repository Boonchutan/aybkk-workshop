"""Chinese whole-video title for the 4 layers reel: title.py's box (50% white, radius 14, TOP 70, the same height and padding) around
zh_final.json's title in Noto Sans SC Bold (700), black, one line, the English size 52 (shrinks only past 980 px). Output work/title_zh.png."""
import json
from PIL import Image, ImageDraw, ImageFont
B = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/layers/'
W, H, TOP = 1080, 1920, 70
L = [json.load(open(B + 'work/zh_final.json'))['title']]
def F(s):
    f = ImageFont.truetype(B + 'fonts/NotoSansSC.ttf', s); f.set_variation_by_axes([700]); return f
f = F(52)
while max(f.getlength(l) for l in L) > 980: f = F(f.size - 1)
lh = int(f.size * 1.18); tw = max(f.getlength(l) for l in L); padx, pady = 30, 14
bw, bh = int(tw + 2 * padx), lh * len(L) + 2 * pady - int(f.size * 0.18)
x0 = (W - bw) // 2
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((x0, TOP, x0 + bw, TOP + bh), radius=14, fill=(255, 255, 255, 128))
for i, l in enumerate(L):           # the ink centred in the box (CJK has no descenders, so title.py's top alignment would sit high)
    bb = f.getbbox(l); d.text((W / 2 - f.getlength(l) / 2, TOP + bh / 2 + i * lh - (bb[1] + bb[3]) / 2), l, font=f, fill=(0, 0, 0, 255))
im.save(B + 'work/title_zh.png'); print('size', f.size, 'box', x0, TOP, x0 + bw, TOP + bh)
