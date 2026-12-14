"""Spec for the lion chicken ZH version. Captions follow his voice, and the posted audio is in sync with the clean audio
(the English picture was retimed, not the sound), so caption frames map by time: clean = ceil(1.25 x English frame).
Chinese size = 1.13 x English font (English font = cap height / 0.72). Title drawn for the whole clean file."""
import json, math, sys
B = sys.argv[1].rstrip('/') + '/'
R = json.load(open(B + 'out/zh_result.json')); rd = R['read']; zh = {l['id']: l['zh'] for l in R['checked']['lines']}
NC = 1736; c = lambda k: min(NC, math.ceil(1.25 * k))
blocks = [{'id': 'title', 'layout': R['checked']['title'], 'en': rd['title']['en'], 'states': [{'f0': 0, 'f1': NC, 'text': R['checked']['title']}],
           'size': round(1.13 * rd['title']['em'] / 0.72, 4), 'cy': rd['title']['cy'], 'stroke': 0.05,
           'shadow': {'dx': 0.0, 'dy': 0.03, 'blur': 0.03, 'alpha': 0.5}}]
lines = rd['lines']
for i, L in enumerate(lines):
    t = zh[L['id']]
    if t.strip().upper() == 'MERGE': continue
    f1 = L['ref_f1']; j = i + 1
    while j < len(lines) and zh[lines[j]['id']].strip().upper() == 'MERGE': f1 = lines[j]['ref_f1']; j += 1
    blocks.append({'id': L['id'], 'layout': t, 'en': L['en'], 'states': [{'f0': c(L['ref_f0']), 'f1': c(f1), 'text': t}],
                   'size': round(1.13 * L['em'] / 0.72, 4), 'cy': L['cy']})
# independent check 14 Dec: follow the voice where the English card was late or left early; hold the last picture over the source's black tail
OVR = {'c04': {'f1': 214}, 'c05': {'f0': 214}, 'c10': {'f1': 500}, 'c11': {'f0': 533}, 'c35': {'f0': 1528}}
for b in blocks:
    if b['id'] in OVR: b['states'][0].update(OVR[b['id']])
    if b['id'] == 'c09': b['layout'] = b['states'][0]['text'] = b['layout'] + '”'
spec = {'src': 'raw/clean_hold.mp4', 'out': 'build/Lion chicken ZH.mp4', 'crf': 20, 'audio': {'gain_db': 9.5, 'limit': 0.89},
        'defaults': {'font': 'body', 'fill': 'white', 'stroke': 0.0, 'shadow': {'dx': -0.02, 'dy': 0.06, 'blur': 0.035, 'alpha': 0.7},
                     'line_gap': 1.2, 'align': 'center', 'cx': 0.5, 'emoji_scale': 1.25}, 'blocks': blocks}
json.dump(spec, open(B + 'lion_zh.json', 'w'), ensure_ascii=False, indent=1)
for b in blocks: print(b['id'], b['states'][0]['f0'], b['states'][0]['f1'], b['size'], b['cy'], b['layout'])
