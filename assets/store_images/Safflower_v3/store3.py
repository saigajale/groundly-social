# Store images v3, label-led. Photos (1122x1402) at full height + a label strip; text images as full label panels.
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = '/root/.fonts/'; L = '/home/claude/zipin/09_Logos/'; G = '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
fI = lambda s: ImageFont.truetype(G + 'CrimsonText-Italic.ttf', s)
W = H = 2000
NAVY, KHAKI, GOLDB = (34, 50, 92), (222, 204, 168), (146, 104, 40)
CREAM, MUTED, BROWN = (246, 238, 222), (196, 200, 214), (58, 29, 21)
UP = '/mnt/user-data/uploads/'
PH = {'pour': UP + '20eceaaa-image.png', 'kitchen': UP + '6a5597e4-image.png', 'tile': UP + '987577d5-image.png'}
OUT = '/home/claude/out/store3/Safflower_'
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
def para(d, x, y, text, font, fill, maxw, lh, anchor='ls'):
    for ln in wrap(d, text, font, maxw): y += lh; d.text((x, y), ln, font=font, fill=fill, anchor=anchor)
    return y
def zig_h(d, x0, x1, y, col, up=True, t=24, h=13):  # serrated edge along a horizontal line
    for x in range(int(x0), int(x1), t): d.polygon([(x, y), (x + t / 2, y - h if up else y + h), (x + t, y)], fill=col)
def save(im, n, slug):
    import os; os.makedirs('/home/claude/out/store3', exist_ok=True)
    im.convert('RGB').save(f'{OUT}{n}_{slug}.jpg', quality=95); print('saved', n, slug)
# ---------- photo + label strip ----------
SW = 560; TOP = 300; BOT = 1650
def photo_frame(key, crop_x):
    ph = Image.open(PH[key]).convert('RGB').crop((crop_x, 0, crop_x + 1009, 1402))
    ph = ph.resize((W - SW, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 60, 2))
    im = Image.new('RGBA', (W, H), NAVY + (255,)); im.paste(ph, (SW, 0))
    sh = Image.new('L', (60, H), 0); sd = ImageDraw.Draw(sh)
    for i in range(60): sd.line([(i, 0), (i, H)], fill=int(90 * (1 - i / 60) ** 2))
    shl = Image.new('RGBA', (60, H), (10, 10, 20, 0)); shl.putalpha(sh); im.alpha_composite(shl, (SW, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, SW, TOP), fill=KHAKI); zig_h(d, 0, SW, TOP, KHAKI, up=False)
    d.rectangle((0, BOT, SW, H), fill=GOLDB); zig_h(d, 0, SW, BOT, GOLDB, up=True)
    wm = fit(L + 'wordmark_brown.png', w=330); im.alpha_composite(wm, ((SW - 330) // 2, 92))
    spaced(ImageDraw.Draw(im), SW / 2, 92 + wm.height + 62, 'FOOD, UNTOUCHED.', fS(26), BROWN, 9, 'm')
    return im, ImageDraw.Draw(im)
def strip_head(d, eyebrow, title_lines, y=470, size=112):
    spaced(d, 70, y, eyebrow, fS(32), KHAKI, 10); y += 30
    for ln in title_lines: y += int(size * 0.98); d.text((68, y), ln, font=fB(size), fill=CREAM, anchor='ls')
    d.rectangle((70, y + 40, 170, y + 46), fill=KHAKI)
    return y + 46
def band_lines(d, lines, font, sp=8, y0=None, lh=64):
    n = len(lines); y = y0 or (BOT + (H - BOT) / 2 - (n - 1) * lh / 2 + 16)
    for ln in lines: spaced(d, SW / 2, y, ln, font, CREAM, sp, 'm'); y += lh
def img01():
    im, d = photo_frame('pour', 113)
    y = strip_head(d, 'COLD-PRESSED', ['SAFFLOWER', 'OIL'], size=104)
    para(d, 70, y + 40, 'A naturally mild oil for everyday Indian cooking.', fI(54), MUTED, 430, 64)
    band_lines(d, ['SINGLE-PRESSED', 'UNREFINED', 'NOTHING ADDED'], fS(40), 9)
    save(im, '01', 'intro')
def img02():
    im, d = photo_frame('tile', 40)
    y = strip_head(d, 'THE INGREDIENT', ['MADE', 'ENTIRELY', 'FROM', 'SAFFLOWER', 'SEEDS.'], size=96)
    y = para(d, 70, y + 30, 'You may know safflower as Kardi.', fI(50), KHAKI, 430, 58)
    para(d, 70, y + 14, 'Beneath those bright orange petals are small, ivory-coloured seeds.', fR(36), MUTED, 430, 50)
    band_lines(d, ['THEY\u2019RE THE ONLY', 'INGREDIENT WE NEED.'], fS(40), 6)
    save(im, '02', 'ingredient')
def img06():
    im, d = photo_frame('kitchen', 113)
    y = strip_head(d, 'IN YOUR KITCHEN', ['COOKING', 'WITH', 'SAFFLOWER', 'OIL.'], size=100)
    y = para(d, 70, y + 26, 'A good choice when you\u2019d like your ingredients to do most of the flavouring.', fR(36), MUTED, 430, 50)
    y += 40
    for lab, val in [('FLAVOUR', 'Mild and neutral'), ('AROMA', 'Light and delicate')]:
        d.line([(70, y), (490, y)], fill=(70, 86, 126), width=2); y += 58
        spaced(d, 70, y, lab, fS(28), KHAKI, 8); d.text((230, y + 2), val, font=fS(40), fill=CREAM, anchor='ls'); y += 34
    d.line([(70, y), (490, y)], fill=(70, 86, 126), width=2)
    spaced(d, SW / 2, BOT + 120, 'GOOD FOR', fS(30), (238, 214, 170), 9, 'm')
    for i, ln in enumerate(['Saut\u00e9ing, marinating', 'and dressing salads']):
        d.text((SW / 2, BOT + 190 + i * 58), ln, font=fS(46), fill=CREAM, anchor='ms')
    save(im, '06', 'in_your_kitchen')
# ---------- full label panels ----------
PT, PB = 330, 1700
def panel():
    im = Image.new('RGBA', (W, H), NAVY + (255,)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, PT), fill=KHAKI); zig_h(d, 0, W, PT, KHAKI, up=False)
    d.rectangle((0, PB, W, H), fill=GOLDB); zig_h(d, 0, W, PB, GOLDB, up=True)
    im.alpha_composite(fit(L + 'icon_brown.png', h=80), (150, 125))
    wm = fit(L + 'wordmark_brown.png', w=440); im.alpha_composite(wm, ((W - 440) // 2, 88))
    d = ImageDraw.Draw(im); spaced(d, W / 2, 88 + wm.height + 66, 'FOOD, UNTOUCHED.', fS(32), BROWN, 12, 'm')
    spaced(d, W - 150, 182, 'COLD-PRESSED OILS', fS(32), BROWN, 11, 'r')
    return im, d
def p_head(d, eyebrow, lines, y=520, size=150, x=150):
    spaced(d, x, y, eyebrow, fS(40), KHAKI, 13); y += 40
    for ln in lines: y += int(size * 0.97); d.text((x - 3, y), ln, font=fB(size), fill=CREAM, anchor='ls')
    return y
def band_text(d, text, font=None, lh=70):
    font = font or fS(54); lines = wrap(d, text, font, 1720); y = PB + (H - PB) / 2 - (len(lines) - 1) * lh / 2 + 20
    for ln in lines: d.text((W / 2, y), ln, font=font, fill=CREAM, anchor='ms'); y += lh
def label_art(im, box_xy, w):
    # the botanical painting from the real label, feathered into the navy field
    ph = Image.open(PH['pour']).convert('RGBA').crop((608, 752, 868, 1010))
    ph = ph.resize((w, int(ph.height * w / ph.width)), Image.LANCZOS)
    m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).ellipse((ph.width * 0.06, ph.height * 0.04, ph.width * 0.94, ph.height * 0.96), fill=255)
    ph.putalpha(m.filter(ImageFilter.GaussianBlur(w * 0.05))); im.alpha_composite(ph, box_xy)
def img03():
    im, d = panel()
    y = p_head(d, 'SINGLE PRESSING', ['WE PRESS OUR SAFFLOWER', 'SEEDS JUST ONCE.'], size=140)
    d.text((150, y + 100), 'That helps preserve their delicate flavour.', font=fI(68), fill=KHAKI, anchor='ls')
    cy = 1300; xs = [450, 1000, 1550]
    for i, (n, a, b) in enumerate([('1', 'PRESSED', 'once'), ('2', 'LEFT TO SETTLE', 'naturally'), ('3', 'THEN', 'bottled')]):
        x = xs[i]; d.ellipse((x - 120, cy - 120, x + 120, cy + 120), outline=KHAKI, width=5)
        d.text((x, cy + 44), n, font=fB(130), fill=CREAM, anchor='ms')
        spaced(d, x, cy + 215, a, fS(46), CREAM, 8, 'm'); d.text((x, cy + 285), b, font=fI(56), fill=MUTED, anchor='ms')
        if i < 2: d.line([(x + 165, cy), (x + 385, cy)], fill=KHAKI, width=4); d.polygon([(x + 400, cy), (x + 376, cy - 16), (x + 376, cy + 16)], fill=KHAKI)
    band_text(d, 'Then we wait. Once the oil settles naturally, we bottle it.')
    save(im, '03', 'single_pressing')
def img04():
    im, d = panel()
    y = p_head(d, 'NUTRITION', ['A LITTLE ABOUT', 'THE FATS IN', 'YOUR OIL.'], size=140)
    d.text((150, y + 100), 'Safflower oil is naturally high in unsaturated fats.', font=fI(62), fill=KHAKI, anchor='ls')
    label_art(im, (1180, 380), 680); d = ImageDraw.Draw(im)
    y0 = 1260
    for i, (a, b, c) in enumerate([('HIGH IN', 'PUFA', 'Polyunsaturated fatty acids'), ('CONTAINS', 'MUFA', 'Monounsaturated fatty acids')]):
        x = 150 + i * 870
        d.rounded_rectangle((x, y0, x + 830, y0 + 330), 28, outline=KHAKI, width=4)
        spaced(d, x + 60, y0 + 90, a, fS(40), KHAKI, 12)
        d.text((x + 56, y0 + 220), b, font=fB(150), fill=CREAM, anchor='ls')
        d.text((x + 60, y0 + 290), c, font=fR(40), fill=MUTED, anchor='ls')
    band_text(d, 'Single-pressed \u00b7 Unrefined \u00b7 Nothing added', fS(56))
    save(im, '04', 'nutrition')
def img05():
    im, d = panel()
    y = p_head(d, 'OUR STORY', ['WE WERE FARMERS', 'LONG BEFORE WE', 'WERE GROUNDLY.'], size=132)
    label_art(im, (1290, 420), 560); d = ImageDraw.Draw(im)
    y += 50
    for t in ['For as long as anyone in our family can remember, farming has been our only livelihood.',
              'Generation after generation, we\u2019ve grown food and seen how much it can change on its way from the farm to the kitchen.',
              'That\u2019s what led us to start Groundly. We began with oil. Most meals in our kitchen do, too.']:
        y = para(d, 150, y + 22, t, fR(48), MUTED, 1700, 68)
    band_text(d, 'Groundly. Food untouched.', fI(76))
    save(im, '05', 'our_story')
def img07():
    im, d = panel()
    y = p_head(d, 'THE COMPARISON', ['SAFFLOWER AND SUNFLOWER.', 'EASILY CONFUSED.'], size=120, y=480)
    d.text((150, y + 80), 'They\u2019re two different plants that produce two different cooking oils.', font=fI(54), fill=KHAKI, anchor='ls')
    rows = [('Made from', 'Safflower seeds', 'Safflower seeds', 'Sunflower seeds'), ('Extraction', 'Cold-pressed once', 'Mechanical or solvent', 'Mechanical or solvent'),
            ('Refined', 'No', 'Yes', 'Yes'), ('Bleached', 'No', 'Yes', 'Yes'), ('Deodorised', 'No', 'Yes', 'Yes'),
            ('Flavour', 'Naturally mild', 'Neutral', 'Neutral'), ('Added antioxidants', 'None', 'May be added', 'May be added')]
    xs = [150, 540, 990, 1425, 1860]; top = y + 140; rh = 84; hh = 96
    d.rounded_rectangle((xs[1], top, xs[2], top + hh + rh * len(rows) + 14), 24, fill=KHAKI)
    for j, c in enumerate(['', 'Groundly Safflower', 'Refined Safflower', 'Refined Sunflower']):
        if j: d.text(((xs[j] + xs[j + 1]) / 2, top + 66), c, font=fS(42), fill=BROWN if j == 1 else CREAM, anchor='ms')
    yy = top + hh
    for r in rows:
        d.line([(xs[0], yy), (xs[4], yy)], fill=(70, 86, 126), width=2)
        d.text((xs[0] + 6, yy + 56), r[0], font=fS(42), fill=CREAM, anchor='ls')
        for j in range(1, 4):
            d.text(((xs[j] + xs[j + 1]) / 2, yy + 56), r[j], font=fS(40) if j == 1 else fR(38), fill=BROWN if j == 1 else MUTED, anchor='ms')
        yy += rh
    print('07 table ends', yy)
    band_text(d, 'If you\u2019re accustomed to a neutral cooking oil, cold-pressed safflower is an easy switch.', fI(52))
    save(im, '07', 'comparison')
if __name__ == '__main__':
    for w in (sys.argv[1:] or ['01', '02', '03', '04', '05', '06', '07']): globals()['img' + w]()
