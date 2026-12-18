"""4 layers talk track. cut.json segments at 1.0x (alternate 1.00/1.03 punch-in per segment to hide jump cuts, anchored on his face),
gentle highlight roll-off (the window sky is clipped in the source), joined, sped by SP (setpts + atempo, pitch kept), then the slow
zoom rhythm on the whole track (Boonchu 18 Dec: in to 105% over 2 s, hold 3 s, out over 2.2 s, repeat; bots/tools/zoom/zoompush.py),
anchored on his face. Mic audio cleaned to -14 LUFS. Writes work/aroll_video.mp4, work/aroll_audio.wav, work/map.json."""
import json, subprocess, os, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/home/user/bots-mem/bots/tools/zoom'); import zoompush as Z
B = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/layers/'
C = json.load(open(B + 'work/cut.json')); keep = C['keep']; fr = C['frames']; FPS = 24.0
SP = 1.04
TM = "format=gbrp,curves=all='0/0 0.25/0.25 0.5/0.5 0.75/0.72 1/0.9'"
ZOOM = [1.0, 1.03]; AX, AY = 508, 787          # his face centre in the 1080x1920 frame
os.makedirs(B + 'work/seg', exist_ok=True)
def seg(i):
    a, b = keep[i]; n = fr[i]; z = ZOOM[i % 2]; W, H = 1080, 1920
    sw, sh = int(round(W * z / 2) * 2), int(round(H * z / 2) * 2); cx, cy = int(round(AX * (z - 1))), int(round(AY * (z - 1)))
    out = B + f'work/seg/s{i:03d}.mp4'
    if os.path.exists(out) and '--force' not in sys.argv: return out
    vf = f'scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:{cx}:{cy},{TM},format=yuv420p'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{a:.4f}', '-i', B + 'raw/talk.MP4', '-frames:v', str(n), '-an',
                    '-vf', vf, '-r', '24', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-color_primaries', 'bt709',
                    '-color_trc', 'bt709', '-colorspace', 'bt709', out], check=True)
    return out
with ThreadPoolExecutor(4) as ex: outs = list(ex.map(seg, range(len(keep))))
open(B + 'work/seg/list.txt', 'w').write('\n'.join(f"file '{o}'" for o in outs))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + 'work/seg/list.txt', '-c', 'copy', B + 'work/aroll_1x.mp4'], check=True)
NF = round(sum(fr) / SP)
zf, used = Z.build_filter([(0, NF)], FPS, 1.05, 2.0, 3.0, 2.2, 0.0, AX / 1080, AY / 1920)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', B + 'work/aroll_1x.mp4', '-vf', f'setpts=(PTS-STARTPTS)/{SP:.6f},fps=24,{zf},format=yuv420p', '-frames:v', str(NF),
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-r', '24', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                B + 'work/aroll_video.mp4'], check=True)
x = np.fromfile(B + 'work/talk48.f32', np.float32); sr = 48000; parts = []; fl = int(0.006 * sr)
for (a, b), n in zip(keep, fr):
    L = int(round(n / FPS * sr)); s0 = int(round(a * sr)); sg = x[s0:s0 + L].copy()
    if len(sg) < L: sg = np.pad(sg, (0, L - len(sg)))
    ramp = np.linspace(0, 1, fl, dtype=np.float32); sg[:fl] *= ramp; sg[-fl:] *= ramp[::-1]; parts.append(sg)
np.concatenate(parts).astype(np.float32).tofile(B + 'work/aroll_mic.f32')
CH = f'atempo={SP:.6f},highpass=f=70,afftdn=nf=-30,acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=3,alimiter=limit=0.9:level=disabled'
m = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', B + 'work/aroll_mic.f32', '-af',
                    CH + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rfind('{'):m.rfind('}') + 1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
NS = int(round(NF / FPS * sr))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', B + 'work/aroll_mic.f32', '-af',
                CH + ',' + ln + f',aresample=48000,apad,atrim=end_sample={NS}', '-ac', '2', '-c:a', 'pcm_s16le', B + 'work/aroll_audio.wav'], check=True)
st, acc = [], 0
for (a, b), n in zip(keep, fr): st.append([a, b, acc / FPS / SP]); acc += n
json.dump({'sp': SP, 'nf': NF, 'segs': st}, open(B + 'work/map.json', 'w'), indent=1)
print('SP', SP, 'NF', NF, 'dur %.3f' % (NF / FPS))
