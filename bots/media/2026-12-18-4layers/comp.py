"""Compose the 4 layers reel: face track (zoom rhythm) + square chest box (B-roll clips and photos from work/broll_plan.json, each square
crop moving from 'crop' to 'crop_end' with an ease; photos get the slow zoom) + stick figures + the 4-layer pyramid + captions + the
one-line title + aybkk.net at the end + the quiet room-sound bed. The last frame of his talk holds EXTRA s for the end card.
Usage: comp.py out.mp4 [--pieces-only] [--clean] [--force]
ZH=1: the Chinese version (draw_zh.mov, pyr_zh.mov, caps_zh.mov, title_zh.png); it reads the English B-roll pieces and writes its own
scratch (pieces it has to render, box, mask, end card) under zh/, so it never rewrites anything in work/ but the output."""
import json, subprocess, sys, os, io
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmap, drawkit
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = bmap.B; FPS = 24.0; NF = drawkit.NF; EXTRA = drawkit.EXTRA
BX, BY, BW, BH, R = 260, int(os.environ.get('BOXY', '1160')), 560, 560, 26        # square box a little under his chin (his chin reaches about y 1145 when he leans in at the top of the zoom, QA v1; Boonchu 18 Dec: "a little lower than my chin")
CAPY = int(os.environ.get('CAPY', '1400'))     # v5 English: BOXY=1225 CAPY=1116 (captions right under his chin, box a bit lower)
VOL = float(os.environ.get('MIXVOL', '0'))          # make-up gain after the mix (the voice loudnorm lands about 1 LU low)
TM = {'hlg': 'zscale=t=linear:npl=203,format=gbrpf32le,exposure=exposure=-0.3,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=full,format=rgb24',
      'sdr': 'format=rgb24'}
PLAN = json.load(open(B + 'work/broll_plan.json'))
def snap(t): return round(t * FPS) / FPS
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def probe(f):
    s = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation', '-of', 'json', f], capture_output=True, text=True).stdout)['streams'][0]
    w, h = s['width'], s['height']; rot = 0
    for sd in s.get('side_data_list', []): rot = int(sd.get('rotation', 0) or 0)
    return (h, w) if abs(rot) == 90 else (w, h)
ZH = os.environ.get('ZH') == '1'
PC = B + ('zh/pc/' if ZH else 'work/pc/'); BOX = B + ('zh/box.mp4' if ZH else 'work/box.mp4')
SRC = {k: B + 'work/' + (k.replace('.', '_zh.') if ZH else k) for k in ('draw.mov', 'pyr.mov', 'caps.mov', 'title.png')}
os.makedirs(PC, exist_ok=True)
def render_piece(i, p):
    out = B + f'work/pc/p{i:02d}.mp4'
    a, b = snap(p['start']), snap(p['end']); n = round((b - a) * FPS)
    if os.path.exists(out) and '--force' not in sys.argv:
        m = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip() or 0)
        if m == n: return out
    if ZH: out = PC + f'p{i:02d}.mp4'
    c0 = p['crop']; c1 = p.get('crop_end') or c0
    enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{BW}x{BH}', '-r', '24', '-i', '-', '-c:v', 'libx264',
                            '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], stdin=subprocess.PIPE)
    def put(img, k):
        u = ease(k); x = c0[0] + (c1[0] - c0[0]) * u; y = c0[1] + (c1[1] - c0[1]) * u; s = c0[2] + (c1[2] - c0[2]) * u
        enc.stdin.write(img.transform((BW, BH), Image.EXTENT, (x, y, x + s, y + s), Image.BICUBIC).tobytes())
    if p['kind'] == 'photo':
        img = Image.open(B + 'photos/' + p['src']).convert('RGB')
        for j in range(n): put(img, j / max(1, n - 1))
    else:
        src = B + 'raw/' + p['src']; W, H = probe(src)
        dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', f"{p['in']:.3f}", '-i', src, '-an', '-vf', f"fps=24,{TM[p.get('grade', 'sdr')]}", '-frames:v', str(n),
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        fs = W * H * 3; j = 0; last = None
        while j < n:
            buf = dec.stdout.read(fs)
            if len(buf) < fs: break
            last = Image.frombuffer('RGB', (W, H), buf); put(last, j / max(1, n - 1)); j += 1
        while j < n and last is not None: put(last, j / max(1, n - 1)); j += 1      # source ran short: hold its last frame
        dec.wait()
    enc.stdin.close(); enc.wait(); return out
def main():
    outp = sys.argv[1]; P = sorted(PLAN['pieces'], key=lambda q: q['start'])
    hidden = PLAN.get('hidden', [])
    # fill hidden ranges with black pieces so the box track runs the whole timeline; the overlay is switched off there
    seq = []; t = 0.0
    for p in P:
        if p['start'] > t + 0.02: seq.append({'start': t, 'end': p['start'], 'kind': 'black'})
        seq.append(p); t = p['end']
    if t < NF / FPS - 0.02: seq.append({'start': t, 'end': NF / FPS, 'kind': 'black'})
    from concurrent.futures import ThreadPoolExecutor
    def job(ip):
        i, p = ip
        if p['kind'] == 'black':
            n = round((snap(p['end']) - snap(p['start'])) * FPS); out = PC + f'k{i:02d}.mp4'
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=black:s={BW}x{BH}:r=24', '-frames:v', str(n), '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', out], check=True)
            return out
        return render_piece(i, p)
    with ThreadPoolExecutor(3) as ex: paths = list(ex.map(job, list(enumerate(seq))))
    open(PC + 'list.txt', 'w').write('\n'.join(f"file '{x}'" for x in paths))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', PC + 'list.txt', '-c', 'copy', BOX], check=True)
    m = Image.new('L', (BW, BH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, BW - 1, BH - 1), R, fill=255); m.save(PC + 'mask.png')
    if '--pieces-only' in sys.argv: return
    clean = '--clean' in sys.argv
    # end card: aybkk.net in the caption style, from the end of the last caption to the end
    caps = json.load(open(B + 'work/captions.json')); tend = caps[-1][1] + 0.05
    f = ImageFont.truetype(B + 'fonts/Montserrat.ttf', 72); f.set_variation_by_axes([800])
    card = Image.new('RGBA', (1080, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(card); tx = 'aybkk.net'
    d.text(((1080 - f.getlength(tx)) / 2, 40), tx, font=f, fill=(255, 255, 255, 255)); al = card.getchannel('A')
    sh = Image.new('RGBA', (1080, 300), (0, 0, 0, 0)); sh.paste((0, 0, 0, 215), mask=al.filter(ImageFilter.MaxFilter(5))); sh = sh.filter(ImageFilter.GaussianBlur(6))
    endc = B + ('zh/' if ZH else 'work/') + 'endcard.png'; Image.alpha_composite(sh, card).save(endc)
    bed = PLAN.get('bed') or {}
    args = ['ffmpeg', '-loglevel', 'error', '-y', '-i', os.environ.get('AROLL', B + 'work/aroll_video.mp4'), '-i', B + 'work/aroll_audio.wav', '-i', BOX,
            '-loop', '1', '-t', f'{NF / FPS + 0.5:.3f}', '-i', PC + 'mask.png', '-i', SRC['draw.mov'], '-i', SRC['pyr.mov'], '-i', SRC['caps.mov'],
            '-loop', '1', '-t', f'{NF / FPS + 0.5:.3f}', '-i', SRC['title.png'], '-loop', '1', '-t', f'{NF / FPS + 0.5:.3f}', '-i', endc]
    hid = '+'.join(f'between(t,{snap(a):.3f},{snap(b) - 0.001:.3f})' for a, b in hidden) or '0'
    fc = [f"[0:v]tpad=stop_mode=clone:stop_duration={EXTRA}[av]",
          "[2:v]format=rgba[bx];[3:v]format=gray[m];[bx][m]alphamerge[bxm]",
          f"[av][bxm]overlay={BX}:{BY}:enable='not({hid})'[v1]",
          "[v1][4:v]overlay=0:0:eof_action=pass[v2]", "[v2][5:v]overlay=0:0:eof_action=pass[v3]"]
    if clean: fc.append('[v3]format=yuv420p[vout]')
    else: fc += [f"[v3][6:v]overlay=0:{CAPY}:eof_action=pass[v4]", "[v4][7:v]overlay=0:0[v5]",
                 f"[v5][8:v]overlay=0:{CAPY}:enable='gte(t,{tend:.3f})',format=yuv420p[vout]"]
    dur = NF / FPS
    if bed.get('src'):
        args += ['-i', B + 'work/bed.wav']          # the 28 s room clip looped 7 times with 1 s crossfades (no click at the joins)
        fc.append(f"[9:a]atrim=0:{dur:.3f},asetpts=N/SR/TB,aresample=48000,"
                  f"highpass=f=110,lowpass=f=7500,loudnorm=I=-31:TP=-9:LRA=6,volume=-4dB,afade=t=in:d=0.5,afade=t=out:st={dur - 0.6:.3f}:d=0.6[bed]")
        fc.append(f"[1:a]apad=whole_dur={dur:.3f}[voice];[voice][bed]amix=inputs=2:duration=first:normalize=0,volume={VOL}dB,alimiter=limit=0.89:level=disabled[aout]")
    else:
        fc.append(f"[1:a]apad=whole_dur={dur:.3f},volume={VOL}dB,alimiter=limit=0.89:level=disabled[aout]")
    args += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]', '-frames:v', str(NF), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
             '-r', '24', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', outp]
    subprocess.run(args, check=True); print('done', outp, NF, 'frames')
if __name__ == '__main__':
    main()
