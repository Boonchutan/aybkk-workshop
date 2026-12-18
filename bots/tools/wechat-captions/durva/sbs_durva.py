"""sbs_durva.py post out map.json outimg k1,k2,...: English frame k (left) beside the ZH file's frame at the same picture (right), caption band crop."""
import sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw
post, out, mapf, oimg = sys.argv[1:5]; ks = [int(x) for x in sys.argv[5].split(',')]
mp = json.load(open(mapf))['map']
def grab(f, n, W, H):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f"select=eq(n\\,{n}),scale={W}:{H}", '-vsync', '0', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.frombytes('RGB', (W, H), r)
W, H = 1080, 1920; y0, y1 = int(0.235 * H), int(0.325 * H); x0, x1 = int(0.25 * W), int(0.82 * W)
rows = []
for k in ks:
    a = grab(post, k, W, H).crop((x0, y0, x1, y1)); b = grab(out, mp[k], W, H).crop((x0, y0, x1, y1))
    t = Image.new('RGB', (a.width * 2 + 6, a.height + 16), 'black'); t.paste(a, (0, 16)); t.paste(b, (a.width + 6, 16))
    ImageDraw.Draw(t).text((4, 2), f'EN frame {k} ({k / 24:.2f}s)  |  ZH frame {mp[k]} ({mp[k] / 30:.2f}s)', fill='yellow')
    rows.append(t)
S = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)))
y = 0
for r in rows: S.paste(r, (0, y)); y += r.height
S.save(oimg, quality=88); print(S.size)
