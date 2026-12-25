# Store image 01 - Introduction (Safflower). 2000x2000, marketplace-safe (no platform mentions)
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = '/root/.fonts/'; L = '/home/claude/zipin/09_Logos/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
CREAM, INK, BROWN, SAND, DEEP = (236, 229, 217), (56, 58, 85), (58, 29, 21), (176, 140, 84), (40, 41, 62)
W = H = 2000
def spaced(d, x, y, s, font, fill, sp, anchor='l'):
    w = sum(d.textlength(c, font=font) + sp for c in s) - sp
    if anchor == 'm': x -= w / 2
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
def fit(p, h=None, w=None):
    im = Image.open(p).convert('RGBA')
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS) if h else im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
im = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(im)
# floor band with the brand's serrated edge
FLOOR = 1690
d.rectangle((0, FLOOR, W, H), fill=INK)
tooth = 22
for x in range(0, W + tooth, tooth): d.polygon([(x, FLOOR + 1), (x + tooth / 2, FLOOR - 12), (x + tooth, FLOOR + 1)], fill=INK)
# soft warm glow behind the bottle
g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((1000, 260, 1880, 1640), fill=120)
glow = Image.new('RGBA', (W, H), (250, 244, 232, 0)); glow.putalpha(g.filter(ImageFilter.GaussianBlur(120))); im.alpha_composite(glow)
# bottle
b = fit('/home/claude/photos/safflower_angle_cut.png', h=1480); bx = 1440 - b.width // 2; base = FLOOR + 40
s = Image.new('L', (W, H), 0); ImageDraw.Draw(s).ellipse((1440 - b.width * 0.62, base - 26, 1440 + b.width * 0.62, base + 20), fill=170)
sh = Image.new('RGBA', (W, H), (20, 20, 34, 0)); sh.putalpha(s.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(sh)
im.alpha_composite(b, (bx, base - b.height))
d = ImageDraw.Draw(im)
# brand mark
im.alpha_composite(fit(L + 'icon_brown.png', h=78), (140, 130))
# text block
x = 140
spaced(d, x, 520, 'COLD-PRESSED', fS(54), SAND, 16)
d.text((x - 6, 740), 'Safflower', font=fB(250), fill=INK, anchor='ls')
d.text((x - 6, 960), 'Oil', font=fB(250), fill=INK, anchor='ls')
d.rectangle((x, 1020, x + 150, 1030), fill=SAND)
for i, ln in enumerate(['A naturally mild oil', 'for everyday Indian', 'cooking.']):
    d.text((x, 1150 + i * 84), ln, font=fR(64), fill=(70, 62, 66), anchor='ls')
# the three facts, in the floor band
facts = ['SINGLE-PRESSED', 'UNREFINED', 'NOTHING ADDED']
f = fS(52); sp = 12; gap = 90
ws = [sum(d.textlength(c, font=f) + sp for c in t) - sp for t in facts]
tot = sum(ws) + gap * 2; xx = (W - tot) / 2; y = FLOOR + 190
for k, (t, w) in enumerate(zip(facts, ws)):
    spaced(d, xx, y, t, f, CREAM, sp); xx += w
    if k < 2: d.ellipse((xx + gap / 2 - 7, y - 25, xx + gap / 2 + 7, y - 11), fill=SAND); xx += gap
im.convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out/store/Safflower_01_intro.jpg', quality=94)
