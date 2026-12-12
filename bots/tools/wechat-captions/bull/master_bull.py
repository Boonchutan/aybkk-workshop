"""master_bull.py spec.json out.mp4 [procs]: overlay in parallel chunks, then clean video (4K full range) -> 1440x2560 bt709,
overlay composited in RGB, voice from the clean file with two-pass loudnorm to -16 LUFS (no music copied)."""
import sys, os, json, subprocess, re
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
spec, out = sys.argv[1], sys.argv[2]; NP = int(sys.argv[3]) if len(sys.argv) > 3 else 4
N = 1912; step = -(-N // NP); parts = []; procs = []
for k in range(NP):
    i0, i1 = k * step, min(N, (k + 1) * step); part = B + 'work/ov_part%d.mov' % k; parts.append(part)
    procs.append(subprocess.Popen(['python3', '-I', B + 'tools/render_bull.py', spec, part, '--range', str(i0), str(i1)]))
for p in procs: assert p.wait() == 0
open(B + 'work/ov_parts.txt', 'w').write(''.join("file '%s'\n" % x for x in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + 'work/ov_parts.txt', '-c', 'copy', B + 'work/overlay.mov'], check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', B + 'raw/clean.mp4', '-vn', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
ln = 'loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true' % (m['input_i'], m['input_tp'], m['input_lra'], m['input_thresh'], m['target_offset'])
fc = ('[0:v]scale=1440:2560:flags=lanczos:in_range=full:in_color_matrix=bt709,format=gbrp[b];'
      '[1:v]format=gbrap[o];[b][o]overlay=format=gbrp:eof_action=pass,'
      'scale=out_color_matrix=bt709:out_range=limited,format=yuv420p[v];[0:a]' + ln + ',aresample=48000[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B + 'raw/clean.mp4', '-i', B + 'work/overlay.mov', '-filter_complex', fc,
                '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-r', '30',
                '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
print('done', out, 'loudnorm in', m['input_i'])
