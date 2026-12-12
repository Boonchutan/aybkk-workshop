"""render_bull.py spec.json out_overlay.mov [--frames t1,t2,... sheet.jpg] [--range i0 i1]
Overlay for the Chinese Bull Breath reel at 1440x2560, 30 fps: dripping title (top), dripping slime captions (y 0.74),
HUFF word, our own bull and devil stickers."""
import sys, os, json, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from horror import caption
from stickers import bull, devil
from PIL import Image, ImageDraw
W, H, FPS = 1440, 2560, 30
N = 1912
def frame(t, S):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    T = S['title']; ts = S.get('title_size', 80)
    im, cy = caption(T, sz=ts, kind=S.get('kind', 'kuaile'), style=S.get('title_style', 'bone'), t=t + 0.4, seed=11, wob=0.25, pop=False)
    img.alpha_composite(im, (int((W - im.width) / 2), int(H * S.get('title_cy', 0.12) - cy)))
    cs = S.get('cap_size', 120); cyc = H * S.get('cap_cy', 0.74)
    for i, c in enumerate(S['chunks']):
        if c['a'] <= t < c['b']:
            im, cy = caption(c['zh'], sz=c.get('size', cs), kind=S.get('kind', 'kuaile'), style=c.get('style', 'slime'), t=t - c['a'], seed=100 + i)
            img.alpha_composite(im, (int((W - im.width) / 2), int(cyc - cy)))
    hf = S.get('huff')
    if hf and hf['a'] <= t < hf['b']:
        k = t - hf['a']; sh = 14 * math.sin(k * 60)
        im, cy = caption(hf['zh'], sz=hf.get('size', 190), kind=S.get('kind', 'kuaile'), style=hf.get('style', 'slime'), t=k, seed=77, wob=2.0)
        img.alpha_composite(im, (int((W - im.width) / 2 + sh), int(cyc - cy)))
    for st in S.get('stickers', []):
        if st['a'] <= t < st['b']:
            k = t - st['a']; pop = min(1, k / 0.15); fn = bull if st['kind'] == 'bull' else devil
            im = fn(k, int(st.get('size', 330) * (0.6 + 0.4 * pop)))
            img.alpha_composite(im, (int(W / 2 - im.width / 2), int(H * st['cy'] - im.height / 2)))
    return img
if __name__ == '__main__':
    S = json.load(open(sys.argv[1])); out = sys.argv[2]
    if '--frames' in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        bgp = sys.argv[sys.argv.index('--bg') + 1] if '--bg' in sys.argv else None
        cols = min(6, len(ts)); rows = (len(ts) + cols - 1) // cols; sw, sh = W // 3, H // 3
        sheet = Image.new('RGB', (sw * cols, sh * rows), (40, 40, 40))
        for k, t in enumerate(ts):
            if bgp:
                fr = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.3f' % t, '-i', bgp, '-frames:v', '1', '-vf', 'scale=%d:%d' % (W, H), '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True).stdout
                bg = Image.frombytes('RGBA', (W, H), fr)
            else: bg = Image.new('RGBA', (W, H), (110, 100, 90, 255))
            bg.alpha_composite(frame(t, S)); ImageDraw.Draw(bg).text((10, 10), '%.2f' % t, fill=(255, 255, 0, 255))
            sheet.paste(bg.convert('RGB').resize((sw, sh)), ((k % cols) * sw, (k // cols) * sh))
        sheet.save(out, quality=88); sys.exit()
    i0, i1 = 0, N
    if '--range' in sys.argv: j = sys.argv.index('--range'); i0, i1 = int(sys.argv[j + 1]), int(sys.argv[j + 2])
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(frame(i / FPS, S).tobytes())
    p.stdin.close(); p.wait(); print('frames', i1 - i0)
