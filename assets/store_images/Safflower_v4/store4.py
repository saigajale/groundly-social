# Store images v4: photo-led. Real farm + studio photos, serif headline with one italic accent word, navy callout tags.
import sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
F = '/root/.fonts/'; L = '/home/claude/zipin/09_Logos/'; CT = '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/'
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
fH = lambda s: ImageFont.truetype(CT + 'CrimsonText-SemiBold.ttf', s)
fHI = lambda s: ImageFont.truetype(CT + 'CrimsonText-SemiBoldItalic.ttf', s)
fI = lambda s: ImageFont.truetype(CT + 'CrimsonText-Italic.ttf', s)
W = H = 2000; MX = 140
NAVY, CREAM, INKD, BODY = (34, 50, 92), (250, 244, 232), (40, 34, 36), (78, 68, 70)
ACC, ACC_L = (198, 84, 28), (246, 170, 96)
UP = '/mnt/user-data/uploads/'
P = dict(pour=UP + '20eceaaa-image.png', kitchen=UP + '6a5597e4-image.png', flower=UP + '7614fcbd-image.jpg', field=UP + '0dd454bc-image.jpg',
         studio_front=UP + '235c2675-image.jpg', studio_angle=UP + '36c4a1c6-image.jpg')
OUT = '/home/claude/out/store4/Safflower_'
def load(k): return ImageOps.exif_transpose(Image.open(P[k])).convert('RGB')
def wrap(d, text, font, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: out.append(cur); cur = w
    return out + [cur]
def para(d, x, y, text, font, fill, maxw, lh):
    for ln in wrap(d, text, font, maxw): y += lh; d.text((x, y), ln, font=font, fill=fill, anchor='ls')
    return y
def spaced(d, x, y, s, font, fill, sp):
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
def headline(d, x, y, lines, size, col, acc):
    """lines: list of lists of (text, italic?)"""
    for ln in lines:
        y += int(size * 1.02); xx = x
        for t, it in ln:
            f = fHI(size) if it else fH(size); d.text((xx, y), t, font=f, fill=acc if it else col, anchor='ls'); xx += d.textlength(t, font=f)
    return y
def tag(im, text, x, y, target=None, side='l', small=None, dark=False):
    """pill at (x,y)=left-baseline anchor box; optional leader to target point"""
    d = ImageDraw.Draw(im); f = fS(44); f2 = fR(34)
    tw = d.textlength(text, font=f); w = tw + 70 + (d.textlength(small, font=f2) + 24 if small else 0); h = 86
    x0 = x if side == 'l' else x - w
    if target:
        sx = x0 + w if target[0] > x0 + w / 2 else x0; sy = y + h / 2
        d.line([(sx, sy), target], fill=CREAM if dark else NAVY, width=3)
        d.ellipse((target[0] - 9, target[1] - 9, target[0] + 9, target[1] + 9), fill=CREAM if dark else NAVY)
        d.ellipse((target[0] - 18, target[1] - 18, target[0] + 18, target[1] + 18), outline=CREAM if dark else NAVY, width=2)
    d.rounded_rectangle((x0, y, x0 + w, y + h), h / 2, fill=NAVY)
    d.text((x0 + 35, y + 58), text, font=f, fill=CREAM, anchor='ls')
    if small: d.text((x0 + 35 + tw + 24, y + 56), small, font=f2, fill=(196, 202, 220), anchor='ls')
    return w
def mark(im, dark=False):
    wm = Image.open(L + ('wordmark_cream.png' if dark else 'wordmark_brown.png')).convert('RGBA'); ww = 230
    wm = wm.resize((ww, int(wm.height * ww / wm.width)), Image.LANCZOS); im.alpha_composite(wm, (W - MX - ww, H - 130 - wm.height // 2))
def scrim(im, y0, y1, a0, a1, col=(20, 16, 14)):
    g = np.zeros((H, 1), np.float32); g[y0:y1, 0] = np.linspace(a0, a1, y1 - y0)
    if y1 < H: g[y1:, 0] = a1
    a = Image.fromarray((np.repeat(g, W, 1) * 255).astype(np.uint8)); lay = Image.new('RGBA', (W, H), col + (0,)); lay.putalpha(a); im.alpha_composite(lay)
def extend(img, total_w, place_x):
    """place img (already at H tall) at place_x in a total_w canvas, filling sides by stretching edge columns, blurred, with grain"""
    w, h = img.size; a = np.asarray(img)
    out = np.zeros((h, total_w, 3), np.uint8); out[:, place_x:place_x + w] = a
    if place_x > 0:
        edge = a[:, :6].mean(1, keepdims=True).astype(np.uint8); fill = np.repeat(edge, place_x, 1)
        out[:, :place_x] = cv2.GaussianBlur(fill, (0, 0), 25)
    r = total_w - place_x - w
    if r > 0:
        edge = a[:, -6:].mean(1, keepdims=True).astype(np.uint8); fill = np.repeat(edge, r, 1)
        out[:, place_x + w:] = cv2.GaussianBlur(fill, (0, 0), 25)
    # feather the seam
    for xs in ([place_x] if place_x > 0 else []) + ([place_x + w] if r > 0 else []):
        x0, x1 = max(0, xs - 40), min(total_w, xs + 40); out[:, x0:x1] = cv2.GaussianBlur(out[:, x0:x1], (0, 0), 6)
    n = np.random.default_rng(5).normal(0, 2.0, out.shape).astype(np.float32)
    mask = np.ones((1, total_w, 1), np.float32); mask[:, place_x:place_x + w] = 0
    out = np.clip(out + n * mask, 0, 255).astype(np.uint8)
    return Image.fromarray(out).convert('RGBA')
def save(im, n, slug):
    import os; os.makedirs('/home/claude/out/store4', exist_ok=True)
    im.convert('RGB').save(f'{OUT}{n}_{slug}.jpg', quality=95); print('saved', n, slug)
def squarecrop(img, cx=0.5, cy=0.5):
    w, h = img.size; s = min(w, h); x = int((w - s) * cx); y = int((h - s) * cy)
    return img.crop((x, y, x + s, y + s)).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 50, 2))

# ---------- 01 Introduction: golden pour ----------
def img01():
    ph = load('pour'); s = H / ph.height; ph = ph.resize((round(ph.width * s), H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 50, 2))
    im = extend(ph, W, 0); d = ImageDraw.Draw(im)
    scrim(im, 0, 700, 0.30, 0.0)
    d = ImageDraw.Draw(im)
    spaced(d, MX, 210, 'COLD-PRESSED', fS(40), CREAM, 13)
    y = headline(d, MX - 4, 220, [[('Safflower', False)], [('Oil', True)]], 160, CREAM, ACC_L)
    para(d, MX, y + 10, 'A naturally mild oil for everyday Indian cooking.', fI(56), CREAM, 560, 64)
    bx = int(930 * s)  # right edge of the bottle in the photo
    for i, t in enumerate(['Single-pressed', 'Unrefined', 'Nothing added']):
        ty = 1060 + i * 150; tag(im, t, W - 70, ty, target=(bx - 40, ty + 43 + (i - 1) * 60), side='r')
    mark(im)
    save(im, '01', 'intro')
# ---------- 02 The ingredient: real farm flower ----------
def img02():
    im = squarecrop(load('flower'), 0.5, 0.62).convert('RGBA')
    scrim(im, 0, 1000, 0.72, 0.0); scrim(im, 1300, 2000, 0.0, 0.66)
    d = ImageDraw.Draw(im)
    spaced(d, MX, 200, 'THE INGREDIENT', fS(40), CREAM, 13)
    y = headline(d, MX - 4, 210, [[('Made entirely from', False)], [('safflower', True), (' seeds.', False)]], 140, CREAM, ACC_L)
    para(d, MX, y + 10, 'You may know safflower as Kardi.', fI(62), CREAM, 1500, 72)
    para(d, MX, 1740, 'Beneath those bright orange petals are small, ivory-coloured seeds.', fR(44), CREAM, 1300, 60)
    d.text((MX, 1880), 'They\u2019re the only ingredient we need.', font=fH(64), fill=CREAM, anchor='ls')
    tag(im, 'Kardi', 1460, 760, target=(1150, 930), small='safflower in bloom', dark=True)
    d = ImageDraw.Draw(im); spaced(d, W - MX - 470, 1880, 'REAL PHOTO \u00b7 OUR FIELDS', fS(30), (236, 228, 212), 9)
    save(im, '02', 'ingredient')
# ---------- studio bottle helper ----------
def studio(key, shift):
    ph = load(key).resize((W, H), Image.LANCZOS)
    im = extend(ph.crop((0, 0, W - shift, H)), W, shift)
    a = np.asarray(ph.convert('L')).astype(int); bg = np.median(a[:200, :200])
    m = np.abs(a - bg) > 28; ys, xs = np.where(m[:, 300:1700]); xs = xs + 300
    box = (xs.min() + shift, ys.min(), xs.max() + shift, ys.max())
    return im, box
def img03():
    im, (x0, y0, x1, y1) = studio('studio_front', 420); d = ImageDraw.Draw(im)
    spaced(d, MX, 300, 'SINGLE PRESSING', fS(40), ACC, 13)
    y = headline(d, MX - 4, 310, [[('We press our', False)], [('safflower seeds', False)], [('just once.', True)]], 132, INKD, ACC)
    y = para(d, MX, y + 20, 'That helps preserve their delicate flavour.', fI(58), BODY, 720, 68)
    para(d, MX, y + 30, 'Then we wait. Once the oil settles naturally, we bottle it.', fR(42), BODY, 680, 58)
    for i, t in enumerate(['Pressed once', 'Left to settle naturally', 'Then bottled']):
        tag(im, f'{i + 1}   {t}', MX, 1200 + i * 140)
    mark(im); save(im, '03', 'single_pressing')
def img04():
    im, (x0, y0, x1, y1) = studio('studio_angle', 420); d = ImageDraw.Draw(im)
    spaced(d, MX, 300, 'NUTRITION', fS(40), ACC, 13)
    y = headline(d, MX - 4, 310, [[('A little about', False)], [('the ', False), ('fats', True), (' in', False)], [('your oil.', False)]], 140, INKD, ACC)
    y = para(d, MX, y + 20, 'Safflower oil is naturally high in unsaturated fats.', fI(58), BODY, 720, 68)
    hgt = y1 - y0
    tag(im, 'High in PUFA', MX, 1250, target=(x0 + 70, 1293), small='Polyunsaturated fatty acids')
    tag(im, 'Contains MUFA', MX, 1400, target=(x0 + 90, 1443), small='Monounsaturated fatty acids')
    mark(im); save(im, '04', 'nutrition')
def img05():
    im = squarecrop(load('field'), 0.5, 0.55).convert('RGBA')
    scrim(im, 0, 1300, 0.62, 0.38); scrim(im, 1300, 2000, 0.38, 0.72)
    d = ImageDraw.Draw(im)
    spaced(d, MX, 230, 'OUR STORY', fS(40), (236, 214, 170), 13)
    y = headline(d, MX - 4, 240, [[('We were ', False), ('farmers', True), (' long', False)], [('before we were Groundly.', False)]], 128, CREAM, ACC_L)
    y += 40
    for t in ['For as long as anyone in our family can remember, farming has been our only livelihood.',
              'Generation after generation, we\u2019ve grown food and seen how much it can change on its way from the farm to the kitchen.',
              'That\u2019s what led us to start Groundly. We began with oil. Most meals in our kitchen do, too.']:
        y = para(d, MX, y + 26, t, fR(50), CREAM, 1640, 70)
    d.text((MX, y + 140), 'Groundly. Food untouched.', font=fHI(80), fill=ACC_L, anchor='ls')
    spaced(d, W - MX - 360, 1880, 'REAL PHOTO \u00b7 OUR FIELDS', fS(30), (236, 228, 212), 9)
    save(im, '05', 'our_story')
def img06():
    ph = load('kitchen'); s = H / ph.height; ph = ph.resize((round(ph.width * s), H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 50, 2))
    im = extend(ph, W, W - ph.width)
    fog = Image.new('L', (W, H), 0); fd = ImageDraw.Draw(fog)
    for x in range(900): fd.line([(x, 0), (x, H)], fill=int(205 * (1 - x / 900) ** 1.6))
    fl = Image.new('RGBA', (W, H), (248, 242, 232, 0)); fl.putalpha(fog); im.alpha_composite(fl)
    d = ImageDraw.Draw(im)
    spaced(d, MX, 240, 'IN YOUR KITCHEN', fS(40), ACC, 13)
    y = headline(d, MX - 4, 250, [[('Cooking with', False)], [('safflower', True)], [('oil.', False)]], 112, INKD, ACC)
    para(d, MX, y + 20, 'A good choice when you\u2019d like your ingredients to do most of the flavouring.', fI(50), BODY, 500, 60)
    px = W - ph.width
    tag(im, 'Flavour', W - 70, 1220, small='Mild and neutral', side='r')
    tag(im, 'Aroma', W - 70, 1360, small='Light and delicate', side='r')
    tag(im, 'Good for', W - 70, 1500, small='Saut\u00e9ing, marinating, salads', side='r')
    mark(im); save(im, '06', 'in_your_kitchen')
def img07():
    ph = load('studio_front').resize((W, H), Image.LANCZOS)
    strip = np.asarray(ph)[:, :260]; bg = cv2.resize(strip, (W, H), interpolation=cv2.INTER_LINEAR); bg = cv2.GaussianBlur(bg, (0, 0), 30)
    bg = np.clip(bg + np.random.default_rng(2).normal(0, 2.0, bg.shape), 0, 255).astype(np.uint8)
    im = Image.fromarray(bg).convert('RGBA')
    b = Image.open('/home/claude/photos/safflower_front_cut.png').convert('RGBA'); bh = 840; b = b.resize((int(b.width * bh / b.height), bh), Image.LANCZOS)
    bx, base = 1640, 990
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse((bx - b.width * 0.6, base - 16, bx + b.width * 0.6, base + 14), fill=150)
    shl = Image.new('RGBA', (W, H), (30, 24, 20, 0)); shl.putalpha(sh.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(shl)
    im.alpha_composite(b, (int(bx - b.width / 2), base - bh))
    d = ImageDraw.Draw(im)
    spaced(d, MX, 240, 'THE COMPARISON', fS(40), ACC, 13)
    y = headline(d, MX - 4, 250, [[('Safflower and', False)], [('sunflower.', False)], [('Easily confused.', True)]], 120, INKD, ACC)
    para(d, MX, y + 20, 'They\u2019re two different plants that produce two different cooking oils.', fI(52), BODY, 760, 62)
    rows = [('Made from', 'Safflower seeds', 'Safflower seeds', 'Sunflower seeds'), ('Extraction', 'Cold-pressed once', 'Mechanical or solvent', 'Mechanical or solvent'),
            ('Refined', 'No', 'Yes', 'Yes'), ('Bleached', 'No', 'Yes', 'Yes'), ('Deodorised', 'No', 'Yes', 'Yes'),
            ('Flavour', 'Naturally mild', 'Neutral', 'Neutral'), ('Added antioxidants', 'None', 'May be added', 'May be added')]
    xs = [MX, 520, 940, 1390, 1860]; top = 1060; rh = 78; hh = 92
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((xs[1], top - 6, xs[2], top + hh + rh * 7 + 14), 22, fill=NAVY)
    for j, c in enumerate(['', 'Groundly Safflower', 'Refined Safflower', 'Refined Sunflower']):
        if j: d.text(((xs[j] + xs[j + 1]) / 2, top + 62), c, font=fS(42), fill=CREAM if j == 1 else INKD, anchor='ms')
    yy = top + hh
    for r in rows:
        d.line([(xs[0], yy), (xs[4], yy)], fill=(214, 204, 188), width=2)
        d.text((xs[0], yy + 56), r[0], font=fS(42), fill=INKD, anchor='ls')
        for j in range(1, 4): d.text(((xs[j] + xs[j + 1]) / 2, yy + 56), r[j], font=fS(40) if j == 1 else fR(38), fill=CREAM if j == 1 else BODY, anchor='ms')
        yy += rh
    para(d, MX, yy + 30, 'If you\u2019re accustomed to a neutral cooking oil, cold-pressed safflower is an easy switch.', fI(50), BODY, 1300, 60)
    mark(im); save(im, '07', 'comparison')
if __name__ == '__main__':
    for w in (sys.argv[1:] or ['01', '02', '03', '04', '05', '06', '07']): globals()['img' + w]()
