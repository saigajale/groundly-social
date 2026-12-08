# Parcel insert card, A6 105x148mm @300dpi + 3mm bleed, double-sided, platform-neutral
from PIL import Image, ImageDraw, ImageFont
F = '/root/.fonts/'; L = '/home/claude/zipin/09_Logos/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
fI = lambda s: ImageFont.truetype(F + 'Barlow-Italic.ttf', s)
CREAM, BROWN, GOLD, SAND, MUT = (244, 236, 222), (58, 29, 21), (160, 120, 47), (216, 196, 150), (110, 80, 64)
mm = 300 / 25.4; W, H = round(104.6 * mm), round(155.4 * mm); B = (W - 1200) // 2; CX = W // 2
def spaced(d, cx, y, s, font, fill, sp):
    w = sum(d.textlength(c, font=font) + sp for c in s) - sp; x = cx - w / 2
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
def fit(p, w): im = Image.open(L + p).convert('RGBA'); return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
def wrap(d, text, font, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: out.append(cur); cur = w
    return out + [cur]
# ---------- FRONT ----------
fr = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(fr)
wm = fit('wordmark_brown.png', 640); fr.alpha_composite(wm, (CX - 320, 300))
spaced(d, CX, 300 + wm.height + 80, 'FOOD, UNTOUCHED.', fS(40), GOLD, 14)
d.line([(CX - 60, 760), (CX + 60, 760)], fill=GOLD, width=4)
d.text((CX, 1000), 'Thank you.', font=fB(190), fill=BROWN, anchor='ms')
for i, ln in enumerate(['What you are holding was pressed slowly,', 'settled and filtered the old way,', 'with nothing added.']):
    d.text((CX, 1130 + i * 72), ln, font=fR(48), fill=MUT, anchor='ms')
d.text((CX, 1430), 'We hope it tastes the way food should.', font=fI(48), fill=BROWN, anchor='ms')
g = fit('icon_brown.png', 110); fr.alpha_composite(g, (CX - 55, H - B - 260))
# ---------- BACK ----------
bk = Image.new('RGBA', (W, H), BROWN + (255,)); d = ImageDraw.Draw(bk)
g = fit('icon_cream.png', 120); bk.alpha_composite(g, (CX - 60, 230))
spaced(d, CX, 520, 'A SMALL REQUEST', fS(40), SAND, 14)
d.text((CX, 720), 'Liked it?', font=fB(200), fill=CREAM, anchor='ms')
d.text((CX, 840), 'Tell others, in your own words.', font=fS(62), fill=CREAM, anchor='ms')
body = ('A few honest lines where you ordered help a small brand like ours, '
        'and help someone else find food that is left alone.')
for i, ln in enumerate(wrap(d, body, fR(46), W - 2 * B - 260)):
    d.text((CX, 980 + i * 68), ln, font=fR(46), fill=SAND, anchor='ms')
bx = (B + 110, 1250, W - B - 110, 1470); d.rounded_rectangle(bx, 26, outline=SAND, width=3)
spaced(d, CX, 1325, 'HOW', fS(34), SAND, 12)
fh = fS(52); a, b = 'Your Orders', 'Write a product review'; gap = 110
tw = d.textlength(a, font=fh) + gap + d.textlength(b, font=fh); x = CX - tw / 2
d.text((x, 1410), a, font=fh, fill=CREAM, anchor='ls'); x += d.textlength(a, font=fh)
ax0, ax1, ay = x + 26, x + gap - 26, 1392
d.line([(ax0, ay), (ax1 - 10, ay)], fill=SAND, width=5); d.polygon([(ax1 + 4, ay), (ax1 - 16, ay - 13), (ax1 - 16, ay + 13)], fill=SAND)
d.text((x + gap, 1410), b, font=fh, fill=CREAM, anchor='ls')
wmc = fit('wordmark_cream.png', 330); bk.alpha_composite(wmc, (CX - 165, H - B - 230))
d.text((CX, H - B - 80), 'With care, Team Groundly', font=fI(38), fill=SAND, anchor='ms')
import os; os.makedirs('/home/claude/out/parcel', exist_ok=True)
FR, BK = fr.convert('RGB'), bk.convert('RGB')
FR.save('/home/claude/out/parcel/Parcel_card_VP_front.png', dpi=(300, 300)); BK.save('/home/claude/out/parcel/Parcel_card_VP_back.png', dpi=(300, 300))
FR.save('/home/claude/out/parcel/Groundly_parcel_card_Vistaprint_4x6.pdf', save_all=True, append_images=[BK], resolution=300)
pv = Image.new('RGB', (W * 2 + 60, H), 'white'); pv.paste(FR, (0, 0)); pv.paste(BK, (W + 60, 0)); pv.thumbnail((1600, 1200)); pv.save('/home/claude/out/_parcel.jpg')
print(W, H)
