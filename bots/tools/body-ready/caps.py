"""Burned-in captions for the Body Ready reel (approved style: Montserrat ExtraBold 66 px, lowercase except names, white, soft dark
shadow, at most 2 rows, wrap 700 px for the square chest box). Words from Whisper large-v3 on the WAV, with re-heard fixes, mapped to
the reel through work/tl.json; starts snapped to the real voice onset in work/voice_raw.wav. Output work/caps.mov 1080x300 at CAPY.
Usage: caps.py [--json-only]"""
import json, os, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
TL = json.load(open(B + 'work/tl.json')); FPS = TL['fps']; NF = TL['nf']; END = NF / FPS
BW, BH, SIZE, GAP, MAXW = 1080, 500, 66, 18, 700
BOXF = set()
FORCE_UP = ('how students use', 'good range')   # over a cutaway the low spot sits on the student's head
for _b in json.load(open(B + 'work/boxes.json')): BOXF.update(range(_b['f0'], _b['f0'] + _b['n']))
KEEP = {'I', 'AYBKK', 'Ashtanga'}
# words (WAV seconds). Re-heard fixes: 17.0-24.2 with an Ashtanga prompt; 68-77.5 in a focused window.
W = [tuple(w[:3]) for s in json.load(open(B + 'work/asr_talk.json')) for w in s['words']]
LED = [(17.50, 18.08, 'Every'), (18.10, 18.40, 'week,'), (18.40, 18.50, 'led'), (18.50, 18.86, 'primary'), (18.86, 19.16, 'series'),
       (19.16, 19.34, 'and'), (19.34, 19.50, 'led'), (19.50, 19.84, 'intermediate'), (19.84, 20.28, 'series'), (20.28, 20.70, 'test'),
       (20.70, 20.98, 'the'), (20.98, 21.58, 'stamina,'), (21.58, 22.42, 'vinyasa,'), (22.42, 23.64, 'non-stop'), (23.64, 23.98, 'moving.')]
RDY = [(68.58, 69.16, 'When'), (69.16, 69.48, 'students'), (69.48, 69.72, 'get'), (69.72, 69.86, 'the'), (69.86, 70.00, 'new'),
       (70.00, 70.40, 'asana,'), (70.40, 70.50, 'the'), (70.50, 70.80, 'body'), (70.80, 70.86, 'is'), (70.86, 71.10, 'ready.')]
TAKE3 = [(54.30, 54.40, 'I'), (54.40, 54.58, "don't"), (54.58, 54.78, 'worry'), (54.78, 55.10, 'whether'), (55.10, 55.24, 'a'), (55.24, 55.56, 'student'),
         (55.56, 55.78, 'can'), (55.78, 56.14, 'or'), (56.14, 56.56, "can't"), (56.56, 56.78, 'do'), (56.78, 57.02, 'the'), (57.02, 57.40, 'asana.')]   # last take (re-heard alone)
W = [w for w in W if not (17.4 <= w[0] < 23.97 or 68.4 <= w[0] < 71.1 or 50.4 <= w[0] < 57.7)] + LED + RDY + TAKE3
W.sort()
FIX = {'achitanga': 'Ashtanga', 'control': 'controls'}
def norm(t):
    t = t.strip(); core = t.rstrip('.,?!'); tail = t[len(core):]
    core = FIX.get(core.lower(), core)
    return (core if core in KEEP else core.lower()) + tail
def segmap(w, e=None):
    # Whisper starts a word early after a pause: a word belongs to the segment it ENDS in; its start is clamped to the cut
    e = w + 0.2 if e is None else e
    for s in TL['segs']:
        if e > s['wa'] + 0.05 and w < s['wb'] - 0.05: return s['f0'] / FPS + (max(w, s['wa']) - s['wa'])
    return None
words = []
hv = TL['hook']['voice']; hat = TL['hook']['voice_at']
words += [(hat + 0.05, hat + 0.17, 'I', 'body'), (hat + 0.17, hat + (hv['wb'] - hv['wa']), "don't", 'body')]   # J-cut: one caption runs across the cut
for a, e, t in W:
    if a < hv['wb'] - 0.15: continue
    m = segmap(a, e)
    if m is not None: words.append((m, m + (e - max(a, m)) if False else m + max(0.1, e - a), norm(t), 'body'))
C = TL['come']
cw = [w for s in json.load(open(B + 'work/asr_come.json')) for w in s['words'] if w[1] > C['wa'] + 0.1 and w[0] < C['wb']]
if cw and cw[0][2].strip().lower() != 'come': cw.insert(0, [C['wa'], C['wa'] + 0.3, 'Come', 1.0])   # Whisper stretched the 2nd 'Come' over the pause
for a, e, t, _ in cw:
    a = max(a, C['wa']); m = C['f0'] / FPS + (a - C['wa']); words.append((m, m + (e - a), norm(t), 'come'))
words.sort()
# hook: "I don't..." alone; then sentences split into pieces of at most ~34 characters, commas preferred
def L(ws): return len(' '.join(x[2] for x in ws))
def split(ws):
    if L(ws) <= 34 or len(ws) < 3: return [ws]
    best = None
    for k in range(1, len(ws)):
        a, b = ws[:k], ws[k:]
        if L(a) < 8 or L(b) < 8: continue
        cost = max(L(a), L(b)) - (14 if a[-1][2][-1] == ',' else 0)
        if best is None or cost < best[0]: best = (cost, a, b)
    return [ws] if best is None else split(best[1]) + split(best[2])
chunks, cur = [], []
for i, w in enumerate(words):
    cur.append(w); nx = words[i + 1] if i + 1 < len(words) else None
    if nx is None or w[3] != nx[3] or w[2][-1] in '.?!' or (nx[0] - w[1]) > 0.7: chunks += split(cur); cur = []
REGROUP = ['for me, the Ashtanga method|is a tool that improves|how students use their body.',
           'led primary series|and led intermediate series|test the stamina,',
           'where the head goes|in every Ashtanga movement.',
           'we develop the joint or muscle|that controls that movement.',
           'over time they can do|many similar asanas|without starting over.']
flat = [w for c in chunks for w in c]; txt = [w[2] for w in flat]; cuts, n = set(), 0
for c in chunks: cuts.add(n); n += len(c)
for g in REGROUP:
    parts = [q.split() for q in g.split('|')]; allw = sum(parts, [])
    for i in range(len(txt) - len(allw) + 1):
        if txt[i:i + len(allw)] == allw:
            cuts -= set(range(i + 1, i + len(allw))); k = i
            for q in parts: cuts.add(k); k += len(q)
            cuts.add(k); break
    else: print('REGROUP not found:', g)
chunks, cur = [], []
for i, w in enumerate(flat):
    if i in cuts and cur: chunks.append(cur); cur = []
    cur.append(w)
chunks.append(cur)
# voice energy for onsets
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', B + 'work/voice_raw.wav', '-af', 'highpass=f=120,lowpass=f=3000', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32); hop = 160
db = 20 * np.log10(np.sqrt(np.convolve(x * x, np.ones(hop) / hop, 'same')[::hop]) + 1e-9)
ON = np.percentile(db[db > -80], 60) - 4; OFF = ON - 9
def onset(t0, t1):
    for i in range(max(int(t0 * 100), 15), int(t1 * 100)):
        if i + 10 < len(db) and db[i] > ON and db[i:i + 10].mean() > ON - 3 and np.percentile(db[i - 15:i], 75) < OFF: return i / 100
    return None
def lastvoice(t0, t1):
    for i in range(min(int(t1 * 100), len(db) - 1), int(t0 * 100), -1):
        if db[i] > OFF: return i / 100
    return t0
starts = []
for k, c in enumerate(chunks):
    ws = c[0][0]; pe = (chunks[k - 1][-1][1] + 0.05) if k else 0.0
    o = onset(max(pe, ws - 0.6), ws + 0.7) if (k == 0 or ws - chunks[k - 1][-1][1] > 0.25) else None
    starts.append(max(0.0, (o if o is not None else ws) - 0.05))
caps = []
for k, c in enumerate(chunks):
    a = starts[k]; nxt = starts[k + 1] if k + 1 < len(chunks) else END
    v = lastvoice(a, nxt - 0.02); b = min(nxt - 0.04, max(a + 0.7, v + 0.35), END)
    tx = ' '.join(w[2] for w in c)
    if c[0][3] == 'hook': tx = tx.rstrip('.,') + '...'; b = min(nxt - 0.04, TL['hook']['n'] / FPS - 0.02)   # hold 'I don't...' through his pause
    caps.append((round(a, 3), round(b, 3), tx, c[0][3]))
json.dump(caps, open(B + 'work/captions.json', 'w'), indent=1, ensure_ascii=False)
open(B + 'work/captions.txt', 'w').write('\n'.join('%6.2f-%6.2f  %s' % c[:3] for c in caps) + '\n')
print('\n'.join('%6.2f-%6.2f  %s' % c[:3] for c in caps))
if '--json-only' in sys.argv: sys.exit()
f = ImageFont.truetype(B + 'fonts/Montserrat.ttf', SIZE); f.set_variation_by_axes([800])
def rows(text):
    if f.getlength(text) <= MAXW: return [text]
    ws_ = text.split(); best = None
    for k in range(1, len(ws_)):
        a, b = ' '.join(ws_[:k]), ' '.join(ws_[k:]); m = max(f.getlength(a), f.getlength(b))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]
cache = {}
def card(text, up=False):
    if (text, up) in cache: return cache[(text, up)]
    txt = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); y = 20 if up else 300
    rr = rows(text); ff = f
    if max(f.getlength(r) for r in rr) > MAXW + 40:
        ff = ImageFont.truetype(B + 'fonts/Montserrat.ttf', int(SIZE * (MAXW + 40) / max(f.getlength(r) for r in rr))); ff.set_variation_by_axes([800])
    for r in rr: d.text(((BW - ff.getlength(r)) / 2, y), r, font=ff, fill=(255, 255, 255, 255)); y += SIZE + GAP
    a = txt.getchannel('A')
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); sh.paste((0, 0, 0, 215), mask=a.filter(ImageFilter.MaxFilter(5))); sh = sh.filter(ImageFilter.GaussianBlur(6))
    ol = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ol.paste((0, 0, 0, 150), mask=a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)))
    out = Image.alpha_composite(Image.alpha_composite(sh, ol), txt); cache[(text, up)] = out; return out
blank = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)).tobytes()
p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{BW}x{BH}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', B + 'work/caps.mov'], stdin=subprocess.PIPE)
for n in range(NF):
    t = n / FPS; cur = [c for c in caps if c[0] <= t < c[1]]
    if cur:
        c = cur[0]; up = c[3] != 'come' and (any(int(c[0] * FPS) <= f < int(c[1] * FPS) for f in BOXF) or ' '.join(c[2].split()).lower().startswith(FORCE_UP))
        p.stdin.write(card(c[2], up).tobytes())
    else: p.stdin.write(blank)
p.stdin.close(); p.wait(); print('caps frames', NF)
