import json, math, sys
sys.path.insert(0, '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/reel3/tools')
from inkcal import ink
W, H, N = 2160, 3840, 1051
S = H / 2560.0                     # English reference is 1440x2560
ZH_SIZE = float(sys.argv[1]) if len(sys.argv) > 1 else 0.047
LAT_SIZE = float(sys.argv[2]) if len(sys.argv) > 2 else 0.041
OUT = sys.argv[3] if len(sys.argv) > 3 else 'uttitha_zh.json'
# ref frame range [k0,k1) @24 fps, English on screen, Chinese, back-translation, English geometry in the 2560-px reference:
# one line: (asc_top,)  two lines: (L1 asc_top, L2 baseline)
CAPS = [
 ('c01', 0, 73, 'You want to get through this one\nas soon as possible.', '这个体式\n你只想赶紧熬过去', 'This asana / you just want to hurry up and get through it', (294, 405)),
 ('c02', 73, 183, 'The first hard moment of the\npractice.', '整套练习的\n第一道难关', 'The first hurdle / of the whole practice', (292, 403)),
 ('c03', 183, 237, 'Utthita Hasta Padangusthasana.', 'Utthita Hasta Padangusthasana', '(pose name kept in Latin letters)', (302,)),
 ('c04', 237, 293, 'You will be OK if...', '你能过关的，只要⋯⋯', 'You will get past it, as long as...', (306,)),
 ('c05', 293, 348, "you don't pull too much,", '别拉得太猛', "don't pull too hard", (283,)),
 ('c06', 348, 403, "you don't relax too much,", '别放得太松', "don't let it go too loose", (291,)),
 ('c07', 403, 457, "you don't use too much muscle,", '别动用太多肌肉', "don't bring in too much muscle", (274,)),
 ('c08', 457, 513, "you don't use too much energy,", '别消耗太多体力', "don't burn too much energy", (291,)),
 ('c09', 513, 567, 'and you keep breathing..', '还要保持呼吸', 'and also keep breathing', (300,)),
 ('c10', 567, 622, 'While holding belly..', '同时收住小腹', 'while holding in the lower belly', (302,)),
 ('c11', 622, 677, "And when it's finished,", '等这个体式做完', 'When this asana is done', (290,)),
 ('c12', 677, 732, 'you feel relieved.', '你会松一口气', 'you breathe a sigh of relief', (284,)),
 ('c13', 732, 787, 'And satisfied.', '而且心满意足', 'and feel completely satisfied', (294,)),
 ('c14', 787, 841, 'Come balance with us.', '来和我们一起找平衡吧', 'Come find balance with us', (298,)),
]
CAP = 43                            # English ascender height (px, 2560 frame)
dflt = {'font': 'body', 'size': ZH_SIZE, 'stroke': 0.0, 'shadow': {'dx': 0.045, 'dy': 0.06, 'blur': 0.035, 'alpha': 0.7}, 'line_gap': 1.20, 'align': 'center', 'cx': 0.5}
def cf(k):                          # clean frame where an English change at ref frame k lands (lock to seconds)
    return min(N, math.ceil(k * 1.25 - 1e-9))
blocks = []
for cid, k0, k1, en, zh, bt, geo in CAPS:
    b = dict(dflt); b.update({'id': cid, 'layout': zh, 'en': en, 'bt': bt})
    latin = all(ord(ch) < 128 for ch in zh)
    if latin:
        b['size'] = LAT_SIZE
        m = ink(b, W, H, zh.replace('g', 'a'))            # no descender: top..baseline
        target = (geo[0] + CAP / 2.0) * S
        cur = (m['top'] + m['bot']) / 2.0
    elif len(geo) == 1:
        m = ink(b, W, H)
        target = (geo[0] + CAP / 2.0) * S
        cur = (m['top'] + m['bot']) / 2.0
    else:
        m = ink(b, W, H)
        target = (geo[0] + geo[1]) / 2.0 * S             # English block: L1 ascender top .. L2 baseline
        cur = (m['top'] + m['bot']) / 2.0
    b['cy'] = round((H / 2.0 + (target - cur)) / H, 5)
    f0 = 0 if k0 == 0 else cf(k0); f1 = N if k1 >= 841 else cf(k1)
    b['states'] = [{'f0': f0, 'f1': f1, 'text': zh}]
    b['ref'] = [k0, k1]
    blocks.append(b)
for b in blocks:
    for k in ('font', 'stroke', 'shadow', 'line_gap', 'align', 'cx'):
        if b[k] == dflt[k]: b.pop(k)
    if b['size'] == dflt['size']: b.pop('size')
spec = {'src': 'clean.mp4', 'out': 'Uttitha ZH master.mp4', 'crf': 16, 'hdr_range': 'limited',
        'defaults': dflt, 'blocks': blocks}
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
for b in blocks: print(b['id'], b['states'][0]['f0'], b['states'][0]['f1'], b['cy'], repr(b['layout']))
