"""inkbox.py ref clean scan_dir k1,k2,...: for each English frame, white-text ink box (ref brighter than matched clean) in full-res fractions,
and per-line row bands."""
import sys, subprocess, numpy as np
ref, clean, sd = sys.argv[1:4]; ks = [int(x) for x in sys.argv[4].split(',')]
RF = float(__import__("os").environ.get("RF", "24"))
cmap = np.load(sd + '/cmap.npy'); W, H = 1440, 2560
def grab(f, k, fps):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{k / fps + 0.001:.4f}', '-i', f, '-frames:v', '1', '-vf', f'scale={W}:{H},format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W).astype(np.float32)
q = np.linspace(0, 100, 33)
for k in ks:
    a = grab(ref, k, RF); b = grab(clean, int(cmap[k]), 30)
    y0, y1 = int(float(__import__("os").environ.get("Y0","0.155")) * H), int(float(__import__("os").environ.get("Y1","0.40")) * H); A = a[y0:y1]; B = b[y0:y1]
    Bm = np.interp(B, np.percentile(B, q), np.percentile(A, q)); m = (A - Bm > 70) & (A > 215)
    rows = np.nonzero(m.sum(1) > 6)[0]; cols = np.nonzero(m.sum(0) > 2)[0]
    if not len(rows): print(k, 'none'); continue
    # split rows into lines
    lines = []; s = rows[0]; p = rows[0]
    for r in rows[1:]:
        if r - p > 12: lines.append((s, p)); s = r
        p = r
    lines.append((s, p))
    out = []
    for (s, e) in lines:
        if e - s < 10: continue
        c = np.nonzero(m[s:e + 1].sum(0) > 1)[0]
        out.append('y %.4f-%.4f x %.4f-%.4f h %d' % ((s + y0) / H, (e + y0) / H, c[0] / W, c[-1] / W, e - s))
    print(k, ' | '.join(out))
