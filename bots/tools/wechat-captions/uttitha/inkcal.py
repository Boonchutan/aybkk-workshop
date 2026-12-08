"""inkcal: measure where wxcap2 puts the ink of a block relative to the layer centre (output-frame px)."""
import sys, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/reel3/tools')
import wxcap2r3 as X

def ink(b, W, H, text=None):
    bb = dict(b); bb['stroke'] = 0; bb['shadow'] = None; bb.pop('box', None); bb['cy'] = 0.5
    if text is not None: bb['layout'] = text
    B = X.Block(bb, W, H)
    im, px, py = B.render(bb['layout'])
    a = np.asarray(im)[..., 3] > 100
    rows = np.where(a.any(1))[0]; cols = np.where(a.any(0))[0]
    lc = py + im.height / 2.0
    # per line bands
    prof = a.any(1); bands = []; s = None
    for i, v in enumerate(prof):
        if v and s is None: s = i
        if not v and s is not None: bands.append((s + py, i - 1 + py)); s = None
    if s is not None: bands.append((s + py, len(prof) - 1 + py))
    return {'top': rows.min() + py, 'bot': rows.max() + py, 'x0': cols.min() + px, 'x1': cols.max() + px, 'layer_c': lc, 'bands': bands, 'maxw': B.maxw / X.SS}
