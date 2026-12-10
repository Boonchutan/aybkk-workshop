"""Chinese whole-video title, Boonchu's plain style (black bold text on a 50% white rounded box near the top), one line."""
import json, sys
from PIL import Image, ImageDraw, ImageFont
B = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/move/'
W, H, TOP = 1080, 1920, 78
L = [json.load(open(B + 'work/zh_final.json'))['title_zh']]
def F(s):
    f = ImageFont.truetype(B + 'fonts/NotoSansSC.ttf', s); f.set_variation_by_axes([800]); return f
f = F(46)
while max(f.getlength(l) for l in L) > 1000: f = F(f.size - 1)
lh = int(f.size * 1.18); tw = max(f.getlength(l) for l in L); padx, pady = 30, 12
bw, bh = int(tw + 2 * padx), lh * len(L) + 2 * pady - int(f.size * 0.18)
x0 = (W - bw) // 2
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((x0, TOP, x0 + bw, TOP + bh), radius=14, fill=(255, 255, 255, 128))
for i, l in enumerate(L):
    bb = f.getbbox(l); d.text((W / 2 - f.getlength(l) / 2, TOP + pady + i * lh - bb[1] + 2), l, font=f, fill=(0, 0, 0, 255))
im.save(B + 'work/title_zh.png'); print('size', f.size, 'box', x0, TOP, x0 + bw, TOP + bh)
