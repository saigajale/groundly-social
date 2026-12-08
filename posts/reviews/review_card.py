import math
from PIL import Image, ImageDraw, ImageFont
F = '/root/.fonts/'
fB = lambda s: ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', s)
fS = lambda s: ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', s)
fR = lambda s: ImageFont.truetype(F + 'Barlow-Regular.ttf', s)
fI = lambda s: ImageFont.truetype(F + 'Barlow-Italic.ttf', s)
CREAM, BROWN, GOLD, MUT, STAR = (244, 236, 222), (58, 29, 21), (160, 120, 47), (110, 80, 64), (233, 185, 73)
def spaced(d, cx, y, s, font, fill, sp):
    w = sum(d.textlength(c, font=font) + sp for c in s) - sp; x = cx - w / 2
    for c in s: d.text((x, y), c, font=font, fill=fill, anchor='ls'); x += d.textlength(c, font=font) + sp
def star(d, cx, cy, r, fill):
    pts = []
    for k in range(10):
        a = math.radians(-90 + k * 36); rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)
def quote_mark(d, cx, y, size, fill):
    d.text((cx, y), '“', font=fB(size), fill=fill, anchor='ms')
def block(d, cx, y0, scale=1.0):
    y = y0
    spaced(d, cx, y, 'WHAT OUR CUSTOMERS SAY', fS(int(40 * scale)), GOLD, int(12 * scale)); y += int(150 * scale)
    quote_mark(d, cx, y + int(90 * scale), int(260 * scale), STAR); y += int(150 * scale)
    for ln in ['It really tastes as', 'cold pressed oil,', 'not only a claim.']:
        d.text((cx, y), ln, font=fB(int(132 * scale)), fill=BROWN, anchor='ms'); y += int(140 * scale)
    y += int(20 * scale)
    d.text((cx, y), '“Package and branding is top notch.”', font=fI(int(50 * scale)), fill=MUT, anchor='ms'); y += int(110 * scale)
    for k in range(5): star(d, cx + (k - 2) * int(70 * scale), y - int(18 * scale), int(28 * scale), STAR)
    y += int(90 * scale)
    d.text((cx, y), 'Vivek M.', font=fS(int(54 * scale)), fill=BROWN, anchor='ms'); y += int(56 * scale)
    d.text((cx, y), 'White Sesame Oil  ·  Verified Amazon review', font=fR(int(36 * scale)), fill=MUT, anchor='ms')
    return y
# ---- feed card 2000x2120 in the page system ----
page = Image.open('/home/claude/zipin/04_WhatsApp_Instagram_pages/01_Groundly.png').convert('RGB')
foot = Image.open('/home/claude/groundly-social/posts/02b_Fri-04-Dec_7.30pm_Farm_to_bottle.png').convert('RGB')
im = Image.new('RGB', (2000, 2120), CREAM); im.paste(page.crop((0, 0, 2000, 284)), (0, 0)); im.paste(foot.crop((0, 1757, 2000, 2120)), (0, 1757))
d = ImageDraw.Draw(im); end = block(d, 1000, 560)
print('feed content ends at', end)
im.save('/home/claude/out/review/Review_Vivek_post.png')
# ---- story 1080x1920 ----
st = Image.new('RGB', (1080, 1920), CREAM); d = ImageDraw.Draw(st)
WM = Image.open('/home/claude/zipin/09_Logos/wordmark_brown.png').convert('RGBA'); ww = 360; wm = WM.resize((ww, int(WM.height * ww / WM.width)), Image.LANCZOS)
st.paste(wm, ((1080 - ww) // 2, 330), wm)
end = block(d, 540, 640, 0.74)
d.line([(440, end + 120), (640, end + 120)], fill=GOLD, width=3)
spaced(d, 540, end + 200, 'AVAILABLE ON AMAZON', fS(34), GOLD, 10)
print('story ends', end + 200)
st.save('/home/claude/out/review/Review_Vivek_story.png')
s = Image.new('RGB', (1000 + 20 + 563, 1060), 'white'); s.paste(im.resize((1000, 1060)), (0, 0)); s.paste(st.resize((563, 1000)), (1020, 30)); s.save('/home/claude/out/_rev.jpg')
