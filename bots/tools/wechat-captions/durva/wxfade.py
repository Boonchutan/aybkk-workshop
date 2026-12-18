#!/usr/bin/env python3
"""wxfade.py spec.json [--still n,n,... out.png] [--ink]
wxcap2three's block model plus WORD FADES like Instagram/Edits auto-captions: each block is laid out once (full text) and
its chunks fade in one after another (alpha = clip((k - s)/T, 0, 1) ** P, k = English frame position of the clean frame).
spec: {src, out, crf, audio, pre_vf, fade:{T, P}, kmap: [clean frame of each English frame],
       defaults:{...}, blocks:[{id, layout, f0, f1, chunks:[{upto, s}], size, ink_lx, ink_cy, ...}]}
 upto = the block text up to and including this chunk (a prefix of layout, same line breaks).
 s = English frame where the chunk's fade starts. f0/f1 = clean frames the block may show (f1 exclusive).
 ink_lx / ink_cy: left edge / vertical centre of the white fill ink of the FULL layout, as fractions of the frame.
"""
import sys, os, json, re, subprocess, io
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wxcap2three as X3
W1 = X3.W1
SS = X3.SS
items_of = X3.items_of


class FBlock(X3.Block):
    def layers(self, text):
        """(premultiplied float RGBA of the whole look, fill-only alpha) for text, at the block's own layer size."""
        b, em = self.b, self.em
        outline = Image.new('L', (self.LW, self.LH), 0)
        fill = Image.new('RGBA', (self.LW, self.LH), (0, 0, 0, 0))
        do, df = ImageDraw.Draw(outline), ImageDraw.Draw(fill)
        for i, ln in enumerate(text.split('\n')):
            pos, w = self.lines[i]
            x0 = self.pad + ((self.maxw - w) / 2 if b.get('align', 'center') == 'center' else 0)
            y0 = self.pad + i * self.lh
            for k, (kind, v, c) in enumerate(items_of(ln, self.base)):
                x, ff, _, g = pos[k]
                if kind == 't' and v != ' ':
                    do.text((x0 + x, y0), g, font=ff, fill=255, stroke_width=self.sw, stroke_fill=255)
                    df.text((x0 + x, y0), g, font=ff, fill=c + (255,))
        layer = Image.new('RGBA', (self.LW, self.LH), (0, 0, 0, 0))
        if self.sw > 0:
            ol = Image.new('RGBA', (self.LW, self.LH), W1.COL['black'] + (0,))
            ol.putalpha(outline)
            layer = Image.alpha_composite(layer, ol)
        layer = Image.alpha_composite(layer, fill)
        w, h = max(1, round(self.LW / SS)), max(1, round(self.LH / SS))
        im = np.asarray(layer.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255.0
        im[..., :3] *= im[..., 3:4]
        fa = np.asarray(fill.getchannel('A').resize((w, h), Image.LANCZOS))
        return im, fa

    def setup(self, W, H):
        full = self.b['layout']
        im, fa = self.layers(full)
        ys, xs = np.nonzero(fa > 128)
        self.ink = (xs.min(), xs.max(), ys.min(), ys.max())
        h, w = im.shape[:2]
        self.px = int(round(self.b['ink_lx'] * W - xs.min()))
        self.py = int(round(self.b['ink_cy'] * H - (ys.min() + ys.max()) / 2))
        self.R = [np.zeros_like(im)]
        for c in self.b['chunks']:
            self.R.append(self.layers(c['upto'])[0])
        self.size = (w, h)

    def frame(self, alphas):
        acc = np.zeros_like(self.R[0])
        for i, a in enumerate(alphas):
            if a > 0:
                acc += a * (self.R[i + 1] - self.R[i])
        acc = np.clip(acc, 0, 1)
        A = acc[..., 3:4]
        rgb = np.where(A > 1e-4, acc[..., :3] / np.maximum(A, 1e-4), 0)
        out = np.concatenate([rgb, A], -1)
        return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')


def load(specf):
    spec = json.load(open(specf))
    base = os.path.dirname(os.path.abspath(specf))
    src = os.path.join(base, spec['src'])
    st = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,nb_frames,pix_fmt,color_range,color_transfer', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
    W, H, N = st['width'], st['height'], int(st['nb_frames'])
    dflt = spec.get('defaults', {})
    blocks = []
    for b in spec['blocks']:
        B = FBlock({**dflt, **b}, W, H)
        B.setup(W, H)
        blocks.append(B)
    km = np.array(spec['kmap'], np.float64)            # clean frame of English frame k (content-locked)
    kpos = lambda n: float(np.interp(n, km, np.arange(len(km))))
    T, P = spec['fade']['T'], spec['fade']['P']

    def alphas(B, n):
        if not (B.b['f0'] <= n < B.b['f1']):
            return None
        k = kpos(n)
        a = [min(1.0, max(0.0, (k - c['s']) / T)) ** P for c in B.b['chunks']]
        a = [round(x, 3) for x in a]
        return a if any(x > 0 for x in a) else None
    return spec, base, src, st, W, H, N, blocks, alphas


def compose(blocks, alphas, n, W, H, cache):
    key = []
    for bi, B in enumerate(blocks):
        a = alphas(B, n)
        if a is not None:
            key.append((bi, tuple(a)))
    key = tuple(key)
    if key in cache:
        return key, cache[key]
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for bi, a in key:
        B = blocks[bi]
        canvas.alpha_composite(B.frame(a), (B.px, B.py))
    if len(cache) > 64:
        cache.clear()
    cache[key] = canvas
    return key, canvas


def main():
    spec, base, src, st, W, H, N, blocks, alphas = load(sys.argv[1])
    num, den = st['r_frame_rate'].split('/')
    cache = {}
    if '--ink' in sys.argv:
        for B in blocks:
            x0, x1, y0, y1 = B.ink
            print(B.b['id'], 'fill ink x %.4f-%.4f y %.4f-%.4f' % ((B.px + x0) / W, (B.px + x1) / W, (B.py + y0) / H, (B.py + y1) / H))
        return
    if len(sys.argv) > 2 and sys.argv[2] == '--still':
        ns = [int(x) for x in sys.argv[3].split(',')]
        tiles = []
        for n in ns:
            vf = (spec['pre_vf'] + ',' if spec.get('pre_vf') else '') + f"select='eq(n,{n})'"
            p = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', vf, '-vsync', '0', '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
            bg = Image.open(io.BytesIO(p)).convert('RGBA')
            _, ov = compose(blocks, alphas, n, W, H, cache)
            tiles.append(Image.alpha_composite(bg, ov).convert('RGB'))
        S = Image.new('RGB', (W * len(tiles), H))
        for i, t in enumerate(tiles):
            S.paste(t, (i * W, 0))
        S.save(sys.argv[4])
        return
    out = os.path.join(base, spec['out'])
    au = spec.get('audio')
    if not au:
        AUD = ['-map', '0:a?', '-c:a', 'copy']
    else:
        AUD = ['-map', '0:a?', '-af', f"volume={au['gain_db']}dB,alimiter=limit={au.get('limit', 0.84)}:level=false:attack=5:release=80", '-c:a', 'aac', '-b:a', '256k']
    inputs = ['-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', f'{num}/{den}', '-i', '-']
    PRE = spec.get('pre_vf') or 'null'
    full = st.get('color_range') == 'pc' or st.get('pix_fmt', '').startswith('yuvj')
    pixfmt = 'yuvj420p' if full else 'yuv420p'
    fc = f"[0:v]{PRE}[b0];[1:v]scale=out_color_matrix=bt709:out_range={'full' if full else 'limited'},format=yuva420p[ov];[b0][ov]overlay=0:0:format=yuv420:eof_action=pass,format={pixfmt}[v]"
    VID = ['-c:v', 'libx264', '-preset', 'slow', '-crf', str(spec.get('crf', 14)), '-profile:v', 'high',
           '-color_range', 'pc' if full else 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
    cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', fc, '-map', '[v]'] + AUD + VID + ['-r', f'{num}/{den}', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last_key, last_bytes = None, None
    for n in range(N):
        key, canvas = compose(blocks, alphas, n, W, H, cache)
        if key != last_key:
            last_bytes = canvas.tobytes()
            last_key = key
        p.stdin.write(last_bytes)
    p.stdin.close()
    print('encoded', out, 'rc', p.wait(), 'frames', N)


if __name__ == '__main__':
    main()
