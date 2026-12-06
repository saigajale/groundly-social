import sys, math, subprocess
sys.path.insert(0, '/home/claude/scripts')
import brand_reel3 as B
from PIL import Image
W, Hh = 2000, 1473                       # body area between header (284) and footer (1757)
C, BR, GOLD, OIL, BOX, SUN = B.CREAM, B.BROWN, B.GOLD, B.OIL, B.BOX, B.SUN
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}"><rect width="{W}" height="{Hh}" fill="{C}"/>']
T = lambda x, y, s, size, fill=BR, w=700, fam='Barlow Condensed', anchor='start', ls=0: o.append(
    f'<text x="{x}" y="{y}" font-family="{fam}" font-weight="{w}" font-size="{size}" letter-spacing="{ls}" text-anchor="{anchor}" fill="{fill}">{s}</text>')
T(1000, 130, 'A SMALL THING WE THOUGHT ABOUT', 40, GOLD, 600, anchor='middle', ls=12)
T(1000, 270, 'Shaped for the hand that cooks.', 132, anchor='middle')

# ---------- hero: Groundly bottle tilted, pouring into a kadhai ----------
cx, top, BH, ang = 730, 580, 580, -118
pcx, pcy = cx, top + BH / 2
r = math.radians(ang)
mx, my = pcx + math.sin(-r) * (-BH / 2) * -1, pcy - math.cos(r) * BH / 2      # mouth after rotation
mx = pcx + (BH / 2) * math.sin(r) * -1 * -1
my = pcy - (BH / 2) * math.cos(r)
# kadhai under the mouth
kx, ky = mx, 1250
o.append(f'<path d="M{kx-330},{ky} L{kx-395},{ky-22} M{kx+330},{ky} L{kx+395},{ky-22}" stroke="{BR}" stroke-width="18" stroke-linecap="round"/>')
o.append(f'<path d="M{kx-340},{ky-8} Q{kx},{ky+300} {kx+340},{ky-8} Z" fill="{BR}"/>')
o.append(f'<ellipse cx="{kx}" cy="{ky-6}" rx="320" ry="38" fill="#5A3324"/><ellipse cx="{kx}" cy="{ky-4}" rx="230" ry="26" fill="{OIL}"/>')
# stream
o.append(f'<path d="M{mx:.0f},{my:.0f} C{mx-4:.0f},{my+140:.0f} {kx+4},{ky-160} {kx+2},{ky-10}" stroke="{OIL}" stroke-width="16" fill="none" stroke-linecap="round"/>')
o.append(f'<g transform="rotate({ang} {pcx} {pcy})">' + B.bottle(cx, top, BH, 1.0) + '</g>')
# ---------- right column: only about our bottle ----------
X = 1120
for k, ln in enumerate(['We designed our bottle around', 'the moment you pour.', 'A slanted rectangle, so your hand', 'finds its grip naturally as you tip it.']):
    T(X, 450 + k * 62, ln, 44, BR, 500, 'Barlow')
o.append(f'<rect x="{X-40}" y="760" width="840" height="560" rx="26" fill="{BOX}"/>')
def ic(kind, x, y):
    s_ = f'fill="none" stroke="{BR}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'
    o.append(f'<circle cx="{x}" cy="{y}" r="52" fill="{C}"/>')
    if kind == 'slant':
        o.append(f'<path d="M{x-7},{y-36} L{x-7},{y-24} L{x-20},{y-14} L{x-27},{y+32} L{x+27},{y+32} L{x+20},{y-14} L{x+7},{y-24} L{x+7},{y-36} Z" fill="{OIL}" stroke="{BR}" stroke-width="5" stroke-linejoin="round"/>')
        o.append(f'<path d="M{x-34},{y-10} L{x-40},{y+30} M{x+34},{y-10} L{x+40},{y+30}" stroke="{GOLD}" stroke-width="4" stroke-dasharray="3 7" stroke-linecap="round"/>')
    elif kind == 'pour':
        o.append(f'<path d="M0,-30 C8,-16 22,-2 22,10 C22,24 12,32 0,32 C-12,32 -22,24 -22,10 C-22,-2 -8,-16 0,-30 z" transform="translate({x},{y})" fill="{OIL}" stroke="{BR}" stroke-width="5"/>')
    else:
        o.append(f'<path d="M{x-24},{y+2} l15,16 l32,-36" fill="none" stroke="{BR}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')
rows = [('slant', 'Slanted sides', 'Your hand settles into the shape'),
        ('pour', 'Easy to hold while pouring', 'Steady in the hand as you tip it'),
        ('check', 'Tested in real kitchens', 'Our customers say it just feels easier')]
for k, (kind, a1, a2) in enumerate(rows):
    y = 860 + k * 175
    ic(kind, X + 50, y)
    T(X + 135, y - 6, a1, 48, BR, 700)
    T(X + 135, y + 40, a2, 32, '#6A4A3A', 500, 'Barlow')
o.append('</svg>')
open('/home/claude/out/pour/body.svg', 'w').write(''.join(o))
subprocess.run(['rsvg-convert', '/home/claude/out/pour/body.svg', '-o', '/home/claude/out/pour/body.png'], check=True)
page = Image.open('/home/claude/zipin/04_WhatsApp_Instagram_pages/01_Groundly.png').convert('RGB')
foot = Image.open('/home/claude/groundly-social/posts/02b_Fri-04-Dec_7.30pm_Farm_to_bottle.png').convert('RGB')
im = Image.new('RGB', (2000, 2120))
im.paste(page.crop((0, 0, 2000, 284)), (0, 0)); im.paste(Image.open('/home/claude/out/pour/body.png').convert('RGB'), (0, 284))
im.paste(foot.crop((0, 1757, 2000, 2120)), (0, 1757))
im.save('/home/claude/out/Bottle_shape_card.png'); im.resize((1000, 1060)).save('/home/claude/out/_pour.jpg'); print('ok')
