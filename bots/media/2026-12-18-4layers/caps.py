"""Burned-in captions, Boonchu's style: Montserrat ExtraBold 66 px, lowercase (names kept), white, soft dark shadow, max 2 rows, lines
up to 700 px so they stay on the square chest box. Words from Whisper (fixed where it misheard), the cut-out bits dropped, starts
snapped to the voice onsets in the edited audio. Output work/caps.mov (1080x300 RGBA, overlaid at CAPY) + work/captions.json."""
import json, subprocess, sys, os, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bmap, drawkit
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = bmap.B; FPS = 24.0
BW, BH, SIZE, GAP, MAXW = 1080, 300, 60, 16, 860      # v5 (Boonchu 18 Dec): a tiny bit smaller, right under his chin, mostly one row so the box shows
C = json.load(open(B + 'work/cut.json')); REM = [(a, b) for a, b, _ in C['remove']]
T = json.load(open(B + 'work/tx.json'))
raw = [(w['s'], w['e'], w['w'].strip()) for s in T for w in s['words'] if not any(a <= w['s'] < b for a, b in REM)]
# --- fixes where Whisper misheard (checked against his script) ---
def fix(ws):
    out = []; i = 0
    while i < len(ws):
        s, e, w = ws[i]; lw = w.lower().strip('.,')
        nxt = ws[i + 1][2].lower().strip('.,') if i + 1 < len(ws) else ''
        if i == 0 and lw == 'therefore': out += [(s, e, 'there are 4')]; i += 1; continue
        if 190.8 <= s <= 191.9 and lw in ('you', 'know'): i += 1; continue      # QA v1: Whisper heard 'you know' in silence (190.58-191.88)
        if lw == 'jump' and 30.3 <= s <= 30.6: s = 31.02                           # QA v1: 'jump' starts at talk 31.02 (energy), not 30.44
        if lw == 'my' and nxt == 'saw': out.append((s, ws[i + 1][1], 'Mysore,')); i += 2; continue
        if lw == 'a' and nxt == 'couple' and i + 3 < len(ws) and ws[i + 3][2].lower().startswith('asanas'):
            tail = ws[i + 3][2][len('asanas'):]; out.append((s, ws[i + 3][1], 'Kapotasana' + tail)); i += 4; continue
        if lw == 'a' and nxt == 'new': i += 1; continue                       # 'you might get a new asanas'
        if lw == 'hard' and nxt == 'stop' and i + 2 < len(ws) and ws[i + 2][2].lower() == 'stop':
            out += [(s, e, 'hard'), (ws[i + 1][0], ws[i + 1][1], 'stuff'), (ws[i + 2][0], ws[i + 2][1], 'stops')]; i += 3; continue
        if lw == 'drop' and nxt == 'in': out.append((s, ws[i + 1][1], 'drop-in')); i += 2; continue
        if lw == 'one' and nxt == 'on' and i + 2 < len(ws) and ws[i + 2][2].lower().startswith('one'):
            out.append((s, ws[i + 2][1], 'one-on-one')); i += 3; continue
        punct = w[len(w.rstrip('.,')):]
        rep = {'sweep': 'sweat', 'banda': 'bandha', 'sedutations': 'salutations', 'sharadji': "Sharathji's", 'shala': 'shala', 'ashtanga': 'Ashtanga',
               'their': 'there', 'bakasana': 'Bakasana', 'india': 'India', 'youtube': 'YouTube', 'bangkok': 'Bangkok'}.get(lw)
        if rep: w = rep + punct
        prev = out[-1][2].lower() if out else ''
        if prev == 'layer' and lw in ('one', 'two', 'three', 'four'): w = {'one': '1', 'two': '2', 'three': '3', 'four': '4'}[lw] + punct
        if lw in ('three', 'four') and nxt in ('to', 'times'): w = {'three': '3', 'four': '4'}[lw] + punct
        out.append((s, e, w)); i += 1
    return out
COMMA = [(29.24, 31.0, 'salutations'), (88.36, 90.0, 'India'), (90.0, 94.0, 'started'), (184.2, 184.4, 'know'), (193.2, 193.6, 'head'), (194.5, 194.8, 'head'), (203.3, 203.7, 'you')]
def punct(ws):
    out = []
    for s, e, w in ws:
        if any(a_ <= s <= b_ and w.lower().rstrip('.,:') == k.lower() for a_, b_, k in COMMA) and w[-1] not in '.,:': w = w + (':' if w.lower() == 'know' else ',')
        if w.lower() in ('practice', 'practice.') and out and out[-1][2].lower() in ('to', 'you'): w = 'practise' + w[8:]
        if w.lower() == 'keep' and out and out[-1][2].lower() == 'teacher': w = 'keeps'
        out.append((s, e, w))
    return out
KEEP = {'Ashtanga', 'Mysore,', 'India,', 'India', "Sharathji's", 'YouTube.', 'YouTube', 'Kapotasana', 'Kapotasana,', 'Bakasana.', 'Bakasana', 'Bangkok.', 'I'}
words = [(s, e, w if w in KEEP or w.rstrip('.,') in {k.rstrip('.,') for k in KEEP} else w.lower()) for s, e, w in punct(fix(raw))]
# sentences (. ? ! or a pause over 0.8 s in talk time), then phrases at commas, then balanced pieces of at most 34 characters
sents, cur = [], []
for i, w in enumerate(words):
    cur.append(w); nx = words[i + 1] if i + 1 < len(words) else None
    if w[2][-1] in '.?!' or nx is None or nx[0] - w[1] > 0.8: sents.append(cur); cur = []
Ln = lambda ws: len(' '.join(x[2] for x in ws))
def split(ws):
    if Ln(ws) <= 34 or len(ws) < 3: return [ws]
    best = None
    for k in range(1, len(ws)):
        a, b = ws[:k], ws[k:]
        if Ln(a) < 9 or Ln(b) < 9: continue
        cost = max(Ln(a), Ln(b)) - (14 if a[-1][2][-1] == ',' else 0)
        if best is None or cost < best[0]: best = (cost, a, b)
    return [ws] if best is None else split(best[1]) + split(best[2])
def phrases(s):
    out, cur = [], []
    for w in s:
        cur.append(w)
        if w[2][-1] in ',.:': out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for ph in out:
        if res and (Ln(res[-1]) < 12 or Ln(ph) < 8) and Ln(res[-1] + ph) <= 34: res[-1] = res[-1] + ph
        else: res.append(ph)
    return res
chunks = [c for s in sents for ph in phrases(s) for c in split(ph)]
# voice onsets in the edited audio
r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', B + 'work/aroll_audio.wav', '-af', 'highpass=f=120,lowpass=f=3000', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(r, np.float32); hop = 160
db = 20 * np.log10(np.sqrt(np.convolve(x * x, np.ones(hop) / hop, 'same')[::hop]) + 1e-9)
ON, OFFDB = -30.0, -38.0
ONS = []
for i in range(15, len(db) - 10):
    if db[i] > ON and db[i:i + 10].mean() > ON - 3 and np.median(db[i - 15:i]) < OFFDB and (not ONS or i / 100 - ONS[-1] > 0.3): ONS.append(i / 100)
def lastvoice(t0, t1):
    for i in range(int(min(bmap.END, t1) * 100) - 1, int(max(0, t0) * 100), -1):
        if db[i] > OFFDB: return i / 100
    return t0
starts = []
for k, c in enumerate(chunks):
    ws = bmap.m2n(c[0][0]); prevw = chunks[k - 1][-1] if k else None
    gap = (c[0][0] - prevw[1]) if prevw else 9.0
    o = None
    rem_between = prevw is not None and any(prevw[1] - 0.05 <= a_ and b_ <= c[0][0] + 0.05 for a_, b_ in REM)
    if gap > 0.25 and not rem_between:                 # QA v1: after a cut-out bit the onset finder misses the word ('local'), so use the word time
        lo = (bmap.m2n(prevw[1]) + 0.05) if prevw else 0.0
        cand = [t for t in ONS if lo < t <= ws + 0.6 and (not starts or t > starts[-1] + 0.3)]
        o = cand[0] if cand else None
    starts.append(max(0.0, (o if o is not None else ws) - 0.05))
caps = []
for k, c in enumerate(chunks):
    a = starts[k]; nxt = starts[k + 1] if k + 1 < len(chunks) else bmap.END + 0.2
    v = lastvoice(a, nxt - 0.02); b = min(nxt - 0.04, max(a + 0.6, v + 0.35))
    caps.append((round(a, 3), round(b, 3), ' '.join(w[2] for w in c)))
merged = []                                    # never flash a caption for under 0.45 s: join it to the next one
for c in caps:
    if merged and merged[-1][1] - merged[-1][0] < 0.45 and len(merged[-1][2] + c[2]) <= 44: merged[-1] = (merged[-1][0], c[1], merged[-1][2] + ' ' + c[2])
    else: merged.append(c)
caps = merged
json.dump(caps, open(B + 'work/captions.json', 'w'), indent=1, ensure_ascii=False)
f = ImageFont.truetype(B + 'fonts/Montserrat.ttf', SIZE); f.set_variation_by_axes([800])
def rows(text):
    if f.getlength(text) <= MAXW: return [text]
    ws_ = text.split(); best = None
    for k in range(1, len(ws_)):
        a, b = ' '.join(ws_[:k]), ' '.join(ws_[k:]); m = max(f.getlength(a), f.getlength(b))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]
cache = {}
def card(text):
    if text in cache: return cache[text]
    txt = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); y = 20
    rr = rows(text); ff = f
    if max(f.getlength(r_) for r_ in rr) > MAXW + 40:
        ff = ImageFont.truetype(B + 'fonts/Montserrat.ttf', int(SIZE * (MAXW + 40) / max(f.getlength(r_) for r_ in rr))); ff.set_variation_by_axes([800])
    for r_ in rr: d.text(((BW - ff.getlength(r_)) / 2, y), r_, font=ff, fill=(255, 255, 255, 255)); y += SIZE + GAP
    a = txt.getchannel('A')
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); sh.paste((0, 0, 0, 215), mask=a.filter(ImageFilter.MaxFilter(5))); sh = sh.filter(ImageFilter.GaussianBlur(6))
    ol = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ol.paste((0, 0, 0, 150), mask=a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)))
    out = Image.alpha_composite(Image.alpha_composite(sh, ol), txt); cache[text] = out; return out
if '--list' in sys.argv:
    [print('%.2f-%.2f %s' % c) for c in caps]; sys.exit()
blank = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)).tobytes()
p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{BW}x{BH}', '-r', '24', '-i', '-', '-c:v', 'qtrle', B + 'work/caps.mov'], stdin=subprocess.PIPE)
for n in range(drawkit.NF):
    t = n / FPS; cur = [c for c in caps if c[0] <= t < c[1]]
    if not cur: p.stdin.write(blank); continue
    a, b, text = cur[0]; im = card(text); k = min(1.0, (t - a) / 0.08)
    if k < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v, k=k: int(v * k)))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
print('caps', len(caps))
