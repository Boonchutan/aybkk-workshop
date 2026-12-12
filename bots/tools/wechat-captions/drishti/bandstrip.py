"""bandstrip.py ref.mp4 out.jpg t0 t1 [step]: one row per English frame (caption band y 0.15-0.34), labelled with frame and time."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
ref, out, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); st = int(sys.argv[5]) if len(sys.argv) > 5 else 1
W, H = 540, 960; y0, y1 = int(0.15 * H), int(0.34 * H)
r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', ref, '-t', f'{t1 - t0:.3f}', '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
F = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)[::st]
cols = 2; rows = (len(F) + cols - 1) // cols; h = y1 - y0
S = Image.new('RGB', (W * cols, h * rows), 'black'); d = ImageDraw.Draw(S)
for i, f in enumerate(F):
    x, y = (i % cols) * W, (i // cols) * h; S.paste(Image.fromarray(f[y0:y1]), (x, y))
    k = round(t0 * 24) + i * st; d.rectangle((x, y, x + 120, y + 14), fill='black'); d.text((x + 2, y + 1), f'{k} {k / 24:.3f}', fill='yellow')
S.save(out, quality=85)
