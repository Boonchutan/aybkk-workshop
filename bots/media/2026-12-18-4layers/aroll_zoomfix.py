"""Re-run only aroll.py's last video step (speed + zoom rhythm) into work/aroll_video_v5.mp4 with the fixed zoompush (last frame no longer
snaps to 100%). Same settings as aroll.py; the cached work/aroll_1x.mp4 is the input."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmap
sys.path.insert(0, '/home/user/bots-mem/bots/tools/zoom'); import zoompush as Z
B = bmap.B; FPS = 24.0; SP = bmap.SP; AX, AY = 508, 787; NF = bmap.NF
zf, used = Z.build_filter([(0, NF)], FPS, 1.05, 2.0, 3.0, 2.2, 0.0, AX / 1080, AY / 1920)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', B + 'work/aroll_1x.mp4', '-vf', f'setpts=(PTS-STARTPTS)/{SP:.6f},fps=24,{zf},format=yuv420p', '-frames:v', str(NF),
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-r', '24', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                B + 'work/aroll_video_v5.mp4'], check=True)
print('aroll v5', NF)
