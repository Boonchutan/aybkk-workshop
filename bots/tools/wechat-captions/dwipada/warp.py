import sys, json, subprocess, numpy as np
clean, mapf, out = sys.argv[1:4]
W, H = 540, 960
mp = json.load(open(mapf))['map']
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', clean, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], capture_output=True).stdout
fs = W * H * 3 // 2; n = len(r) // fs
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', out], stdin=subprocess.PIPE)
for j in mp: p.stdin.write(r[j * fs:(j + 1) * fs])
p.stdin.close(); p.wait(); print('clean frames', n, 'warped', len(mp))
