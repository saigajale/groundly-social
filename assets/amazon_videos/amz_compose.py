import sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
oil, frames, photo_path, box, name, line, out = sys.argv[1], sys.argv[2], sys.argv[3], tuple(map(int, sys.argv[4].split(','))), sys.argv[5], sys.argv[6], sys.argv[7]
W, H, FPS = 1920, 1080, 30
F = '/root/.fonts/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
BROWN, GOLD, CREAMC = (58, 29, 21), (160, 120, 47), (244, 236, 222)
first = Image.open(f'{frames}/f0000.png').convert('RGB'); PANEL = first.getpixel((5, 540))
N_ANIM = len([1 for _ in range(10000) if __import__('os').path.exists(f'{frames}/f{_:04d}.png')])
ph = Image.open(photo_path).convert('RGB').crop(box)
import numpy as _np
_a = _np.array(ph).astype(float); _e = _np.concatenate([_a[:20].reshape(-1,3), _a[-20:].reshape(-1,3), _a[:, :20].reshape(-1,3), _a[:, -20:].reshape(-1,3)])
PBG = tuple(int(v) for v in _e.mean(0))
def feather(im, r=90):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle((r, r, im.width - r, im.height - r), fill=255)
    return m.filter(ImageFilter.GaussianBlur(r / 2))
def spaced(d, xy, s, font, fill, sp, anchor='l'):
    x, y = xy
    tw = sum(d.textlength(c, font=font) + sp for c in s) - sp
    if anchor == 'm': x -= tw / 2
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
def ease(v): v = max(0, min(1, v)); return 1 - (1 - v) ** 3
def eio(v): v = max(0, min(1, v)); return v * v * (3 - 2 * v)
def a_(t, st, du=0.6): return ease((t - st) / du)
WM = Image.open('/home/claude/zipin/09_Logos/wordmark_cream.png').convert('RGBA')
T1, T2 = 5.0, 5.0 + N_ANIM / FPS          # intro end, animation end
DUR = T2 + 6.5
def txt(img, t, st, xy, s, font, fill, rise=24, anchor='ls'):
    a = a_(t, st)
    if a <= 0: return
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((xy[0], xy[1] + rise * (1 - a)), s, font=font, fill=fill + (int(255 * a),), anchor=anchor)
    img.alpha_composite(lay)
def intro(t):
    im = Image.new('RGBA', (W, H), PBG + (255,))
    z = 1.0 + 0.05 * (t / T1); h = int(1000 * z); w = int(ph.width * h / ph.height)
    p = ph.resize((w, h), Image.LANCZOS); im.paste(p, (560 - w // 2, 540 - h // 2), feather(p))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = a_(t, 0.6)
    if a > 0: spaced(d, (1000, 400 + 20 * (1 - a)), 'COLD-PRESSED', fS(40), GOLD + (int(255 * a),), 10)
    im.alpha_composite(lay)
    txt(im, t, 1.0, (995, 540), name, fB(124), BROWN)
    a = a_(t, 1.6)
    if a > 0: ImageDraw.Draw(im).rectangle((1000, 580, 1000 + int(120 * a), 586), fill=GOLD)
    txt(im, t, 1.9, (1000, 660), line, fR(42), (90, 62, 50))
    # wipe to the animation panel
    wp = eio((t - 4.4) / 0.6)
    if wp > 0: ImageDraw.Draw(im).rectangle((W - int(W * wp), 0, W, H), fill=PANEL)
    return im
def anim(i):
    im = Image.new('RGBA', (W, H), PANEL + (255,))
    im.paste(Image.open(f'{frames}/f{i:04d}.png').convert('RGB'), ((W - 1466) // 2, 0)); return im
def outro(t):
    tt = t - T2
    im = Image.new('RGBA', (W, H), PANEL + (255,))
    # cream window with the real bottle, sliding in
    sx = int(400 * (1 - eio(tt / 0.8)))
    win = Image.new('RGB', (720, 920), PBG); h = 860; w = int(ph.width * h / ph.height); p = ph.resize((w, h), Image.LANCZOS)
    win.paste(p, ((720 - w) // 2, 30), feather(p, 40))
    m = Image.new('L', win.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 719, 919), 28, fill=255)
    im.paste(win, (1080 + sx, 80), m)
    a = a_(tt, 0.5)
    if a > 0:
        ww = 560; wm = WM.resize((ww, int(WM.height * ww / WM.width)), Image.LANCZOS)
        wm.putalpha(wm.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(wm, (140, int(330 + 20 * (1 - a))))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = a_(tt, 0.9)
    if a > 0: spaced(d, (145, 560), 'FOOD, UNTOUCHED.', fS(40), (201, 168, 119, int(255 * a)), 12)
    im.alpha_composite(lay)
    txt(im, tt, 1.3, (140, 700), f'{name}', fB(84), CREAMC)
    txt(im, tt, 1.6, (142, 770), 'Cold-pressed  ·  1 L  ·  Nothing added', fR(40), (215, 200, 185))
    return im
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    t = i / FPS
    f = intro(t) if t < T1 else (anim(i - int(T1 * FPS)) if t < T2 else outro(t))
    f = f.convert('RGB')
    if i in (60, 140, 400, int(DUR * FPS) - 1): f.save(f'/home/claude/out/_amz{i}.jpg')
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('done', DUR)
