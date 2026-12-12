"""capseg.py ref clean scan_dir out.json: white-caption mask per English frame (ref brighter than the matched clean frame),
in the band under the title; prints segments where the mask is stable (IoU) and saves crops of each segment."""
import sys, json, subprocess, numpy as np
from PIL import Image
ref, clean, sd, outp = sys.argv[1:5]
W, H = 540, 960
def rd(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W)
A = rd(ref); B = rd(clean); cmap = np.load(sd + '/cmap.npy')
y0, y1 = int(0.152 * H), int(0.36 * H)
q = np.linspace(0, 100, 33)
M = []
for k in range(len(A)):
    a = A[k, y0:y1].astype(np.float32); b = B[min(cmap[k], len(B) - 1), y0:y1].astype(np.float32)
    bm = np.interp(b, np.percentile(b, q), np.percentile(a, q))
    M.append((a - bm > 55) & (a > 200))
M = np.array(M); cnt = M.sum((1, 2))
segs = []; s = 0
def iou(x, y):
    u = (x | y).sum(); return 1.0 if u == 0 else (x & y).sum() / u
for k in range(1, len(M) + 1):
    if k == len(M) or (abs(int(cnt[k]) - int(cnt[k - 1])) > max(40, 0.12 * max(cnt[k], cnt[k - 1])) and iou(M[k], M[k - 1]) < 0.75):
        segs.append({'f0': s, 'f1': k, 't0': round(s / 24, 3), 't1': round(k / 24, 3), 'px': int(np.median(cnt[s:k]))}); s = k
json.dump(segs, open(outp, 'w'), indent=0)
for g in segs: print(g)
