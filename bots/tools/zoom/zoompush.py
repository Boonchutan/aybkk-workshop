"""Slow zoom rhythm (Boonchu, 18 Dec 2026: 'From now we should do this', after a reel on MrBeast-style punch-ins).
On every shot of MIN seconds or longer: zoom in to PEAK over TIN s (eased), hold HOLD s, ease back to 100% over TOUT s, repeat.
Footage only: use the printed filter as the renderer's 'pre_vf', so text and figures stay still on top.
Usage:
  zoompush.py VIDEO --filter [--shots a-b,c-d | --cuts auto] [--peak 1.05 --tin 2 --hold 3 --tout 2.2 --min 4 --cx 0.5 --cy 0.45]
  zoompush.py VIDEO --preview OUT.mp4 [--start s --dur s --width 1080]   (a quick SDR check clip)
Shots are clean-frame ranges [a, b). --cuts auto finds cuts by luma change (check them: a slow fade is not found)."""
import sys, json, subprocess, argparse
import numpy as np

def probe(v):
    s = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,nb_frames,color_transfer',
                                   '-of', 'json', v], capture_output=True, text=True).stdout)['streams'][0]
    n, d = s['r_frame_rate'].split('/'); return s, float(n) / float(d), int(s['nb_frames'])

def find_cuts(v, n):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'scale=135:240:flags=area,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    Y = np.frombuffer(r, np.uint8).reshape(-1, 240, 135).astype(np.float32)
    d = np.abs(np.diff(Y, axis=0)).mean((1, 2)); med = float(np.median(d))
    return [int(i + 1) for i in np.where(d > max(12.0, 5 * med))[0]]

def shots_from(cuts, n):
    b = [0] + [c for c in cuts if 0 < c < n] + [n]; return [(b[i], b[i + 1]) for i in range(len(b) - 1)]

def zexpr(shots, fps, peak, tin, hold, tout, minlen):
    Fi, Fh, Fo = tin * fps, hold * fps, tout * fps; P = Fi + Fh + Fo; parts = []; used = []
    for a, b in shots:
        if (b - a) < minlen * fps: continue
        p = f'mod(in-1-{a},{P:.3f})'          # perspective's 'in' counts from 1; frame index = in-1
        seg = (f'if(lt({p},{Fi:.3f}),(1-cos(PI*{p}/{Fi:.3f}))/2,if(lt({p},{Fi + Fh:.3f}),1,'
               f'(1-cos(PI*(1-({p}-{Fi + Fh:.3f})/{Fo:.3f})))/2))')
        parts.append(f'between(in-1,{a},{b - 1})*{seg}'); used.append((a, b))   # fixed 18 Dec: was between(in,a,b-1), so each shot's last frame snapped to 100%
    return ('+'.join(parts) if parts else '0'), used

def build_filter(shots, fps, peak=1.05, tin=2.0, hold=3.0, tout=2.2, minlen=4.0, cx=0.5, cy=0.45):
    e, used = zexpr(shots, fps, peak, tin, hold, tout, minlen)
    if not used: return None, used
    u = f'(1-1/(1+{peak - 1:.4f}*({e})))'          # share of the frame trimmed at this frame
    x0, x1 = f'{cx}*W*{u}', f'W-{1 - cx}*W*{u}'; y0, y2 = f'{cy}*H*{u}', f'H-{1 - cy}*H*{u}'
    en = '+'.join(f'between(n,{a},{b - 1})' for a, b in used)
    esc = lambda s: s.replace(',', '\\,')
    return (f"perspective=x0='{esc(x0)}':y0='{esc(y0)}':x1='{esc(x1)}':y1='{esc(y0)}':x2='{esc(x0)}':y2='{esc(y2)}':x3='{esc(x1)}':y3='{esc(y2)}'"
            f":interpolation=cubic:sense=source:eval=frame:enable='{esc(en)}'"), used

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--filter', action='store_true'); ap.add_argument('--preview')
    ap.add_argument('--shots'); ap.add_argument('--cuts', default='auto')
    for k, v in (('peak', 1.05), ('tin', 2.0), ('hold', 3.0), ('tout', 2.2), ('min', 4.0), ('cx', 0.5), ('cy', 0.45), ('start', 0.0), ('dur', 0.0)): ap.add_argument('--' + k, type=float, default=v)
    ap.add_argument('--width', type=int, default=1080); A = ap.parse_args()
    st, fps, n = probe(A.video)
    shots = [tuple(int(x) for x in s.split('-')) for s in A.shots.split(',')] if A.shots else shots_from(find_cuts(A.video, n), n)
    vf, used = build_filter(shots, fps, A.peak, A.tin, A.hold, A.tout, A.min, A.cx, A.cy)
    print('fps', fps, 'frames', n, 'shots', shots, file=sys.stderr); print('zoomed shots', used, file=sys.stderr)
    if A.filter: print(vf or '')
    if A.preview:
        hdr = st.get('color_transfer') == 'arib-std-b67'
        tm = ',zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=full,format=yuv420p' if hdr else ',format=yuv420p'
        chain = (vf + ',' if vf else '') + f'scale={A.width}:-2:flags=lanczos' + tm
        cmd = ['ffmpeg', '-v', 'error', '-y', '-i', A.video, '-vf', chain]
        if A.start or A.dur: cmd += ['-ss', str(A.start)] + (['-t', str(A.dur)] if A.dur else [])
        cmd += ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', A.preview]
        print('preview rc', subprocess.run(cmd).returncode, file=sys.stderr)
