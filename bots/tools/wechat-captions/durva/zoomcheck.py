"""Measure the zoom factor of every 2nd frame of the output against the clean file (caption band masked)."""
import sys, subprocess, numpy as np
from PIL import Image
out, clean, cx, cy = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
W, H = 270, 480
def rd(f, sc):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W*sc}:{H*sc}:flags=area,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H*sc, W*sc).astype(np.float32)
O = rd(out, 1); C = rd(clean, 2)            # clean at 2x so a zoomed crop can be resampled accurately
mask = np.ones((H, W), bool); mask[int(0.23*H):int(0.33*H)] = False
zs = np.arange(1.0, 1.0561, 0.002)
res = []
for n in range(0, len(O), 2):
    best = None
    c = Image.fromarray(C[n])
    for z in zs:
        u = 1 - 1 / z
        x0, y0 = cx * 2*W * u, cy * 2*H * u; x1, y1 = 2*W - (1 - cx) * 2*W * u, 2*H - (1 - cy) * 2*H * u
        im = np.asarray(c.resize((W, H), Image.BILINEAR, box=(x0, y0, x1, y1)), np.float32)
        e = np.abs(im - O[n])[mask].mean()
        if best is None or e < best[0]: best = (e, z)
    res.append((n, best[1], best[0]))
z = np.array([r[1] for r in res])
for i in range(0, len(res), 6): print(f'{res[i][0]:4d} {res[i][0]/30:5.2f}s zoom {res[i][1]:.3f} err {res[i][2]:.2f}')
dz = np.diff(z); sign_changes = int(((dz[1:] * dz[:-1]) < 0).sum())
print('max zoom', z.max(), 'min', z.min(), 'max step between measured frames', np.abs(dz).max(), 'direction reversals', sign_changes)
np.save(sys.argv[5], np.array(res))
