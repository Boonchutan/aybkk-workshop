import json, sys
p = sys.argv[1]; s = json.load(open(p)); B = {b['id']: b for b in s['blocks']}
def setb(i, f0=None): return B[i]
# A, I: two steps 2 frames earlier to sit on the English fade
a = B['A']['states']; a[4]['f1'] = 65; a[5]['f0'] = 65
i = B['I']['states']; i[0]['f1'] = 585; i[1]['f0'] = 585
# F: 关键 instead of 它
f = B['F']; f['layout'] = f['layout'].replace('它', '关键', 1)
for st in f['states']: st['text'] = st['text'].replace('它', '关键', 1)
# N/O: 别吃 moves into O (it showed for 2 frames only)
n = B['N']; n['layout'] = '吃得太晚，也'; n['states'] = n['states'][:4]; n['states'][3]['f1'] = 1023
o = B['O']; o['layout'] = '别吃' + o['layout']
for st in o['states']: st['text'] = '别吃' + st['text']
o['states'][4]['f1'] = 1086; o['states'][5]['f0'] = 1086
# Q: 做扭转 so it reads as the twist asana
q = B['Q']; q['layout'] = '陪着你，而且它\n不会帮你做扭转'; q['states'][-1]['text'] = q['layout']
# S: 重新 (again)
sb = B['S']; sb['layout'] = sb['layout'].replace('\n启动', '\n重新启动')
for st in sb['states']: st['text'] = st['text'].replace('\n启动', '\n重新启动')
# U: 两件 (there are exactly two tips)
u = B['U']; u['layout'] = u['layout'].replace('这几件', '这两件')
for st in u['states']: st['text'] = st['text'].replace('这几件', '这两件')
# V/W: no 1-frame 来; ending reads 欢迎来一起练
v = B['V']; v['layout'] = '有没有轻松一点\n到下周看看，欢迎'; v['states'] = v['states'][:8]; v['states'][7]['text'] = v['layout']; v['states'][7]['f1'] = 1625
w = B['W']; w['layout'] = '来一起练'; w['states'] = [{'f0': 1628, 'f1': 1635, 'text': '来一起'}, {'f0': 1635, 'f1': 1639, 'text': '来一起练'}]
bt = {'F': 'The key is not for you to get stronger / and not for you to get', 'N': 'eat too late, and also', 'O': "don't eat greasy/heavy food / on the evening before practice",
      'Q': "keeping you company, and it / won't help you do the twist", 'S': 'too often, you have to / restart your energy', 'U': 'Please do these two simple things / then tell me',
      'V': 'whether it got a bit easier / see by next week, welcome', 'W': 'come practise together'}
for k, t in bt.items(): B[k]['bt'] = t
for b in s['blocks']:
    for x in b['states']: assert b['layout'].startswith(x['text']) or x['text'] == b['layout'], (b['id'], x['text'])
    for x, y in zip(b['states'], b['states'][1:]): assert x['f1'] == y['f0'] and y['text'].startswith(x['text']), (b['id'], x, y)
    for line in b['layout'].split('\n'): assert not line.endswith(('，', '。')), (b['id'], line)
json.dump(s, open(p, 'w'), ensure_ascii=False, indent=1)
print('ok')
