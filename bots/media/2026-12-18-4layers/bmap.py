"""Talk time <-> new (edited, sped) time for the 4 layers reel."""
import json
B = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/layers/'
C = json.load(open(B + 'work/cut.json')); FPS = 24.0
SP = 1.04
SEG = []; acc = 0
for (a, b), n in zip(C['keep'], C['frames']): SEG.append((a, a + n / FPS, acc / FPS / SP, n / FPS / SP)); acc += n
NF = round(acc / SP); END = NF / FPS
def m2n(t):
    for a, b, s, d in SEG:
        if t < a: return s
        if t <= b: return s + (t - a) / SP
    return END
def n2m(tn):
    for a, b, s, d in SEG:
        if tn < s + d: return a + max(0.0, tn - s) * SP
    return SEG[-1][1]
def cuts(): return [s for a, b, s, d in SEG] + [END]
