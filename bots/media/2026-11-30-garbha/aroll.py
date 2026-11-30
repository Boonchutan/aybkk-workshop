"""Garbha talking track: cut segments, played SPEED x faster (pitch kept), tm_talk.txt tone map, alternating 1.0/1.06
punch-in anchored at the hair line, DJI mic audio to -14 LUFS. Writes work/aroll_video.mp4 + work/aroll_audio.wav."""
import json, subprocess, os, numpy as np, imageio_ffmpeg
from concurrent.futures import ThreadPoolExecutor
FF = imageio_ffmpeg.get_ffmpeg_exe()
G = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/garbha/'
C = json.load(open(G + 'work/cut.json')); OFF = C['off']; keep = C['keep_mic']; SP = C.get('speed', 1.0); fr = C.get('frames_new', C['frames']); TR = C.get('trim_head', [0.0] * len(keep))
keep = [[a + t, b] for (a, b), t in zip(keep, TR)]
TM = open(G + 'work/tm_talk.txt').read().strip()
os.makedirs(G + 'work/seg', exist_ok=True)
ZOOM = [1.0, 1.06]; AX, AY = 510, 360; FPS = 24000 / 1001
def seg(i):
    a, b = keep[i]; n = fr[i]; z = ZOOM[i % 2]; W, H = 1080, 1920
    sw, sh = int(round(W * z / 2) * 2), int(round(H * z / 2) * 2)
    cx, cy = int(round(AX * (z - 1))), int(round(AY * (z - 1)))
    out = G + f'work/seg/s{i:02d}.mp4'
    vf = f'setpts=(PTS-STARTPTS)/{SP:.6f},{TM},fps=24000/1001,scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:{cx}:{cy},format=yuv420p'
    subprocess.run([FF, '-loglevel', 'error', '-y', '-ss', f'{a + OFF:.4f}', '-i', G + 'src/talk.mov', '-frames:v', str(n), '-an',
                    '-vf', vf, '-r', '24000/1001', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-color_primaries', 'bt709',
                    '-color_trc', 'bt709', '-colorspace', 'bt709', out], check=True)
    return out
with ThreadPoolExecutor(4) as ex: outs = list(ex.map(seg, range(len(keep))))
open(G + 'work/seg/list.txt', 'w').write('\n'.join(f"file '{o}'" for o in outs))
subprocess.run([FF, '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', G + 'work/seg/list.txt', '-c', 'copy', G + 'work/aroll_video.mp4'], check=True)
raw = subprocess.run([FF, '-loglevel', 'error', '-i', G + 'src/mic.wav', '-f', 'f32le', '-ac', '1', '-ar', '48000', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.float32); sr = 48000; parts = []; fl = int(0.006 * sr)
for (a, b), n in zip(keep, fr):
    L = int(round(n / FPS * SP * sr)); s0 = int(round(a * sr)); sg = x[s0:s0 + L].copy()
    if len(sg) < L: sg = np.pad(sg, (0, L - len(sg)))
    ramp = np.linspace(0, 1, fl, dtype=np.float32); sg[:fl] *= ramp; sg[-fl:] *= ramp[::-1]; parts.append(sg)
y = np.concatenate(parts); y.astype(np.float32).tofile(G + 'work/aroll_mic.f32')
CH = f'atempo={SP:.6f},highpass=f=70,afftdn=nf=-28,acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=3,alimiter=limit=0.9:level=disabled'
m = subprocess.run([FF, '-hide_banner', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', G + 'work/aroll_mic.f32', '-af',
                    CH + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rfind('{'):m.rfind('}') + 1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
NS = int(round(sum(fr) / FPS * sr))
subprocess.run([FF, '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', G + 'work/aroll_mic.f32', '-af',
                CH + ',' + ln + f',aresample=48000,apad,atrim=end_sample={NS}', '-ac', '2', '-c:a', 'pcm_s16le', G + 'work/aroll_audio.wav'], check=True)
print('speed %.4f frames %d video s %.3f audio in %.3f' % (SP, sum(fr), sum(fr) / FPS, len(y) / sr / SP))
