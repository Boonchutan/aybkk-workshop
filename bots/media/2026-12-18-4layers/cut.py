"""4 layers talk: cut list in talk time from the VOICE ENERGY (Whisper word times drift after pauses). Pauses of MINP s or more
shrink to TGT; the false start, the first take of the 'Being consistent' line and the student count are cut out (REMOVE).
Snaps to 24 fps frames. Writes work/cut.json."""
import json, numpy as np
B = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/layers/'
FPS = 24.0; MINP = 0.40; TGT = 0.34; TAIL = 0.15
x = np.fromfile(B + 'work/talk48.f32', np.float32); sr = 48000; hop = 480; n = len(x) // hop
db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12))
sp = db > -50
def runs(m):
    out = []; i = 0
    while i < len(m):
        j = i
        while j < len(m) and m[j] == m[i]: j += 1
        out.append((bool(m[i]), i, j)); i = j
    return out
for v, a, b in runs(sp):                       # fill dips inside words (< 0.14 s), drop blips (< 0.06 s)
    if not v and b - a < 14 and a > 0: sp[a:b] = True
for v, a, b in runs(sp):
    if v and b - a < 6: sp[a:b] = False
REMOVE = [(11.20, 13.45, 'false start: "It\'s about what you,"'),
          (148.05, 149.60, 'student count "maybe 30 to 50" (private, CLAUDE.md): "with local students"'),
          (222.55, 227.00, 'first take of "Being consistent gives a knowledgeable teacher the time." (retake follows)'),
          (136.25, 138.70, 'breath-only pause before "The layer four" (QA v1: 2.3 s of dead air); v4: all of it, he reaches to the camera there'),
          (42.30, 43.10, 'v4 (Boonchu: "cut the second that my arm reach to camera just before I say layer 2"): breath + reach before "Layer two"')]
for a, b, _ in REMOVE: sp[int(a * 100):int(b * 100)] = False
START, END = 2.15, 234.20
segs = [(a / 100, b / 100) for v, a, b in runs(sp) if v]
segs = [(max(a, START), min(b, END)) for a, b in segs if b > START and a < END]
keep = []; cur = segs[0][0] - 0.08
for (a0, b0), (a1, b1) in zip(segs, segs[1:]):
    gap = a1 - b0
    rem = any(b0 - 0.05 <= ra <= a1 + 0.05 or (ra <= b0 and rb >= a1) for ra, rb, _ in REMOVE if ra < a1 + 0.05 and rb > b0 - 0.05)
    if gap >= MINP or rem:
        ra_ = min([ra for ra, rb, _ in REMOVE if b0 - 0.05 <= ra <= a1 + 0.05] or [9e9]); rb_ = max([rb for ra, rb, _ in REMOVE if b0 - 0.05 <= rb <= a1 + 0.05] or [-1])
        keep.append([cur, min(b0 + TAIL, ra_)]); cur = max(a1 - (TGT - TAIL), rb_)
keep.append([cur, END])
snap = lambda t: round(t * FPS) / FPS
keep = [[snap(a), snap(b)] for a, b in keep if b - a > 0.05]
fr = [round((b - a) * FPS) for a, b in keep]
json.dump({'fps': FPS, 'keep': keep, 'frames': fr, 'remove': REMOVE}, open(B + 'work/cut.json', 'w'), indent=1)
tot = sum(fr) / FPS
print(len(keep), 'segments, %.2f s at 1.0x; 1.05x %.1f, 1.08x %.1f, 1.10x %.1f' % (tot, tot / 1.05, tot / 1.08, tot / 1.1))
