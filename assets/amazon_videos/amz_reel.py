import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
front_p, angle_p, lit, deep, out, PNAME = sys.argv[1], sys.argv[2], tuple(map(int, sys.argv[3].split(','))), tuple(map(int, sys.argv[4].split(','))), sys.argv[5], sys.argv[6]
W, H, FPS = 1080, 1350, 30
F = '/root/.fonts/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fL = lambda s: ImageFont.truetype(F + 'Barlow-Light.ttf', s)
CREAM, GOLD, MUT = (244, 236, 222), (214, 178, 108), (205, 192, 200)
FRONT, ANG = Image.open(front_p).convert('RGBA'), Image.open(angle_p).convert('RGBA')
def backdrop(cx, cy, r=900):
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - cx) / r) ** 2 + ((y - cy) / (r * 0.8)) ** 2); k = np.clip(d, 0, 1) ** 1.4
    arr = np.array(lit)[None, None] * (1 - k[..., None]) + np.array(deep)[None, None] * k[..., None]
    arr += np.random.default_rng(1).normal(0, 2.2, (H, W, 1)); return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
BG_A, BG_B, BG_C = backdrop(540, 860, 760), backdrop(540, 860, 760), backdrop(540, 640, 820)
def ease(v): v = max(0, min(1, v)); return 1 - (1 - v) ** 3
def eio(v): v = max(0, min(1, v)); return v * v * (3 - 2 * v)
def bottle(im, b, cx, base, h, sheen=None, alpha=1.0):
    w = int(b.width * h / b.height); s = b.resize((w, int(h)), Image.LANCZOS)
    if sheen is not None and 0 < sheen < 1:
        L = Image.new('L', s.size, 0); d = ImageDraw.Draw(L); bx = -200 + sheen * (w + 400)
        d.polygon([(bx, 0), (bx + 60, 0), (bx - 140, h), (bx - 200, h)], fill=90); L = L.filter(ImageFilter.GaussianBlur(20))
        L = ImageChops.multiply(L, s.getchannel('A')); s = Image.composite(Image.new('RGBA', s.size, (255, 250, 235, 255)), s, L); s.putalpha(Image.open(b.filename).convert('RGBA').resize(s.size).getchannel('A') if False else s.getchannel('A'))
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse((cx - w * 0.55, base - 26, cx + w * 0.55, base + 22), fill=int(150 * alpha))
    im.paste(Image.new('RGBA', (W, H), (18, 10, 16, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
    ref = s.transpose(Image.FLIP_TOP_BOTTOM).crop((0, 0, w, int(h * 0.28))); a = np.array(ref.getchannel('A')).astype(float)
    a *= np.linspace(0.22, 0, a.shape[0])[:, None] * alpha; ref.putalpha(Image.fromarray(a.astype(np.uint8)))
    im.alpha_composite(ref, (int(cx - w / 2), int(base + 4)))
    if alpha < 1: s.putalpha(s.getchannel('A').point(lambda v: int(v * alpha)))
    im.alpha_composite(s, (int(cx - w / 2), int(base - h)))
def spaced(d, x, y, s, font, fill, sp):
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
def lines(im, t, st, end, items, x=540):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    out = eio((t - end) / 0.6)
    for k, (kind, s, y) in enumerate(items):
        al = ease((t - st - 0.3 * k) / 0.85) * (1 - out)
        if al <= 0: continue
        dy = 26 * (1 - ease((t - st - 0.3 * k) / 0.85)) - 18 * out; A = int(255 * al)
        if kind == 'eyebrow':
            tw = sum(d.textlength(c, font=fS(34)) + 12 for c in s) - 12; spaced(d, x - tw / 2, y + dy, s, fS(34), GOLD + (A,), 12)
        elif kind == 'title': d.text((x, y + dy), s, font=fB(108), fill=CREAM + (A,), anchor='ms')
        elif kind == 'rule': d.rectangle((x - int(60 * al), y, x + int(60 * al), y + 4), fill=GOLD + (A,))
        else: d.text((x, y + dy), s, font=fL(44), fill=MUT + (A,), anchor='ms')
    im.alpha_composite(lay)
POINTS = [('No heat.', None, 'Pressed slowly, at its own pace.'),
          ('Natural aroma', '& flavour.', "The seed's own character, kept."),
          ('Single seed.', None, 'One kind of seed in every bottle.'),
          ('Settled &', 'cloth-filtered.', 'Cleaned naturally, never refined.'),
          ('No chemicals.', 'No preservatives.', 'Just the oil, as pressed.')]
T_OPEN, T_PT0, PT = 5.6, 5.9, 3.4
T_END = T_PT0 + 5 * PT
DUR = T_END + 6.0
def frame(t):
    if t < T_OPEN + 0.6:
        im = BG_A.copy(); p = t / (T_OPEN + 0.6)
        if t >= T_OPEN: im = Image.blend(BG_A, BG_B, eio((t - T_OPEN) / 0.6))
        fa = 1 - eio((t - T_OPEN) / 0.3)
        if fa > 0: bottle(im, ANG, 540, 1285, 650 * (1 + 0.04 * eio(p)), sheen=(t - 2.0) / 2.2, alpha=fa)
        if t >= T_OPEN + 0.3: bottle(im, FRONT, 540, 1285, 630 * (0.97 + 0.03 * eio((t - T_OPEN - 0.3) / 0.3)), alpha=eio((t - T_OPEN - 0.3) / 0.3))
        lines(im, t, 0.5, T_OPEN - 0.3, [('eyebrow', 'COLD-PRESSED', 250), ('title', 'Made the', 360), ('title', 'slow way.', 470), ('rule', '', 510)])
        return im
    if t < T_END + 0.6:
        im = BG_B.copy(); tt = t - T_PT0; p = tt / (5 * PT)
        fade = eio((t - T_END) / 0.6)
        if fade > 0: im = Image.blend(BG_B, BG_C, fade)
        h = 630 * (1 + 0.035 * eio(p)) * (1 - 0.05 * fade); cx = 540; base = 1285 - 165 * fade
        k = int(min(4, tt // PT)); within = tt - k * PT
        bottle(im, FRONT, cx, base, h, sheen=(within - 0.35) / 1.8)
        if t < T_END:
            d = ImageDraw.Draw(im)
            for j in range(5): d.ellipse((540 - 60 + j * 28 - 4, 228, 540 - 60 + j * 28 + 5, 237), fill=GOLD if j == k else (125, 105, 120))
            a1, a2, sub = POINTS[k]; st = T_PT0 + k * PT; en = st + PT - 0.6
            it = [('title', a1, 360)] + ([('title', a2, 468)] if a2 else []) + [('body', sub, 550 if a2 else 445)]
            lines(im, t, st + 0.1, en, it)
        return im
    im = BG_C.copy(); tt = t - T_END
    bottle(im, FRONT, 540, 1000, 640, sheen=(tt - 2.0) / 2.0)
    al = ease((tt - 1.2) / 0.9)
    if al > 0:
        WM = Image.open('/home/claude/zipin/09_Logos/wordmark_cream.png').convert('RGBA'); ww = 420; wm = WM.resize((ww, int(WM.height * ww / WM.width)), Image.LANCZOS)
        wm.putalpha(wm.getchannel('A').point(lambda v: int(v * al))); im.alpha_composite(wm, ((W - ww) // 2, int(1090 + 16 * (1 - al))))
    a2 = ease((tt - 1.9) / 0.8)
    if a2 > 0:
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); s = 'FOOD, UNTOUCHED.'; f = fS(30)
        tw = sum(d.textlength(c, font=f) + 11 for c in s) - 11; spaced(d, (W - tw) / 2, 1250, s, f, GOLD + (int(255 * a2),), 11); im.alpha_composite(lay)
    return im
WMS = Image.open('/home/claude/zipin/09_Logos/wordmark_cream.png').convert('RGBA'); _w = 170; WMS = WMS.resize((_w, int(WMS.height * _w / WMS.width)), Image.LANCZOS)
def corners(im, t):
    a = ease((t - 0.3) / 0.9) * (1 - eio((t - T_END - 0.4) / 0.8))
    if a <= 0: return
    w = WMS.copy(); w.putalpha(w.getchannel('A').point(lambda v: int(v * a * 0.92))); im.alpha_composite(w, (60, 58))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = fS(28); s_ = PNAME.upper()
    tw = sum(d.textlength(c, font=f) + 8 for c in s_) - 8; spaced(d, W - 60 - tw, 96, s_, f, (228, 214, 190, int(235 * a)), 8)
    im.alpha_composite(lay)
_frame = frame
def frame(t):
    im = _frame(t); corners(im, t); return im
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
N = int(DUR * FPS)
for i in range(N):
    f = frame(i / FPS).convert('RGB')
    if i in (60, 200, 330, N - 120, N - 1): f.save(f'/home/claude/out/_r{i}.jpg')
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('done', DUR)
