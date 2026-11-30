"""Garbha talking-head cut list. video t = mic t + OFF (OFF negative). Long gaps cut in the middle; cuts snap to video frames."""
import json
G = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/garbha/work/'
OFF = float(open(G + 'off.txt').read()); FPS = 24000 / 1001
TARGET = {3.51: 0.95, 5.31: 0.5, 6.95: 0.6, 9.8: 0.5, 11.99: 0.5, 14.7: 0.5, 18.45: 0.55, 23.21: 0.5, 25.1: 1.0,
          28.39: 0.55, 31.63: 0.55, 34.63: 0.6, 37.2: 0.5, 43.18: 0.45, 44.94: 0.45, 46.7: 0.45, 49.36: 0.5, 51.81: 1.2,
          56.24: 0.45, 57.51: 0.45, 60.22: 0.5, 61.94: 0.45, 63.37: 0.45, 66.38: 0.45, 68.11: 0.5, 71.39: 2.2, 79.28: 0.45,
          83.03: 1.3, 89.31: 0.55, 91.53: 0.45, 93.42: 0.45, 94.78: 0.45, 99.42: 0.45, 101.04: 0.6, 103.69: 0.9,
          106.26: 0.5, 107.98: 0.55}
START, END = 0.86, 110.70
BUMP = 0.05
def snap(m): return round((m + OFF) * FPS) / FPS - OFF
gaps = json.load(open(G + 'speech.json'))['gaps']
keep, cur = [], START
for g0, g1, d in gaps:
    tg = next((v for k, v in TARGET.items() if abs(k - round(g0, 2)) < 0.03), None)
    if tg is None or d <= tg + 0.05: continue
    if tg < 0.9: tg += BUMP
    if d <= tg + 0.05: continue
    tail = min(0.25, 0.5 * tg); head = tg - tail
    a, b = snap(g0 + tail), snap(g1 - head)
    keep.append([round(snap(cur), 4), round(a, 4)]); cur = b
keep.append([round(snap(cur), 4), round(snap(END), 4)])
fr = [round((b - a) * FPS) for a, b in keep]
json.dump({'off': OFF, 'fps': FPS, 'keep_mic': keep, 'frames': fr}, open(G + 'cut.json', 'w'), indent=1)
print(len(keep), 'segments, output %.2f s' % (sum(fr) / FPS))
