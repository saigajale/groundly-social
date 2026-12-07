import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1920, 1080, 30
F = '/root/.fonts/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
BROWN, GOLD, MUTED = (58, 29, 21), (160, 120, 47), (106, 74, 58)
Z = '/home/claude/zipin/'
front = Image.open(Z + '05_Bottle_posts/08_White_Sesame_Oil_bottle.png').convert('RGB').crop((500, 292, 1500, 2330))
studio = Image.open(Z + '03_Bottle_photos/Range_four_bottles/Groundly_range_studio.jpg').convert('RGB')
page = Image.open(Z + '01_Amazon_and_brand_pages/02_White_Sesame_Oil.png').convert('RGB')
a = np.array(front).astype(float); BG = tuple(int(v) for v in np.concatenate([a[:20].reshape(-1, 3), a[:, :20].reshape(-1, 3)]).mean(0))
TILEBG = page.getpixel((140, 1440))
PAD = 600
fpad = Image.new('RGB', (front.width + 2 * PAD, front.height + 2 * PAD), BG); fpad.paste(front, (PAD, PAD))
_fm = Image.new('L', front.size, 0); ImageDraw.Draw(_fm).rectangle((120, 110, front.width - 120, front.height - 110), fill=255)
fpad.paste(front, (PAD, PAD), _fm.filter(ImageFilter.GaussianBlur(55)))
def fb(b): return tuple(v + PAD for v in b)
tiles = [page.crop((40 + x0, 1380 + 70, 40 + x1, 1380 + 245)) for x0, x1 in [(120, 545), (545, 970), (968, 1392), (1392, 1820)]]
def ease(v): v = max(0, min(1, v)); return 1 - (1 - v) ** 3
def eio(v): v = max(0, min(1, v)); return v * v * (3 - 2 * v)
def kb(src, box0, box1, p, size):
    b = [box0[k] + (box1[k] - box0[k]) * eio(p) for k in range(4)]
    return src.crop(tuple(int(v) for v in b)).resize(size, Image.LANCZOS)
def window(im, pic, x, y, r=30):
    m = Image.new('L', pic.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pic.width - 1, pic.height - 1), r, fill=255); im.paste(pic, (x, y), m)
def spaced(d, x, y, s, font, fill, sp):
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
def text_block(im, t, st, lines):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, (kind, s, y) in enumerate(lines):
        al = ease((t - st - 0.25 * k) / 0.6)
        if al <= 0: continue
        dy = 22 * (1 - al); A = int(255 * al)
        if kind == 'eyebrow': spaced(d, 1060, y + dy, s, fS(38), GOLD + (A,), 10)
        elif kind == 'title':
            fs_ = 104
            while d.textlength(s, font=fB(fs_)) > 780: fs_ -= 4
            d.text((1056, y + dy), s, font=fB(fs_), fill=BROWN + (A,), anchor='ls')
        elif kind == 'rule': d.rectangle((1060, y, 1060 + int(120 * al), y + 6), fill=GOLD + (A,))
        else:
            fr_ = 42
            while d.textlength(s, font=fR(fr_)) > 790: fr_ -= 2
            d.text((1060, y + dy), s, font=fR(fr_), fill=MUTED + (A,), anchor='ls')
    im.alpha_composite(lay)
WIN = (860, 940)
def scene_window(t, st, dur, src, b0, b1, lines):
    im = Image.new('RGBA', (W, H), BG + (255,))
    window(im, kb(src, b0, b1, (t - st) / dur, WIN).convert('RGBA'), 120, 70)
    text_block(im, t, st + 0.3, lines); return im
fw, fh = front.size
# boxes keep the window's 860:940 aspect
def ab(cx, cy, w): h = w * WIN[1] / WIN[0]; return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
S = [
 (0.0, 4.5, lambda t: scene_window(t, 0.0, 4.5, fpad, fb(ab(500, 1000, 1350)), fb(ab(500, 1000, 1700)), [
     ('eyebrow', 'COLD-PRESSED', 400), ('title', 'White Sesame Oil', 520), ('rule', '', 560), ('body', 'Only white sesame seeds, pressed into oil.', 640)])),
 (4.5, 3.8, lambda t: scene_window(t, 4.5, 3.8, studio, ab(720, 560, 500), ab(720, 700, 460), [
     ('eyebrow', 'LOOK CLOSER', 430), ('title', 'Real seed. Real colour.', 550), ('body', 'The golden colour comes straight from the seed.', 630)])),
 (8.3, 3.8, lambda t: scene_window(t, 8.3, 3.8, fpad, fb(ab(490, 1330, 560)), fb(ab(490, 1300, 480)), [
     ('eyebrow', 'ON THE LABEL', 430), ('title', 'One seed. Nothing else.', 550), ('body', 'Only white sesame seeds, pressed slowly.', 630)])),
 (12.1, 3.8, None),
]
def shape_scene(t):
    st = 12.1; im = Image.new('RGBA', (W, H), BG + (255,))
    bx = ab(500, 1010, 1650)
    pic = kb(fpad, fb(bx), fb(bx), 0, WIN).convert('RGBA')
    al = ease((t - st - 0.6) / 0.6)
    if al > 0:
        d = ImageDraw.Draw(pic)
        M = lambda x, y: ((x - bx[0]) / (bx[2] - bx[0]) * WIN[0], (y - bx[1]) / (bx[3] - bx[1]) * WIN[1])
        for (x0, y0, x1, y1) in [(195, 700, 172, 1810), (805, 700, 828, 1810)]:
            p0, p1 = M(x0, y0), M(x1, y1); n = 20
            for k in range(0, n, 2):
                q0 = (p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n)
                q1 = (p0[0] + (p1[0] - p0[0]) * (k + 1) / n, p0[1] + (p1[1] - p0[1]) * (k + 1) / n)
                d.line([q0, q1], fill=GOLD + (int(255 * al),), width=6)
    window(im, pic, 120, 70)
    text_block(im, t, st + 0.3, [('eyebrow', 'A SMALL THING WE THOUGHT ABOUT', 430), ('title', 'Shaped for pouring.', 550),
                                 ('body', 'Slanted sides, easy to hold while you pour.', 630)])
    return im
def features(t):
    st = 15.9; im = Image.new('RGBA', (W, H), BG + (255,))
    h = 960; w = int(fw * h / fh); p = front.resize((w, h), Image.LANCZOS)
    m = Image.new('L', p.size, 0); ImageDraw.Draw(m).rectangle((60, 60, w - 60, h - 60), fill=255); m = m.filter(ImageFilter.GaussianBlur(40))
    al0 = ease((t - st) / 0.6); m = m.point(lambda v: int(v * al0))
    im.paste(p, (W // 2 - w // 2, 40), m)
    pos = [(70, 230, 'L', (820, 420)), (70, 650, 'L', (830, 820)), (1430, 230, 'R', (1100, 420)), (1430, 650, 'R', (1090, 820))]
    for k, (tile, (x, y, side, tgt)) in enumerate(zip(tiles, pos)):
        al = ease((t - st - 0.7 - 0.7 * k) / 0.55)
        if al <= 0: continue
        tw, th = 420, int(tiles[0].height * 420 / tiles[0].width)
        card = Image.new('RGB', (tw + 30, th + 30), TILEBG); card.paste(tile.resize((tw, th), Image.LANCZOS), (15, 15))
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        cx = x + (tw + 30 if side == 'L' else 0); cy = y + (th + 30) // 2
        d.line([(cx, cy), tgt], fill=GOLD + (int(255 * al),), width=4); d.ellipse((tgt[0] - 9, tgt[1] - 9, tgt[0] + 9, tgt[1] + 9), fill=GOLD + (int(255 * al),))
        im.alpha_composite(lay)
        mk = Image.new('L', card.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 22, fill=int(255 * al))
        im.paste(card, (x, y + int(20 * (1 - al))), mk)
    al = ease((t - st - 4.0) / 0.6)
    if al > 0:
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.text((W // 2, 1050), 'Groundly  ·  Food, untouched.', font=fS(40), fill=BROWN + (int(255 * al),), anchor='ms')
        im.alpha_composite(lay)
    return im
DUR = 15.9 + 8.6
def frame(t):
    if t < 4.5: return S[0][2](t)
    if t < 8.3: return S[1][2](t)
    if t < 12.1: return S[2][2](t)
    if t < 15.9: return shape_scene(t)
    return features(t)
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '/home/claude/out/Amazon_video_White_Sesame.mp4'], stdin=subprocess.PIPE)
prev = None; N = int(DUR * FPS); cuts = [4.5, 8.3, 12.1, 15.9]
for i in range(N):
    t = i / FPS; f = frame(t).convert('RGB')
    for c in cuts:                      # 0.4 s cross-dissolve into each scene
        if c <= t < c + 0.4: f = Image.blend(frame(c - 0.01).convert('RGB'), f, (t - c) / 0.4)
    if i in (90, 190, 300, 420, N - 1): f.save(f'/home/claude/out/_tour{i}.jpg')
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('done', DUR)
