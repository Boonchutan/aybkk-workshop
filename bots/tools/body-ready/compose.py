"""Compose the Body Ready reel: base.mp4 (face + full cutaways) + rounded 600x600 chest box pieces + stick figures (canvas at y CANVY)
+ captions (y CAPY) + one-line title + voice (loudnorm -14) with the hook's room sound.
Usage: compose.py out.mp4 [--clean]   (--clean: no captions, no title, for Meta Edits)"""
import json, os, sys, subprocess, re
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
TL = json.load(open(B + 'work/tl.json')); FPS = TL['fps']; NF = TL['nf']
BX, BY, BS, R = 240, 1300, 600, 26; CANVY, CAPY = 110, 1100
out = sys.argv[1]; clean = '--clean' in sys.argv; ZH = '--zh' in sys.argv; SFX = '_zh' if ZH else ''
P = json.load(open(B + 'work/plan.json'))
# title
W, H, TOP = 1080, 1920, 34
L = [json.load(open(B + 'work/zh.json'))['title'] if ZH else P.get('title', "I don't teach asana.")]
fp = B + 'fonts/noto-sans-sc-800.ttf' if ZH else '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; f = ImageFont.truetype(fp, 54 if ZH else 50)
while max(f.getlength(l) for l in L) > 1000: f = ImageFont.truetype(fp, f.size - 1)
ink = lambda l: f.getbbox(l)[2] if ZH else f.getlength(l)   # full-width ？ carries blank space on its right
lh = int(f.size * 1.18); tw = max(ink(l) for l in L); padx, pady = 30, 12
bw, bh = int(tw + 2 * padx), lh * len(L) + 2 * pady - int(f.size * 0.18); x0 = (W - bw) // 2
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((x0, TOP, x0 + bw, TOP + bh), radius=14, fill=(255, 255, 255, 128))
for i, l in enumerate(L):
    bb = f.getbbox(l); d.text((W / 2 - ink(l) / 2, TOP + pady + i * lh - bb[1] + 2), l, font=f, fill=(0, 0, 0, 255))
im.save(B + f'work/title{SFX}.png')
TW, TH = 1080, 620                     # box track canvas at (0, BY): square boxes at x 240, wide boxes at x 20
# audio: voice to -14 LUFS, room bed under the hook only
COMP = 'highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=2'
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', B + 'work/voice_raw.wav', '-af', COMP + ',ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', r)[-1]); g = -13.0 - I
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + 'work/voice_raw.wav', '-af', COMP + f',volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled',
                '-ar', '48000', B + 'work/voice_ln.wav'], check=True)
print('voice measured %.1f LUFS, gain %+.1f dB' % (I, g))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + 'work/room_raw.wav', '-af', 'highpass=f=100,volume=1.0,loudnorm=I=-24:TP=-6:LRA=7', '-ar', '48000', B + 'work/room_ln.wav'], check=True)
boxes = json.load(open(B + 'work/boxes.json'))
# one 1080x620 RGBA box track for the whole reel, written frame by frame (exact frame count, rounded masks baked in)
import numpy as np
def rmask(w, h):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), R, fill=255); return np.array(m)
bp = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{TW}x{TH}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', B + 'work/boxtrack.mov'], stdin=subprocess.PIPE)
empty = np.zeros((TH, TW, 4), np.uint8).tobytes(); cur_f = 0
for b in sorted(boxes, key=lambda b: b['f0']):
    w, h, x0 = b.get('w', BS), b.get('h', BS), b.get('x', BX); mask = rmask(w, h)
    for _ in range(b['f0'] - cur_f): bp.stdin.write(empty)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', b['path'], '-frames:v', str(b['n']), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr_ = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    if len(fr_) != b['n']: raise SystemExit(f"box {b['path']}: {len(fr_)} frames, wanted {b['n']}")
    canvas = np.zeros((TH, TW, 4), np.uint8)
    for x in fr_:
        canvas[:h, x0:x0 + w, :3] = x; canvas[:h, x0:x0 + w, 3] = mask; bp.stdin.write(canvas.tobytes())
    cur_f = b['f0'] + b['n']
for _ in range(NF - cur_f): bp.stdin.write(empty)
bp.stdin.close(); bp.wait()
args = ['ffmpeg', '-v', 'error', '-y', '-i', B + 'work/base.mp4', '-i', B + f'work/figs{SFX}.mov', '-i', B + f'work/caps{SFX}.mov', '-loop', '1', '-i', B + f'work/title{SFX}.png',
        '-i', B + 'work/boxtrack.mov', '-i', B + 'work/voice_ln.wav', '-i', B + 'work/room_ln.wav']
fc = [f'[0:v][4:v]overlay=0:{BY}:eof_action=pass[vb]']
cur = '[vb]'
fc.append(f'{cur}[1:v]overlay=0:{CANVY}:eof_action=pass[vf]')
if clean: fc.append('[vf]format=yuv420p[vout]')
else: fc += [f'[vf][2:v]overlay=0:{CAPY}:eof_action=pass[vc]', '[vc][3:v]overlay=0:0,format=yuv420p[vout]']
fc.append('[5:a][6:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.86:level=disabled[aout]')
args += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]', '-frames:v', str(NF), '-r', str(FPS), '-c:v', 'libx264', '-preset', 'slow',
         '-crf', '17', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
         '-movflags', '+faststart', out]
subprocess.run(args, check=True); print('done', out, '%.2f s' % (NF / FPS))
