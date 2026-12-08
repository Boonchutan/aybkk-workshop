"""qa_r3.py clean out spec ref_changes.json : qa_blocks.py adapted to this reel (captions at the top, no title).
Checks: no caption in gaps, every state frame lit, every text change visible on its frame, and the frames where
the output caption changes against the English change times."""
import sys, json, subprocess, math, numpy as np
clean, out, specf = sys.argv[1:4]
spec = json.load(open(specf)); Wd, Hd = 360, 640
def rd(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={Wd}:{Hd}:flags=area,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, Hd, Wd).astype(np.float32)
A, B = rd(out), rd(clean); n = min(len(A), len(B)); print('frames out/clean', len(A), len(B))
D = np.abs(A[:n] - B[:n]) > 20
z0, z1 = int(0.095 * Hd), int(0.18 * Hd)
cz = D[:, z0:z1].sum((1, 2))
rest = D[:, z1:].sum((1, 2)) + D[:, :z0].sum((1, 2))
print('lit outside the caption zone: max', int(rest.max()), 'mean', round(float(rest.mean()), 1))
key = [None] * n
for b in spec['blocks']:
    for s in b['states']:
        for f in range(s['f0'], min(n, s['f1'])): key[f] = (b['id'], s['text'])
bad = 0
gaps = [f for f in range(n) if key[f] is None]
lit_gaps = [f for f in gaps if cz[f] > 15]
print('gap frames', len(gaps), 'lit gap frames', lit_gaps[:30]); bad += len(lit_gaps)
unlit = [f for f in range(n) if key[f] is not None and cz[f] < 20]
print('state frames with no caption', unlit[:30]); bad += len(unlit)
print('lit pixels per state frame: min', int(min(cz[f] for f in range(n) if key[f])), 'max', int(cz.max()))
# visible change points from the mask itself
Dz = D[:, z0:z1]
xo = np.array([0] + [int(np.logical_xor(Dz[f], Dz[f - 1]).sum()) for f in range(1, n)])
thr = 120
seen = [f for f in range(1, n) if xo[f] > thr]
plan = [f for f in range(1, n) if key[f] != key[f - 1]]
print('planned change frames ', plan)
print('visible change frames ', seen)
miss = [f for f in plan if f not in seen]; extra = [f for f in seen if f not in plan]
print('planned but not seen', miss, '| seen but not planned', extra); bad += len(miss) + len(extra)
if len(sys.argv) > 4:
    ch = json.load(open(sys.argv[4]))
    print('timing vs English (seconds):')
    for b in spec['blocks']:
        k0 = b['ref'][0]
        if k0 == 0: continue
        f0 = b['states'][0]['f0']
        print(f"  {b['id']}: English on at {k0 / 24:.4f}s (ref {k0}), Chinese on at {f0 / 30:.4f}s (clean {f0}), diff {1000 * (f0 / 30 - k0 / 24):+.1f} ms")
print('RESULT', 'PASS' if bad == 0 else 'CHECK')
