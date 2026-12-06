import json, sys
W = sys.argv[1]
fb = json.load(open(f'{W}/agents/merger/final_build.json'))
zh = json.load(open(f'{W}/build/wf_result.json'))['zh']
box = json.load(open(f'{W}/build/en_boxes.json'))
Z = {b['id']: b for b in zh['blocks']}
H, Wd = 2560, 1440
LH = 0.063 * Wd * 1.22 / H          # one Chinese line step as a share of height
CY2 = 0.753                          # 2-line block centre that puts line 1 top at the English line 1 top (calibrated on block A, top 1842)
blocks = [{'id': 'title', 'layout': zh['title_zh'], 'states': [{'f0': 0, 'f1': 1642, 'text': zh['title_zh']}],
           'size': 0.045, 'stroke': 0, 'align': 'center', 'cx': 0.5, 'cy': 0.134, 'line_gap': 1.2, 'en': 'The first thing you need to\npractice Ashtanga.'}]
for b in fb['blocks']:
    z = Z[b['id']]; assert len(z['zh_states']) == len(b['states']), b['id']
    st = []
    for s, t in zip(b['states'], z['zh_states']):
        assert z['zh_full'].startswith(t), (b['id'], t)
        st.append({'f0': s['clean_f0'], 'f1': s['clean_f1'], 'text': t})
    blocks.append({'id': b['id'], 'layout': z['zh_full'], 'en': b['en_full'], 'bt': z['back_translation'], 'states': st,
                   'cx': 0.5, 'cy': 0.752})
spec = {'src': 'clean.mp4', 'out': 'More energy ZH.mp4',
        'defaults': {'font': 'body', 'size': 0.063, 'stroke': 0.05, 'shadow': {'dx': 0, 'dy': 0.03, 'blur': 0.05, 'alpha': 0.5}, 'line_gap': 1.22, 'align': 'left'},
        'groups': [['B', 'C'], ['F', 'G'], ['M', 'N']],
        'blocks': blocks}
json.dump(spec, open(f'{W}/build/energy_zh.json', 'w'), ensure_ascii=False, indent=1)
print(len(blocks), 'blocks')
for b in blocks[1:]: print(b['id'], b['cy'], repr(b['layout']))
