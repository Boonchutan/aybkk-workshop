"""The whole class clip, start to finish, real speed: HLG -> natural BT.709 (hable), 1080x1920, 23.976 fps."""
import subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
G = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/garbha/'
HB = ('zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:t=linear:npl=100,format=gbrpf32le,exposure=exposure=-0.5,'
      "zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,curves=master='0/0 0.06/0.05 0.5/0.52 0.85/0.86 1/0.93'")
subprocess.run([FF, '-loglevel', 'error', '-y', '-i', G + 'src/broll.mov', '-an', '-vf', HB + ',fps=24000/1001,scale=1080:1920:flags=lanczos,format=yuv420p',
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                G + 'work/class.mp4'], check=True)
r = subprocess.run([FF, '-i', G + 'work/class.mp4', '-map', '0:v', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr
print([l for l in r.splitlines() if 'frame=' in l][-1][:60])
