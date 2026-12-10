"""Burned-in captions for the move-your-body reel: Montserrat ExtraBold 66 px, lowercase (names kept), white, soft dark shadow, max 2 rows.
Chunks from the word timings (mic) mapped to the edit (bmap). Output work/caps.mov 1080x300 RGBA, overlaid at CAPY."""
import json, subprocess, sys, os, imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bmap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FF = imageio_ffmpeg.get_ffmpeg_exe(); B = bmap.B
BW, BH, SIZE, GAP, MAXW = 1080, 300, 66, 18, (700 if '--square' in sys.argv else 820)
FIX = {'banda': 'bandha', 'banda.': 'bandha.', 'banda,': 'bandha,', 'aybkk.': 'AYBKK.', 'shtanga': 'Ashtanga', 'yoga.': 'yoga.'}
KEEP = {'I', "I'm", 'AYBKK.', 'AYBKK', 'HIIT.', 'HIIT', 'Ashtanga'}
W = json.load(open(B + 'work/talk_tr.json')); ws0 = [dict(w) for s in W for w in s['words']]
ws = []
for w in ws0:
    tx = w['w'].strip()
    if ws and tx.startswith('-'): ws[-1]['w'] = ws[-1]['w'].strip() + tx; ws[-1]['e'] = w['e']; continue
    if ws and tx == 'Shtanga' and ws[-1]['w'].strip() == 'a': ws[-1] = dict(w, s=ws[-1]['s']); continue
    ws.append(w)
DROP = (999.0, 999.0)
words = []
for w in ws:
    if DROP[0] < w['s'] < DROP[1]: continue
    t = w['w'].strip(); t = FIX.get(t.lower(), t)
    t = t if t in KEEP else t.lower()
    words.append((w['s'], w['e'], t))
# sentences first (split at . ? ! or a long pause), then balanced pieces of at most ~36 characters, commas preferred
sents, cur = [], []
for i, w in enumerate(words):
    cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None
    if w[2][-1] in '.?!' or nxt is None or (nxt[0] - w[1]) > 0.8: sents.append(cur); cur = []
def L(ws): return len(' '.join(x[2] for x in ws))
def split(ws):
    if L(ws) <= 36 or len(ws) < 3: return [ws]
    best = None
    for k in range(1, len(ws)):
        a, b = ws[:k], ws[k:]
        if L(a) < 9 or L(b) < 9: continue
        cost = max(L(a), L(b)) - (14 if a[-1][2][-1] == ',' else 0)
        if best is None or cost < best[0]: best = (cost, a, b)
    if best is None: return [ws]
    return split(best[1]) + split(best[2])
def phrases(s):
    out, cur = [], []
    for w in s:
        cur.append(w)
        if w[2].rstrip('.,?!') == 'repetition' or w[2][-1] in ',.': out.append(cur); cur = []
    if cur: out.append(cur)
    # glue very short pieces (under 12 characters) to the next one when the result still fits
    res = []
    for ph in out:
        if res and (L(res[-1]) < 12 or L(ph) < 8) and L(res[-1] + ph) <= 36: res[-1] = res[-1] + ph
        else: res.append(ph)
    return res
chunks = [c for s in sents for ph in phrases(s) for c in split(ph)]
# snap each caption to the real speech in the edited audio (voice band energy, 10 ms windows)
import numpy as np
raw = subprocess.run([FF, '-loglevel', 'error', '-i', B + 'work/aroll_audio.wav', '-af', 'highpass=f=120,lowpass=f=3000', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32); hop = 160
db = 20 * np.log10(np.sqrt(np.convolve(x * x, np.ones(hop) / hop, 'same')[::hop]) + 1e-9)
ON, OFFDB = -30.0, -38.0
def onset(t0, t1):
    i0, i1 = int(max(0, t0) * 100), int(min(bmap.END, t1) * 100)
    for i in range(max(i0, 15), max(i0, i1 - 10)):
        if db[i] > ON and db[i:i + 10].mean() > ON - 3 and np.percentile(db[i - 15:i], 75) < OFFDB: return i / 100
    return None
def lastvoice(t0, t1):
    i0, i1 = int(max(0, t0) * 100), int(min(bmap.END, t1) * 100)
    for i in range(i1 - 1, i0, -1):
        if db[i] > OFFDB: return i / 100
    return t0
starts, prev_end = [], 0.0
ONS = []
for i in range(15, len(db) - 10):
    if db[i] > ON and db[i:i + 10].mean() > ON - 3 and np.median(db[i - 15:i]) < OFFDB and (not ONS or i / 100 - ONS[-1] > 0.3): ONS.append(i / 100)
allw = [w for c in chunks for w in c]
def quiet(x, d): return np.percentile(db[max(0, int((x - d) * 100)):int(x * 100)], 75) < OFFDB
starts = []
for k, c in enumerate(chunks):
    ws = bmap.m2n(c[0][0]); j = allw.index(c[0])
    gap = (c[0][0] - allw[j - 1][1]) if j else 9.0; dur = c[0][1] - c[0][0]
    o = None
    i_ws = int(ws * 100); silent_ws = np.max(db[i_ws:i_ws + 12]) < ON - 6     # Whisper put the word start inside a pause
    if gap > 0.3 or dur > 0.6 or silent_ws:
        pe = bmap.m2n(allw[j - 1][1]) + 0.05 if j else bmap.H0
        if silent_ws and gap <= 0.3: pe = max(pe, ws - 0.02)
        lim = ws + (1.8 if dur > 0.6 else 0.8)
        if gap <= 0.3 and not silent_ws: lim = min(lim, bmap.m2n(c[0][1]))   # length-only trigger: never search past the word itself
        cand = [x_ for x_ in ONS if x_ > pe and (not starts or x_ > starts[-1] + 0.3) and x_ <= lim and quiet(x_, 0.22)]   # v3: a new caption needs a real pause before it (a word's last syllable is not an onset)
        o = cand[0] if cand else None
    starts.append(max(0.0, (o if o is not None else ws) - 0.05))
# measured voice onsets (QA v1, in v1 reel seconds -> talk time) where Whisper merged the pause into the first word
import oldmap
PIN = {'is calisthenics.': oldmap.n2m(30.28), 'with flips and jumps,': oldmap.n2m(35.32)}
for k, c in enumerate(chunks):
    tx = ' '.join(x[2] for x in c)
    if tx in PIN: starts[k] = bmap.m2n(PIN[tx]) - 0.04
caps = []
for k, c in enumerate(chunks):
    a = starts[k]; nxt = starts[k + 1] if k + 1 < len(chunks) else bmap.END
    v = lastvoice(a, nxt - 0.02)
    b = min(nxt - 0.04, max(a + 0.6, v + 0.35))
    caps.append((a, b, ' '.join(x[2] for x in c)))
# narrow lines while the square box is on screen
SQ_ON = []
def narrow(a, b): return any(a < y and b > x_ for x_, y in SQ_ON)
# hook: the punchy part of the last line plays first (talk 46.40-50.20); its captions use the hook part of the time map
HK = [w for w in words if 46.40 < w[0] < 50.20]
hph = phrases(HK); hook_caps = []
for k, ph in enumerate(hph):
    a = bmap.m2n(ph[0][0], 'hook')
    if k:                                          # snap to the real voice onset (Whisper starts are early after pauses)
        pe = bmap.m2n(hph[k - 1][-1][1], 'hook') + 0.05
        cand = [x_ for x_ in ONS if pe < x_ <= a + 0.5]
        a = cand[0] if cand else a
    a = max(0.0, a - 0.05)
    b = bmap.H0 - 0.04
    hook_caps.append((round(a, 3), round(b, 3), ' '.join(x[2] for x in ph).rstrip(',') + ('...' if k + 1 == len(hph) else '')))
hook_caps = [(a, (hook_caps[i + 1][0] - 0.04) if i + 1 < len(hook_caps) else b, tx) for i, (a, b, tx) in enumerate(hook_caps)]
caps = hook_caps + [(max(c[0], bmap.H0 + 0.04), c[1], c[2]) for c in caps if c[1] > bmap.H0 + 0.3]
json.dump(caps, open(B + 'work/captions.json', 'w'), indent=1, ensure_ascii=False)
f = ImageFont.truetype(B + 'fonts/Montserrat.ttf', SIZE); f.set_variation_by_axes([800])
def rows(text, maxw=MAXW):
    if f.getlength(text) <= maxw: return [text]
    ws_ = text.split(); best = None
    for k in range(1, len(ws_)):
        a, b = ' '.join(ws_[:k]), ' '.join(ws_[k:]); m = max(f.getlength(a), f.getlength(b))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]
cache = {}
def card(text, maxw=MAXW):
    if (text, maxw) in cache: return cache[(text, maxw)]
    txt = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(txt); y = 20
    rr = rows(text, maxw); ff = f
    if max(f.getlength(r) for r in rr) > maxw + 40:
        ff = ImageFont.truetype(B + 'fonts/Montserrat.ttf', int(SIZE * (maxw + 40) / max(f.getlength(r) for r in rr))); ff.set_variation_by_axes([800])
    for r in rr: d.text(((BW - ff.getlength(r)) / 2, y), r, font=ff, fill=(255, 255, 255, 255)); y += SIZE + GAP
    a = txt.getchannel('A')
    sh = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); sh.paste((0, 0, 0, 215), mask=a.filter(ImageFilter.MaxFilter(5))); sh = sh.filter(ImageFilter.GaussianBlur(6))
    ol = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); ol.paste((0, 0, 0, 150), mask=a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)))
    out = Image.alpha_composite(Image.alpha_composite(sh, ol), txt); cache[(text, maxw)] = out; return out
blank = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)).tobytes()
p = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{BW}x{BH}', '-r', '24', '-i', '-', '-c:v', 'qtrle', B + ('work/caps_sq.mov' if '--square' in sys.argv else 'work/caps.mov')], stdin=subprocess.PIPE)
for n in range(bmap.NF):
    t = n / 24.0; cur = [c for c in caps if c[0] <= t < c[1]]
    if not cur: p.stdin.write(blank); continue
    a, b, text = cur[0]; im = card(text, 560 if narrow(a, b) else MAXW); k = min(1.0, (t - a) / 0.08)
    if k < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v, k=k: int(v * k)))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
print('caps', len(caps)); [print('%.2f-%.2f %s' % c) for c in caps]
