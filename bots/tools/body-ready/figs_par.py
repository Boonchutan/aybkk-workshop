"""figs_par.py out.mov [N]: figs.py in N parallel frame ranges, joined by stream copy."""
import sys, os, json, subprocess
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
out = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 3
NF = json.load(open(B + 'work/tl.json'))['nf']; step = -(-NF // N); parts, procs = [], []
for k in range(N):
    i0, i1 = k * step, min(NF, (k + 1) * step); pt = B + 'work/figs_part%d%s.mov' % (k, '_zh' if '--zh' in sys.argv else ''); parts.append(pt)
    procs.append(subprocess.Popen(['python3', '-I', B + 'scripts/figs.py', pt, '--range', str(i0), str(i1)] + [a for a in sys.argv[3:] if a == '--zh']))
for p in procs: assert p.wait() == 0
open(B + 'work/figs_parts%s.txt' % ('_zh' if '--zh' in sys.argv else ''), 'w').write(''.join("file '%s'\n" % x for x in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', B + 'work/figs_parts%s.txt' % ('_zh' if '--zh' in sys.argv else ''), '-c', 'copy', out], check=True)
print('figs', NF)
