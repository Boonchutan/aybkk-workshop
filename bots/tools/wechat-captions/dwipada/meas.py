import sys, json, subprocess, numpy as np
from PIL import Image
ref, clean, mapf, out = sys.argv[1:5]; ks = [int(x) for x in sys.argv[5].split(',')]
mp = json.load(open(mapf))['map']; W, H = 2160, 3840
def grab(f, n):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f"select=eq(n\\,{n})", '-vsync', '0', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3).astype(np.float32)
res = {}
for k in ks:
    a = grab(ref, k); b = grab(clean, mp[k])
    # tone-match clean to ref per channel
    q = np.linspace(0, 100, 65)
    bm = np.stack([np.interp(b[..., c], np.percentile(b[..., c], q), np.percentile(a[..., c], q)) for c in range(3)], -1)
    d = np.abs(a - bm).max(-1)
    white = (a.min(-1) > 215) & (d > 40)
    rows = np.where(white.sum(1) > 3)[0]
    # split into bands
    bands = []; s = rows[0] if len(rows) else None; p = s
    for r in rows[1:]:
        if r - p > 12: bands.append((s, p)); s = r
        p = r
    if s is not None: bands.append((s, p))
    info = []
    for y0, y1 in bands:
        cols = np.where(white[y0:y1+1].sum(0) > 0)[0]
        info.append({'y0': int(y0), 'y1': int(y1), 'x0': int(cols.min()), 'x1': int(cols.max()), 'h': int(y1 - y0 + 1)})
    res[k] = info
    Image.fromarray(np.concatenate([a, bm], 1).astype(np.uint8)).resize((1080, 960)).save(f'{out}/sbs_{k}.jpg', quality=85)
    print(k, mp[k], info)
json.dump(res, open(f'{out}/bands.json', 'w'))
