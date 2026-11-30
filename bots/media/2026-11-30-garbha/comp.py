"""Compose the Garbha reel: talking track + the whole class clip in real time (full screen or in a chest box) +
drawings above his head + captions. Usage: python3 -I comp.py out.mp4 [--zh] [--boxes-only]"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFilter
import imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2o
FF = imageio_ffmpeg.get_ffmpeg_exe()
G = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/garbha/'
FPS = 24000 / 1001; NF = sum(m2o.fr); END = NF / FPS
CUTS = m2o.cuts()
def cut(x): return min(CUTS, key=lambda c: abs(c - x))
T0 = cut(16.56)
FULL = [(18.30, cut(20.73)), (cut(46.84), cut(54.64)), (cut(70.86), cut(76.08))]
BX, BY, BW, BH, M, R, BWD = 120, 1270, 840, 520, 30, 30, 6
B4Y = "if(lt(t,8.28),430,if(lt(t,9.48),430-250*(t-8.28)/1.2,if(lt(t,15.48),180,if(lt(t,16.48),180+70*(t-15.48),250))))"
BOXES = [dict(a=T0, b=18.30, crop=(1080, 668, 0, 560)),
         dict(a=cut(20.73), b=cut(28.40), crop=(1080, 668, 0, 560)),
         dict(a=cut(38.91), b=cut(46.84), crop=(940, 582, 70, 150)),
         dict(a=cut(54.64), b=cut(67.23), crop=(864, 535, 108, 30)),
         dict(a=cut(76.08), b=END, crop=(1080, 668, 0, B4Y))]
CANVY, CAPY = 60, 1330
os.makedirs(G + 'work/box', exist_ok=True)
def pngs():
    W, H = BW + 2 * M, BH + 2 * M
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(fr).rounded_rectangle((M - 2, M + 6, M + BW + 2, M + BH + 10), R + 4, fill=(0, 0, 0, 120))
    fr = fr.filter(ImageFilter.GaussianBlur(12))
    ImageDraw.Draw(fr).rounded_rectangle((M - BWD, M - BWD, M + BW + BWD - 1, M + BH + BWD - 1), R + BWD, fill=(255, 255, 255, 255))
    fr.save(G + 'work/box/frame.png')
    m = Image.new('L', (BW, BH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, BW - 1, BH - 1), R, fill=255); m.save(G + 'work/box/mask.png')
def box(i, b):
    w, h, x, y = b['crop']; n = round((b['b'] - b['a']) * FPS); ca = b['a'] - T0
    out = G + f'work/box/b{i}.mov'
    k = round(ca * FPS); ys = str(y).replace(',', '\\,')
    subprocess.run([FF, '-loglevel', 'error', '-y', '-i', G + 'work/class.mp4', '-loop', '1', '-i', G + 'work/box/mask.png',
                    '-loop', '1', '-i', G + 'work/box/frame.png', '-filter_complex',
                    f'[0:v]trim=start_frame={k},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{ys},scale={BW}:{BH}:flags=lanczos,format=rgba[v];[1:v]setpts=PTS-STARTPTS,format=gray[m];[v][m]alphamerge[a];'
                    f'[2:v]setpts=PTS-STARTPTS,format=rgba[f];[f][a]overlay={M}:{M}:shortest=1,format=rgba' + (f',fade=t=out:st={n / FPS - 0.13:.3f}:d=0.13:alpha=1' if b.get('fout') else ''), '-frames:v', str(n), '-r', '24000/1001', '-c:v', 'png', out], check=True)
    return out, n
def main():
    outp = sys.argv[1]; zh = '--zh' in sys.argv
    pngs(); bx = [box(i, b) for i, b in enumerate(BOXES)]
    if '--boxes-only' in sys.argv: return
    args = [FF, '-loglevel', 'error', '-y', '-i', G + 'work/aroll_video.mp4', '-i', G + 'work/aroll_audio_14.wav', '-i', G + 'work/class.mp4']
    for p, _ in bx: args += ['-i', p]
    k0 = 3 + len(bx)
    args += ['-i', G + 'work/draw.mov', '-i', G + ('work/caps_zh.mov' if zh else 'work/caps.mov')]
    en = '+'.join(f'between(t,{a:.4f},{b - 0.002:.4f})' for a, b in FULL)
    fc = [f'[2:v]setpts=PTS-STARTPTS+{T0:.4f}/TB[cf]', f"[0:v][cf]overlay=0:0:eof_action=pass:enable='{en}'[v0]"]
    last = 'v0'
    for i, (b, (p, n)) in enumerate(zip(BOXES, bx)):
        fc.append(f'[{3 + i}:v]setpts=PTS-STARTPTS+{b["a"]:.4f}/TB[b{i}]')
        fc.append(f"[{last}][b{i}]overlay={BX - M}:{BY - M}:eof_action=pass:enable='between(t,{b['a']:.4f},{b['b'] - 0.002:.4f})'[v{i + 1}]")
        last = f'v{i + 1}'
    fc.append(f'[{last}][{k0}:v]overlay=0:{CANVY}:eof_action=pass[vd]')
    fc.append(f'[vd][{k0 + 1}:v]overlay=0:{CAPY}:eof_action=pass,format=yuv420p[vout]')
    args += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '1:a', '-frames:v', str(NF), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
             '-r', '24000/1001', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
             '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', outp]
    subprocess.run(args, check=True)
    print('done', outp, 'T0 %.3f end %.3f class ends %.3f' % (T0, END, T0 + 78.15))
if __name__ == '__main__':
    main()
