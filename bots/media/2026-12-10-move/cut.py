"""Move-your-body talk cut list (talk time = camera time, the talk file's own audio). Gaps over 0.5 s cut to TGT (the build-up pauses
in the Ashtanga line keep BEAT). Cuts snap to video frames (24 fps)."""
import json, sys
B = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/move/'
FPS = 24.0
W = json.load(open(B + 'work/talk_tr.json')); ws = [w for s in W for w in s['words']]
TGT = 0.42
BEAT = {40.40: 0.62, 46.02: 0.5, 47.18: 0.55, 48.62: 0.5, 49.88: 0.55}
START, END = 4.25, 54.917                    # v3: end 0.3 s after 'AYBKK' dies away (lips closed)      # v2: his voice starts at 4.44 (Whisper said 3.84): no dead air after the hook
def snap(m): return round(m * FPS) / FPS
HOOK = (46.40, 50.20)            # Boonchu: 'Open hook with the last line.. With stretching with bandha, Non-stop... Then cut to the first line'
def trim(a0, a1):
    out, cur = [], a0
    for i in range(len(ws) - 1):
        e, s = ws[i]['e'], ws[i + 1]['s']; d = s - e
        if not (a0 < e and s < a1): continue
        tg = next((v for k, v in BEAT.items() if abs(k - e) < 0.03), TGT)
        if d < 0.5 or d <= tg + 0.05: continue
        tail = min(0.25, 0.55 * tg); head = tg - tail
        out.append([snap(cur), snap(e + tail)]); cur = s - head
    out.append([snap(cur), snap(a1)]); return out
hook = trim(*HOOK)
keep, cur = [], START
for i in range(len(ws) - 1):
    e, s = ws[i]['e'], ws[i + 1]['s']; d = s - e
    tg = next((v for k, v in BEAT.items() if abs(k - e) < 0.03), TGT)
    if d < 0.5 or d <= tg + 0.05: continue
    tail = min(0.25, 0.55 * tg); head = tg - tail
    keep.append([snap(cur), snap(e + tail)]); cur = s - head
keep.append([snap(cur), snap(END)])
keep = [[a, (41.0 if abs(b - 40.667) < 0.03 else b)] for a, b in keep]   # v3: keep the whole word 'gymnastics' (the 'tic' and final 's' run to 40.98)
keep = hook + keep
fr = [round((b - a) * FPS) for a, b in keep]
json.dump({'fps': FPS, 'keep': keep, 'frames': fr, 'nhook': len(hook)}, open(B + 'work/cut.json', 'w'), indent=1)
print(len(keep), 'segments, output %.2f s at 1.0x; at 1.03x %.2f' % (sum(fr) / FPS, sum(fr) / FPS / 1.03), 'end', END)
