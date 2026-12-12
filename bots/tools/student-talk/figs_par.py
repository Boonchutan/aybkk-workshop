"""figs_par.py overlay.json out.mov [N]: render figs.py frames in N parallel chunks, then join them (same codec, stream copy)."""
import sys, os, json, subprocess
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
ov, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 3
tot = round(json.load(open(ov))['duration'] * 30); step = -(-tot // N)
code = ("import sys,runpy;A=sys.argv[1:];sys.argv=['figs.py'];sys.path.insert(0,%r);" % (B + 'scripts') + "g=runpy.run_path(%r,run_name='lib');import json,subprocess;"
        "P=json.load(open(%r));i0,i1,o=int(A[0]),int(A[1]),A[2];W,H=g['W'],g['H'];"
        "p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','30','-i','-','-c:v','qtrle',o],stdin=subprocess.PIPE)\n"
        "for i in range(i0,i1): p.stdin.write(g['render'](i/30,P).tobytes())\n"
        "p.stdin.close();p.wait()") % (B + 'scripts/figs.py', ov)
procs, parts = [], []
for k in range(N):
    i0, i1 = k * step, min(tot, (k + 1) * step); part = B + 'work/figs_part%d.mov' % k; parts.append(part)
    procs.append(subprocess.Popen(['python3', '-I', '-c', code, str(i0), str(i1), part]))
for p in procs: assert p.wait() == 0
lst = B + 'work/figs_parts.txt'; open(lst, 'w').write(''.join("file '%s'\n" % x for x in parts))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
print('frames', tot, 'chunks', N)
