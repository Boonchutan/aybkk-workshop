"""English word fades: for each word (block, label, onset guess, x-range, line), find the first frame at full alpha (ratio >= 0.93) and print the curve."""
import numpy as np, json, sys
S = sys.argv[1]
D = np.load(S + 'work/inkd.npy').astype(np.float32); m = json.load(open(S + 'work/inkd.npy.json'))
W, H, X0, Y0 = m['W'], m['H'], m['X0'], m['Y0']
D = np.where(D > 25, D, 0)
L = {'L1': (0.256, 0.282), 'L2': (0.284, 0.309), 'S': (0.269, 0.296)}
# block: (on guess, off frame = first English frame with no text)
B = {'B1': 102, 'B2': 131, 'B3': 199, 'B4': 213, 'B5': 304, 'B6': 310, 'B7': 408, 'B8': 488, 'B9': 544, 'B10': 619, 'B11': 658, 'B12': 720, 'B13': 775}
WORDS = [('B1','An',50,.290,.345,'L1'),('B1','adjustment',56,.355,.585,'L1'),('B1',"isn't",68,.592,.678,'L1'),('B1','there',75,.290,.399,'L2'),('B1','to',79,.409,.452,'L2'),('B1','put',84,.462,.530,'L2'),('B1','you',89,.537,.610,'L2'),('B1','in',96,.620,.655,'L2'),('B1','the',100,.665,.730,'L2'),
 ('B2','asana',107,.290,.419,'S'),
 ('B3',"It's",146,.290,.352,'L1'),('B3','there',154,.359,.470,'L1'),('B3','to',163,.479,.521,'L1'),('B3','teach',168,.530,.644,'L1'),('B3','you',175,.654,.726,'L1'),('B3','how',181,.290,.374,'L2'),('B3','to',186,.383,.426,'L2'),('B3','get',191,.434,.502,'L2'),('B3','there',197,.513,.621,'L2'),
 ('B4','yourself',201,.290,.466,'S'),
 ('B5','The',246,.290,.364,'L1'),('B5','right',252,.373,.471,'L1'),('B5','assist',259,.481,.599,'L1'),('B5','gives',273,.609,.715,'L1'),('B5','you',280,.290,.362,'L2'),('B5','a',284,.373,.394,'L2'),('B5','taste',289,.404,.509,'L2'),('B5','of',296,.519,.559,'L2'),('B5','more',301,.569,.670,'L2'),
 ('B6','depth',307,.290,.419,'S'),
 ('B7','In',341,.290,.326,'L1'),('B7','that',345,.334,.421,'L1'),('B7','moment,',353,.431,.606,'L1'),('B7','you',373,.615,.687,'L1'),('B7','learn',378,.290,.391,'L2'),('B7','how',386,.402,.485,'L2'),('B7','far',393,.492,.552,'L2'),('B7','to',399,.560,.603,'L2'),('B7','go,',404,.612,.673,'L2'),
 ('B8','how',435,.290,.374,'L1'),('B8','to',440,.381,.426,'L1'),('B8','breathe',446,.436,.592,'L1'),('B8','and',468,.602,.673,'L1'),('B8','relax,',474,.290,.402,'L2'),
 ('B9','which',516,.290,.408,'S'),('B9','part',524,.419,.503,'S'),('B9','to',528,.513,.556,'S'),('B9','control.',533,.565,.720,'S'),
 ('B10',"It's",578,.290,.352,'S'),('B10','a',582,.360,.383,'S'),('B10','learning',586,.394,.555,'S'),('B10','process.',595,.566,.731,'S'),
 ('B11','Over',641,.290,.387,'S'),('B11','time,',650,.395,.496,'S'),
 ('B12','the',682,.290,.358,'S'),('B12','asana',689,.367,.483,'S'),('B12','become',699,.494,.649,'S'),('B12','yours.',710,.658,.760,'S'),
 ('B13','Come',756,.290,.402,'S'),('B13','learn.',765,.413,.524,'S')]
ON = {'B1': 49, 'B2': 104, 'B3': 144, 'B4': 200, 'B5': 244, 'B6': 305, 'B7': 339, 'B8': 433, 'B9': 514, 'B10': 576, 'B11': 639, 'B12': 680, 'B13': 754}
T, P = 5.0, 1.6
def fit(pts):
    best = None
    for s in np.arange(min(k for k, _ in pts) - 6, max(k for k, _ in pts) + 0.01, 0.05):
        e = sum((min(1, max(0, (k - s) / T)) ** P - min(v, 1)) ** 2 for k, v in pts)
        if best is None or e < best[0]: best = (e, s)
    return round(float(best[1]), 2), best[0]
out = []
for blk, w, g, xa, xb, ln in WORDS:
    ya, yb = L[ln]
    r = (slice(int(ya * H) - Y0, int(yb * H) - Y0 + 1), slice(int(xa * W) - X0, int(xb * W) - X0 + 1))
    off = B[blk]
    k0 = max(g - 6, ON[blk])
    v = np.array([D[k][r].sum() for k in range(k0, off)])
    ks = list(range(k0, off))
    ref = max(v.max(), 1.0)
    full = next((ks[i] for i in range(len(v)) if v[i] >= 0.93 * ref), None)
    tail = v[-4:].mean() / ref
    reached = (off - 1 - full) >= 2 if full is not None else False
    start = next((ks[i] for i in range(len(v)) if v[i] >= 0.05 * ref), None)
    curve = ' '.join(f'{k}:{x / ref:.2f}' for k, x in zip(ks, v) if 0.02 < x / ref < 0.99)
    fe = full if reached else off
    pts = [(k, x / ref) for k, x in zip(ks, v) if k <= fe + 1 and (k >= start - 2 if start else True)]
    if not reached:   # cut before full: scale is unknown, so fit on shape with the same model using the last value as a lower bound
        pts = [(k, x / ref) for k, x in zip(ks, v) if k >= start - 2]
    s_, err = fit(pts)
    k50 = None
    for i in range(1, len(v)):
        a0, a1 = v[i - 1] / ref, v[i] / ref
        if ks[i] >= (start or 0) - 1 and a0 < 0.5 <= a1:
            k50 = round(float(ks[i - 1] + (0.5 - a0) / (a1 - a0)), 2); break
    out.append({'block': blk, 'word': w, 'first': start, 'full': full, 'reached_full': bool(reached), 'off': off, 's': s_, 'k50': k50, 'err': round(float(err), 4)})
    print(f'{blk:4s} {w:10s} first {start} full {full} off {off} reached {reached} s {s_} err {err:.3f} | {curve}')
json.dump(out, open(S + 'work/en_words.json', 'w'), indent=0)
