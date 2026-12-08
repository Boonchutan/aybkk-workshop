import sys, subprocess, numpy as np
def rd(f, W=90, H=160):
    r = subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}:flags=area,format=gray','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,H,W).astype(np.float32)
for f, fps in ((sys.argv[1], 24), (sys.argv[2], 30)):
    A = rd(f); A = A[:, 40:, :]   # skip the caption rows at the top
    d = np.abs(np.diff(A, axis=0)).mean((1, 2))
    med = np.median(d)
    print('==', f, 'median diff', round(float(med), 2))
    for i in np.where(d > max(12, 4 * med))[0]:
        print(f'  cut before frame {i+1}  t={(i+1)/fps:.4f}s  diff {d[i]:.1f}')
    np.save(f + '.diff.npy', d)
