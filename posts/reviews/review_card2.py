import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = '/root/.fonts/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
CREAM, BROWN, GOLD, MUT, STAR = (244, 236, 222), (58, 29, 21), (160, 120, 47), (110, 80, 64), (233, 185, 73)
def spaced(d, cx, y, s, font, fill, sp):
    w = sum(d.textlength(c, font=font) + sp for c in s) - sp; x = cx - w / 2
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
# ---- the real review, cropped (no customer photos), surname pixelated ----
shot = Image.open('/home/claude/photos/review_screenshot.png').convert('RGB')
rv = shot.crop((20, 100, 2200, 395)).copy()
box = (172, 14, 345, 66); reg = rv.crop(box)
reg = reg.resize((max(1, reg.width // 14), max(1, reg.height // 14)), Image.BILINEAR).resize(reg.size, Image.NEAREST)
rv.paste(reg, box[:2])
# split the long review line into two lines so it stays legible (same words, same Amazon look)
head = rv.crop((0, 0, 560, 160))
line = rv.crop((0, 214, 2180, 295))
cut = 1005                                                     # break after "...top notch."
l1 = line.crop((0, 0, cut, 40)); l2 = line.crop((cut + 5, 0, 2180, 40)); l3 = line.crop((0, 40, 200, 80))
pad = 36
card_w = max(l1.width, l2.width, 560) + 2 * pad
card = Image.new('RGB', (card_w, 160 + 30 + 48 * 3 + 2 * pad), 'white')
card.paste(head, (pad, pad)); y = pad + 160 + 30
for row, dx in ((l1, 0), (l2, 14), (l3, 0)):
    card.paste(row, (pad + dx, y)); y += 48
def place_card(im, cx, cy, width, angle):
    c = card.resize((width, int(card.height * width / card.width)), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 18, fill=255); c.putalpha(m)
    c = c.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(c.getchannel('A').point(lambda v: int(v * 0.28)))
    sh = sh.filter(ImageFilter.GaussianBlur(18)); blk = Image.new('RGBA', c.size, (40, 20, 10, 255)); blk.putalpha(sh.getchannel('A'))
    im.alpha_composite(blk, (int(cx - c.width / 2 + 10), int(cy - c.height / 2 + 22)))
    im.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
def compose(W, H, top, scale, cardw, header=None, footer=None, wordmark_y=None):
    im = Image.new('RGBA', (W, H), CREAM + (255,))
    if header: im.paste(header, (0, 0))
    if footer: im.paste(footer, (0, H - footer.height))
    d = ImageDraw.Draw(im)
    if wordmark_y is not None:
        WM = Image.open('/home/claude/zipin/09_Logos/wordmark_brown.png').convert('RGBA'); ww = int(360 * scale / 0.74)
        wm = WM.resize((ww, int(WM.height * ww / WM.width)), Image.LANCZOS); im.alpha_composite(wm, ((W - ww) // 2, wordmark_y))
    cx = W // 2; y = top
    spaced(d, cx, y, 'WHAT OUR CUSTOMERS SAY', fS(int(40 * scale)), GOLD, int(12 * scale)); y += int(150 * scale)
    d.text((cx, y + int(95 * scale)), '\u201c', font=fB(int(260 * scale)), fill=STAR, anchor='ms'); y += int(175 * scale)
    lines_y = []
    for ln in ['It really tastes as', 'cold pressed oil,', 'not only a claim.']:
        lines_y.append(y); y += int(140 * scale)
    # the real review card sits tucked just under the quote, slightly turned
    ch = card.height * cardw / card.width
    ccy = y - int(40 * scale) + ch / 2
    place_card(im, cx, ccy, cardw, 3.5)
    d = ImageDraw.Draw(im)
    for ln, yy in zip(['It really tastes as', 'cold pressed oil,', 'not only a claim.'], lines_y):
        d.text((cx, yy), ln, font=fB(int(132 * scale)), fill=BROWN, anchor='ms')
    y = int(ccy + ch / 2 + 110 * scale)
    d.text((cx, y), 'Vivek M.', font=fS(int(54 * scale)), fill=BROWN, anchor='ms'); y += int(56 * scale)
    d.text((cx, y), 'White Sesame Oil  ·  Verified Amazon review', font=fR(int(36 * scale)), fill=MUT, anchor='ms')
    return im.convert('RGB'), y
page = Image.open('/home/claude/zipin/04_WhatsApp_Instagram_pages/01_Groundly.png').convert('RGB')
foot = Image.open('/home/claude/groundly-social/posts/02b_Fri-04-Dec_7.30pm_Farm_to_bottle.png').convert('RGB')
post, e1 = compose(2000, 2120, 395, 1.0, 1240, header=page.crop((0, 0, 2000, 284)), footer=foot.crop((0, 1757, 2000, 2120)))
post.save('/home/claude/out/review/Review_Vivek_post_proof.png'); print('post ends', e1)
story, e2 = compose(1080, 1920, 640, 0.74, 900, wordmark_y=330)
d = ImageDraw.Draw(story); d.line([(440, e2 + 110), (640, e2 + 110)], fill=GOLD, width=3); spaced(d, 540, e2 + 190, 'AVAILABLE ON AMAZON', fS(34), GOLD, 10)
story.save('/home/claude/out/review/Review_Vivek_story_proof.png'); print('story ends', e2 + 190)
s = Image.new('RGB', (1000 + 20 + 563, 1060), 'white'); s.paste(post.resize((1000, 1060)), (0, 0)); s.paste(story.resize((563, 1000)), (1020, 30)); s.save('/home/claude/out/_rev2.jpg')
