"""Whole-video title in Boonchu's plain style: black bold text on a 50% white rounded box, centre y CY. EN and ZH."""
from PIL import Image, ImageDraw, ImageFont
G = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/garbha/'
W, H, CY = 1080, 1920, 142
def make(text, font, out, size=48, weight=None):
    s = size
    while True:
        f = ImageFont.truetype(font, s)
        if weight:
            try: f.set_variation_by_axes([weight])
            except Exception: pass
        if f.getlength(text) <= 860: break
        s -= 1
    bb = f.getbbox(text); tw, th = f.getlength(text), bb[3] - bb[1]
    padx, pady = 30, 16; bw, bh = int(tw + 2 * padx), int(th + 2 * pady)
    x0, y0 = (W - bw) // 2, CY - bh // 2
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=14, fill=(255, 255, 255, 128))
    d.text((W / 2 - tw / 2, y0 + pady - bb[1]), text, font=f, fill=(0, 0, 0, 255))
    im.save(out); print(out, 'size', s, 'box', x0, y0, x0 + bw, y0 + bh)
make('The most devastating asana', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', G + 'work/title.png')
make('瑜伽课上最具杀伤力的体式', G + 'fonts/NotoSansSC.ttf', G + 'work/title_zh.png', size=50, weight=800)
