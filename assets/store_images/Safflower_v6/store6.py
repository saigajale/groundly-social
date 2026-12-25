# Store images v6: one uniform layout. Cream text column (left) + sharp, cropped photo (right). No blur, no stretching.
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
F = '/root/.fonts/'; L = '/home/claude/zipin/09_Logos/'; CT = '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/'
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
fH = lambda s: ImageFont.truetype(CT + 'CrimsonText-SemiBold.ttf', s)
fHI = lambda s: ImageFont.truetype(CT + 'CrimsonText-SemiBoldItalic.ttf', s)
fI = lambda s: ImageFont.truetype(CT + 'CrimsonText-Italic.ttf', s)
W = H = 2000; COL = 700; MX = 100; TW = COL - 2 * MX
CREAM_BG, BROWN, BODY, GOLD, NAVY, HAIR, CREAM = (245, 239, 228), (58, 29, 21), (92, 76, 72), (160, 120, 47), (34, 50, 92), (214, 200, 178), (250, 244, 232)
UP = '/mnt/user-data/uploads/'
P = dict(pour=UP + '20eceaaa-image.png', tile=UP + '987577d5-image.png', kitchen=UP + '6a5597e4-image.png', field=UP + '0dd454bc-image.jpg',
         studio_front=UP + '235c2675-image.jpg', studio_angle=UP + '36c4a1c6-image.jpg')
OUT = '/home/claude/out/store6/Safflower_'
# --- type system (identical on every slide) ---
EY_Y, HL_Y, HL_SIZE = 250, 262, 94
def spaced(d, x, y, s, font, fill, sp):
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
def wrap(d, text, font, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: out.append(cur); cur = w
    return out + [cur]
def para(d, y, text, font, fill, lh, x=MX, maxw=TW):
    for ln in wrap(d, text, font, maxw): y += lh; d.text((x, y), ln, font=font, fill=fill, anchor='ls')
    return y
def eyebrow(d, s, x=MX): spaced(d, x, EY_Y, s.upper(), fS(34), GOLD, 11)
def headline(d, lines, x=MX, y=HL_Y, size=HL_SIZE):
    for ln in lines:
        y += int(size * 1.02); xx = x
        for t, it in ln:
            f = fHI(size) if it else fH(size); d.text((xx, y), t, font=f, fill=NAVY if it else BROWN, anchor='ls'); xx += d.textlength(t, font=f)
    return y
def sub(d, y, text): return para(d, y + 24, text, fI(50), BODY, 58)
def body(d, y, text): return para(d, y + 20, text, fR(38), BODY, 54)
def rule(d, y, x=MX, w=TW): d.line([(x, y), (x + w, y)], fill=HAIR, width=2)
def facts(d, y, items):
    """label (small gold caps) above value (brown), hairlines between - same on every slide"""
    y += 70
    for lab, vals in items:
        rule(d, y); y += 60
        spaced(d, MX, y, lab.upper(), fS(30), GOLD, 9); y += 58
        for v in vals: d.text((MX, y), v, font=fS(46), fill=BROWN, anchor='ls'); y += 52
        y -= 22
    rule(d, y + 30)
    return y + 30
def mark(im, x=MX):
    wm = Image.open(L + 'wordmark_brown.png').convert('RGBA'); ww = 210
    wm = wm.resize((ww, int(wm.height * ww / wm.width)), Image.LANCZOS); im.alpha_composite(wm, (x, H - 150 - wm.height // 2))
# --- canvas: cream column + cropped photo ---
def load(k): return ImageOps.exif_transpose(Image.open(P[k])).convert('RGB')
def canvas(key, crop_x=None, crop_box=None):
    ph = load(key)
    pw = W - COL
    if crop_box is None:
        s = H / ph.height; cw = round(pw / s); x0 = crop_x if crop_x is not None else (ph.width - cw) // 2
        crop_box = (x0, 0, x0 + cw, ph.height)
    ph = ph.crop(crop_box).resize((pw, H), Image.LANCZOS)
    if ph.size[0] * 1.0 / (crop_box[2] - crop_box[0]) > 1.05: ph = ph.filter(ImageFilter.UnsharpMask(1.2, 40, 2))
    im = Image.new('RGBA', (W, H), CREAM_BG + (255,)); im.paste(ph, (COL, 0))
    return im, ImageDraw.Draw(im)
def save(im, n, slug):
    import os; os.makedirs('/home/claude/out/store6', exist_ok=True)
    im.convert('RGB').save(f'{OUT}{n}_{slug}.jpg', quality=95); print('saved', n, slug)

def img01():
    im, d = canvas('pour', crop_x=200)
    eyebrow(d, 'Cold-pressed')
    y = headline(d, [[('Safflower', False)], [('Oil', True)]], size=132)
    y = sub(d, y, 'A naturally mild oil for everyday Indian cooking.')
    facts(d, y, [('Pressing', ['Single-pressed']), ('Process', ['Unrefined']), ('Ingredients', ['Nothing added'])])
    mark(im); save(im, '01', 'intro')
def img02():
    im, d = canvas('tile', crop_x=30)
    eyebrow(d, 'The ingredient')
    y = headline(d, [[('Made entirely', False)], [('from', False)], [('safflower', True)], [('seeds.', False)]])
    y = sub(d, y, 'You may know safflower as Kardi.')
    y = body(d, y, 'Beneath those bright orange petals are small, ivory-coloured seeds.')
    y += 60; rule(d, y)
    para(d, y + 10, 'They\u2019re the only ingredient we need.', fH(50), BROWN, 60)
    mark(im); save(im, '02', 'ingredient')
def img03():
    im, d = canvas('studio_front', crop_box=(330, 0, 1630, 2000))
    eyebrow(d, 'Single pressing')
    y = headline(d, [[('We press', False)], [('our safflower', False)], [('seeds', False)], [('just once.', True)]])
    y = sub(d, y, 'That helps preserve their delicate flavour.')
    y = facts(d, y, [('Step 01', ['Pressed once']), ('Step 02', ['Left to settle naturally']), ('Step 03', ['Then bottled'])])
    body(d, y + 10, 'Then we wait. Once the oil settles naturally, we bottle it.')
    mark(im); save(im, '03', 'single_pressing')
def img04():
    im, d = canvas('studio_angle', crop_box=(360, 0, 1660, 2000))
    eyebrow(d, 'Nutrition')
    y = headline(d, [[('A little about', False)], [('the ', False), ('fats', True), (' in', False)], [('your oil.', False)]])
    y = sub(d, y, 'Safflower oil is naturally high in unsaturated fats.')
    facts(d, y, [('High in PUFA', ['Polyunsaturated', 'fatty acids']), ('Contains MUFA', ['Monounsaturated', 'fatty acids'])])
    mark(im); save(im, '04', 'nutrition')
def img05():
    im, d = canvas('field', crop_x=None)
    eyebrow(d, 'Our story')
    y = headline(d, [[('We were', False)], [('farmers', True), (' long', False)], [('before we were', False)], [('Groundly.', False)]], size=86)
    for t in ['For as long as anyone in our family can remember, farming has been our only livelihood.',
              'Generation after generation, we\u2019ve grown food and seen how much it can change on its way from the farm to the kitchen.',
              'That\u2019s what led us to start Groundly. We began with oil. Most meals in our kitchen do, too.']:
        y = body(d, y + 6, t)
    y += 50; rule(d, y)
    d.text((MX, y + 80), 'Groundly. Food untouched.', font=fHI(52), fill=NAVY, anchor='ls')
    d2 = ImageDraw.Draw(im); spaced(d2, COL + 40, H - 50, 'REAL PHOTO \u00b7 OUR FIELDS', fS(26), CREAM, 8)
    mark(im); save(im, '05', 'our_story')
def img06():
    im, d = canvas('kitchen', crop_x=185)
    eyebrow(d, 'In your kitchen')
    y = headline(d, [[('Cooking with', False)], [('safflower', True)], [('oil.', False)]])
    y = sub(d, y, 'A good choice when you\u2019d like your ingredients to do most of the flavouring.')
    facts(d, y, [('Flavour', ['Mild and neutral']), ('Aroma', ['Light and delicate']), ('Good for', ['Saut\u00e9ing, marinating', 'and dressing salads'])])
    mark(im); save(im, '06', 'in_your_kitchen')
def img07():
    im = Image.new('RGBA', (W, H), CREAM_BG + (255,)); d = ImageDraw.Draw(im)
    b = Image.open('/home/claude/photos/safflower_front_cut.png').convert('RGBA'); bh = 760; b = b.resize((int(b.width * bh / b.height), bh), Image.LANCZOS)
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse((1640 - b.width * 0.6, 976, 1640 + b.width * 0.6, 1004), fill=140)
    shl = Image.new('RGBA', (W, H), (30, 24, 20, 0)); shl.putalpha(sh.filter(ImageFilter.GaussianBlur(12))); im.alpha_composite(shl)
    im.alpha_composite(b, (1640 - b.width // 2, 990 - bh)); d = ImageDraw.Draw(im)
    eyebrow(d, 'The comparison')
    y = headline(d, [[('Safflower and sunflower.', False)], [('Easily confused.', True)]])
    para(d, y + 24, 'They\u2019re two different plants that produce two different cooking oils.', fI(50), BODY, 58, maxw=1100)
    rows = [('Made from', 'Safflower seeds', 'Safflower seeds', 'Sunflower seeds'), ('Extraction', 'Cold-pressed once', 'Mechanical or solvent', 'Mechanical or solvent'),
            ('Refined', 'No', 'Yes', 'Yes'), ('Bleached', 'No', 'Yes', 'Yes'), ('Deodorised', 'No', 'Yes', 'Yes'),
            ('Flavour', 'Naturally mild', 'Neutral', 'Neutral'), ('Added antioxidants', 'None', 'May be added', 'May be added')]
    xs = [MX, 500, 930, 1390, 1900]; top = 1070; rh = 78; hh = 92
    d.rounded_rectangle((xs[1], top - 6, xs[2], top + hh + rh * 7 + 14), 20, fill=NAVY)
    for j, c in enumerate(['', 'Groundly Safflower', 'Refined Safflower', 'Refined Sunflower']):
        if j: d.text(((xs[j] + xs[j + 1]) / 2, top + 62), c, font=fS(42), fill=CREAM if j == 1 else BROWN, anchor='ms')
    yy = top + hh
    for r in rows:
        rule(d, yy, xs[0], xs[4] - xs[0]); d.text((xs[0], yy + 54), r[0], font=fS(42), fill=BROWN, anchor='ls')
        for j in range(1, 4): d.text(((xs[j] + xs[j + 1]) / 2, yy + 54), r[j], font=fS(40) if j == 1 else fR(38), fill=CREAM if j == 1 else BODY, anchor='ms')
        yy += rh
    para(d, yy + 20, 'If you\u2019re accustomed to a neutral cooking oil, cold-pressed safflower is an easy switch.', fI(46), BODY, 56, maxw=1500)
    mark(im, x=W - MX - 210); save(im, '07', 'comparison')
if __name__ == '__main__':
    for w in (sys.argv[1:] or ['01', '02', '03', '04', '05', '06', '07']): globals()['img' + w]()
