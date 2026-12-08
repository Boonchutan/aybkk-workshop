import sys, json, subprocess, numpy as np
clean, out, specf = sys.argv[1:4]; CZ0, CZ1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0.70, 0.83)
spec = json.load(open(specf)); Wd, Hd = 360, 640
def rd(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={Wd}:{Hd}:flags=area,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, Hd, Wd).astype(np.float32)
A, B = rd(out), rd(clean); n = min(len(A), len(B)); print('frames', len(A), len(B))
D = np.abs(A[:n] - B[:n]) > 28
cz = D[:, int(CZ0 * Hd):int(CZ1 * Hd)].sum((1, 2))      # caption zone lit pixels
tz = D[:, int(0.09 * Hd):int(0.18 * Hd)].sum((1, 2))      # title zone
key = [None] * n
for b in spec['blocks']:
    if b['id'] == 'title': continue
    for s in b['states']:
        for f in range(s['f0'], min(n, s['f1'])): key[f] = (b['id'], s['text'])
bad = 0
print('title lit min/max', int(tz.min()), int(tz.max()))
if tz.min() < 50: print('TITLE MISSING somewhere', np.where(tz < 50)[0][:20]); bad += 1
gaps = [f for f in range(n) if key[f] is None]
lit_gaps = [f for f in gaps if cz[f] > 15]
print('gap frames', len(gaps), 'lit gap frames', lit_gaps[:30]); bad += len(lit_gaps)
unlit = [f for f in range(n) if key[f] is not None and cz[f] < 20]
print('state frames with no caption', unlit[:30]); bad += len(unlit)
# change points: the lit count must change on each state boundary where text grows, and stay steady inside a state
steady_bad = []
for f in range(1, n):
    if key[f] == key[f - 1] and key[f] is not None and abs(cz[f] - cz[f - 1]) > max(25, 0.08 * cz[f]):
        steady_bad.append((f, int(cz[f - 1]), int(cz[f])))
print('in-state jumps (background motion can cause a few)', steady_bad[:20], len(steady_bad))
miss = []
for f in range(1, n):
    if key[f] != key[f - 1] and key[f] is not None and key[f - 1] is not None and key[f][1] != key[f - 1][1]:
        if abs(cz[f] - cz[f - 1]) < 8: miss.append((f, key[f - 1][1][-4:], key[f][1][-4:]))
print('text changes with no visible change', miss[:20])
print('RESULT', 'PASS' if bad == 0 and not miss else 'CHECK')
