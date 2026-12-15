"""Spec for the What backbend ZH version. Clean and English match frame for frame (24 fps, 1212 frames), so frames copy 1:1.
Style like the English: white bold rounded sans, thin black outline, no shadow, one centred line at cy 0.204.
Chinese size = 1.13 x English font (English font = cap height / 0.72)."""
import json, sys
B = sys.argv[1].rstrip('/') + '/'
R = json.load(open(B + 'out/zh_result.json')); rd = R['read']; zh = {l['id']: l['zh'] for l in R['checked']['lines']}
NC = 1212
blocks = []
lines = rd['lines']
for i, L in enumerate(lines):
    t = zh[L['id']]
    if t.strip().upper() == 'MERGE': continue
    f1 = L['ref_f1']; j = i + 1
    while j < len(lines) and zh[lines[j]['id']].strip().upper() == 'MERGE': f1 = lines[j]['ref_f1']; j += 1
    blocks.append({'id': L['id'], 'layout': t, 'en': L['en'], 'states': [{'f0': L['ref_f0'], 'f1': min(NC, f1), 'text': t}],
                   'size': round(1.13 * L['em'] / 0.72, 4), 'cy': L['cy']})
spec = {'src': 'raw/clean.mp4', 'out': 'build/What backbend ZH.mp4', 'crf': 18, 'audio': {'gain_db': -2.1, 'limit': 0.89},
        'defaults': {'font': 'body', 'fill': 'white', 'stroke': 0.045, 'shadow': None, 'line_gap': 1.2, 'align': 'center', 'cx': 0.5,
                     'emoji_scale': 1.25}, 'blocks': blocks}
json.dump(spec, open(B + 'wbb_zh.json', 'w'), ensure_ascii=False, indent=1)
for b in blocks: print(b['id'], b['states'][0]['f0'], b['states'][0]['f1'], b['size'], b['cy'], b['layout'])
