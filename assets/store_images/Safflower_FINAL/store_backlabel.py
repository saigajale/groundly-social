import sys; sys.argv = ['x', 'none']
sys.path.insert(0, '/home/claude/scripts')
import store8 as S
from PIL import Image, ImageDraw, ImageFilter
W = H = 2000
im = Image.new('RGBA', (W, H), (246, 242, 234, 255)); d = ImageDraw.Draw(im)
lab = Image.open('/mnt/user-data/uploads/2e99f51a-image.png').convert('RGBA')
lh = 1800; lab = lab.resize((round(lab.width * lh / lab.height), lh), Image.LANCZOS)
m = Image.new('L', lab.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, lab.width - 1, lab.height - 1), 26, fill=255)
lab.putalpha(m)
x0, y0 = W - 120 - lab.width, (H - lh) // 2
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 24, x0 + lab.width + 10, y0 + lh + 24), 26, fill=90)
shl = Image.new('RGBA', (W, H), (40, 30, 24, 0)); shl.putalpha(sh.filter(ImageFilter.GaussianBlur(28))); im.alpha_composite(shl)
im.alpha_composite(lab, (x0, y0)); d = ImageDraw.Draw(im)
w = x0 - S.TX - 90
y = S.top(d, 'On the label', [[('What\u2019s in', False)], [('the ', False), ('bottle.', True)]])
y = S.sub(d, y, 'The nutrition panel, as printed on the back of every bottle.', w)
S.facts(d, y, [('Ingredients', ['Cold-pressed', 'safflower seed oil']), ('Serving size', ['2 tsp (approx 10 g)'])], w)
wm = Image.open('/home/claude/zipin/09_Logos/wordmark_brown.png').convert('RGBA'); ww = 230
wm = wm.resize((ww, int(wm.height * ww / wm.width)), Image.LANCZOS); im.alpha_composite(wm, (S.TX, H - 130 - wm.height // 2))
im.convert('RGB').save('/home/claude/out/Safflower_final/Safflower_08_back_label.jpg', quality=95); print('saved', w)
