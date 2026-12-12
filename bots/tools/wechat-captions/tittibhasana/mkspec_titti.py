import json, sys
B = sys.argv[1]
zh = {l['id']: l['zh'] for l in json.load(open(B + '/zh_final.json'))['lines']}
EN = {l['id']: l['en'] for l in json.load(open(B + '/en_lines.json'))['lines']}
NC = 1434
STRONG = {'stroke': 0.04, 'shadow': {'dx': 0.055, 'dy': 0.085, 'blur': 0, 'alpha': 1}}
blocks = [dict({'id': 'C01', 'layout': zh['C01'], 'en': EN['C01'], 'states': [{'f0': 0, 'f1': NC, 'text': zh['C01']}], 'size': 0.059, 'cy': 0.151}, **STRONG)]   # Aybkk.net is already in the clean file (35.07-38.07 s)
spec = {'src': 'raw/clean.mp4', 'out': 'build/Tittibhasana ZH master.mp4', 'crf': 18, 'hdr_range': 'limited', 'audio': {'gain_db': 9, 'limit': 0.89},
        'defaults': {'font': 'body', 'size': 0.059, 'line_gap': 1.15, 'align': 'center', 'cx': 0.5, 'fill': 'white'}, 'blocks': blocks}
json.dump(spec, open(B + '/tittibhasana_zh.json', 'w'), ensure_ascii=False, indent=1)
print(len(blocks), 'blocks')
