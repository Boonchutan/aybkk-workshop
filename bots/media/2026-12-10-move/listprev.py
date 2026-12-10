import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import list as LS
from PIL import Image, ImageDraw
B = LS.B; ts = [float(v) for v in sys.argv[2].split(',')]
tiles = []
for t in ts:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', B + 'work/Move your body v3.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    im = Image.frombytes('RGB', (1080, 1920), r).convert('RGBA'); im.alpha_composite(LS.render(t), (0, LS.LY))
    tiles.append(im.convert('RGB').resize((360, 640)))
sh = Image.new('RGB', (360 * len(tiles), 640))
for i, t in enumerate(tiles): sh.paste(t, (i * 360, 0))
sh.save(sys.argv[1], quality=86)
