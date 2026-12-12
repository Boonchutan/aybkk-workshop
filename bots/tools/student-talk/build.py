"""build.py plan.json: edit plan (segments in talk.mov seconds) -> work/edl.json (pieces), work/overlay.json (subs, names, figs on the
output timeline). Zoom cuts are sharp static crops of the 4K source (z 2.0 = a 1080x1920 window of the 2160x3840 source)."""
import json, sys, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
FPS = 30; ZZ = float(os.environ.get('ZOOM', '2.0')); BZ = float(os.environ.get('BASEZ', '1.12')); BCY = float(os.environ.get('BASECY', '0.54'))
P = json.load(open(sys.argv[1]))
import subprocess
def _len(c): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',B+'work/broll/'+c+'.mp4'],capture_output=True,text=True).stdout)
class _L(dict):
    def __missing__(self, k): self[k] = _len(k); return self[k]
CLIPLEN = _L()
fr = lambda t: round(t * FPS)
pieces, subs, names, figs = [], [], [], []
out_f = 0
for si, s in enumerate(P['segments']):
    a, b = s['a'], s['b']; fa, fb = fr(a), fr(b); seg_out0 = out_f
    ev = []   # (fstart, fend, kind, data) in talk frames
    for z in s.get('zooms', []):
        ev.append((max(fa, fr(z['a'])), min(fb, fr(z['b'])), 'zoom', z))
    for r in s.get('broll', []):
        ev.append((max(fa, fr(r['a'])), min(fb, fr(r['b'])), 'broll', r))
    ev = sorted([e for e in ev if e[1] - e[0] >= 6], key=lambda e: e[0])
    clean = []; last = fa
    for e in ev:                                   # drop overlaps (first wins)
        if e[0] < last: continue
        clean.append(e); last = e[1]
    cur = fa; first = True
    def add(f0, f1, kind, data=None):
        global out_f
        nonlocal_first = None
        n = f1 - f0
        if n <= 0: return
        p = {'ta': f0 / FPS, 'join': 'none' if not pieces or add.first else 'prev'}
        if kind == 'base':
            p.update({'src': 'talk', 'a': f0 / FPS, 'b': f1 / FPS, 'z': BZ, 'cx': 0.5, 'cy': BCY})
        elif kind == 'zoom':
            cy = min(0.9, data['fy'] / 1280 + 0.03)
            p.update({'src': 'talk', 'a': f0 / FPS, 'b': f1 / FPS, 'z': ZZ, 'cx': data['fx'] / 720, 'cy': cy})
        else:
            off = data['offset']; dur = n / FPS
            off = max(0, min(off, CLIPLEN[data['clip']] - dur - 0.05))
            p.update({'src': 'broll/' + data['clip'], 'a': off, 'b': off + dur})
        add.first = False
        pieces.append(p); out_f += n
    add.first = True
    for f0, f1, kind, data in clean:
        add(cur, f0, 'base'); add(f0, f1, kind, data); cur = f1
    add(cur, fb, 'base')
    seg_t0 = seg_out0 / FPS; seg_t1 = out_f / FPS
    m = lambda t: seg_t0 + (t - a)
    for x in s.get('subs', []):
        t0, t1 = max(seg_t0, m(x['a'])), min(seg_t1, m(x['b']))
        if t1 - t0 > 0.2: subs.append({'t0': round(t0, 3), 't1': round(t1, 3), 'zh': x['zh'], 'en': x['en']})
    if s.get('name_tag'):
        ta = seg_t0 + s.get('tag_at', 0); names.append({'t0': ta + 0.05, 't1': min(seg_t1, ta + s.get('tag_len', 2.8)), 'name': s['speaker'], 'place': s.get('place', ''), 'x': s.get('tag_x', 40)})
    f = s.get('fig') or {}
    if f.get('scene'):
        g = dict(f); g['t0'] = seg_t0; g['t1'] = seg_t1; figs.append(g)
# subtitles must not overlap: trim each to the next start
subs.sort(key=lambda x: x['t0'])
for x, y in zip(subs, subs[1:]):
    if x['t1'] > y['t0']: x['t1'] = y['t0']
dur = out_f / FPS
json.dump({'pieces': pieces, 'voice': 'work/clean_C.wav'}, open(B + 'work/edl.json', 'w'), indent=1)
json.dump({'duration': dur, 'subs': subs, 'names': names, 'figs': figs}, open(B + 'work/overlay.json', 'w'), ensure_ascii=False, indent=1)
print('pieces', len(pieces), 'duration %.2f' % dur, 'subs', len(subs), 'figs', len(figs))
