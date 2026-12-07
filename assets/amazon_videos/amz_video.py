import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
front_p, fbox, angle_p, abox, out = sys.argv[1], tuple(map(int, sys.argv[2].split(','))), sys.argv[3], tuple(map(int, sys.argv[4].split(','))), sys.argv[5]
W, H, FPS = 1920, 1080, 30
F = '/root/.fonts/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
BROWN, GOLD, MUTED, CARD = (58, 29, 21), (160, 120, 47), (106, 74, 58), (232, 220, 196)
front = Image.open(front_p).convert('RGB').crop(fbox)
a = np.array(front).astype(float); BG = tuple(int(v) for v in np.concatenate([a[:15].reshape(-1, 3), a[:, :15].reshape(-1, 3), a[:, -15:].reshape(-1, 3)]).mean(0))
ang = Image.open(angle_p).convert('RGB').crop(abox)
ang = ImageChops.multiply(ang, Image.new('RGB', ang.size, BG))           # white studio background -> the same cream
def feather(im, inset, blur):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle((inset, inset, im.width - inset, im.height - inset), fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur))
FM, AM = feather(front, 70, 45), feather(ang, 70, 45)
def ease(v): v = max(0, min(1, v)); return 1 - (1 - v) ** 3
def eio(v): v = max(0, min(1, v)); return v * v * (3 - 2 * v)
def place(im, src, mask, cx, cy, h):
    w = int(src.width * h / src.height); s = src.resize((w, int(h)), Image.LANCZOS); m = mask.resize(s.size, Image.LANCZOS)
    im.paste(s, (int(cx - w / 2), int(cy - h / 2)), m)
def spaced(d, x, y, s, font, fill, sp):
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
def block(im, t, st, items, x=1040):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, (kind, s, y) in enumerate(items):
        al = ease((t - st - 0.3 * k) / 0.6)
        if al <= 0: continue
        dy, A = 22 * (1 - al), int(255 * al)
        if kind == 'eyebrow': spaced(d, x, y + dy, s, fS(40), GOLD + (A,), 11)
        elif kind == 'title':
            fs = 116
            while d.textlength(s, font=fB(fs)) > 800: fs -= 4
            d.text((x - 4, y + dy), s, font=fB(fs), fill=BROWN + (A,), anchor='ls')
        elif kind == 'rule': d.rectangle((x, y, x + int(130 * al), y + 6), fill=GOLD + (A,))
        else: d.text((x, y + dy), s, font=fR(44), fill=MUTED + (A,), anchor='ls')
    im.alpha_composite(lay)
# ---- icons for the four points (drawn once) ----
def icon(kind, size=110):
    S = 4; im = Image.new('RGBA', (size * S, size * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size * S / 2; w = 5 * S
    d.ellipse((w, w, size * S - w, size * S - w), outline=BROWN, width=w)
    def L(pts): d.line([(c + x * S, c + y * S) for x, y in pts], fill=BROWN, width=w, joint='curve')
    if kind == 'seed':
        d.ellipse((c - 16 * S, c - 24 * S, c + 16 * S, c + 24 * S), outline=BROWN, width=w); L([(0, -14), (0, 14)])
    elif kind == 'noheat':
        L([(0, -24), (-12, -4), (-14, 8), (-8, 20), (0, 24), (8, 20), (14, 8), (12, -4), (0, -24)]); L([(-24, 24), (24, -24)])
    elif kind == 'cloth':
        L([(-24, -16), (24, -16), (4, 10), (4, 22), (-4, 22), (-4, 10), (-24, -16)])
        for x in (-12, 0, 12): L([(x, -16), (x * 0.4, 6)])
    else:
        L([(-6, -24), (-6, -6), (-20, 18), (20, 18), (6, -6), (6, -24)]); L([(-10, -24), (10, -24)]); L([(-24, 24), (24, -24)])
    return im.resize((size, size), Image.LANCZOS)
POINTS = [('seed', 'Single seed', 'One kind of seed in every bottle'),
          ('noheat', 'Slow-pressed, no heat', 'Cold-pressed at its own pace'),
          ('cloth', 'Settled & cloth-filtered', 'Cleaned naturally, never refined'),
          ('nochem', 'No chemicals, no preservatives', 'Just the oil, as pressed')]
ICONS = {k: icon(k) for k, _, _ in POINTS}
def card(kind, t1, t2):
    cw, ch = 560, 170; im = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, cw - 1, ch - 1), 24, fill=CARD)
    im.alpha_composite(ICONS[kind], (28, (ch - 110) // 2))
    fs = 46
    while d.textlength(t1, font=fB(fs)) > cw - 175: fs -= 2
    d.text((160, 78), t1, font=fB(fs), fill=BROWN, anchor='ls'); d.text((160, 122), t2, font=fR(28), fill=MUTED, anchor='ls')
    return im
CARDS = [card(*p) for p in POINTS]
WM = Image.open('/home/claude/zipin/09_Logos/wordmark_brown.png').convert('RGBA')
# ---- scenes ----
def s1(t):
    im = Image.new('RGBA', (W, H), BG + (255,)); place(im, front, FM, 560, 540, 1000 * (1.06 - 0.06 * eio(t / 4.5)))
    block(im, t, 0.5, [('eyebrow', 'COLD-PRESSED', 430), ('title', 'Made the slow way.', 560), ('rule', '', 600)]); return im
def s2(t):
    tt = t - 4.5; im = Image.new('RGBA', (W, H), BG + (255,)); place(im, ang, AM, 560 + 30 * eio(tt / 5), 545, 1020 * (1.0 + 0.05 * eio(tt / 5)))
    block(im, tt, 0.4, [('title', 'Pressed slowly.', 470), ('title', 'Never heated.', 590), ('body', "So the seed's natural flavour and", 690), ('body', 'aroma stay in the oil.', 750)]); return im
def s3(t):
    tt = t - 9.5; im = Image.new('RGBA', (W, H), BG + (255,)); place(im, front, FM, 960, 540, 1000)
    pos = [(90, 190), (90, 650), (1270, 190), (1270, 650)]
    tg = [(850, 440), (850, 800), (1070, 440), (1070, 800)]
    for k, (cd, (x, y), g) in enumerate(zip(CARDS, pos, tg)):
        al = ease((tt - 0.5 - 1.2 * k) / 0.6)
        if al <= 0: continue
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        sx = x + (560 if x < 960 else 0); sy = y + 85
        ex, ey = sx + (g[0] - sx) * al, sy + (g[1] - sy) * al
        d.line([(sx, sy), (ex, ey)], fill=GOLD + (int(255 * al),), width=4)
        if al > 0.95: d.ellipse((g[0] - 9, g[1] - 9, g[0] + 9, g[1] + 9), fill=GOLD + (255,))
        im.alpha_composite(lay)
        c2 = cd.copy(); c2.putalpha(cd.getchannel('A').point(lambda v: int(v * al)))
        im.alpha_composite(c2, (x, int(y + 24 * (1 - al))))
    return im
def s4(t):
    tt = t - 19.0; im = Image.new('RGBA', (W, H), BG + (255,))
    al = ease(tt / 0.7)
    ww = 640; wm = WM.resize((ww, int(WM.height * ww / WM.width)), Image.LANCZOS); wm.putalpha(wm.getchannel('A').point(lambda v: int(v * al)))
    im.alpha_composite(wm, ((W - ww) // 2, int(400 + 20 * (1 - al))))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a2 = ease((tt - 0.5) / 0.6)
    if a2 > 0:
        s = 'FOOD, UNTOUCHED.'; f = fS(44); tw = sum(d.textlength(c, font=f) + 12 for c in s) - 12
        spaced(d, (W - tw) / 2, 640, s, f, GOLD + (int(255 * a2),), 12)
    im.alpha_composite(lay); return im
SC = [(0, s1), (4.5, s2), (9.5, s3), (19.0, s4)]; DUR = 23.0
def frame(t):
    f = None
    for st, fn in SC:
        if t >= st: f = fn
    return f(t)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
N = int(DUR * FPS)
for i in range(N):
    t = i / FPS; f = frame(t).convert('RGB')
    for c in (4.5, 9.5, 19.0):
        if c <= t < c + 0.5: f = Image.blend(frame(c - 0.01).convert('RGB'), f, eio((t - c) / 0.5))
    if i in (100, 230, 520, 660): f.save(f'/home/claude/out/_v{i}.jpg')
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('done')
