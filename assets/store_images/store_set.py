# Store images 02-07 for one oil, from the final store copy. 2000x2000, marketplace-safe.
import sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = '/root/.fonts/'; L = '/home/claude/zipin/09_Logos/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
fI = lambda s: ImageFont.truetype(F + 'Barlow-Italic.ttf', s)
W = H = 2000
CREAM, SAND, BODY = (236, 229, 217), (176, 140, 84), (70, 62, 66)
OIL = {
    'safflower': dict(name='Safflower', ink=(56, 58, 85), page='05_Safflower_Oil.png', field=(266, 840)),
}
K = sys.argv[1] if len(sys.argv) > 1 else 'safflower'; C = OIL[K]; INK = C['ink']
OUT = f'/home/claude/out/store/{C["name"]}_'
PAGE = Image.open('/home/claude/zipin/04_WhatsApp_Instagram_pages/' + C['page']).convert('RGB')
def spaced(d, x, y, s, font, fill, sp, anchor='l'):
    w = sum(d.textlength(c, font=font) + sp for c in s) - sp
    if anchor == 'm': x -= w / 2
    if anchor == 'r': x -= w
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
    return w
def fit(p, h=None, w=None):
    im = Image.open(p).convert('RGBA')
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS) if h else im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
def wrap(d, text, font, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: out.append(cur); cur = w
    return out + [cur]
FLOOR = 1760
def frame(band=True):
    im = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(im)
    if band:
        d.rectangle((0, FLOOR, W, H), fill=INK)
        for x in range(0, W + 22, 22): d.polygon([(x, FLOOR + 1), (x + 11, FLOOR - 12), (x + 22, FLOOR + 1)], fill=INK)
        wm = fit(L + 'wordmark_cream.png', w=300); im.alpha_composite(wm, ((W - 300) // 2, FLOOR + 70))
        spaced(ImageDraw.Draw(im), W / 2, FLOOR + 70 + wm.height + 56, 'FOOD, UNTOUCHED.', fS(30), SAND, 11, 'm')
    im.alpha_composite(fit(L + 'icon_brown.png', h=78), (140, 130))
    return im
def head(d, num, eyebrow, title_lines, x=140, y=330, size=150, maxw=None):
    spaced(d, x, y, f'{num}  \u00b7  {eyebrow.upper()}', fS(46), SAND, 14)
    y += 40
    for ln in title_lines:
        y += int(size * 1.0); d.text((x - 4, y), ln, font=fB(size), fill=INK, anchor='ls')
    d.rectangle((x, y + 50, x + 140, y + 59), fill=SAND)
    return y + 59
def para(d, x, y, text, font, fill, maxw, lh):
    for ln in wrap(d, text, font, maxw): y += lh; d.text((x, y), ln, font=font, fill=fill, anchor='ls')
    return y
def bottle(im, path, cx, base, h, glow=True):
    b = fit(path, h=h)
    if glow:
        g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((cx - h * 0.33, base - h * 0.95, cx + h * 0.33, base - h * 0.05), fill=120)
        gl = Image.new('RGBA', (W, H), (250, 244, 232, 0)); gl.putalpha(g.filter(ImageFilter.GaussianBlur(110))); im.alpha_composite(gl)
    s = Image.new('L', (W, H), 0); ImageDraw.Draw(s).ellipse((cx - b.width * 0.62, base - 24, cx + b.width * 0.62, base + 18), fill=170)
    sh = Image.new('RGBA', (W, H), (20, 20, 34, 0)); sh.putalpha(s.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(sh)
    im.alpha_composite(b, (int(cx - b.width / 2), int(base - b.height)))
def save(im, n, slug): im.convert('RGB').save(f'{OUT}{n}_{slug}.jpg', quality=94); print('saved', n, slug)
CUT_A = f'/home/claude/photos/{K}_angle_cut.png'; CUT_F = f'/home/claude/photos/{K}_front_cut.png'

# ---------- 02 The ingredient: illustrated flower + seeds ----------
def flower(dd, cx, base, hgt, s):  # s = supersample factor, coords already scaled
    stem = (88, 120, 66); leaf = (110, 146, 80); bud = (112, 140, 82)
    top = base - hgt
    dd.line([(cx, base), (cx, top + 40 * s)], fill=stem, width=int(14 * s))
    for k, (yy, side) in enumerate([(0.28, -1), (0.46, 1), (0.64, -1)]):
        y0 = base - hgt * yy; Ln = hgt * 0.20; ang = math.radians(-35 if side > 0 else -145); wd = Ln * 0.22
        pts = []
        for t in [i / 20 for i in range(21)]:
            px, py = t * Ln, math.sin(t * math.pi) * wd * (1 - 0.3 * t); pts.append((px, py))
        pts += [(px, -py) for px, py in reversed(pts)]
        ca, sa = math.cos(ang), math.sin(ang)
        dd.polygon([(cx + px * ca - py * sa, y0 + px * sa + py * ca) for px, py in pts], fill=leaf)
    r = hgt * 0.085
    cols = [(224, 98, 40), (238, 140, 52), (232, 176, 66), (214, 80, 36)]
    rnd = random.Random(int(cx))
    for i in range(26):
        a = math.radians(-160 + i * (140 / 25) + rnd.uniform(-3, 3)); ln = r * rnd.uniform(1.5, 2.3)
        x0, y0 = cx + math.cos(a) * r * 0.5, top + math.sin(a) * r * 0.5
        dd.line([(x0, y0), (cx + math.cos(a) * (r * 0.5 + ln), top + math.sin(a) * (r * 0.5 + ln))], fill=cols[i % 4], width=int(7 * s))
    dd.ellipse((cx - r, top - r * 0.6, cx + r, top + r * 1.25), fill=bud)
    for i in range(7):  # bracts
        a = math.radians(200 + i * 20); dd.polygon([(cx + math.cos(a) * r * 0.9, top + r * 0.3 + math.sin(a) * r * 0.9),
                                                   (cx + math.cos(a) * r * 1.5, top + r * 0.3 + math.sin(a) * r * 1.5 - 6 * s),
                                                   (cx + math.cos(a + 0.2) * r, top + r * 0.3 + math.sin(a + 0.2) * r)], fill=stem)
def seeds(dd, cx, base, wid, s, n=170):
    rnd = random.Random(7)
    pts = []
    for i in range(n):
        u = rnd.uniform(-1, 1); hmax = (1 - u * u) * wid * 0.30
        pts.append((cx + u * wid / 2, base - rnd.uniform(0, 1) ** 0.8 * hmax, rnd.uniform(0, 180)))
    pts.sort(key=lambda p: -p[1])
    for x, y, a in pts:
        e = Image.new('RGBA', (int(46 * s), int(30 * s)), (0, 0, 0, 0)); ed = ImageDraw.Draw(e)
        ed.ellipse((2 * s, 2 * s, 44 * s, 28 * s), fill=(238, 229, 205), outline=(196, 180, 150), width=int(2 * s))
        ed.line([(10 * s, 15 * s), (36 * s, 15 * s)], fill=(214, 200, 172), width=int(2 * s))
        e = e.rotate(a, expand=True, resample=Image.BICUBIC)
        dd._image.alpha_composite(e, (int(x - e.width / 2), int(y - e.height / 2)))
def img02():
    im = frame(); d = ImageDraw.Draw(im)
    y = head(d, '02', 'The ingredient', ['Made entirely', 'from safflower', 'seeds.'], size=140)
    y = para(d, 140, y + 40, 'You may know safflower as Kardi. Beneath those bright orange petals are small, ivory-coloured seeds.', fR(56), BODY, 860, 80)
    d.text((140, y + 110), 'They\u2019re the only ingredient we need.', font=fS(60), fill=INK, anchor='ls')
    s = 2; art = Image.new('RGBA', (900 * s, 1500 * s), (0, 0, 0, 0)); ad = ImageDraw.Draw(art)
    flower(ad, 300 * s, 1300 * s, 1000 * s, s); flower(ad, 640 * s, 1300 * s, 760 * s, s)
    seeds(ad, 450 * s, 1400 * s, 820 * s, s)
    art = art.resize((900, 1500), Image.LANCZOS); im.alpha_composite(art, (1040, 250))
    save(im, '02', 'ingredient')
# ---------- 03 Single pressing: three steps ----------
def img03():
    im = frame(); d = ImageDraw.Draw(im)
    y = head(d, '03', 'Single pressing', ['We press our safflower', 'seeds just once.'], size=150)
    para(d, 140, y + 40, 'That helps preserve their delicate flavour.', fR(60), BODY, 1720, 84)
    steps = [('1', 'Pressed', 'once'), ('2', 'Left to settle', 'naturally'), ('3', 'Then', 'bottled')]
    cy = 1140; xs = [400, 1000, 1600]
    for i, (n, a, b) in enumerate(steps):
        x = xs[i]
        d.ellipse((x - 150, cy - 150, x + 150, cy + 150), outline=INK, width=8)
        d.text((x, cy + 48), n, font=fB(150), fill=INK, anchor='ms')
        d.text((x, cy + 270), a, font=fS(66), fill=INK, anchor='ms'); d.text((x, cy + 345), b, font=fR(54), fill=BODY, anchor='ms')
        if i < 2:
            ax = x + 200; d.line([(ax, cy), (ax + 200, cy)], fill=SAND, width=8); d.polygon([(ax + 222, cy), (ax + 194, cy - 20), (ax + 194, cy + 20)], fill=SAND)
    d.text((W / 2, 1690), 'Then we wait. Once the oil settles naturally, we bottle it.', font=fI(54), fill=BODY, anchor='ms')
    save(im, '03', 'single_pressing')
# ---------- 04 Nutrition: bottle + two pointers ----------
def img04():
    im = frame(); d = ImageDraw.Draw(im)
    bottle(im, CUT_A, 1480, FLOOR + 40, 1420); d = ImageDraw.Draw(im)
    y = head(d, '04', 'Nutrition', ['A little about', 'the fats in', 'your oil.'], size=150)
    y = para(d, 140, y + 40, 'Safflower oil is naturally high in unsaturated fats.', fR(58), BODY, 820, 82)
    rows = [('High in', 'PUFA', 'Polyunsaturated fatty acids'), ('Contains', 'MUFA', 'Monounsaturated fatty acids')]
    y += 90
    for a, b, c in rows:
        d.rounded_rectangle((140, y, 1000, y + 230), 24, fill=(228, 220, 206))
        spaced(d, 190, y + 80, a.upper(), fS(40), SAND, 10)
        d.text((190, y + 165), b, font=fB(96), fill=INK, anchor='ls')
        d.text((190 + d.textlength(b, font=fB(96)) + 30, y + 160), c, font=fR(44), fill=BODY, anchor='ls')
        y += 270
    save(im, '04', 'nutrition')
# ---------- 05 Our story: field illustration from the product page ----------
def img05():
    im = frame(band=False); d = ImageDraw.Draw(im)
    a, b = C['field']; fld = PAGE.crop((0, a, PAGE.width, b)).resize((W, int((b - a) * W / PAGE.width)), Image.LANCZOS)
    im.paste(fld, (0, H - fld.height)); d = ImageDraw.Draw(im)
    y = head(d, '05', 'Our story', ['We were farmers long', 'before we were Groundly.'], size=128)
    txt = ['For as long as anyone in our family can remember, farming has been our only livelihood.',
           'Generation after generation, we\u2019ve grown food and seen how much it can change on its way from the farm to the kitchen.',
           'That\u2019s what led us to start Groundly. We began with oil. Most meals in our kitchen do, too.']
    y += 20
    for t in txt: y = para(d, 140, y + 24, t, fR(52), BODY, 1720, 72)
    d.text((140, y + 110), 'Groundly. Food untouched.', font=fS(62), fill=INK, anchor='ls')
    print('05 text ends', y + 110, 'field top', H - fld.height)
    save(im, '05', 'our_story')
# ---------- 06 In your kitchen: bottle + three rows ----------
def img06():
    im = frame(); d = ImageDraw.Draw(im)
    bottle(im, CUT_F, 1500, FLOOR + 40, 1420); d = ImageDraw.Draw(im)
    y = head(d, '06', 'In your kitchen', ['Cooking with', 'safflower oil.'], size=150)
    y = para(d, 140, y + 40, 'A good choice when you\u2019d like your ingredients to do most of the flavouring.', fR(56), BODY, 900, 80)
    rows = [('FLAVOUR', ['Mild and neutral']), ('AROMA', ['Light and delicate']), ('GOOD FOR', ['Saut\u00e9ing, marinating', 'and dressing salads'])]
    y += 70
    for lab, val in rows:
        d.line([(140, y), (1060, y)], fill=(206, 196, 180), width=3); y += 72
        spaced(d, 140, y, lab, fS(40), SAND, 10)
        for v in val: d.text((420, y + 4), v, font=fS(62), fill=INK, anchor='ls'); y += 74
        y += 26
    d.line([(140, y), (1060, y)], fill=(206, 196, 180), width=3)
    save(im, '06', 'in_your_kitchen')
# ---------- 07 Comparison table ----------
def img07():
    im = frame(); d = ImageDraw.Draw(im)
    y = head(d, '07', 'The comparison', ['Safflower and sunflower.', 'Easily confused.'], size=128)
    y = para(d, 140, y + 30, 'They\u2019re two different plants that produce two different cooking oils.', fR(52), BODY, 1720, 74)
    cols = ['', 'Groundly Safflower', 'Refined Safflower', 'Refined Sunflower']
    rows = [('Made from', 'Safflower seeds', 'Safflower seeds', 'Sunflower seeds'), ('Extraction', 'Cold-pressed once', 'Mechanical or solvent', 'Mechanical or solvent'),
            ('Refined', 'No', 'Yes', 'Yes'), ('Bleached', 'No', 'Yes', 'Yes'), ('Deodorised', 'No', 'Yes', 'Yes'),
            ('Flavour', 'Naturally mild', 'Neutral', 'Neutral'), ('Added antioxidants', 'None', 'May be added', 'May be added')]
    x0, xs = 140, [140, 530, 980, 1420, 1860]; top = y + 50; rh = 90; hh = 110
    d.rounded_rectangle((xs[1], top, xs[2], top + hh + rh * len(rows) + 10), 26, fill=INK)
    for j in range(1, 4):
        f = fS(46); txt = cols[j]
        d.text(((xs[j] + xs[j + 1]) / 2, top + 78), txt, font=f, fill=CREAM if j == 1 else INK, anchor='ms')
    yy = top + hh
    for i, r in enumerate(rows):
        d.line([(x0, yy), (xs[4], yy)], fill=(206, 196, 180), width=2) if True else None
        d.text((x0 + 10, yy + 60), r[0], font=fS(46), fill=INK, anchor='ls')
        for j in range(1, 4):
            f = fS(44) if j == 1 else fR(42); fill = CREAM if j == 1 else BODY
            d.text(((xs[j] + xs[j + 1]) / 2, yy + 60), r[j], font=f, fill=fill, anchor='ms')
        yy += rh
    d.text((140, yy + 85), 'If you\u2019re accustomed to a neutral cooking oil, cold-pressed safflower is an easy switch.', font=fI(48), fill=BODY, anchor='ls')
    print('07 ends', yy + 85)
    save(im, '07', 'comparison')
for f in (img02, img03, img04, img05, img06, img07): f()
