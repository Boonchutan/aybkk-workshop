"""Render work/draw.mov in N parallel chunks (scenes are pure functions of t), then join them losslessly.
Usage: drawpar.py out.mov [N]"""
import sys, os, subprocess
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drawkit as K
from PIL import Image

def part(args):
    i, a, b, out = args
    K.load()
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{K.CW}x{K.CH}', '-r', '24', '-i', '-',
                          '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    blank = Image.new('RGBA', (K.CW, K.CH), (0, 0, 0, 0)).tobytes()
    for n in range(a, b):
        tn = n / K.FPS
        p.stdin.write(K.render(tn).tobytes() if any(s <= K.warp(tn) < e for s, e, f in K.SCN) else blank)
    p.stdin.close(); p.wait(); return out

if __name__ == '__main__':
    out = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    step = -(-K.NF // N)
    jobs = [(i, i * step, min(K.NF, (i + 1) * step), out.replace('.mov', f'_part{i}.mov')) for i in range(N)]
    with ProcessPoolExecutor(N) as ex: parts = list(ex.map(part, jobs))
    lst = out.replace('.mov', '_parts.txt'); open(lst, 'w').write('\n'.join(f"file '{os.path.abspath(x)}'" for x in parts))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
    for x in parts: os.remove(x)
    print('frames', K.NF)
