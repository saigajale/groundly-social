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
# ---------- right column: copy + comparison ----------
X = 1120
for k, ln in enumerate(['Round bottles are hard to grip.', 'Straight, boxy ones are awkward to tip.',
                        'Ours is a slanted rectangle, so your', 'grip settles naturally as you pour.']):
    T(X, 450 + k * 62, ln, 44, BR if k < 2 else BR, 500, 'Barlow')
T(X, 730, 'Our customers say it just feels easier.', 46, GOLD, 700)
o.append(f'<rect x="{X-40}" y="820" width="840" height="430" rx="26" fill="{BOX}"/>')
def mini(x, y, kind):
    s = f'fill="none" stroke="{BR}" stroke-width="6" stroke-linejoin="round"'
    o.append(f'<rect x="{x-14}" y="{y-120}" width="28" height="26" rx="4" fill="{BR}"/>')
    if kind == 'round':
        o.append(f'<path d="M{x-12},{y-94} L{x-12},{y-70} C{x-60},{y-58} {x-62},{y+70} {x},{y+72} C{x+62},{y+70} {x+60},{y-58} {x+12},{y-70} L{x+12},{y-94}" {s}/>')
    elif kind == 'boxy':
        o.append(f'<path d="M{x-12},{y-94} L{x-12},{y-70} L{x-48},{y-46} L{x-48},{y+72} L{x+48},{y+72} L{x+48},{y-46} L{x+12},{y-70} L{x+12},{y-94}" {s}/>')
    else:
        o.append(f'<path d="M{x-12},{y-94} L{x-12},{y-70} L{x-40},{y-48} L{x-54},{y+72} L{x+54},{y+72} L{x+40},{y-48} L{x+12},{y-70} L{x+12},{y-94}" fill="{OIL}" stroke="{BR}" stroke-width="6" stroke-linejoin="round"/>')
        o.append(f'<rect x="{x-50}" y="{y-10}" width="100" height="44" fill="{BR}"/>')
rows = [('round', 'Round', 'Harder to grip'), ('boxy', 'Boxy', 'Harder to tip'), ('slant', 'Groundly', 'Easy to hold &amp; pour')]
for k, (kind, a, b) in enumerate(rows):
    y = 960 + k * 160 if False else 950
    x = X + 110 + k * 275
    mini(x, y, kind)
    T(x, y + 150, a, 46, GOLD if kind == 'slant' else BR, 700, anchor='middle')
    T(x, y + 200, b, 30, '#6A4A3A', 500, 'Barlow', anchor='middle')
    if kind == 'slant':
        o.append(f'<circle cx="{x+62}" cy="{y-92}" r="26" fill="{GOLD}"/><path d="M{x+50},{y-92} l9,10 l16,-20" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
o.append('</svg>')
open('/home/claude/out/pour/body.svg', 'w').write(''.join(o))
subprocess.run(['rsvg-convert', '/home/claude/out/pour/body.svg', '-o', '/home/claude/out/pour/body.png'], check=True)
page = Image.open('/home/claude/zipin/04_WhatsApp_Instagram_pages/01_Groundly.png').convert('RGB')
foot = Image.open('/home/claude/groundly-social/posts/02b_Fri-04-Dec_7.30pm_Farm_to_bottle.png').convert('RGB')
im = Image.new('RGB', (2000, 2120))
im.paste(page.crop((0, 0, 2000, 284)), (0, 0)); im.paste(Image.open('/home/claude/out/pour/body.png').convert('RGB'), (0, 284))
im.paste(foot.crop((0, 1757, 2000, 2120)), (0, 1757))
im.save('/home/claude/out/Bottle_shape_card.png'); im.resize((1000, 1060)).save('/home/claude/out/_pour.jpg'); print('ok')
