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
NAVY, CREAM, INKD, BODY = (34, 50, 92), (250, 244, 232), (58, 29, 21), (92, 76, 72)
ACC, ACC_L, GOLD, HAIR = (34, 50, 92), (240, 216, 166), (160, 120, 47), (206, 192, 172)
BROWN_T, GOLD_D = (70, 36, 22), (130, 92, 30)
UP = '/mnt/user-data/uploads/'
P = dict(tile=UP + '987577d5-image.png', pour=UP + '20eceaaa-image.png', kitchen=UP + '6a5597e4-image.png', flower=UP + '7614fcbd-image.jpg', field=UP + '0dd454bc-image.jpg',
         studio_front=UP + '235c2675-image.jpg', studio_angle=UP + '36c4a1c6-image.jpg')
OUT = '/home/claude/out/store7/Safflower_'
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
    import os; os.makedirs('/home/claude/out/store7', exist_ok=True)
    im.convert('RGB').save(f'{OUT}{n}_{slug}.jpg', quality=95); print('saved', n, slug)
def squarecrop(img, cx=0.5, cy=0.5):
    w, h = img.size; s = min(w, h); x = int((w - s) * cx); y = int((h - s) * cy)
    return img.crop((x, y, x + s, y + s)).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 50, 2))

def facts(d, x, y, items, w, dark=False, lab_size=34, val_size=50):
    """typographic fact list: small caps label + value, separated by hairlines"""
    hc = (255, 255, 255, 90) if dark else HAIR
    for lab, val in items:
        d.line([(x, y), (x + w, y)], fill=(236, 214, 180) if dark else HAIR, width=2); y += 70
        if lab: spaced(d, x, y, lab.upper(), fS(lab_size), ACC_L if dark else GOLD, 10); 
        vx = x + (230 if lab else 0)
        d.text((vx, y + 2), val, font=fS(val_size), fill=CREAM if dark else INKD, anchor='ls'); y += 40
    d.line([(x, y), (x + w, y)], fill=(236, 214, 180) if dark else HAIR, width=2)
    return y
def fit_photo(key, top, bot, left_share=0.5):
    """Scale so rows top..bot fill the height, then pad the width to 2000 with a thin mirrored edge (no blur, no stretching)."""
    ph = load(key).crop((0, top, None or 1122, bot)); sc = H / ph.height
    ph = ph.resize((round(ph.width * sc), H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
    ext = W - ph.width; lp = int(ext * left_share); rp = ext - lp
    a = cv2.copyMakeBorder(np.asarray(ph), 0, 0, lp, rp, cv2.BORDER_REFLECT)
    return Image.fromarray(a).convert('RGBA'), sc, lp
# ===== one text system for every slide =====
TX, EYE_Y, HL_Y, HLS = 110, 260, 270, 100
def top(d, eyebrow, lines, dark=False, x=TX):
    spaced(d, x, EYE_Y, eyebrow.upper(), fS(36), ACC_L if dark else NAVY, 12)
    return headline(d, x - 4, HL_Y, lines, HLS, CREAM if dark else INKD, ACC_L if dark else ACC)
def sub(d, y, text, w, dark=False, x=TX): return para(d, x, y + 20, text, fI(50), CREAM if dark else BODY, w, 58)
def body(d, y, text, w, dark=False, x=TX): return para(d, x, y + 14, text, fR(38), CREAM if dark else BODY, w, 52)
def facts(d, y, items, w, dark=False, x=TX):
    lc = (236, 214, 176) if dark else (150, 132, 112)
    y += 50
    for lab, vals in items:
        d.line([(x, y), (x + w, y)], fill=lc, width=2); y += 56
        spaced(d, x, y, lab.upper(), fS(30), ACC_L if dark else NAVY, 9); y += 54
        for v in vals: d.text((x, y), v, font=fS(44), fill=CREAM if dark else INKD, anchor='ls'); y += 50
        y -= 20
    d.line([(x, y + 20), (x + w, y + 20)], fill=lc, width=2)
    return y + 20
def img01():
    im, sc, lp = fit_photo('pour', 117, 1335, 0.0); d = ImageDraw.Draw(im)
    y = top(d, 'Cold-pressed', [[('Safflower ', False), ('Oil', True)]], dark=True)
    y = sub(d, y, 'A naturally mild oil for everyday Indian cooking.', 700, dark=True)
    facts(d, 830, [('Pressing', ['Single-pressed']), ('Process', ['Unrefined']), ('Ingredients', ['Nothing added'])], 360, dark=True)
    mark(im, dark=True); save(im, '01', 'intro')
def img02():
    im, sc, lp = fit_photo('tile', 113, 1290, 1.0); d = ImageDraw.Draw(im)
    y = top(d, 'The ingredient', [[('Made', False)], [('entirely', False)], [('from', False)], [('safflower', True)], [('seeds.', False)]])
    y = sub(d, y, 'You may know safflower as Kardi.', 400)
    y = body(d, y, 'Beneath those bright orange petals are small, ivory-coloured seeds.', 400)
    facts(d, y, [('The only ingredient', ['Safflower seeds'])], 400)
    mark(im); save(im, '02', 'ingredient')
def img06():
    im, sc, lp = fit_photo('kitchen', 116, 1345, 1.0); d = ImageDraw.Draw(im)
    y = top(d, 'In your kitchen', [[('Cooking', False)], [('with', False)], [('safflower', True)], [('oil.', False)]])
    y = sub(d, y, 'A good choice when you\u2019d like your ingredients to do most of the flavouring.', 400)
    facts(d, y, [('Flavour', ['Mild and neutral']), ('Aroma', ['Light and delicate']), ('Good for', ['Saut\u00e9ing, marinating', 'and dressing salads'])], 400)
    mark(im); save(im, '06', 'in_your_kitchen')
# ---------- studio helper ----------
def studio(key, shift):
    ph = load(key).resize((W, H), Image.LANCZOS)
    return extend(ph.crop((0, 0, W - shift, H)), W, shift)
def img03():
    im = studio('studio_front', 420); d = ImageDraw.Draw(im)
    y = top(d, 'Single pressing', [[('We press our', False)], [('safflower seeds', False)], [('just once.', True)]])
    y = sub(d, y, 'That helps preserve their delicate flavour.', 700)
    y = facts(d, y, [('Step 01', ['Pressed once']), ('Step 02', ['Left to settle naturally']), ('Step 03', ['Then bottled'])], 640)
    body(d, y + 10, 'Then we wait. Once the oil settles naturally, we bottle it.', 640)
    mark(im); save(im, '03', 'single_pressing')
def img04():
    im = studio('studio_angle', 420); d = ImageDraw.Draw(im)
    y = top(d, 'Nutrition', [[('A little about', False)], [('the ', False), ('fats', True), (' in', False)], [('your oil.', False)]])
    y = sub(d, y, 'Safflower oil is naturally high in unsaturated fats.', 700)
    facts(d, y, [('High in PUFA', ['Polyunsaturated fatty acids']), ('Contains MUFA', ['Monounsaturated fatty acids'])], 640)
    mark(im); save(im, '04', 'nutrition')
def img05():
    ph = load('field'); w, h = ph.size; ch = int(w * 1040 / W); y0 = int((h - ch) * 0.45)
    top = ph.crop((0, y0, w, y0 + ch)).resize((W, 1040), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 50, 2))
    bg = studio('studio_front', 0) if False else None
    im = Image.new('RGBA', (W, H), (244, 238, 227, 255)); im.paste(top, (0, 0))
    n = np.clip(np.asarray(im).astype(np.float32) + np.random.default_rng(4).normal(0, 1.8, (H, W, 4)) * np.array([1, 1, 1, 0]) * (np.arange(H)[:, None, None] > 1040), 0, 255).astype(np.uint8)
    im = Image.fromarray(n, 'RGBA'); d = ImageDraw.Draw(im)
    spaced(d, W - MX - 330, 1000, 'REAL PHOTO \u00b7 OUR FIELDS', fS(28), (250, 244, 232), 8)
    spaced(d, TX, 1150, 'OUR STORY', fS(36), NAVY, 12)
    y = headline(d, TX - 4, 1160, [[('We were ', False), ('farmers', True), (' long before', False)], [('we were Groundly.', False)]], HLS, INKD, ACC)
    y += 10
    for t in ['For as long as anyone in our family can remember, farming has been our only livelihood. Generation after generation, we\u2019ve grown food and seen how much it can change on its way from the farm to the kitchen.',
              'That\u2019s what led us to start Groundly. We began with oil. Most meals in our kitchen do, too.']:
        y = body(d, y + 8, t, 1760)
    d.text((TX, y + 90), 'Groundly. Food untouched.', font=fHI(50), fill=ACC, anchor='ls')
    mark(im); save(im, '05', 'our_story')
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
    y = top(d, 'The comparison', [[('Safflower and', False)], [('sunflower.', False)], [('Easily confused.', True)]])
    sub(d, y, 'They\u2019re two different plants that produce two different cooking oils.', 760)
    rows = [('Made from', 'Safflower seeds', 'Safflower seeds', 'Sunflower seeds'), ('Extraction', 'Cold-pressed once', 'Mechanical or solvent', 'Mechanical or solvent'),
            ('Refined', 'No', 'Yes', 'Yes'), ('Bleached', 'No', 'Yes', 'Yes'), ('Deodorised', 'No', 'Yes', 'Yes'),
            ('Flavour', 'Naturally mild', 'Neutral', 'Neutral'), ('Added antioxidants', 'None', 'May be added', 'May be added')]
    xs = [MX, 520, 940, 1390, 1860]; ttop = 1060; rh = 78; hh = 92
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((xs[1], ttop - 6, xs[2], ttop + hh + rh * 7 + 14), 22, fill=NAVY)
    for j, c in enumerate(['', 'Groundly Safflower', 'Refined Safflower', 'Refined Sunflower']):
        if j: d.text(((xs[j] + xs[j + 1]) / 2, ttop + 62), c, font=fS(42), fill=CREAM if j == 1 else INKD, anchor='ms')
    yy = ttop + hh
    for r in rows:
        d.line([(xs[0], yy), (xs[4], yy)], fill=(214, 204, 188), width=2)
        d.text((xs[0], yy + 56), r[0], font=fS(42), fill=INKD, anchor='ls')
        for j in range(1, 4): d.text(((xs[j] + xs[j + 1]) / 2, yy + 56), r[j], font=fS(40) if j == 1 else fR(38), fill=CREAM if j == 1 else BODY, anchor='ms')
        yy += rh
    para(d, MX, yy + 30, 'If you\u2019re accustomed to a neutral cooking oil, cold-pressed safflower is an easy switch.', fI(50), BODY, 1300, 60)
    mark(im); save(im, '07', 'comparison')
if __name__ == '__main__':
    for w in (sys.argv[1:] or ['01', '02', '03', '04', '05', '06', '07']): globals()['img' + w]()
