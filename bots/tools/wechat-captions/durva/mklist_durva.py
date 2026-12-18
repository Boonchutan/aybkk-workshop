"""Caption list (markdown) for the Durvasana ZH file: block on/off and each chunk's fade, in seconds of the final file (30 fps)."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wxfade as F
spec, base, src, st, W, H, N, blocks, alphas = F.load(sys.argv[1])
T, P = spec['fade']['T'], spec['fade']['P']
km = np.array(spec['kmap'])
c_of = lambda k: float(np.interp(k, np.arange(len(km)), km))
L = ['# xiaoma Durva ZH: Chinese caption list', '',
     'File: `xiaoma Durva ZH.mp4` (2160x3840, 30 fps, 1022 frames, 34.07 s). Times are seconds in this file; frames are its 30 fps frames.',
     'Look: Edits-style auto captions like the English post: white Chiron GoRound TC Black, thin black outline, no box, left-aligned at x 0.2925,',
     'each block centred at y 0.2807 (one-line blocks sit half a line lower than line 1 of two-line blocks). Each Chinese chunk fades in (0.21 s) with the English word it belongs to.', '',
     '| # | On - off (s) | Chinese (line break = /) | English on the post | Chunk fade-ins (s, chunk @ English word) |', '|---|---|---|---|---|']
for i, B in enumerate(blocks):
    on = next(n for n in range(N) if alphas(B, n) is not None)
    off = B.b['f1']
    ch = ', '.join(f"{c_of(c['s'] + T * 0.5 ** (1 / P)) / 30:.2f} {c['upto'].replace(chr(10), '')[len(B.b['chunks'][j - 1]['upto'].replace(chr(10), '')) if j else 0:]} @{c['en']}" for j, c in enumerate(B.b['chunks']))
    L.append(f"| {B.b['id']} | {on / 30:.2f} - {off / 30:.2f} (frames {on}-{off - 1}) | {B.b['layout'].replace(chr(10), ' / ')} | {B.b['en']} | {ch} |")
L += ['', 'Notes:',
      '- B5 stays on through the English one-word flash "depth." (English 12.79-12.88 s, 3 frames at 24 fps, after a 3-frame gap): the Chinese sentence already ends on 更深的体式, so the flash is not copied and B5 turns off when the flash ends.',
      '- English typo "the asana become yours" is translated as spoken ("becomes yours").',
      '- No title, sticker or URL in the English post; none added.']
open(sys.argv[2], 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
