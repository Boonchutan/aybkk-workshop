"""pieces.py edl.json: renders every EDL piece to work/pc/NNN.mp4 (1080x1920, 30 fps, SDR, no audio), then work/video.mp4 (concat)
and work/voice.wav (cleaned talk audio for the same talk ranges, short fades at every cut).
EDL piece: {src: 'talk' | 'broll/<name>', a, b (source seconds), z (zoom, 1 = full width), cx, cy (crop centre, 0..1 of source),
            zz: optional [z2, cx2, cy2] to ease into during the piece (slow push), audio: 'talk' (default) | 'none'}
For broll pieces the audio still comes from the talk: give ta (talk seconds) for the voice under the b-roll, or audio 'none'."""
import json, sys, os, subprocess, math
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
TM = 'zscale=t=linear:npl=203,format=gbrpf32le,tonemap=hable,zscale=t=bt709:m=bt709:r=tv,format=yuv420p'
SW, SH = 2160, 3840; OW, OH = 1080, 1920; FPS = 30
E = json.load(open(sys.argv[1])); os.makedirs(B + 'work/pc', exist_ok=True)
force = '--force' in sys.argv
def crop_expr(z, cx, cy):
    w = SW / z; h = SH / z; x = min(max(cx * SW - w / 2, 0), SW - w); y = min(max(cy * SH - h / 2, 0), SH - h)
    return w, h, x, y
def render(i, p):
    out = B + f'work/pc/{i:03d}.mp4'
    key = json.dumps(p, sort_keys=True)
    if os.path.exists(out) and not force and os.path.exists(out + '.key') and open(out + '.key').read() == key: return out
    n = round((p['b'] - p['a']) * FPS)
    if p['src'] == 'talk':
        z, cx, cy = p.get('z', 1.0), p.get('cx', 0.5), p.get('cy', 0.5)
        if 'zz' in p:
            z2, cx2, cy2 = p['zz']
            # per-frame crop via scale up then crop with time expressions (smooth push), on a 2x canvas
            k = f"min(1,t/{(p['b'] - p['a']):.3f})"; k = f"(3*{k}*{k}-2*{k}*{k}*{k})"
            zt = f"({z}+({z2}-{z})*{k})"
            cxt = f"({cx}+({cx2}-{cx})*{k})"; cyt = f"({cy}+({cy2}-{cy})*{k})"
            vf = (f"scale=1080:1920,{TM},scale=2160:3840:flags=bicubic,"
                  f"crop=w='2160/{zt}':h='3840/{zt}':x='max(0,min(2160-2160/{zt},{cxt}*2160-1080/{zt}))':y='max(0,min(3840-3840/{zt},{cyt}*3840-1920/{zt}))',"
                  f"scale=1080:1920:flags=lanczos")
        else:
            w, h, x, y = crop_expr(z, cx, cy)
            vf = f"crop={w:.0f}:{h:.0f}:{x:.0f}:{y:.0f},scale=1080:1920:flags=lanczos,{TM}"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f"{p['a']:.3f}", '-i', B + 'raw/talk.mov', '-frames:v', str(n), '-map', '0:v:0', '-vf', vf + ',fps=30,format=yuv420p']
    else:
        z, cx, cy = p.get('z', 1.0), p.get('cx', 0.5), p.get('cy', 0.5)
        w = 1080 / z; h = 1920 / z; x = min(max(cx * 1080 - w / 2, 0), 1080 - w); y = min(max(cy * 1920 - h / 2, 0), 1920 - h)
        vf = f"crop={w:.0f}:{h:.0f}:{x:.0f}:{y:.0f},scale=1080:1920:flags=lanczos,fps=30,format=yuv420p"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f"{p['a']:.3f}", '-i', B + f"work/{p['src']}.mp4", '-frames:v', str(n), '-vf', vf]
    cmd += ['-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-an', out]
    subprocess.run(cmd, check=True); open(out + '.key', 'w').write(key); return out
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as ex: paths = list(ex.map(lambda ip: render(*ip), enumerate(E['pieces'])))
open(B + 'work/pc/list.txt', 'w').write('\n'.join(f"file '{x}'" for x in paths))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + 'work/pc/list.txt', '-c', 'copy', B + 'work/video.mp4'], check=True)
# voice: talk ranges from the cleaned track
import wave, numpy as np
w = wave.open(B + E.get('voice', 'work/clean_C.wav')); sr = w.getframerate(); X = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
if w.getnchannels() > 1: X = X.reshape(-1, w.getnchannels()).mean(1)
out = []
PC = E['pieces']
for i, p in enumerate(PC):
    n = round((p['b'] - p['a']) * FPS); ns = round(n / FPS * sr)
    if p.get('audio', 'talk') == 'none': out.append(np.zeros(ns, np.float32)); continue
    ta = p['a'] if p['src'] == 'talk' else p['ta']
    s0 = round(ta * sr); seg = X[s0:s0 + ns].copy()
    if len(seg) < ns: seg = np.pad(seg, (0, ns - len(seg)))
    f = int(0.012 * sr); r = np.linspace(0, 1, f)
    if p.get('join') != 'prev': seg[:f] *= r
    if i + 1 == len(PC) or PC[i + 1].get('join') != 'prev': seg[-f:] *= r[::-1]
    out.append(seg * p.get('gain', 1.0))
Y = np.concatenate(out)
w2 = wave.open(B + 'work/voice.wav', 'wb'); w2.setnchannels(1); w2.setsampwidth(2); w2.setframerate(sr); w2.writeframes((np.clip(Y, -1, 1) * 32767).astype(np.int16).tobytes()); w2.close()
print('pieces', len(paths), 'duration %.2f s' % (len(Y) / sr))
