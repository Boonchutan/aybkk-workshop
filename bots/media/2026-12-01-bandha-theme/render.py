"""Bandha month-theme video, 4:5 (1080x1350) for the IG carousel, or 9:16 with --tall.
Title header for the whole video, EN caption with a short Thai line under it, soft dark band at the bottom."""
import json, subprocess, sys, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
FF = imageio_ffmpeg.get_ffmpeg_exe()
D = '/tmp/claude-0/-home-user-aybkk-workshop/5fef75e8-f96a-51ec-a2b6-837dec39c8e1/scratchpad/bandha/'
TALL = '--tall' in sys.argv
W, H = (1080, 1920) if TALL else (1080, 1350)
FPS, DUR = 30, 40.68; N = int(DUR * FPS)
TM = open(D + 'work/tm.txt').read().strip()
TITLE = 'Bandha, once you learn it, you can never unlearn it.'
CAPS = json.load(open(D + 'scripts/caps.json'))
def mont(size, wg=800):
    f = ImageFont.truetype(D + 'fonts/Montserrat.ttf', size); f.set_variation_by_axes([wg]); return f
def thai(size, wg=700):
    f = ImageFont.truetype(D + 'fonts/notothai-th.ttf', size); f.set_variation_by_axes([wg]); return f
THCMAP = TTFont(D + 'fonts/notothai-th.ttf').getBestCmap()
def runs(text):
    out = []
    for ch in text:
        k = 'th' if (ord(ch) in THCMAP and not ch.isascii()) or ch == ' ' and out and out[-1][0] == 'th' else 'la'
        if out and out[-1][0] == k: out[-1][1] += ch
        else: out.append([k, ch])
    return out
def mixlen(text, fth, fla): return sum((fth if k == 'th' else fla).getlength(s) for k, s in runs(text))
def mixdraw(d, x, y, text, fth, fla, fill):
    for k, s in runs(text):
        f = fth if k == 'th' else fla
        d.text((x, y + (0 if k == 'th' else int(fth.size * 0.12))), s, font=f, fill=fill); x += f.getlength(s)
def wrap(text, measure, maxw):
    if measure(text) <= maxw: return [text]
    ws = text.split(' '); best = None
    for k in range(1, len(ws)):
        a, b = ' '.join(ws[:k]), ' '.join(ws[k:]); m = max(measure(a), measure(b))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]
def title_png():
    f = mont(46, 800); lines = wrap(TITLE, f.getlength, 900); lh = 58
    bw = int(max(f.getlength(l) for l in lines) + 56); bh = lh * len(lines) + 30
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y0 = 40 if not TALL else 150; x0 = (W - bw) // 2
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 16, fill=(255, 255, 255, 140))
    for i, l in enumerate(lines): d.text(((W - f.getlength(l)) / 2, y0 + 14 + i * lh), l, font=f, fill=(0, 0, 0, 255))
    # soft dark band at the bottom so white captions read over the light floor
    band = Image.new('L', (1, 400)); band.putdata([int(150 * (i / 399) ** 1.6) for i in range(400)])
    g = Image.new('RGBA', (W, 400), (0, 0, 0, 255)); g.putalpha(band.resize((W, 400)))
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0)); base.alpha_composite(g, (0, H - 400 - (0 if not TALL else 230)))
    base.alpha_composite(im); base.save(D + 'work/overlay%s.png' % ('_tall' if TALL else '')); return lines

SW_H = 130
def swipe_frame(t):
    """Pill under the title: 'Swipe -> for December schedule' + Thai, the arrow nudges right every second."""
    fe = mont(38, 800); ft = thai(30, 700); fl = mont(26, 700)
    en, th = 'Swipe', 'for December schedule'; tht = 'ปัด ดูตารางเดือนธันวาคม'
    aw = 64; gap = 14
    w1 = fe.getlength(en) + gap + aw + gap + fe.getlength(th)
    w = int(max(w1, mixlen(tht, ft, fl)) + 60); h = 112
    im = Image.new('RGBA', (W, SW_H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0 = (W - w) // 2; y0 = 8
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 22, fill=(25, 18, 22, 185))
    x = (W - w1) / 2; y = y0 + 10
    d.text((x, y), en, font=fe, fill=(255, 255, 255, 255)); x += fe.getlength(en) + gap
    k = (t % 1.0); nud = 10 * (1 - abs(2 * k - 1)) if k < 1 else 0
    ax = x + nud; ay = y + 24
    gold = (224, 181, 43, 255)
    d.line((ax, ay, ax + aw - 14, ay), fill=gold, width=7)
    d.polygon([(ax + aw, ay), (ax + aw - 22, ay - 15), (ax + aw - 22, ay + 15)], fill=gold)
    x += aw + gap
    d.text((x, y), th, font=fe, fill=(255, 255, 255, 255))
    mixdraw(d, (W - mixlen(tht, ft, fl)) / 2, y0 + 58, tht, ft, fl, (255, 236, 190, 255))
    return im
cache = {}
def card(i):
    if i in cache: return cache[i]
    a, b, en, th = CAPS[i]; fe = mont(50, 800); ft = thai(40, 700); fl = mont(34, 700)
    el = wrap(en, fe.getlength, 960); tl = wrap(th, lambda s: mixlen(s, ft, fl), 980)
    txt = Image.new('RGBA', (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
    hgt = len(el) * 62 + 12 + len(tl) * 56; y = 420 - 20 - hgt
    for l in el: d.text(((W - fe.getlength(l)) / 2, y), l, font=fe, fill=(255, 255, 255, 255)); y += 62
    y += 12
    for l in tl: mixdraw(d, (W - mixlen(l, ft, fl)) / 2, y, l, ft, fl, (255, 236, 190, 255)); y += 56
    al = txt.getchannel('A')
    sh = Image.new('RGBA', (W, 420), (0, 0, 0, 0)); sh.paste((0, 0, 0, 210), mask=al.filter(ImageFilter.MaxFilter(5))); sh = sh.filter(ImageFilter.GaussianBlur(6))
    out = Image.alpha_composite(sh, txt); cache[i] = out; return out
def main():
    lines = title_png()
    capy = H - 420 - (30 if not TALL else 260)
    p = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x420', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle',
                          D + 'work/caps%s.mov' % ('_tall' if TALL else '')], stdin=subprocess.PIPE)
    blank = Image.new('RGBA', (W, 420), (0, 0, 0, 0))
    for n in range(N):
        t = n / FPS; cur = [k for k, c in enumerate(CAPS) if c[0] <= t < c[1]]
        if not cur: p.stdin.write(blank.tobytes()); continue
        k = cur[0]; a, b = CAPS[k][0], CAPS[k][1]; im = card(k)
        al = min(1.0, (t - a) / 0.15) if k > 0 else 1.0
        if k < len(CAPS) - 1: al = min(al, (b - t) / 0.15)
        if al < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v, al=al: int(v * max(al, 0))))
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    q = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{SW_H}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle',
                          D + 'work/swipe%s.mov' % ('_tall' if TALL else '')], stdin=subprocess.PIPE)
    fr = {}
    for n in range(N):
        t = n / FPS; key = round((t % 1.0) * FPS)
        if key not in fr: fr[key] = swipe_frame(t).tobytes()
        q.stdin.write(fr[key])
    q.stdin.close(); q.wait()
    if TALL: crop = 'crop=2160:3840:0:0'
    else: crop = "crop=2160:2700:0:'if(lt(t,7),576,if(lt(t,9),576+(730-576)*(t-7)/2,730))'"
    out = D + ('work/bandha_tall.mp4' if TALL else 'work/bandha_45.mp4')
    subprocess.run([FF, '-loglevel', 'error', '-y', '-i', D + 'src/IMG_8177.MOV', '-loop', '1', '-i', D + 'work/overlay%s.png' % ('_tall' if TALL else ''),
                    '-i', D + 'work/caps%s.mov' % ('_tall' if TALL else ''), '-i', D + 'work/swipe%s.mov' % ('_tall' if TALL else ''), '-filter_complex',
                    f'[0:v]{TM},{crop},scale={W}:{H}:flags=lanczos,fps={FPS}[v];[v][1:v]overlay=0:0[v1];[v1][2:v]overlay=0:{capy}:eof_action=pass[v2];[v2][3:v]overlay=0:{180 if not TALL else 290}:eof_action=pass,format=yuv420p[vo];'
                    '[0:2]highpass=f=60,loudnorm=I=-24:TP=-3:LRA=11[ao]',
                    '-map', '[vo]', '-map', '[ao]', '-t', f'{DUR:.2f}', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-r', str(FPS),
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    '-movflags', '+faststart', out], check=True)
    print('done', out, 'title lines', lines)
if __name__ == '__main__':
    main()
