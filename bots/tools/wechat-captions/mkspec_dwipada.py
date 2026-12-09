import json, sys
sys.path.insert(0, '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/reel3/tools')
from inkcal import ink
D = sys.argv[1]
W, H, N, NR = 2160, 3840, 1082, 826
mp = json.load(open(f'{D}/align/map.json'))['map']
wf = json.load(open(f'{D}/build/wf_result.json'))
en = {b['id']: b for b in wf['en']['blocks']}; zh = wf['zh']
L, S = 0.0465, 0.041                       # Chinese size for the large and the small English (x-height 44.5 vs 39 px)
ASC_L, ASC_S = 64.5, 57.0                  # English ascender height (px at 3840)
GEO = {'L': {1: (1964,), 2: (1865, 1964)}, 'S': {1: (1960,), 2: (1873, 1960)}}   # English baselines: line 2 (and line 1)
SMALL = {'B03', 'B04', 'B05', 'B06'}
CX = {'B11': 0.541}
dflt = {'font': 'body', 'size': L, 'stroke': 0.0, 'shadow': {'dx': 0.045, 'dy': 0.06, 'blur': 0.035, 'alpha': 0.7}, 'line_gap': 1.20, 'align': 'center', 'cx': 0.5}
def cf(k): return 0 if k <= 0 else (N if k >= NR else mp[k])
def place(b, target):
    m = ink(b, W, H); cur = (m['top'] + m['bot']) / 2.0
    return round((H / 2.0 + (target - cur)) / H, 5)
blocks = []
t = dict(dflt); t.update({'id': 'title', 'layout': zh['title_zh'], 'stroke': 0.04, 'shadow': {'dx': 0.055, 'dy': 0.085, 'blur': 0, 'alpha': 1.0}})
t['cy'] = place(t, (497 + 497 + ASC_L) / 2.0); t['states'] = [{'f0': 0, 'f1': N, 'text': zh['title_zh']}]
blocks.append(t)
for z in zh['blocks']:
    e = en[z['id']]; small = z['id'] in SMALL
    b = dict(dflt); b.update({'id': z['id'], 'layout': z['zh_full'], 'en': e['en_full'], 'bt': z['back_translation']})
    if small: b['size'] = S
    if z['id'] in CX: b['cx'] = CX[z['id']]
    asc = ASC_S if small else ASC_L; g = GEO['S' if small else 'L']
    nl_en = e['en_full'].count('\n') + 1
    target = (g[1][0] - asc / 2.0) if nl_en == 1 else ((g[2][0] - asc) + g[2][1]) / 2.0
    b['cy'] = place(b, target)
    if len(z['zh_states']) != len(e['states']): raise SystemExit(f"state count {z['id']}")
    b['states'] = [{'f0': cf(s['ref_f0']), 'f1': cf(s['ref_f1']), 'text': zt} for s, zt in zip(e['states'], z['zh_states'])]
    b['ref'] = [e['states'][0]['ref_f0'], e['states'][-1]['ref_f1']]
    blocks.append(b)
for b in blocks:
    for k in ('font', 'stroke', 'shadow', 'line_gap', 'align', 'cx', 'size'):
        if k in b and b[k] == dflt[k]: b.pop(k)
spec = {'src': 'clean.mp4', 'out': 'Dwipada ZH master.mp4', 'crf': 14, 'defaults': dflt, 'blocks': blocks}
json.dump(spec, open(f'{D}/build/dwipada_zh.json', 'w'), ensure_ascii=False, indent=1)
for b in blocks: print(b['id'], [(s['f0'], s['f1']) for s in b['states']], b['cy'], repr(b['layout']))
