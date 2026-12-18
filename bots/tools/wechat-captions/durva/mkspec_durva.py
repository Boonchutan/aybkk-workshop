"""Spec for the Durvasana (Xiaoma) ZH version. English 1440x2560 24 fps (819 frames) = clean 2160x3840 30 fps (1022 frames),
same picture (work/map.json, content-locked). Captions: Edits-style auto captions, words fade in, left-aligned at x 0.2925,
blocks centred at y 0.2807 (a one-line block sits half a line lower than line 1 of a two-line block).
Each Chinese chunk fades in with the English word it is tied to (work/en_words.json: s = English frame where that fade starts)."""
import json, sys, os, math
import numpy as np
B = sys.argv[1].rstrip('/') + '/'
MP = json.load(open(B + 'work/map.json'))['map']; NR = len(MP); NC = 1022
d = np.load(B + 'work/ld_clean.npy'); DUPS = set(int(i + 1) for i in range(len(d)) if d[i] < 0.6)
EW = {}
for w in json.load(open(B + 'work/en_words.json')):
    EW.setdefault(w['block'], []).append(w)

# smooth content-locked map for fades: clean = 1.25 k + local offset (median over +-12 English frames)
off = np.array([m - 1.25 * k for k, m in enumerate(MP)])
offs = np.array([np.median(off[max(0, k - 12):k + 13]) for k in range(NR)])
KMAP = [round(1.25 * k + offs[k], 3) for k in range(NR)]

def cut(k):
    """clean frame where English frame k's picture starts (step back over a repeated clean frame)."""
    if k >= NR: return NC
    m = MP[k]
    return m - 1 if (m in DUPS and k > 0 and m - 1 > MP[k - 1]) else m

def s_of(blk, word, nth=0):
    hits = [w for w in EW[blk] if w['word'] == word]
    return hits[nth]['s']

# English block off frames (first English frame with no text). B5 holds through the 'depth.' flash (B6, 307-309): see notes.
OFF = {'B1': 102, 'B2': 131, 'B3': 199, 'B4': 213, 'B5': 310, 'B7': 408, 'B8': 488, 'B9': 544, 'B10': 619, 'B11': 658, 'B12': 720, 'B13': 775}
ZH = json.load(open(B + 'build/zh_blocks.json'))
blocks = []
for z in ZH['blocks']:
    chunks = []; upto = ''
    lines = z['layout'].split('\n')
    flat = z['layout'].replace('\n', '')
    for c in z['chunks']:
        upto += c['zh']
        # rebuild line breaks of the layout for this prefix
        txt, n = '', 0
        for i, ln in enumerate(lines):
            take = ln[:max(0, len(upto) - n)]
            n += len(ln)
            if i and take: txt += '\n'
            elif i and not take: break
            txt += take
        chunks.append({'upto': txt, 's': s_of(z['id'], c['en'], c.get('nth', 0)), 'en': c['en']})
    assert upto == flat, (z['id'], upto, flat)
    s0 = chunks[0]['s']
    f0 = int(math.floor(float(np.interp(s0, np.arange(NR), KMAP))))     # first clean frame that could show alpha > 0 (alphas() decides)
    blocks.append({'id': z['id'], 'layout': z['layout'], 'en': z['en'], 'f0': max(0, f0), 'f1': cut(OFF[z['id']]), 'chunks': chunks,
                   'size': ZH['size'], 'ink_lx': ZH['ink_lx'], 'ink_cy': ZH['ink_cy']})
spec = {'src': '../clean/xiaoma_durva.MP4', 'out': os.environ.get('OUT', 'xiaoma Durva ZH.mp4'), 'crf': int(os.environ.get('CRF', '18')),
        'audio': {'gain_db': 4.0, 'limit': 0.89}, 'fade': {'T': 5.0, 'P': 1.6}, 'kmap': KMAP,
        'pre_vf': open(B + 'work/zoom_vf.txt').read().strip() if os.path.exists(B + 'work/zoom_vf.txt') and not os.environ.get('NOZOOM') else '',
        'defaults': {'font': 'body', 'fill': 'white', 'stroke': ZH['stroke'], 'shadow': None, 'line_gap': ZH['line_gap'], 'align': 'left'},
        'blocks': blocks}
json.dump(spec, open(B + 'build/durva_zh_spec.json', 'w'), ensure_ascii=False, indent=1)
for b in blocks:
    print(b['id'], 'clean', b['f0'], b['f1'], ' | '.join(f"{c['upto'].splitlines()[-1][-4:]}@{c['en']}:{c['s']}" for c in b['chunks']))
