import json, sys
B = sys.argv[1]
fb = json.load(open(f'{B}/agents/merger/final_build.json'))
zh = json.load(open(f'{B}/build/wf_result.json'))['zh']
Z = {b['id']: b for b in zh['blocks']}
N = 1806
blocks = [{'id': 'title', 'layout': zh['title_zh'], 'en': 'The moment students (might)hate the teacher.\n😤',
           'states': [{'f0': 0, 'f1': N, 'text': zh['title_zh']}], 'size': 0.047, 'stroke': 0, 'shadow': None, 'fill': 'black',
           'align': 'center', 'cx': 0.5, 'cy': 0.135, 'line_gap': 1.0,
           'box': {'fill': [255, 255, 255, 185], 'padx': 0.35, 'pady': 0.2, 'radius': 0.32, 'per_line': True, 'desc_part': 0.3}}]
for b in fb['blocks']:
    z = Z[b['id']]; assert len(z['zh_states']) == len(b['states']), b['id']
    st = []
    for s, t in zip(b['states'], z['zh_states']):
        assert z['zh_full'].startswith(t), (b['id'], t)
        st.append({'f0': s['clean_f0'], 'f1': s['clean_f1'], 'text': t})
    for x, y in zip(st, st[1:]):
        assert x['f1'] <= y['f0'] and y['text'].startswith(x['text']), (b['id'], x, y)
    blocks.append({'id': b['id'], 'layout': z['zh_full'], 'en': b['en_full'], 'bt': z['back_translation'], 'states': st, 'cx': 0.5, 'cy': 0.4995})
spec = {'src': 'clean.mp4', 'out': 'Backbend teacher ZH master.mp4',
        'defaults': {'font': 'body', 'size': 0.063, 'stroke': 0.05, 'shadow': {'dx': 0, 'dy': 0.03, 'blur': 0.05, 'alpha': 0.5}, 'line_gap': 1.22, 'align': 'left'},
        'groups': [['B01', 'B02'], ['B03', 'B04'], ['B05', 'B06'], ['B09', 'B10'], ['B17', 'B18']],
        'blocks': blocks}
json.dump(spec, open(f'{B}/build/backbend_zh.json', 'w'), ensure_ascii=False, indent=1)
print(len(blocks), 'blocks')
