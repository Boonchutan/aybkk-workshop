import sys, json, subprocess, numpy as np
from PIL import Image
spec, ref, mapf, out = sys.argv[1:5]; ks = [int(x) for x in sys.argv[5].split(',')]
W1 = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/energy/tools/wechat-captions/wxcap2.py'
mp = json.load(open(mapf))['map']; fs = [mp[k] for k in ks]
subprocess.run(['python3', '-I', W1, spec, '--still', ','.join(map(str, fs)), out + '.strip.png'], check=True)
st = Image.open(out + '.strip.png').convert('RGB'); w = st.width // len(ks)
tiles = []
for i, k in enumerate(ks):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', ref, '-vf', f"select=eq(n\\,{k})", '-vsync', '0', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = Image.frombytes('RGB', (2160, 3840), r)
    z = st.crop((i * w, 0, (i + 1) * w, st.height))
    pair = Image.new('RGB', (4320, 2400)); pair.paste(a.crop((0, 300, 2160, 2700)), (0, 0)); pair.paste(z.crop((0, 300, 2160, 2700)), (2160, 0))
    tiles.append(pair.resize((720, 400)))
cols = 3; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (720 * cols, 400 * rows))
for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * 720, (i // cols) * 400))
sheet.save(out, quality=88)
