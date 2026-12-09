import sys, json, subprocess, numpy as np
ref, clean, out = sys.argv[1:4]
W, H = 90, 160
def rd(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W).astype(np.float32)
A, B = rd(ref), rd(clean)
rows = np.ones(H, bool); rows[:int(0.08*H)] = False; rows[int(0.43*H):int(0.58*H)] = False
def feat(X):
    X = X[:, rows, :].reshape(len(X), -1); X = X - X.mean(1, keepdims=True); return X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-6)
a, b = feat(A), feat(B)
C = 1 - a @ b.T                      # cost, ref x clean
n, m = C.shape
INF = 1e9; Dp = np.full((n, m), INF); P = np.zeros((n, m), np.int8)
Dp[0] = C[0]
for i in range(1, n):                # each ref frame maps to one clean frame, clean index strictly increases by 1..4
    best = np.full(m, INF); arg = np.zeros(m, np.int64)
    for s in (1, 2, 3, 4, 5, 6):
        prev = np.full(m, INF); prev[s:] = Dp[i-1, :-s]
        upd = prev < best; best[upd] = prev[upd]; arg[upd] = s
    Dp[i] = best + C[i]; P[i] = arg
j = int(np.argmin(Dp[-1])); path = [j]
for i in range(n-1, 0, -1):
    j -= int(P[i, j]); path.append(j)
path = path[::-1]
cost = [float(C[i, path[i]]) for i in range(n)]
json.dump({'map': [int(x) for x in path], 'cost': cost}, open(out, 'w'))
step = np.diff(path)
print('ref', n, 'clean', m, 'first', path[0], 'last', path[-1], 'mean cost', round(float(np.mean(cost)), 4), 'max', round(max(cost), 4))
# segments of constant step (speed)
seg = []; s0 = 0
for i in range(1, len(step)+1):
    if i == len(step) or abs(np.mean(step[max(s0,i-6):i]) - 1.25) > 0.4 and (i - s0) > 0:
        pass
win = 12
sp = np.convolve(step, np.ones(win)/win, mode='same')
for i in range(0, n-1, 12): print(f'ref {i:4d} ({i/24:5.2f}s) -> clean {path[i]:4d} ({path[i]/30:5.2f}s) speed {sp[i]/1.25:4.2f} cost {cost[i]:.3f}')
