"""Spec for the Navasana lift ZH version. English frames (24 fps, slowed ~1%) map to clean frames through out/map.json
(content-locked). Sizes: Chinese font = 1.13 x English font (English font = cap height / 0.72)."""
import json, sys
B = sys.argv[1].rstrip('/') + '/'
R = json.load(open(B + 'out/zh_result.json')); read = {l['id']: l for l in R['read']['lines']}; zh = {l['id']: l['zh'] for l in R['checked']['lines']}
MP = json.load(open(B + 'out/map.json'))['map']; NC = 1740; NR = len(MP)
c = lambda k: NC if k >= NR else MP[k]
blocks = []
for i, L in read.items():
    size = round(1.13 * L['em'] / 0.72, 4)
    blocks.append({'id': i, 'layout': zh[i], 'en': L['en'], 'states': [{'f0': c(L['ref_f0']), 'f1': c(L['ref_f1']), 'text': zh[i]}],
                   'size': size, 'cy': L['cy']})
def pose(k): return 'A' if k == 372 else ('B' if ((k - 373) // 12) % 2 == 0 else 'A')
st = []
for n in range(c(372), c(1003)):
    k = max(j for j in range(NR) if MP[j] <= n)
    img = ('big_' if k <= 454 else 'small_') + pose(k)
    if st and st[-1]['img'] == img and st[-1]['f1'] == n: st[-1]['f1'] = n + 1
    else: st.append({'f0': n, 'f1': n + 1, 'img': img})
spec = {'src': 'raw/clean.mp4', 'out': 'build/Navasana lift ZH.mp4', 'crf': 20, 'hdr_range': 'limited', 'audio': {'gain_db': 2, 'limit': 0.89},
        'defaults': {'font': 'body', 'fill': 'white', 'stroke': 0.0, 'shadow': {'dx': 0.045, 'dy': 0.06, 'blur': 0.035, 'alpha': 0.7},
                     'line_gap': 1.2, 'align': 'center', 'cx': 0.5},
        'blocks': blocks, 'stickers_dir': 'out/stk', 'stickers': st}
json.dump(spec, open(B + 'navasana_zh.json', 'w'), ensure_ascii=False, indent=1)
for b in blocks: print(b['id'], b['states'][0]['f0'], b['states'][0]['f1'], b['size'], b['cy'], b['layout'].replace('\n', ' / '))
print(len(st), 'sticker states', st[0], st[-1])
