import sys, numpy as np
from PIL import Image
# measure.py refdir cleandir ref:clean ...
pairs = [tuple(map(int, p.split(':'))) for p in sys.argv[3:]]
for k, c in pairs:
    a = np.asarray(Image.open(f'{sys.argv[1]}/ig_{k+1:04d}.jpg').convert('RGB')).astype(np.float32)
    b = np.asarray(Image.open(f'{sys.argv[2]}/c_{c}.png').convert('RGB')).astype(np.float32)
    H, W = a.shape[:2]
    y0, y1 = int(0.08 * H), int(0.20 * H)
    A, B = a[y0:y1].mean(2), b[y0:y1].mean(2)
    text = (A > 215) & (A - B > 20)
    prof = text.sum(1)
    rows = np.where(prof > 3)[0]; cols = np.where(text.sum(0) > 1)[0]
    bands = []; inb = False
    for i, v in enumerate(prof > 3):
        if v and not inb: s = i; inb = True
        if not v and inb: bands.append((s + y0, i - 1 + y0)); inb = False
    if inb: bands.append((s + y0, len(prof) - 1 + y0))
    print(f'ref {k} clean {c}: rows {rows.min()+y0}-{rows.max()+y0} cols {cols.min()}-{cols.max()} cx {(cols.min()+cols.max())/2:.1f} bands {bands}')
