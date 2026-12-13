"""Body Ready reel builder. work/plan.json (normalised edit plan, WAV time) -> work/tl.json (timeline), work/base.mp4 (face + full
cutaways, 1080x1920 24 fps), work/box_*.mp4 (600x600 chest box pieces), work/voice.wav (+ hook room sound), then compose.py adds
title, stick figures and captions.
plan.json: {hook:{clip,a,b,crop{x,y,w,h},voice{wa,wb},voice_at}, segs:[{wa,wb}], come:{wa,wb},
            broll:[{clip,src_a,at,until,kind:'full'|'box',crop}], figs:[...], title}
Usage: build.py [--force]"""
import json, os, sys, subprocess, numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
FPS = 24; LIP = 0.06; SYNC_TALK = 1.9125 + LIP; SYNC_COME = 1.3345 + LIP   # LIP: picture 60 ms later so lips meet the voice (checker 13 Dec)
HLG = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:t=linear:npl=100,format=gbrpf32le,exposure=exposure=-0.8,zscale=p=bt709,"
       "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,curves=master='0/0 0.06/0.05 0.5/0.52 0.85/0.86 1/0.93'")
SRC = {'talk': 'talk.mp4', 'come': 'come.mp4', 'uk.mov': 'uk.mov', 'tictoc.mov': 'tictoc.mov', 'dwipada.mp4': 'dwipada.mp4',
       'epb.mp4': 'epb.mp4', 'karanda.mp4': 'karanda.mp4'}
P = json.load(open(B + 'work/plan.json'))
force = '--force' in sys.argv
fr = lambda t: int(round(t * FPS))

# ---------- timeline ----------
hook = P['hook']; nh = fr(hook['b'] - hook['a'])
segs = []; f0 = nh
for s in P['segs']:
    n = fr(s['wb'] - s['wa']); segs.append(dict(wa=s['wa'], wb=s['wa'] + n / FPS, f0=f0, n=n)); f0 += n
come = P['come']; nc = fr(come['wb'] - come['wa']); come_f0 = f0; NF = f0 + nc
def w2f(w):
    """WAV (talk) time -> output frame (body only)."""
    for s in segs:
        if w < s['wa']: return s['f0']
        if w <= s['wb']: return s['f0'] + int(round((w - s['wa']) * FPS))
    return come_f0
TL = dict(fps=FPS, nf=NF, hook=dict(n=nh, **hook), segs=segs, come=dict(f0=come_f0, n=nc, **come))
json.dump(TL, open(B + 'work/tl.json', 'w'), indent=1)
print('hook %.2f s, body %d segs, total %.2f s' % (nh / FPS, len(segs), NF / FPS))

# ---------- base pieces ----------
def shape_ok(b, W, H):
    c = b['crop']
    if abs(c['w'] / c['h'] - W / H) > 0.01: raise SystemExit(f"crop {c['w']}x{c['h']} does not fit a {W}x{H} box (would squash it): {b}")
def vf_for(clip, crop, W, H):
    c = crop; v = f"setpts=PTS-STARTPTS,crop={int(c['w'])}:{int(c['h'])}:{int(c['x'])}:{int(c['y'])},scale={W}:{H}:flags=lanczos"
    if clip in ('uk.mov', 'tictoc.mov'): v += ',' + HLG
    return v + f',fps={FPS},format=yuv420p'
def enc(args, out, n):
    if os.path.exists(out) and os.path.exists(out + '.key') and open(out + '.key').read() == json.dumps(args) and not force: return out
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args + ['-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15',
                    '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], check=True)
    got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets',
                              '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip() or 0)
    if got != n: raise SystemExit(f'{out}: {got} frames, wanted {n}')
    open(out + '.key', 'w').write(json.dumps(args)); return out
FACE = "setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=%d,format=yuv420p" % FPS
SUN = ",curves=all='0/0 0.55/0.53 0.8/0.72 1/0.9'"      # sunlit face stretches: pull the highlights down (balanced exposure)
ZF = 1.2                          # punch-in on stressed words, anchored at his hair top so the face grows down (chin stays above the box)
FACES = json.load(open(B + 'work/faces.json')); FACES_C = json.load(open(B + 'work/faces_come.json'))
def zoomvf(faces, t0, t1):
    rows = [r for r in faces if t0 - 0.3 <= r[0] <= t1 + 0.3] or faces
    cx = float(np.median([(r[1] + r[3] / 2) * 2 for r in rows])); hair = float(np.median([(r[2] - 0.35 * r[4]) * 2 for r in rows]))
    w, h = round(2160 / ZF / 2) * 2, round(3840 / ZF / 2) * 2
    x = min(max(cx * (2 - w / 1080), 0), 2160 - w); y = min(max(hair * (2 - h / 1920), 0), 3840 - h)
    return f"setpts=PTS-STARTPTS,crop={w}:{h}:{int(x)}:{int(y)},scale=1080:1920:flags=lanczos,fps={FPS},format=yuv420p"
ZOOMS = P.get('zooms', [])
fulls = sorted([b for b in P['broll'] if b['kind'] == 'full'], key=lambda b: b['at'])
pieces = [dict(kind='hook', f0=0, n=nh, args=['-ss', '%.3f' % hook['a'], '-i', B + 'raw/' + SRC[hook['clip']], '-vf', vf_for(hook['clip'], hook['crop'], 1080, 1920)])]
for s in segs:
    cuts = []
    for b in fulls:
        a, e = max(w2f(b['at']), s['f0']), min(w2f(b['until']), s['f0'] + s['n'])
        if e - a >= 1: cuts.append((a, e, b))
    cur = s['f0']
    def face(a, e):
        if e - a <= 0: return
        zs = sorted([(max(w2f(z0), a), min(w2f(z1), e), z0, z1) for z0, z1 in ZOOMS if w2f(z1) > a and w2f(z0) < e])
        cur_ = a
        for za, ze, z0, z1 in zs + [(e, e, None, None)]:
            for (pa, pe, zoom) in ((cur_, za, False), (za, ze, True)):
                if pe - pa <= 0: continue
                vt = s['wa'] + (pa - s['f0']) / FPS - SYNC_TALK
                vf = zoomvf(FACES, z0 - SYNC_TALK, z1 - SYNC_TALK) if zoom else FACE
                if any(abs(s['wa'] - x) < 0.01 for x in P.get('sun_segs', [])): vf = vf.replace(',fps=', SUN + ',fps=', 1)
                pieces.append(dict(kind='face:zoom' if zoom else 'face', f0=pa, n=pe - pa, args=['-ss', '%.4f' % vt, '-i', B + 'raw/talk.mp4', '-vf', vf]))
            cur_ = max(cur_, ze)
    for a, e, b in cuts:
        face(cur, a)
        shape_ok(b, 1080, 1920); st = b['src_a'] + (a - w2f(b['at'])) / FPS
        pieces.append(dict(kind='full:' + b['clip'], f0=a, n=e - a, args=['-ss', '%.4f' % st, '-i', B + 'raw/' + SRC[b['clip']], '-vf', vf_for(b['clip'], b['crop'], 1080, 1920)]))
        cur = e
    face(cur, s['f0'] + s['n'])
cz = P.get('come_zoom')
cza = come_f0 + (fr(cz[0] - come['wa']) if cz else nc); cza = min(max(cza, come_f0), come_f0 + nc)
pieces.append(dict(kind='come', f0=come_f0, n=cza - come_f0, args=['-ss', '%.4f' % (come['wa'] - SYNC_COME), '-i', B + 'raw/come.mp4', '-vf', FACE]))
if cz and come_f0 + nc > cza:
    pieces.append(dict(kind='come:zoom', f0=cza, n=come_f0 + nc - cza, args=['-ss', '%.4f' % (cz[0] - SYNC_COME), '-i', B + 'raw/come.mp4',
                       '-vf', zoomvf(FACES_C, cz[0] - SYNC_COME, cz[1] - SYNC_COME)]))
pieces = [p for p in pieces if p['n'] > 0]
os.makedirs(B + 'work/pc', exist_ok=True)
short = [(p['kind'], p['f0'], p['n']) for p in pieces if p['n'] < 9]
if short: print('WARNING short pieces (<9 frames):', short)
from concurrent.futures import ThreadPoolExecutor
def job(ip):
    i, p = ip; return enc(p['args'], B + f'work/pc/{i:03d}.mp4', p['n'])
with ThreadPoolExecutor(3) as ex: paths = list(ex.map(job, enumerate(pieces)))
open(B + 'work/pc/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in paths))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + 'work/pc/list.txt', '-c', 'copy', B + 'work/base.mp4'], check=True)
json.dump([dict(kind=p['kind'], f0=p['f0'], n=p['n']) for p in pieces], open(B + 'work/pieces.json', 'w'), indent=1)

# ---------- box pieces ----------
BOXK = {'box': (600, 600, 240), 'wide': (1040, 584, 20)}      # w, h, x inside the 1080x620 track at y 1300
boxes = []
for i, b in enumerate(sorted([b for b in P['broll'] if b['kind'] in BOXK], key=lambda b: b['at'])):
    a, e = w2f(b['at']), w2f(b['until']); W, H, X = BOXK[b['kind']]; shape_ok(b, W, H)
    if e - a < 9: print('WARNING short box', b); continue
    out = enc(['-ss', '%.4f' % b['src_a'], '-i', B + 'raw/' + SRC[b['clip']], '-vf', vf_for(b['clip'], b['crop'], W, H)], B + f'work/pc/box{i:02d}.mp4', e - a)
    boxes.append(dict(path=out, f0=a, n=e - a, clip=b['clip'], w=W, h=H, x=X))
cb = P.get('come_box')
if cb:
    shape_ok(cb, 600, 600)
    out = enc(['-ss', '%.4f' % cb['src_a'], '-i', B + 'raw/' + SRC[cb['clip']], '-vf', vf_for(cb['clip'], cb['crop'], 600, 600)], B + 'work/pc/boxcome.mp4', nc)
    boxes.append(dict(path=out, f0=come_f0, n=nc, clip=cb['clip'], w=600, h=600, x=240))
json.dump(boxes, open(B + 'work/boxes.json', 'w'), indent=1)

# ---------- audio ----------
SR = 48000
def rd(path):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
talk = rd(B + 'raw/talk.wav'); cw = rd(B + 'raw/come.wav')
voice = np.zeros(int(NF / FPS * SR) + SR, np.float32)
def put(src, wa, wb, t0, fade=0.008):
    x = src[int(wa * SR): int(wb * SR)].copy(); k = int(fade * SR)
    if len(x) > 2 * k: x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    i = int(t0 * SR); voice[i:i + len(x)] += x[:len(voice) - i]
hv = hook['voice']; put(talk, hv['wa'], hv['wb'], hook['voice_at'], 0.012)
for s in segs: put(talk, s['wa'], s['wb'], s['f0'] / FPS)
put(cw, come['wa'], come['wb'], come_f0 / FPS)
import wave
def wr(path, x):
    y = np.clip(x, -1, 1); w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()
wr(B + 'work/voice_raw.wav', voice[:int(NF / FPS * SR)])
# hook room sound from the clip itself, faded out just after the cut to his face
room = rd_clip = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.3f' % hook['a'], '-t', '%.3f' % (nh / FPS + 0.4), '-i', B + 'raw/' + SRC[hook['clip']],
                                               '-map', '0:a:0', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
fo = int(0.35 * SR); e = int(nh / FPS * SR); room = room[:e + fo]
if len(room) > e: room[e:] *= np.linspace(1, 0, len(room) - e)
bed = np.zeros_like(voice[:int(NF / FPS * SR)]); bed[:len(room)] = room[:len(bed)]
wr(B + 'work/room_raw.wav', bed)
print('base, %d boxes, audio done' % len(boxes))
