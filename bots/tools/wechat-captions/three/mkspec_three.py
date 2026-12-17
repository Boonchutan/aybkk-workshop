"""Spec for the '3 things' ZH version. English frames (24 fps) map to clean frames (30 fps, 4K HLG) through out/map.json
(picture-locked, drift up to -0.17 s). Sizes: Chinese font = 1.13 x English cap height / 0.72. Stick figures = out/figs4k
(one PNG per English frame) as stickers."""
import json, sys, os
B = sys.argv[1].rstrip('/') + '/'
R = json.load(open(B + 'out/zh_result.json')); read = {l['id']: l for l in R['read']['lines']}; zh = {l['id']: l['zh'] for l in R['checked']['lines']}
MP = json.load(open(B + 'out/map.json'))['map']; NC = 1155; NR = len(MP)
DUPS = set(json.load(open(B + 'out/dups.json')))     # clean frames that copy the frame before (24 -> 30 fps); a card starts on the first of the pair
c = lambda k: NC if k >= NR else (MP[k] - 1 if MP[k] in DUPS and k > 0 and MP[k] - 1 > MP[k - 1] else MP[k])
T = R['read']['title']
blocks = [{'id': 'title', 'layout': zh['title'], 'en': T['en'], 'states': [{'f0': 0, 'f1': NC, 'text': zh['title']}],
           'size': round(1.13 * T['em'] / 0.72, 4), 'stroke': 0, 'shadow': None, 'fill': 'black', 'cx': 0.5, 'cy': float(os.environ.get('TCY', '0.107')),
           'line_gap': 1.0, 'box': {'fill': [255, 255, 255, 185], 'padx': 0.42, 'pady': float(os.environ.get('TPY', '0.39')), 'radius': 0.28, 'per_line': True, 'desc_part': 1.05}}]
for i, L in read.items():
    blocks.append({'id': i, 'layout': zh[i], 'en': L['en'], 'states': [{'f0': c(L['ref_f0']), 'f1': c(L['ref_f1']), 'text': zh[i]}],
                   'size': round(1.13 * L['em'] / 0.72, 4), 'cy': L['cy']})
FD = B + 'out/figs4k/'
for b_ in blocks:
    if b_['id'] == 'c10': b_['size'] = 0.0359        # Latin only: match the English width (the CJK 1.13 rule made it 8% wider)
idx = json.load(open(FD + 'index.json')) if os.path.exists(FD + 'index.json') else {}
pos = {v[0][:-4]: [v[1], v[2]] for v in idx.values()}
if idx: json.dump(pos, open(FD + 'pos.json', 'w'))
st = []
for n in range(NC):
    k = max(j for j in range(NR) if MP[j] <= n)
    if str(k) not in idx: continue
    img = idx[str(k)][0][:-4]
    if st and st[-1]['img'] == img and st[-1]['f1'] == n: st[-1]['f1'] = n + 1
    else: st.append({'f0': n, 'f1': n + 1, 'img': img})
spec = {'src': 'raw/clean.mp4', 'out': 'build/3 things ZH.mp4', 'crf': 20, 'hdr_range': 'limited', 'audio': {'gain_db': -0.4, 'limit': 0.89},
        'defaults': {'font': 'body', 'fill': 'white', 'stroke': 0.0, 'shadow': {'dx': -0.035, 'dy': 0.045, 'blur': 0.03, 'alpha': 0.95, 'color': [0, 0, 0]},
                     'line_gap': 1.2, 'align': 'center', 'cx': 0.533},
        'blocks': blocks, **({'stickers_dir': 'out/figs4k', 'stickers': st} if st else {})}
json.dump(spec, open(B + 'three_zh.json', 'w'), ensure_ascii=False, indent=1)
for b in blocks: print(b['id'], b['states'][0]['f0'], b['states'][0]['f1'], b['size'], b['cy'], b['layout'].replace('\n', ' / '))
print(len(st), 'sticker states', st[:1], st[-1:])
