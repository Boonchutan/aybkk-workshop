"""Compose the Garbha reel (fast talk version). Talking track + a 3 s rolling teaser + the whole class clip once in real time
(full screen or chest box) + drawings above his head + captions + the title for the whole video.
Runs are written in the old (1.0x) timeline and mapped with m2o.o2n. Usage: python3 -I comp.py out.mp4 [--zh] [--boxes-only]"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFilter
import imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2o
FF = imageio_ffmpeg.get_ffmpeg_exe()
G = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/garbha/'
FPS = 24000 / 1001; NF = sum(m2o.frn); END = NF / FPS
CUTS = m2o.cuts_new(); N = m2o.o2n
def snap(t): return round(t * FPS) / FPS
def cut(t_old): return snap(min(CUTS, key=lambda c: abs(c - N(t_old))))
T0 = (NF - 1874) / FPS
TEASER = (0.0, snap(N(3.30)), 31.8)
FULL = [(cut(16.558), cut(20.73)), (cut(33.16), snap(N(37.0))), (cut(46.84), cut(54.64)), (cut(70.86), cut(76.08))]
BX, BY, BW, BH, M, R, BWD = 120, 1300, 840, 480, 30, 30, 6
BOXES = [dict(a=T0, b=cut(16.558), crop=(1080, 617, 0, [(0, 250)]), fin=True),
         dict(a=snap(N(37.0)), b=cut(46.84), crop=(830, 474, 125, [(0, 420)])),
         dict(a=cut(54.64), b=cut(67.23), crop=(864, 494, 108, [(0, 30), (45.5, 30), (46.5, 180), (50.5, 180), (51.3, 200)])),
         dict(a=cut(76.08), b=END, crop=(1080, 617, 0, [(0, 384), (67.8, 384), (69.0, 200), (72.5, 200), (73.5, 420)]))]
HF = 0.5 / FPS
def between(a, b): return f'between(t,{a - HF:.6f},{b - HF:.6f})'
CANVY, CAPY = 60, 1330
os.makedirs(G + 'work/box', exist_ok=True)
def yexpr(keys, ca):
    """Piecewise-linear crop y over class time c, written in box-local t (t = c - ca)."""
    ks = [(c - ca, y) for c, y in keys]
    if len(ks) == 1: return str(ks[0][1])
    e = str(ks[-1][1])
    for (t1, y1), (t2, y2) in reversed(list(zip(ks, ks[1:]))):
        e = f'if(lt(t,{t1:.3f}),{y1},if(lt(t,{t2:.3f}),{y1}+({y2}-{y1})*(t-{t1:.3f})/{t2 - t1:.3f},{e}))'
    return e.replace(',', '\\,')
def pngs():
    W, H = BW + 2 * M, BH + 2 * M
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(fr).rounded_rectangle((M - 2, M + 6, M + BW + 2, M + BH + 10), R + 4, fill=(0, 0, 0, 120))
    fr = fr.filter(ImageFilter.GaussianBlur(12))
    ImageDraw.Draw(fr).rounded_rectangle((M - BWD, M - BWD, M + BW + BWD - 1, M + BH + BWD - 1), R + BWD, fill=(255, 255, 255, 255))
    fr.save(G + 'work/box/frame.png')
    m = Image.new('L', (BW, BH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, BW - 1, BH - 1), R, fill=255); m.save(G + 'work/box/mask.png')
def box(i, b):
    w, h, x, keys = b['crop']; n = round((b['b'] - b['a']) * FPS); ca = b['a'] - T0; k = round(ca * FPS)
    keys = [(max(c, ca), y) for c, y in keys]
    out = G + f'work/box/b{i}.mov'
    subprocess.run([FF, '-loglevel', 'error', '-y', '-i', G + 'work/class.mp4', '-loop', '1', '-i', G + 'work/box/mask.png',
                    '-loop', '1', '-i', G + 'work/box/frame.png', '-filter_complex',
                    f'[0:v]trim=start_frame={k},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{yexpr(keys, ca)},scale={BW}:{BH}:flags=lanczos,format=rgba[v];'
                    f'[1:v]setpts=PTS-STARTPTS,format=gray[m];[v][m]alphamerge[a];[2:v]setpts=PTS-STARTPTS,format=rgba[f];[f][a]overlay={M}:{M}:shortest=1,format=rgba' + (',fade=t=in:st=0:d=0.13:alpha=1' if b.get('fin') else ''),
                    '-frames:v', str(n), '-r', '24000/1001', '-c:v', 'png', out], check=True)
    return out, n
def main():
    outp = sys.argv[1]; zh = '--zh' in sys.argv
    pngs(); bx = [box(i, b) for i, b in enumerate(BOXES)]
    if '--boxes-only' in sys.argv: return
    ta, tb, tc = TEASER; tk = round(tc * FPS); tn = round((tb - ta) * FPS)
    args = [FF, '-loglevel', 'error', '-y', '-i', G + 'work/aroll_video.mp4', '-i', G + 'work/aroll_audio.wav', '-i', G + 'work/class.mp4',
            '-i', G + 'work/class.mp4']
    for p, _ in bx: args += ['-i', p]
    k0 = 4 + len(bx)
    args += ['-i', G + 'work/draw.mov', '-i', G + ('work/caps_zh.mov' if zh else 'work/caps.mov'), '-loop', '1', '-i', G + ('work/title_zh.png' if zh else 'work/title.png')]
    en = '+'.join(between(a, b) for a, b in FULL)
    fc = [f'[3:v]trim=start_frame={tk}:end_frame={tk + tn},setpts=PTS-STARTPTS[tz]',
          f"[0:v][tz]overlay=0:0:eof_action=pass:enable='{between(ta, tb)}'[vt]",
          f'[2:v]setpts=PTS-STARTPTS+{T0:.6f}/TB[cf]', f"[vt][cf]overlay=0:0:eof_action=pass:enable='{en}'[v0]"]
    last = 'v0'
    for i, (b, (p, n)) in enumerate(zip(BOXES, bx)):
        fc.append(f'[{4 + i}:v]setpts=PTS-STARTPTS+{b["a"]:.6f}/TB[b{i}]')
        fc.append(f"[{last}][b{i}]overlay={BX - M}:{BY - M}:eof_action=pass:enable='{between(b['a'], b['b'])}'[v{i + 1}]")
        last = f'v{i + 1}'
    fc.append(f"[{last}][{k0}:v]overlay=0:{CANVY}:eof_action=pass:enable='not({en}+{between(ta, tb)})'[vd]")
    fc.append(f'[vd][{k0 + 1}:v]overlay=0:{CAPY}:eof_action=pass[vc]')
    fc.append(f'[vc][{k0 + 2}:v]overlay=0:0,format=yuv420p[vout]')
    args += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '1:a', '-frames:v', str(NF), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
             '-r', '24000/1001', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
             '-af', 'volume=1.0dB', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', outp]
    subprocess.run(args, check=True)
    print('done', outp, 'T0 %.3f end %.3f class ends %.3f teaser %.2f-%.2f' % (T0, END, T0 + 1874 / FPS, ta, tb))
if __name__ == '__main__':
    main()
