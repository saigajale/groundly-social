# Review card v3: White Sesame product-page system, angled bottle, real review as proof, range + order strip
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = '/root/.fonts/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
CREAM, BROWN, PLUM, DEEP = (244, 236, 222), (58, 29, 21), (77, 61, 75), (55, 44, 54)
SAND, STAR, MUTC, GOLD = (216, 196, 150), (233, 185, 73), (205, 192, 200), (160, 120, 47)
L = '/home/claude/zipin/09_Logos/'
PAGE = Image.open('/home/claude/zipin/04_WhatsApp_Instagram_pages/03_White_Sesame_Oil.png').convert('RGB')
def spaced(d, x, y, s, font, fill, sp, anchor='l'):
    w = sum(d.textlength(c, font=font) + sp for c in s) - sp
    if anchor == 'm': x -= w / 2
    if anchor == 'r': x -= w
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
    return w
def fit(path, h=None, w=None):
    im = Image.open(path).convert('RGBA')
    if h: return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
# ---------- real review card (same build as v2) ----------
shot = Image.open('/home/claude/photos/review_screenshot.png').convert('RGB')
rv = shot.crop((20, 100, 2200, 395)).copy()
box = (172, 14, 345, 66); reg = rv.crop(box)
reg = reg.resize((max(1, reg.width // 14), max(1, reg.height // 14)), Image.BILINEAR).resize(reg.size, Image.NEAREST); rv.paste(reg, box[:2])
head = rv.crop((0, 0, 560, 160)); line = rv.crop((0, 214, 2180, 295)); cut = 1005
l1 = line.crop((0, 0, cut, 40)); l2 = line.crop((cut + 5, 0, 2180, 40)); l3 = line.crop((0, 40, 200, 80))
pad = 36; card_w = max(l1.width, l2.width + 14, 560) + 2 * pad
CARD = Image.new('RGB', (card_w, 160 + 30 + 48 * 3 + 2 * pad), 'white'); CARD.paste(head, (pad, pad)); y = pad + 190
for row, dx in ((l1, 0), (l2, 14), (l3, 0)): CARD.paste(row, (pad + dx, y)); y += 48
def place_card(im, x, y, width, angle):
    c = CARD.resize((width, int(CARD.height * width / CARD.width)), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 16, fill=255); c.putalpha(m)
    c = c.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', c.size, (15, 8, 14, 0)); sh.putalpha(c.getchannel('A').point(lambda v: int(v * 0.45)).filter(ImageFilter.GaussianBlur(16)))
    im.alpha_composite(sh, (int(x + 8), int(y + 18))); im.alpha_composite(c, (int(x), int(y)))
    return c.height
# ---------- pieces ----------
def bottle(im, cx, base, h):
    b = fit('/home/claude/photos/sesame_angle_cut.png', h=h)
    g = Image.new('L', im.size, 0); gd = ImageDraw.Draw(g)
    gd.ellipse((cx - h * 0.42, base - h * 0.88, cx + h * 0.42, base - h * 0.05), fill=95); g = g.filter(ImageFilter.GaussianBlur(h * 0.14))
    glow = Image.new('RGBA', im.size, (132, 112, 128, 0)); glow.putalpha(g); im.alpha_composite(glow)
    s = Image.new('L', im.size, 0); ImageDraw.Draw(s).ellipse((cx - b.width * 0.62, base - h * 0.025, cx + b.width * 0.62, base + h * 0.025), fill=150)
    s = s.filter(ImageFilter.GaussianBlur(h * 0.012)); sh = Image.new('RGBA', im.size, (25, 16, 24, 0)); sh.putalpha(s); im.alpha_composite(sh)
    im.alpha_composite(b, (int(cx - b.width / 2), int(base - h)))
def range_row(im, x, top, h, gap, sc):
    d = ImageDraw.Draw(im)
    spaced(d, x, top, 'OUR RANGE', fS(int(34 * sc)), SAND, int(10 * sc))
    names = [('sesame', 'WHITE SESAME'), ('mustard', 'YELLOW MUSTARD'), ('safflower', 'SAFFLOWER'), ('peanut', 'PEANUT')]
    for i, (k, n) in enumerate(names):
        cx = x + gap * 0.5 + i * gap; b = fit(f'/home/claude/photos/{k}_front_cut.png', h=h if k != 'peanut' else int(h * 0.94))
        by = top + int(30 * sc) + h - b.height
        s = Image.new('L', im.size, 0); ImageDraw.Draw(s).ellipse((cx - b.width * 0.6, by + b.height - 6 * sc, cx + b.width * 0.6, by + b.height + 6 * sc), fill=140)
        sh = Image.new('RGBA', im.size, (20, 12, 18, 0)); sh.putalpha(s.filter(ImageFilter.GaussianBlur(5 * sc))); im.alpha_composite(sh)
        im.alpha_composite(b, (int(cx - b.width / 2), by))
        spaced(ImageDraw.Draw(im), cx, top + int(30 * sc) + h + int(48 * sc), n, fS(int(24 * sc)), CREAM, int(5 * sc), 'm')
def order_strip(im, y0, h, sc):
    W = im.width; d = ImageDraw.Draw(im); d.rectangle((0, y0, W, y0 + h), fill=im.getpixel((5, 5))[:3])
    a = fit(L + 'Amazon_icon.png', h=int(70 * sc)); f = fit(L + 'Flipkart_icon.png', h=int(70 * sc))
    f1, f2 = fS(int(34 * sc)), fB(int(46 * sc)); sp = int(11 * sc)
    w1 = sum(d.textlength(c, font=f1) + sp for c in 'ORDER ON') - sp; w2 = d.textlength('www.groundly.in', font=f2)
    tot = w1 + 40 * sc + w2 + 34 * sc + 10 * sc + 34 * sc + a.width + 26 * sc + f.width
    x = (W - tot) / 2; cy = y0 + h / 2; base = cy + 14 * sc
    spaced(d, x, base, 'ORDER ON', f1, (120, 84, 58), sp); x += w1 + 40 * sc
    d.text((x, base + 2 * sc), 'www.groundly.in', font=f2, fill=BROWN, anchor='ls'); x += w2 + 34 * sc
    d.ellipse((x, cy - 5 * sc, x + 10 * sc, cy + 5 * sc), fill=SAND); x += 10 * sc + 34 * sc
    im.alpha_composite(a, (int(x), int(cy - a.height / 2))); x += a.width + 26 * sc
    im.alpha_composite(f, (int(x), int(cy - f.height / 2)))
def quote_block(im, x, y, sc, cardw, maxw):
    d = ImageDraw.Draw(im)
    spaced(d, x, y, 'WHAT OUR CUSTOMERS SAY', fS(int(36 * sc)), SAND, int(10 * sc)); y += int(150 * sc)
    d.text((x - 8 * sc, y + 40 * sc), '“', font=fB(int(220 * sc)), fill=STAR, anchor='ls'); y += int(110 * sc)
    for ln in ['It really tastes as', 'cold pressed oil,', 'not only a claim.']:
        d.text((x, y), ln, font=fB(int(118 * sc)), fill=CREAM, anchor='ls'); y += int(122 * sc)
    y += int(4 * sc)
    for i in range(5):  # stars
        cx, cy, r = x + 26 * sc + i * 58 * sc, y + 4 * sc, 24 * sc
        pts = [(cx + (r if k % 2 == 0 else r * 0.45) * np.sin(k * np.pi / 5), cy - (r if k % 2 == 0 else r * 0.45) * np.cos(k * np.pi / 5)) for k in range(10)]
        d.polygon(pts, fill=STAR)
    y += int(60 * sc)
    ch = place_card(im, x - 10 * sc, y, cardw, 2.5); y += ch + int(62 * sc)
    d = ImageDraw.Draw(im)
    d.text((x, y), 'Vivek M.', font=fS(int(50 * sc)), fill=CREAM, anchor='ls'); y += int(46 * sc)
    d.text((x, y), 'White Sesame Oil  ·  Verified Amazon review', font=fR(int(32 * sc)), fill=MUTC, anchor='ls')
    return y
def wordmark_cream(im, xr, y, w):
    wm = fit(L + 'wordmark_cream.png', w=w); im.alpha_composite(wm, (int(xr - w), int(y)))
# ---------- POST 2000x2120 ----------
P = Image.new('RGBA', (2000, 2120), PLUM + (255,))
P.paste(PAGE.crop((0, 0, 2000, 284)), (0, 0))
ImageDraw.Draw(P).rectangle((0, 1640, 2000, 2000), fill=DEEP)
bottle(P, 380, 1545, 1180)
e = quote_block(P, 720, 395, 1.0, 1150, 1180); print('post quote ends', e)
range_row(P, 110, 1715, 180, 265, 1.0)
wordmark_cream(P, 1880, 1770, 440)
d = ImageDraw.Draw(P); spaced(d, 1880, 1925, 'COLD-PRESSED OILS', fS(30), SAND, 10, 'r')
order_strip(P, 2000, 120, 1.0)
P.convert('RGB').save('/home/claude/out/review/Review_Vivek_post_v3.png')
# ---------- STORY 1080x1920 ----------
S = Image.new('RGBA', (1080, 1920), PAGE.getpixel((20, 20)) + (255,))
hd = PAGE.crop((700, 40, 1300, 250)); hd = hd.resize((570, int(hd.height * 570 / 600)), Image.LANCZOS); S.paste(hd, ((1080 - 570) // 2, 215))
g = fit(L + 'icon_brown.png', h=62); S.alpha_composite(g, (60, 268))
d = ImageDraw.Draw(S); d.rectangle((0, 460, 1080, 1430), fill=PLUM); d.rectangle((0, 1430, 1080, 1700), fill=DEEP)
bottle(S, 205, 1360, 820)
e = quote_block(S, 405, 545, 0.56, 640, 640); print('story quote ends', e)
range_row(S, 70, 1490, 120, 160, 0.72)
wordmark_cream(S, 1020, 1530, 250)
order_strip(S, 1700, 100, 0.75)
S.convert('RGB').save('/home/claude/out/review/Review_Vivek_story_v3.png')
c = Image.new('RGB', (1000 + 20 + 598, 1060), 'white'); c.paste(P.convert('RGB').resize((1000, 1060)), (0, 0)); c.paste(S.convert('RGB').resize((598, 1060)), (1020, 0)); c.save('/home/claude/out/_rev3.jpg')
