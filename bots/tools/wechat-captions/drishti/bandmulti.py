"""bandmulti.py ref.mp4 out.jpg f0:f1 f0:f1 ...: caption band crops (small) for English frames f0..f1-1 of each window, one window per row."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
ref, out = sys.argv[1], sys.argv[2]; wins = [tuple(map(int, a.split(':'))) for a in sys.argv[3:]]
W, H = 360, 640; y0, y1 = int(0.15 * H), int(0.34 * H); h = y1 - y0
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', ref, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
F = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
cols = max(b - a for a, b in wins)
S = Image.new('RGB', (W * cols, h * len(wins)), 'black'); d = ImageDraw.Draw(S)
for j, (a, b) in enumerate(wins):
    for i, k in enumerate(range(a, min(b, len(F)))):
        x, y = i * W, j * h; S.paste(Image.fromarray(F[k, y0:y1]), (x, y)); d.rectangle((x, y, x + 84, y + 12), fill='black'); d.text((x + 2, y), f'{k} {k / 30:.2f}', fill='yellow')
S.save(out, quality=85)
