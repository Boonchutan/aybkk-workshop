import json, sys
B = sys.argv[1]
zh = {l['id']: l['zh'] for l in json.load(open(B + '/zh_final.json'))['lines']}
EN = {l['id']: l['en'] for l in json.load(open(B + '/en_lines.json'))['lines']}
NC = 1307
# id, f0, f1 (same frames in clean and English: both 30 fps), size, cy (centre of the English ink)
T = [('C01', 33, 122, 0.056, 0.2438), ('C02', 122, 285, 0.044, 0.2463), ('C03', 285, 426, 0.044, 0.2588),
     ('C04', 426, 548, 0.044, 0.2604), ('C05', 548, 701, 0.044, 0.2762), ('C06', 701, 814, 0.044, 0.2604),
     ('C07', 814, 951, 0.044, 0.2760), ('C08', 951, 1102, 0.044, 0.2629), ('C09', 1102, 1199, 0.044, 0.2637),
     ('C10', 1199, 1307, 0.044, 0.2436)]
blocks = [{'id': 'title', 'layout': zh['title'], 'en': EN['title'], 'states': [{'f0': 0, 'f1': 1227, 'text': zh['title']}],
           'size': 0.045, 'stroke': 0, 'shadow': None, 'fill': 'black', 'align': 'center', 'cx': 0.5, 'cy': 0.1248, 'line_gap': 1.0,
           'box': {'fill': [255, 255, 255, 185], 'padx': 0.55, 'pady': 0.42, 'radius': 0.3, 'per_line': True, 'desc_part': 0.3}}]
for i, a, b, s, cy in T:
    blocks.append({'id': i, 'layout': zh[i], 'en': EN[i], 'states': [{'f0': a, 'f1': b, 'text': zh[i]}], 'size': s, 'cy': cy})
blocks.append({'id': 'URL', 'layout': 'aybkk.net', 'en': 'aybkk.net', 'states': [{'f0': 1227, 'f1': NC, 'text': 'aybkk.net'}],
               'size': 0.048, 'cy': 0.803})
spec = {'src': 'raw/clean.mp4', 'out': 'build/Scorpion ZH master.mp4', 'crf': 18, 'hdr_range': 'limited', 'audio': {'gain_db': 18, 'limit': 0.89},
        'defaults': {'font': 'body', 'size': 0.044, 'stroke': 0.0, 'shadow': {'dx': 0.045, 'dy': 0.06, 'blur': 0.035, 'alpha': 0.7},
                     'line_gap': 1.15, 'align': 'center', 'cx': 0.5}, 'blocks': blocks}
json.dump(spec, open(B + '/scorpion_zh.json', 'w'), ensure_ascii=False, indent=1)
print(len(blocks), 'blocks')
