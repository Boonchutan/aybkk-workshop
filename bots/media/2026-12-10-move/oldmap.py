"""The v1 time map (work/cut_v1.json): lets v1-timed scenes and box offsets follow the v2 cut through talk time."""
import json
B = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/move/'
C = json.load(open(B + 'work/cut_v1.json')); FPS = 24.0; SP = 1.03
SEG = []; acc = 0; NH = C.get('nhook', 0)
for (a, b), n in zip(C['keep'], C['frames']): SEG.append((a, a + n / FPS, acc / FPS / SP, n / FPS / SP)); acc += n
BODY = SEG[NH:]; H0 = BODY[0][2]
def m2n(t):
    for a, b, s, d in BODY:
        if t < a: return s
        if t <= b: return s + (t - a) / SP
    return BODY[-1][2] + BODY[-1][3]
def n2m(tn):
    for a, b, s, d in BODY:
        if tn < s + d: return a + max(0.0, tn - s) * SP
    return BODY[-1][1]
