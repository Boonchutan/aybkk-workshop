"""Garbha talking track: cut segments (D1 tone map, alternating 1.0/1.06 punch-in anchored at the hair line), DJI mic audio."""
import json, subprocess, os, numpy as np, imageio_ffmpeg
from concurrent.futures import ThreadPoolExecutor
FF = imageio_ffmpeg.get_ffmpeg_exe()
G = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/garbha/'
C = json.load(open(G + 'work/cut.json')); OFF = C['off']; keep = C['keep_mic']; fr = C['frames']
D1 = open(G + 'work/tm_talk.txt').read().strip()
os.makedirs(G + 'work/seg', exist_ok=True)
ZOOM = [1.0, 1.06]; AX, AY = 510, 360
def seg(i):
    a, b = keep[i]; n = fr[i]; z = ZOOM[i % 2]; W, H = 1080, 1920
    sw, sh = int(round(W * z / 2) * 2), int(round(H * z / 2) * 2)
    cx, cy = int(round(AX * (z - 1))), int(round(AY * (z - 1)))
    out = G + f'work/seg/s{i:02d}.mp4'
    vf = f'{D1},fps=24000/1001,scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:{cx}:{cy},format=yuv420p'
    subprocess.run([FF, '-loglevel', 'error', '-y', '-ss', f'{a + OFF:.4f}', '-i', G + 'src/talk.mov', '-frames:v', str(n), '-an',
                    '-vf', vf, '-r', '24000/1001', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-color_primaries', 'bt709',
                    '-color_trc', 'bt709', '-colorspace', 'bt709', out], check=True)
    return out
with ThreadPoolExecutor(4) as ex: outs = list(ex.map(seg, range(len(keep))))
open(G + 'work/seg/list.txt', 'w').write('\n'.join(f"file '{o}'" for o in outs))
subprocess.run([FF, '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', G + 'work/seg/list.txt', '-c', 'copy', G + 'work/aroll_video.mp4'], check=True)
raw = subprocess.run([FF, '-loglevel', 'error', '-i', G + 'src/mic.wav', '-f', 'f32le', '-ac', '1', '-ar', '48000', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32); sr = 48000; parts = []; fl = int(0.006 * sr)
FPS = 24000 / 1001
for (a, b), n in zip(keep, fr):
    L = int(round(n / FPS * sr)); s0 = int(round(a * sr)); seg_ = x[s0:s0 + L].copy()
    if len(seg_) < L: seg_ = np.pad(seg_, (0, L - len(seg_)))
    ramp = np.linspace(0, 1, fl, dtype=np.float32); seg_[:fl] *= ramp; seg_[-fl:] *= ramp[::-1]; parts.append(seg_)
y = np.concatenate(parts); y.astype(np.float32).tofile(G + 'work/aroll_mic.f32')
CH = 'highpass=f=70,afftdn=nf=-28,acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=3,alimiter=limit=0.9:level=disabled'
m = subprocess.run([FF, '-hide_banner', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', G + 'work/aroll_mic.f32', '-af',
                    CH + ',loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rfind('{'):m.rfind('}') + 1])
ln = (f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run([FF, '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', G + 'work/aroll_mic.f32', '-af',
                CH + ',' + ln + ',aresample=48000', '-ac', '2', '-c:a', 'pcm_s16le', G + 'work/aroll_audio.wav'], check=True)
print('frames', sum(fr), 'video s %.3f' % (sum(fr) / FPS), 'audio s %.3f' % (len(y) / sr), 'loudnorm', j['input_i'], '->', -15)
