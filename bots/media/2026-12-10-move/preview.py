import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw3, bmap
from PIL import Image
B = bmap.B; CANVY = 145
ts = [float(v) for v in sys.argv[2].split(',')]
title = Image.open(B + 'work/title.png')
tiles = []
for t in ts:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', B + 'work/aroll_video.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    im = Image.frombytes('RGB', (1080, 1920), r).convert('RGBA')
    im.alpha_composite(draw3.render(t), (0, CANVY)); im.alpha_composite(title)
    tiles.append(im.convert('RGB').resize((360, 640)))
sh = Image.new('RGB', (360 * len(tiles), 640))
for i, t in enumerate(tiles): sh.paste(t, (i * 360, 0))
sh.save(sys.argv[1], quality=88)
