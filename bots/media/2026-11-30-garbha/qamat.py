"""QA material: 2 fps contact sheets (12 per sheet) + timeline text. Usage: qamat.py video.mp4 outdir"""
import subprocess, io, json, sys, os, shutil, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comp
FF = imageio_ffmpeg.get_ffmpeg_exe(); G = comp.G
V, D = sys.argv[1], sys.argv[2]; shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
raw = subprocess.run([FF, '-loglevel', 'error', '-i', V, '-vf', 'fps=2,scale=270:480', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
sig = b'\x89PNG'; ims = [Image.open(io.BytesIO(sig + p)).convert('RGB') for p in raw.split(sig) if p]
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16); n = 0
for k in range(0, len(ims), 12):
    sh = Image.new('RGB', (270 * 6, 500 * 2)); d = ImageDraw.Draw(sh)
    for j, im in enumerate(ims[k:k + 12]):
        x, y = (j % 6) * 270, (j // 6) * 500; sh.paste(im, (x, y)); d.text((x + 4, y + 481), 't=%.1fs' % ((k + j) * 0.5 + 0.25), font=f, fill=(255, 255, 0))
    sh.save(D + f'/sheet_{n:02d}.jpg', quality=85); n += 1
cap = json.load(open(G + 'work/captions.json'))
txt = ['VIDEO: ' + V, '', 'TEASER (class clip preview, full screen): output %.2f-%.2f shows class t %.2f on' % comp.TEASER, 'CLASS CLIP (start to finish, real speed): output t = class t + %.3f' % comp.T0,
       'FULL-SCREEN class runs: ' + ', '.join('%.2f-%.2f' % r for r in comp.FULL),
       'CHEST-BOX class runs (crop w,h,x,y of the 1080x1920 class frame): ' + '; '.join('%.2f-%.2f crop %s' % (b['a'], b['b'], b['crop']) for b in comp.BOXES),
       'Everything else: his face; drawings above his head in face moments.', '',
       'TALKING-HEAD JUMP CUTS: ' + ', '.join('%.2f' % c for c in comp.CUTS), '', 'SPOKEN LINES / CAPTIONS (output seconds)'] + ['%6.2f-%6.2f %s' % (a, b, t) for a, b, t in cap]
open(D + '/timeline.txt', 'w').write('\n'.join(txt)); print(len(ims), 'frames', n, 'sheets')
