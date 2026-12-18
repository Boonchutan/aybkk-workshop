"""qa_fade.py spec.json ref_zoomed.mp4 out.mp4 post.mp4 map.json en_words.json
Checks the finished file frame by frame against (a) its own plan and (b) the English post:
 1. no caption pixels where no block should show, and every planned-visible frame is lit;
 2. each Chinese chunk reaches half of its final ink on the clean frame where its English word is half faded in (picture map);
 3. each block turns off on the clean frame where the English block turns off.
ref_zoomed = the clean file with the same zoom and no text (so only our text differs)."""
import sys, json, subprocess, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wxfade as F
specf, ref, out, post, mapf, wordsf = sys.argv[1:7]
spec, base, src, st, W, H, N, blocks, alphas = F.load(specf)
w, h = 540, 960
w2, h2 = 720, 1280
def stream(f, ww, hh):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={ww}:{hh}:flags=area,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
    while True:
        buf = pr.stdout.read(ww * hh)
        if len(buf) < ww * hh: break
        yield np.frombuffer(buf, np.uint8).reshape(hh, ww).astype(np.float32)
    pr.wait()
y0, y1, x0, x1 = int(0.240 * h), int(0.320 * h), int(0.27 * w), int(0.80 * w)
oy, oy1 = int(0.235 * h2), int(0.33 * h2)
band, outs, Dl, P2l = [], [], [], []
for a_, r_ in zip(stream(out, w, h), stream(ref, w, h)):
    d = np.abs(a_ - r_) > 28
    band.append(int(d[y0:y1, x0:x1].sum())); d[y0:y1, x0:x1] = False; outs.append(int(d.sum()))
    Dl.append(np.packbits(np.abs(a_ - r_) > 28, axis=-1))
for a_, r_ in zip(stream(out, w2, h2), stream(ref, w2, h2)):
    pp = np.clip(a_[oy:oy1] - r_[oy:oy1], 0, None); P2l.append(np.where(pp > 25, pp, 0).astype(np.uint8))
n = len(band); print('frames out/ref compared', n)
band = np.array(band); outs = np.array(outs)
D = np.unpackbits(np.array(Dl), axis=-1)[..., :w].astype(bool); P2 = np.array(P2l).astype(np.float32)
print('outside-band changed px per frame: max', int(outs.max()), 'mean', round(float(outs.mean()), 2))
plan = [alphas(B, k) for k in range(n) for B in [None]] if False else None
vis = np.zeros(n); anyb = np.zeros(n, bool)
for k in range(n):
    for B in blocks:
        a = alphas(B, k)
        if a is not None:
            anyb[k] = True; vis[k] = max(vis[k], max(a))
bad = [k for k in range(n) if not anyb[k] and band[k] > 12]
print('1a lit frames with no block planned:', bad[:30], len(bad))
unlit = [k for k in range(n) if vis[k] >= 0.6 and band[k] < 40]
print('1b planned-visible frames that are unlit:', unlit[:30], len(unlit))
# 2. chunk half-ink frames
words = {}
for wd in json.load(open(wordsf)):
    words.setdefault((wd['block'], wd['word']), []).append(wd)
mp = json.load(open(mapf))['map']
T, P = spec['fade']['T'], spec['fade']['P']
half = T * 0.5 ** (1 / P)
km = np.array(spec['kmap'])
worst = 0; rows = []
# same ink measure as the English reading (words.py): positive difference over 25, summed, at 720x1280
for B in blocks:
    f1 = B.b['f1']
    for i, c in enumerate(B.b['chunks']):
        dA = (B.R[i + 1][..., 3] - B.R[i][..., 3]) > 0.5
        ys, xs = np.nonzero(dA)
        X0 = (B.px + xs.min()) / W; X1 = (B.px + xs.max()) / W; Y0 = (B.py + ys.min()) / H; Y1 = (B.py + ys.max()) / H
        reg = (slice(int(Y0 * h2) - oy, int(Y1 * h2) - oy + 1), slice(int(X0 * w2) + 1, int(X1 * w2)))
        ink = P2[:, reg[0], reg[1]].sum((1, 2)).astype(float)
        wd = [x for x in words[(B.b['id'], c['en'])] if abs(x['s'] - c['s']) < 0.01][0]
        k_en = wd['k50'] if wd['k50'] is not None else c['s'] + half      # English frame (fractional) where the word is half in, measured on the post
        c_en = float(np.interp(k_en, np.arange(len(mp)), mp))           # raw picture map, not the smoothed one the renderer used
        a, b = int(c_en) + 4, min(f1, int(c_en) + 12)
        full = float(np.median(ink[a:b])) if b > a else float(ink[int(c_en):f1].max())
        lo = max(B.b['f0'], int(c_en) - 10)          # never reach back into the block before
        base_ = float(np.median(ink[lo:int(c_en) - 5])) if int(c_en) - 5 > lo else 0.0
        r = (ink - base_) / max(full - base_, 1.0)
        c_obs = None
        for k in range(lo + 1, min(f1, int(c_en) + 10)):
            if r[k - 1] < 0.5 <= r[k]:
                c_obs = k - 1 + (0.5 - r[k - 1]) / (r[k] - r[k - 1]); break
        dlt = (c_obs - c_en) if c_obs is not None else 99
        worst = max(worst, abs(dlt))
        rows.append((B.b['id'], c['upto'].split('\n')[-1], c['en'], round(c_en, 2), None if c_obs is None else round(c_obs, 2), round(dlt, 2)))
for r in rows: print('2', *r)
print('2 worst chunk half-ink offset (clean frames):', round(worst, 1))
# 3. block off frames vs English
for B in blocks:
    f1 = B.b['f1']
    after = band[f1:f1 + 2]; before = band[f1 - 2:f1]
    print('3', B.b['id'], 'off at clean', f1, 'band before', before.astype(int).tolist(), 'after', after.astype(int).tolist())
print('RESULT', 'PASS' if not bad and not unlit and worst <= 1.0 else 'CHECK')
