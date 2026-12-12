import json, math, sys
B = sys.argv[1]
zh = {l['id']: l['zh'] for l in json.load(open(B + '/zh_final.json'))['lines']}
EN = {l['id']: l['en'] for l in json.load(open(B + '/en_lines.json'))['lines']}
NC = 1974
c = lambda k: min(NC, math.ceil(1.25 * k))
# id, ref f0, ref f1, size, cy  (cy = centre of the English ink; sizes = about 1.13 x the English)
T = [('C01', 26, 136, 0.043, 0.264), ('C02', 136, 232, 0.0465, 0.246), ('C03', 232, 327, 0.0465, 0.246),
     ('C04', 327, 460, 0.0465, 0.232), ('C05', 460, 590, 0.0465, 0.251), ('C06', 590, 731, 0.0465, 0.251),
     ('C07', 731, 850, 0.043, 0.238), ('C09', 997, 1099, 0.050, 0.256), ('C10', 1099, 1327, 0.0465, 0.240),
     ('C11', 1327, 1580, 0.040, 0.231)]
blocks = [{'id': 'title', 'layout': zh['title'], 'en': EN['title'], 'states': [{'f0': 0, 'f1': NC, 'text': zh['title']}],
           'size': 0.045, 'stroke': 0, 'shadow': None, 'fill': 'black', 'align': 'center', 'cx': 0.5, 'cy': 0.1236, 'line_gap': 1.0,
           'box': {'fill': [255, 255, 255, 185], 'padx': 0.55, 'pady': 0.42, 'radius': 0.3, 'per_line': True, 'desc_part': 0.3}}]
for i, a, b, s, cy in T:
    blocks.append({'id': i, 'layout': zh[i], 'en': EN[i], 'states': [{'f0': c(a), 'f1': c(b), 'text': zh[i]}], 'size': s, 'cy': cy, 'ref': [a, b]})
d1, d2 = zh['C08'].split('\n')
blocks.append({'id': 'C08a', 'layout': d1, 'en': '..drishti.', 'states': [{'f0': c(850), 'f1': c(997), 'text': d1}], 'size': 0.068, 'cy': 0.235, 'ref': [850, 997]})
blocks.append({'id': 'C08b', 'layout': d2, 'en': '(Chinese term under drishti)', 'states': [{'f0': c(850), 'f1': c(997), 'text': d2}], 'size': 0.046, 'cy': 0.282, 'ref': [850, 997]})
blocks.append({'id': 'URL', 'layout': 'Aybkk.net', 'en': 'Aybkk.net', 'states': [{'f0': c(1479), 'f1': NC, 'text': 'Aybkk.net'}], 'font': 'mono',
               'size': 0.066, 'stroke': 0, 'shadow': {'dx': 0, 'dy': 0.03, 'blur': 0.05, 'alpha': 0.3}, 'cy': 0.786, 'ref': [1479, 1580]})
spec = {'src': 'raw/clean.mp4', 'out': 'build/Drishti ZH master.mp4', 'crf': 18, 'audio': {'gain_db': 12, 'limit': 0.84},
        'defaults': {'font': 'body', 'size': 0.0465, 'stroke': 0.0, 'shadow': {'dx': 0.045, 'dy': 0.06, 'blur': 0.035, 'alpha': 0.7},
                     'line_gap': 1.2, 'align': 'center', 'cx': 0.5}, 'blocks': blocks}
B_ = {b['id']: b for b in blocks}
B_['C01']['line_gap'] = 1.2
B_['C09']['states'][0]['f1'] = 1373; B_['C10']['states'][0]['f0'] = 1373   # check: change on the shot cut, like the English
B_['URL']['states'][0]['f0'] = 1848
json.dump(spec, open(B + '/drishti_zh.json', 'w'), ensure_ascii=False, indent=1)
print(len(blocks), 'blocks')
