# Review card v4: one hero (quote), bottle on the right, one footer strip. Slide 2 = the actual review.
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = '/root/.fonts/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
CREAM, PLUM, DEEP = (244, 236, 222), (77, 61, 75), (55, 44, 54)
SAND, STAR, MUTC = (216, 196, 150), (233, 185, 73), (196, 182, 192)
L = '/home/claude/zipin/09_Logos/'
PAGE = Image.open('/home/claude/zipin/04_WhatsApp_Instagram_pages/03_White_Sesame_Oil.png').convert('RGB')
HDRBG = PAGE.getpixel((20, 20))
def spaced(d, x, y, s, font, fill, sp, anchor='l'):
    w = sum(d.textlength(c, font=font) + sp for c in s) - sp
    if anchor == 'm': x -= w / 2
    if anchor == 'r': x -= w
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
    return w
def fit(path, h=None, w=None):
    im = Image.open(path).convert('RGBA')
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS) if h else im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
# real review card
shot = Image.open('/home/claude/photos/review_screenshot.png').convert('RGB')
rv = shot.crop((20, 100, 2200, 395)).copy()
box = (172, 14, 345, 66); reg = rv.crop(box)
reg = reg.resize((max(1, reg.width // 14), max(1, reg.height // 14)), Image.BILINEAR).resize(reg.size, Image.NEAREST); rv.paste(reg, box[:2])
head = rv.crop((0, 0, 560, 160)); line = rv.crop((0, 214, 2180, 295)); cut = 1005
l1 = line.crop((0, 0, cut, 40)); l2 = line.crop((cut + 5, 0, 2180, 40)); l3 = line.crop((0, 40, 200, 80))
pad = 44; card_w = max(l1.width, l2.width, 560) + 2 * pad
CARD = Image.new('RGB', (card_w, 160 + 30 + 48 * 3 + 2 * pad - 10), 'white'); CARD.paste(head, (pad, pad)); y = pad + 190
for row, dx in ((l1, 0), (l2, 14), (l3, 0)): CARD.paste(row, (pad + dx, y)); y += 48
def card(im, cx, y, width):
    c = CARD.resize((width, int(CARD.height * width / CARD.width)), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), int(width * 0.018), fill=255); c.putalpha(m)
    sh = Image.new('RGBA', c.size, (15, 8, 14, 0)); sh.putalpha(m.point(lambda v: int(v * 0.4)).filter(ImageFilter.GaussianBlur(width * 0.015)))
    x = int(cx - c.width / 2); im.alpha_composite(sh, (x, int(y + width * 0.012))); im.alpha_composite(c, (x, int(y)))
    return c.height
def bottle(im, cx, base, h):
    b = fit('/home/claude/photos/sesame_angle_cut.png', h=h)
    g = Image.new('L', im.size, 0); ImageDraw.Draw(g).ellipse((cx - h * 0.40, base - h * 0.90, cx + h * 0.40, base - h * 0.08), fill=80)
    glow = Image.new('RGBA', im.size, (138, 116, 132, 0)); glow.putalpha(g.filter(ImageFilter.GaussianBlur(h * 0.15))); im.alpha_composite(glow)
    s = Image.new('L', im.size, 0); ImageDraw.Draw(s).ellipse((cx - b.width * 0.6, base - h * 0.022, cx + b.width * 0.6, base + h * 0.012), fill=160)
    sh = Image.new('RGBA', im.size, (22, 14, 21, 0)); sh.putalpha(s.filter(ImageFilter.GaussianBlur(h * 0.012))); im.alpha_composite(sh)
    im.alpha_composite(b, (int(cx - b.width / 2), int(base - h)))
def stars(d, x, y, r, gap):
    for i in range(5):
        cx = x + r + i * gap
        d.polygon([(cx + (r if k % 2 == 0 else r * 0.45) * np.sin(k * np.pi / 5), y - (r if k % 2 == 0 else r * 0.45) * np.cos(k * np.pi / 5)) for k in range(10)], fill=STAR)
RANGE = 'White Sesame  ·  Yellow Mustard  ·  Safflower  ·  Peanut'
def order_row(im, x, base, sc, anchor='l'):
    d = ImageDraw.Draw(im); f2 = fB(int(46 * sc))
    a = fit(L + 'Amazon_icon.png', h=int(64 * sc)); fk = fit(L + 'Flipkart_icon.png', h=int(64 * sc))
    w = d.textlength('www.groundly.in', font=f2) + 36 * sc + a.width + 20 * sc + fk.width
    if anchor == 'r': x -= w
    if anchor == 'm': x -= w / 2
    d.text((x, base), 'www.groundly.in', font=f2, fill=CREAM, anchor='ls'); x += d.textlength('www.groundly.in', font=f2) + 36 * sc
    cy = base - 16 * sc
    im.alpha_composite(a, (int(x), int(cy - a.height / 2))); x += a.width + 20 * sc
    im.alpha_composite(fk, (int(x), int(cy - fk.height / 2)))
def post_frame():
    P = Image.new('RGBA', (2000, 2120), PLUM + (255,)); P.paste(PAGE.crop((0, 0, 2000, 284)), (0, 0))
    d = ImageDraw.Draw(P); d.rectangle((0, 1880, 2000, 2120), fill=DEEP)
    spaced(d, 130, 1975, 'OUR RANGE OF COLD-PRESSED OILS', fS(32), SAND, 10)
    d.text((130, 2045), RANGE, font=fS(42), fill=CREAM, anchor='ls')
    spaced(d, 1870, 1975, 'ORDER ON', fS(32), SAND, 10, 'r'); order_row(P, 1870, 2048, 1.0, 'r')
    return P
def story_frame():
    S = Image.new('RGBA', (1080, 1920), HDRBG + (255,))
    hd = PAGE.crop((700, 40, 1300, 250)); hd = hd.resize((540, int(hd.height * 540 / 600)), Image.LANCZOS); S.paste(hd, (300, 225))
    S.alpha_composite(fit(L + 'icon_brown.png', h=58), (70, 272))
    d = ImageDraw.Draw(S); d.rectangle((0, 470, 1080, 1560), fill=PLUM); d.rectangle((0, 1560, 1080, 1790), fill=DEEP)
    spaced(d, 540, 1620, 'OUR RANGE OF COLD-PRESSED OILS', fS(24), SAND, 7, 'm')
    d.text((540, 1664), RANGE, font=fS(30), fill=CREAM, anchor='ms')
    spaced(d, 540, 1718, 'ORDER ON', fS(22), SAND, 7, 'm'); order_row(S, 540, 1764, 0.66, 'm')
    return S
# ---- slide 1: the quote ----
P = post_frame(); d = ImageDraw.Draw(P)
bottle(P, 1590, 1880, 1460)
x = 140; y = 520
spaced(d, x, y, 'WHAT OUR CUSTOMERS SAY', fS(38), SAND, 11)
d.text((x - 10, y + 230), '“', font=fB(300), fill=STAR, anchor='ls')
y += 360
for ln in ['It really tastes as', 'cold pressed oil,', 'not only a claim.']:
    d.text((x, y), ln, font=fB(162), fill=CREAM, anchor='ls'); y += 168
print('quote width', d.textlength('It really tastes as', font=fB(138)))
y += 70; stars(d, x, y - 18, 30, 72)
y += 100; d.text((x, y), 'Vivek M.', font=fS(54), fill=CREAM, anchor='ls')
y += 52; d.text((x, y), 'White Sesame Oil  ·  Verified Amazon review', font=fR(34), fill=MUTC, anchor='ls')
P.convert('RGB').save('/home/claude/out/review/Review_Vivek_1_quote.png')
# ---- slide 2: the actual review ----
P2 = post_frame(); d = ImageDraw.Draw(P2)
spaced(d, 1000, 560, 'THE ACTUAL REVIEW, AS POSTED ON AMAZON', fS(38), SAND, 11, 'm')
h = card(P2, 1000, 680, 1720)
d.text((1000, 680 + h + 260), 'Thank you, Vivek.', font=fB(120), fill=CREAM, anchor='ms')
d.text((1000, 680 + h + 340), 'Reviews like this keep us pressing the slow way.', font=fR(40), fill=MUTC, anchor='ms')
P2.convert('RGB').save('/home/claude/out/review/Review_Vivek_2_actual.png')
# ---- story frame 1 ----
S = story_frame(); d = ImageDraw.Draw(S)
bottle(S, 840, 1560, 760)
x = 80; y = 590
spaced(d, x, y, 'WHAT OUR CUSTOMERS SAY', fS(26), SAND, 8)
d.text((x - 6, y + 150), '“', font=fB(200), fill=STAR, anchor='ls'); y += 240
for ln in ['It really tastes as', 'cold pressed oil,', 'not only a claim.']:
    d.text((x, y), ln, font=fB(96), fill=CREAM, anchor='ls'); y += 102
y += 50; stars(d, x, y - 12, 21, 50)
y += 74; d.text((x, y), 'Vivek M.', font=fS(40), fill=CREAM, anchor='ls')
y += 40; d.text((x, y), 'Verified Amazon review', font=fR(26), fill=MUTC, anchor='ls')
S.convert('RGB').save('/home/claude/out/review/Review_Vivek_story_1.png')
# ---- story frame 2 ----
S2 = story_frame(); d = ImageDraw.Draw(S2)
spaced(d, 540, 640, 'THE ACTUAL REVIEW', fS(28), SAND, 9, 'm')
h = card(S2, 540, 720, 960)
d.text((540, 720 + h + 200), 'Thank you, Vivek.', font=fB(84), fill=CREAM, anchor='ms')
d.text((540, 720 + h + 256), 'Reviews like this keep us pressing the slow way.', font=fR(27), fill=MUTC, anchor='ms')
S2.convert('RGB').save('/home/claude/out/review/Review_Vivek_story_2.png')
c = Image.new('RGB', (4 * 600 + 60, 1067), 'white')
for i, im in enumerate([P, P2]): c.paste(im.convert('RGB').resize((600, 636)), (i * 620, 0))
for i, im in enumerate([S, S2]): c.paste(im.convert('RGB').resize((600, 1067)), (1240 + i * 620, 0))
c.save('/home/claude/out/_rev4.jpg')
# ---- single post: quote + the actual review as proof ----
def card_tilt(im, x, y, width, angle):
    c = CARD.resize((width, int(CARD.height * width / CARD.width)), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 18, fill=255); c.putalpha(m)
    c = c.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', c.size, (15, 8, 14, 0)); sh.putalpha(c.getchannel('A').point(lambda v: int(v * 0.45)).filter(ImageFilter.GaussianBlur(18)))
    im.alpha_composite(sh, (int(x + 6), int(y + 18))); im.alpha_composite(c, (int(x), int(y))); return c.height
F1 = post_frame(); d = ImageDraw.Draw(F1)
bottle(F1, 1610, 1880, 1420)
x = 140; y = 470
spaced(d, x, y, 'WHAT OUR CUSTOMERS SAY', fS(38), SAND, 11)
d.text((x - 10, y + 210), '“', font=fB(280), fill=STAR, anchor='ls'); y += 330
for ln in ['It really tastes as', 'cold pressed oil,', 'not only a claim.']:
    d.text((x, y), ln, font=fB(150), fill=CREAM, anchor='ls'); y += 156
ch = card_tilt(F1, x - 20, y + 30, 1120, 1.5)
d = ImageDraw.Draw(F1); y = y + 30 + ch + 80
d.text((x, y), 'White Sesame Oil  ·  Verified Amazon review', font=fR(34), fill=MUTC, anchor='ls')
print('final ends', y)
F1.convert('RGB').save('/home/claude/out/review/Review_Vivek_post_final.png')
