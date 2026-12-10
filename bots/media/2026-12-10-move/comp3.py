"""Compose the move-your-body reel: talk track + Mysore footage in a big plain chest box the WHOLE time (Boonchu: 'Run mysore on my
chest through out, cut some teacher adjustment, handstand, leg behind head and backbend asana in there'; 'Make the box big enough to
see clearly') + big stick figures above his head + captions + the one-line title + the Mysore room sound under his voice.
Usage: python3 -I comp3.py out.mp4 [--pieces-only] [--zh] [--clean]"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw
import imageio_ffmpeg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmap
FF = imageio_ffmpeg.get_ffmpeg_exe(); B = bmap.B; FPS = 24.0; NF = bmap.NF; H0 = bmap.H0
BX, BY, BW, BH, R = 240, 1300, 600, 600, 26        # v4: square box (Boonchu: 'a bit smaller ... keep it 1-1 square')
CANVY, CAPY = 145, 1380
GR = {'dji': "curves=all='0/0 0.5/0.48 0.85/0.80 1/0.93',eq=saturation=1.04",
      'hlg': "zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:t=linear:npl=100,format=gbrpf32le,exposure=exposure=-0.8,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,curves=master='0/0 0.06/0.05 0.5/0.52 0.85/0.86 1/0.93'"}
SRCW = {'dji.mov': 1728, 'IMG_9128.MOV': 2160, 'IMG_9130.MOV': 2160, 'IMG_9136.MOV': 2160}
# (v1 reel start, file, source in-time, crop x, crop width, [(seconds into the piece, crop top), ...], what); crop height = width * 0.6.
# v1 times follow the v2 cut through talk time (oldmap). v2 changes from the QA round are marked.
import oldmap
DW, IW = 1728, 2160
def N(old): return 0.0 if old <= 0 else bmap.m2n(oldmap.n2m(old))
L7 = H0 + 38.29
SIN7 = round(153.70 - (bmap.m2n(46.52) - N(L7)), 3)     # v2: 'with stretching' lands on the same frame as in the hook (153.7)
BL = [
 (0.0,        'dji.mov',     153.60, 0, DW, [(0, 580)], 'HOOK: red-tank teacher steadies a standing leg-behind-head (Durvasasana)'),
 (H0 + 0.00,  'dji.mov',       1.00, 0, 1150, [(0, 966)], 'L1 exercise: busy room, teacher among the students (v2: tighter, no close face)'),
 (H0 + 4.27,  'IMG_9136.MOV',  4.35, 0, IW, [(0, 1200)], 'L2 weight: packed room, front-on (v3: runs on, replaces the close-backside room shot)'),
 (H0 + 7.07,  'IMG_9128.MOV',  5.00, 120, 1900, [(0, 820)], 'L2: back corner, teacher hand-on (v4: both heads above the caption, hands below)'),
 (H0 + 8.98,  'IMG_9136.MOV', 13.30, 150, 1700, [(0, 660)], 'L3 non-stop: red-tank teacher opens a seated student\'s shoulder (v2: replaces the wheel close-up)'),
 (H0 + 10.78, 'IMG_9136.MOV',  8.70, 0, IW, [(0, 1250)], 'L3: calm deep room (v2: ends before the stare)'),
 (H0 + 11.48, 'dji.mov',       6.62, 0, DW, [(0, 800)], 'L3-L4: kick-up into handstand, held by the teacher (v2: one run, no jump cut)'),
 (H0 + 19.313,'dji.mov',      30.083, 0, 1200, [(0, 1114)], 'L4-L6: held handstand, then the teacher takes it over into a backbend (v2: one run, punched in)'),
 (H0 + 34.69, 'IMG_9128.MOV',  8.60, 0, IW, [(0, 1630)], 'L7 Ashtanga: leg-behind-head, then full Kapotasana'),
 (L7,         'dji.mov',      SIN7, 0, DW, [(0, 580)], 'L7: the hook shot returns on the same words (red-tank teacher, standing leg-behind-head)'),
 (H0 + 44.40, 'dji.mov',     169.50, 20, 1250, [(0, 1150)], 'CTA: teacher assist, full room, to the last frame (v3: his face below the caption, hands on the student in view)'),
]
def snap(t): return round(t * FPS) / FPS
def pieces():
    out = []
    for i, b in enumerate(BL):
        a = snap(N(b[0])); e = NF / FPS if i + 1 == len(BL) else snap(N(BL[i + 1][0]))
        out.append(dict(i=i, a=a, b=e, n=round((e - a) * FPS), src=b[1], sin=b[2], x=b[3], w=b[4], keys=b[5], top=b[5][0][1], what=b[6]))
    return out
os.makedirs(B + 'work/pc', exist_ok=True)
def render(p):
    out = B + f"work/pc/b{p['i']:02d}.mp4"
    if os.path.exists(out) and '--force' not in sys.argv: return out
    w = p['w']; h = round(w * BH / BW / 2) * 2; g = GR['dji' if p['src'] == 'dji.mov' else 'hlg']
    K = p['keys']; y = str(K[-1][1])
    for (t0, y0), (t1, y1) in reversed(list(zip(K, K[1:]))):
        y = f"if(lt(t\\,{t1})\\,{y0}+({y1}-{y0})*(t-{t0})/{t1 - t0}\\,{y})"
    vf = f"crop={w}:{h}:{p['x']}:'{y}',scale={BW}:{BH}:flags=lanczos,{g},fps=24,format=yuv420p"
    subprocess.run([FF, '-loglevel', 'error', '-y', '-ss', f"{p['sin']:.3f}", '-i', B + 'raw/' + p['src'], '-an', '-vf', vf, '-frames:v', str(p['n']),
                    '-r', '24', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], check=True)
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip() or 0)
    if n != p['n']: raise SystemExit(f"piece {p['i']} has {n} frames, wanted {p['n']}")
    return out
def main():
    outp = sys.argv[1]; P = pieces()
    os.makedirs(B + 'work/pc', exist_ok=True)
    for p in P: print('%6.2f-%6.2f %-13s %7.2f top %4d  %s' % (p['a'], p['b'], p['src'], p['sin'], p['top'], p['what']))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex: paths = list(ex.map(render, P))
    open(B + 'work/pc/list.txt', 'w').write('\n'.join(f"file '{x}'" for x in paths))
    subprocess.run([FF, '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + 'work/pc/list.txt', '-c', 'copy', B + 'work/box.mp4'], check=True)
    m = Image.new('L', (BW, BH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, BW - 1, BH - 1), R, fill=255); m.save(B + 'work/pc/mask.png')
    json.dump(P, open(B + 'work/broll_plan.json', 'w'), indent=1)
    if '--pieces-only' in sys.argv: return
    zh = '--zh' in sys.argv; clean = '--clean' in sys.argv
    # room bed: DJI room sound, no voices in 124 s onward, low cut, under the voice
    bed = B + 'work/room_bed.wav'
    subprocess.run([FF, '-loglevel', 'error', '-y', '-ss', '124', '-t', f'{NF / FPS + 0.5:.3f}', '-i', B + 'raw/dji.mov', '-vn', '-ac', '2', '-ar', '48000',
                    '-af', f'highpass=f=110,lowpass=f=7500,loudnorm=I=-30:TP=-9:LRA=6,afade=t=in:d=0.4,afade=t=out:st={NF / FPS - 0.3:.3f}:d=0.3', bed], check=True)
    args = [FF, '-loglevel', 'error', '-y', '-i', B + 'work/aroll_video.mp4', '-i', B + 'work/aroll_audio.wav', '-i', B + 'work/box.mp4',
            '-loop', '1', '-i', B + 'work/pc/mask.png', '-i', B + ('work/draw_zh.mov' if zh else 'work/draw.mov'),
            '-i', B + (('work/caps_zh_sq.mov' if BW == BH else 'work/caps_zh.mov') if zh else ('work/caps_sq.mov' if BW == BH else 'work/caps.mov')), '-loop', '1', '-i', B + ('work/title_zh.png' if zh else 'work/title.png'), '-i', bed]
    lst = '--list' in sys.argv
    if lst: args += ['-i', B + ('work/list_zh.mov' if zh else 'work/list.mov')]
    if lst: args[args.index(B + ('work/draw_zh.mov' if zh else 'work/draw.mov'))] = B + ('work/draw_zh_nl.mov' if zh else 'work/draw_nl.mov')
    fc = [f"[2:v]format=rgba[bx];[3:v]format=gray[m];[bx][m]alphamerge[bxm]",
          f"[0:v][bxm]overlay={BX}:{BY}:eof_action=pass[v1]",
          f"[v1][4:v]overlay=0:{CANVY}:eof_action=pass[v2a]"]
    fc.append("[v2a][8:v]overlay=0:530:eof_action=pass[v2]" if lst else "[v2a]null[v2]")
    if clean: fc.append('[v2]format=yuv420p[vout]')
    else: fc += [f"[v2][5:v]overlay=0:{CAPY}:eof_action=pass[v3]", "[v3][6:v]overlay=0:0,format=yuv420p[vout]"]
    fc.append("[1:a][7:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=disabled[aout]")
    args += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]', '-frames:v', str(NF), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
             '-r', '24', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
             '-movflags', '+faststart', outp]
    subprocess.run(args, check=True); print('done', outp)
if __name__ == '__main__':
    main()
