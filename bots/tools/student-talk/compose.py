"""compose.py out.mp4: work/video.mp4 + figs band (work/figs.mov at y 0) + subs band (work/subs.mov at y 1230) + work/voice.wav
-> final 1080x1920 30 fps H.264 + AAC, voice loudness -14 LUFS (true peak -1)."""
import sys, os, subprocess
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
out = sys.argv[1]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + 'work/voice.wav', '-af', 'loudnorm=I=-14:TP=-1.0:LRA=8', '-ar', '48000', '-ac', '2', B + 'work/voice_ln.wav'], check=True)
fc = '[0:v][1:v]overlay=0:0:eof_action=pass[v1];[v1][2:v]overlay=0:1230:eof_action=pass,format=yuv420p[v]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + 'work/video.mp4', '-i', B + 'work/figs.mov', '-i', B + 'work/subs.mov', '-i', B + 'work/voice_ln.wav',
                '-filter_complex', fc, '-map', '[v]', '-map', '3:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-r', '30',
                '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
print('done', out)
