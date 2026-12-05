import base64, json, math, os, subprocess, sys
from PIL import Image
W, H, FPS, DUR = 1080, 1350, 30, 26.0
SRC = Image.open('/home/claude/groundly-social/posts/01_Thu-03-Dec_7.30pm_Brand_page.png').convert('RGB')
def px(x, y): return '#%02X%02X%02X' % SRC.getpixel((x, y))
CREAM, BROWN, DEEP, GOLD, SUN, OIL, TAN, BOX = '#F4ECDE', '#3A1D15', px(30, 1900), '#A0782F', '#E9B949', '#E6B53D', '#C9A877', '#E8DCC4'
SKY, H1, H2, FIELD = px(60, 330), px(60, 600), px(60, 680), px(1000, 760)
FURROW = '#5E3F2C'; LEAF = '#6E8B4E'; LEAF2 = '#88A35E'
def b64(p):
    im = Image.open(p); return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode(), im.size
L = '/home/claude/zipin/09_Logos/'
WMB, WMC, ICC, AMZ, FLK = (b64(L + f) for f in ['wordmark_brown.png', 'wordmark_cream.png', 'icon_cream.png', 'Amazon_icon.png', 'Flipkart_icon.png'])
def cl(v): return max(0.0, min(1.0, v))
def eo(v): v = cl(v); return 1 - (1 - v) ** 3
def eio(v): v = cl(v); return v * v * (3 - 2 * v)
def P(t, a, d): return cl((t - a) / d)
def txt(x, y, s, size, t, st, fill=BROWN, w=700, fam='Barlow Condensed', anchor='middle', ls=0, dur=0.6, rise=30, out=None):
    a = eo(P(t, st, dur))
    if out: a *= 1 - eio(P(t, out, 0.35))
    if a <= 0: return ''
    return (f'<text x="{x}" y="{y + rise*(1-a):.1f}" font-family="{fam}" font-weight="{w}" font-size="{size}" letter-spacing="{ls}" '
            f'text-anchor="{anchor}" fill="{fill}" opacity="{a:.3f}">{s}</text>')

# ---------- plants (grow from the soil) ----------
def plant(kind, x, base, hgt, g):
    if g <= 0: return ''
    o = [f'<g transform="translate({x},{base}) scale({0.6+0.4*g:.3f},{g:.3f})">']
    o.append(f'<path d="M0,0 C4,{-hgt*0.4} -4,{-hgt*0.7} 0,{-hgt}" stroke="{LEAF}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    for k, (yy, sd) in enumerate([(0.3, -1), (0.45, 1), (0.6, -1), (0.72, 1)]):
        lx, ly = sd * 78, -hgt * yy
        o.append(f'<path d="M0,{-hgt*yy+8:.0f} Q{lx*0.6:.0f},{ly-44:.0f} {lx:.0f},{ly-10:.0f} Q{lx*0.5:.0f},{ly+14:.0f} 0,{-hgt*yy+8:.0f} z" fill="{LEAF if k%2 else LEAF2}"/>')
    o.append('</g>')
    fg = eo((g - 0.75) / 0.25)
    if fg > 0:
        fx, fy = x, base - hgt * g
        o.append(f'<g transform="translate({fx},{fy}) scale({1.6*fg:.3f})">')
        if kind == 'sesame':
            for dx, dy, r in [(-10, 0, -25), (10, -4, 25), (0, -18, 0)]:
                o.append(f'<ellipse cx="{dx}" cy="{dy}" rx="11" ry="18" fill="#FBF6EC" stroke="{BROWN}" stroke-width="2" transform="rotate({r} {dx} {dy})"/>')
        elif kind == 'mustard':
            for dx, dy in [(-22, 4), (-10, -10), (6, -14), (20, -2), (0, 6), (28, 10), (-30, 14)]:
                o.append(f'<circle cx="{dx}" cy="{dy}" r="9" fill="{SUN}"/><circle cx="{dx}" cy="{dy}" r="3" fill="#C9962E"/>')
        elif kind == 'safflower':
            for a in range(-70, 71, 14):
                r = math.radians(a - 90); o.append(f'<line x1="0" y1="-6" x2="{math.cos(r)*40:.1f}" y2="{-6+math.sin(r)*40:.1f}" stroke="#E2732B" stroke-width="7" stroke-linecap="round"/>')
            o.append(f'<circle cx="0" cy="8" r="20" fill="{LEAF}"/>')
        else:  # peanut: low bush with small yellow flowers
            for dx, dy in [(-16, 0), (14, -6), (2, -16)]:
                o.append(f'<circle cx="{dx}" cy="{dy}" r="7" fill="{SUN}"/>')
        o.append('</g>')
    return ''.join(o)

# ---------- bottle (traced Groundly profile) ----------
PR = json.load(open('/home/claude/out/_ftb/bottle_profile.json')); prof = []
for r_, h_ in PR['profile']:
    if h_ > 280: break
    prof.append((r_, h_))
BD = PR['bands']; SRC_H = prof[-1][0]
def bottle(cx, top, BH, fill):
    k = BH / SRC_H
    Y = lambda v: top + v * k
    HW = lambda v: min(prof, key=lambda p: abs(p[0] - v))[1] * k
    rt = [(cx + h * k, Y(r)) for r, h in prof]; lf = [(cx - h * k, Y(r)) for r, h in reversed(prof)]
    yb = Y(SRC_H)
    d = ('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in rt) + f' Q{rt[-1][0]:.1f},{yb+6:.1f} {cx:.1f},{yb+6:.1f} Q{lf[0][0]:.1f},{yb+6:.1f} {lf[0][0]:.1f},{lf[0][1]:.1f} L' +
         ' L'.join(f'{x:.1f},{y:.1f}' for x, y in lf) + ' Z')
    yT, yI, yB2, yBo, cap = Y(BD['label_top']), Y(BD['label_indigo']), Y(BD['label_band2']), Y(BD['label_bottom']), Y(BD['cap_bottom'])
    oy = yb - (yb - cap) * fill
    o = [f'<defs><clipPath id="bt"><path d="{d}"/></clipPath></defs><g clip-path="url(#bt)">',
         f'<rect x="{cx-300}" y="{top}" width="600" height="{BH+20}" fill="#FBF6EC"/>',
         f'<rect x="{cx-300}" y="{oy:.1f}" width="600" height="{yb-oy+10:.1f}" fill="{OIL}"/>',
         f'<rect x="{cx-300}" y="{top}" width="600" height="{cap-top:.1f}" fill="{BROWN}"/>',
         f'<rect x="{cx-300}" y="{yT:.1f}" width="600" height="{yI-yT:.1f}" fill="{TAN}"/>',
         f'<rect x="{cx-300}" y="{yI:.1f}" width="600" height="{yB2-yI:.1f}" fill="{BROWN}"/>',
         f'<rect x="{cx-300}" y="{yB2:.1f}" width="600" height="{yBo-yB2:.1f}" fill="{TAN}"/>',
         f'<line x1="{cx-HW(700)+16:.1f}" y1="{Y(300):.1f}" x2="{cx-HW(700)+16:.1f}" y2="{Y(600):.1f}" stroke="#FFFFFF" stroke-opacity="0.55" stroke-width="10" stroke-linecap="round"/></g>']
    (u, (w0, h0)) = WMB; ww = HW(BD['label_top']) * 1.4; wh = ww * h0 / w0
    o.append(f'<image href="{u}" x="{cx-ww/2:.1f}" y="{yT+(yI-yT)/2-wh/2:.1f}" width="{ww:.1f}" height="{wh:.1f}"/>')
    (u, (w0, h0)) = ICC; gs = HW((BD['label_indigo'] + BD['label_band2']) / 2) * 0.8
    o.append(f'<image href="{u}" x="{cx-gs/2:.1f}" y="{(yI+yB2)/2-gs/2:.1f}" width="{gs:.1f}" height="{gs*h0/w0:.1f}"/>')
    o.append(f'<path d="{d}" fill="none" stroke="{BROWN}" stroke-width="5" stroke-linejoin="round"/>')
    return ''.join(o)

# ---------- promise icons ----------
def icon(kind, cx, cy, s=1.0):
    st = f'stroke="{BROWN}" stroke-width="{5/s:.1f}" fill="none" stroke-linejoin="round" stroke-linecap="round"'
    o = [f'<g transform="translate({cx},{cy}) scale({s:.3f})"><circle r="62" {st}/>']
    drop = 'M0,-34 C9,-18 26,0 26,14 C26,30 14,38 0,38 C-14,38 -26,30 -26,14 C-26,0 -9,-18 0,-34 z'
    if kind == 'refined': o.append(f'<path d="{drop}" {st}/><line x1="-40" y1="40" x2="40" y2="-40" {st}/>')
    elif kind == 'additives': o.append(f'<path d="{drop}" {st}/><path d="M0,6 v22 M-11,17 h22" {st}/><line x1="-40" y1="40" x2="40" y2="-40" {st}/>')
    elif kind == 'seed': o.append(f'<path d="M0,-36 C26,-16 26,22 0,38 C-26,22 -26,-16 0,-36 z" {st}/><path d="M0,-24 C8,-6 8,14 0,28" {st}/>')
    else: o.append(f'<path d="M-24,-34 h48 M-24,34 h48 M-20,-34 C-20,-8 20,8 20,34 M20,-34 C20,-8 -20,8 -20,34" {st}/><path d="M-10,26 h20 L0,12 z" fill="{BROWN}"/>')
    o.append('</g>'); return ''.join(o)

def frame(t):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{CREAM}"/>']
    # ===== scene 1: dawn on the farm, then the camera drops away =====
    if t < 5.4:
        sh = -H * eio(P(t, 4.5, 0.9))
        o.append(f'<g transform="translate(0,{sh:.1f})">')
        o.append(f'<rect width="{W}" height="{H}" fill="{SKY}"/>')
        sy = 900 - 230 * eo(P(t, 0.0, 2.6))
        o.append(f'<circle cx="540" cy="{sy:.1f}" r="150" fill="{SUN}"/>')
        ra = eo(P(t, 1.6, 1.0))
        if ra > 0: o.append(f'<circle cx="540" cy="{sy:.1f}" r="{190+20*ra:.0f}" fill="none" stroke="{SUN}" stroke-width="5" stroke-dasharray="2 16" stroke-linecap="round" opacity="{ra:.2f}"/>')
        o.append(f'<path d="M0,820 C220,760 380,770 560,800 S880,780 1080,760 L1080,{H} L0,{H} z" fill="{H1}"/>')
        o.append(f'<path d="M0,880 C260,850 460,860 640,866 S900,850 1080,856 L1080,{H} L0,{H} z" fill="{H2}"/>')
        o.append(f'<rect y="905" width="{W}" height="{H-905}" fill="{FIELD}"/>')
        for k in range(-9, 10):
            o.append(f'<line x1="540" y1="905" x2="{540+k*120}" y2="{H}" stroke="{FURROW}" stroke-width="3"/>')
        for kind, x, hgt, st, bs in [('sesame', 160, 520, 0.9, 1190), ('mustard', 390, 430, 1.15, 1150), ('peanut', 680, 170, 1.4, 1215), ('safflower', 905, 560, 1.6, 1200)]:
            o.append(plant(kind, x, bs, hgt, eo(P(t, st, 1.2))))
        o.append(txt(540, 230, 'Four generations', 118, t, 2.2))
        o.append(txt(540, 350, 'of farming.', 118, t, 2.6))
        o.append('</g>')
    # ===== scene 2: somewhere between farm and kitchen, food changed =====
    if 4.9 < t < 9.6:
        oy = H * (1 - eio(P(t, 4.5, 0.9)))
        out = 9.0
        o.append(f'<g transform="translate(0,{oy:.1f})">')
        o.append(txt(540, 400, 'Somewhere between', 92, t, 5.3, out=out))
        o.append(txt(540, 500, 'the farm and your kitchen,', 92, t, 5.6, out=out))
        o.append(txt(540, 630, 'food changed.', 120, t, 6.0, fill=GOLD, out=out))
        for k, wd in enumerate(['Refined.', 'Bleached.', 'Deodorised.']):
            y = 830 + k * 120
            o.append(txt(540, y, wd, 96, t, 6.6 + 0.35 * k, fill='#8A6F5E', w=600, out=out))
            s = eo(P(t, 7.8 + 0.25 * k, 0.4)); fo = 1 - eio(P(t, out, 0.35))
            if s > 0.02 and fo > 0:
                tw = {0: 330, 1: 380, 2: 480}[k]
                o.append(f'<line x1="{540-tw/2}" y1="{y-30}" x2="{540-tw/2+tw*s:.1f}" y2="{y-30}" stroke="{BROWN}" stroke-width="9" stroke-linecap="round" opacity="{fo:.3f}"/>')
        o.append('</g>')
    # ===== scene 3: back to what food was =====
    if 9.4 < t < 12.4:
        out = 11.9
        o.append(txt(540, 520, 'SO WE WENT BACK', 40, t, 9.55, fill=GOLD, w=600, ls=10, out=out))
        o.append(txt(540, 700, 'Back to what', 160, t, 9.9, out=out, rise=50))
        o.append(txt(540, 870, 'food was.', 160, t, 10.3, out=out, rise=50))
        u = eo(P(t, 10.8, 0.6)); fo = 1 - eio(P(t, out, 0.35))
        if u > 0 and fo > 0: o.append(f'<line x1="{540-210*u:.1f}" y1="935" x2="{540+210*u:.1f}" y2="935" stroke="{SUN}" stroke-width="12" stroke-linecap="round" opacity="{fo:.3f}"/>')
    # ===== scene 3b: why oil first =====
    if 12.3 < t < 15.9:
        out = 15.4
        fo = 1 - eio(P(t, out, 0.4))
        o.append(txt(540, 300, 'So we began with oil,', 104, t, 12.5, out=out))
        o.append(txt(540, 390, 'because it is part of almost', 62, t, 13.1, w=600, out=out))
        o.append(txt(540, 465, 'every meal we cook.', 62, t, 13.4, w=600, out=out))
        ka = eo(P(t, 12.4, 0.5)) * fo
        if ka > 0:
            o.append(f'<g opacity="{ka:.3f}">')
            o.append(f'<path d="M250,880 L190,860 M830,880 L890,860" stroke="{BROWN}" stroke-width="16" stroke-linecap="round"/>')
            o.append(f'<path d="M260,870 Q540,1130 820,870 Z" fill="{BROWN}"/>')
            lv = eo(P(t, 13.25, 0.9))
            o.append(f'<ellipse cx="540" cy="872" rx="280" ry="34" fill="#5A3324"/>')
            if lv > 0: o.append(f'<ellipse cx="540" cy="874" rx="{70+190*lv:.1f}" ry="{10+18*lv:.1f}" fill="{OIL}"/>')
            o.append('</g>')
        dp = P(t, 12.6, 0.65)
        if 0 < dp < 1 and fo > 0:
            dy = 540 + (868 - 540) * dp * dp
            o.append(f'<path transform="translate(540,{dy:.1f}) scale(1.6)" d="M0,-34 C9,-18 22,-2 22,10 C22,24 12,32 0,32 C-12,32 -22,24 -22,10 C-22,-2 -9,-18 0,-34 z" fill="{OIL}" stroke="{BROWN}" stroke-width="2"/>')
        for k in range(3):
            rp = P(t, 13.25 + 0.18 * k, 0.8)
            if 0 < rp < 1 and fo > 0:
                o.append(f'<ellipse cx="540" cy="874" rx="{40+230*rp:.1f}" ry="{6+26*rp:.1f}" fill="none" stroke="#FBE7A6" stroke-width="4" opacity="{(1-rp)*fo:.2f}"/>')
        sz = P(t, 13.3, 1.2)
        if 0 < sz < 1 and fo > 0:
            for k, a in enumerate(range(-60, 61, 30)):
                r = math.radians(a - 90); d0, d1 = 30 + 60 * sz, 50 + 90 * sz
                o.append(f'<line x1="{540+math.cos(r)*d0*2:.1f}" y1="{850+math.sin(r)*d0:.1f}" x2="{540+math.cos(r)*d1*2:.1f}" y2="{850+math.sin(r)*d1:.1f}" stroke="{SUN}" stroke-width="5" stroke-linecap="round" opacity="{(1-sz)*fo:.2f}"/>')
        o.append(txt(540, 1180, 'Cold-pressed, the way it always was.', 64, t, 14.2, fill=GOLD, out=out))
    t = t - 3.4
    # ===== scene 4: what we stand for =====
    if 12.2 < t < 16.4:
        out = 15.9
        o.append(txt(540, 280, 'WHAT WE STAND FOR', 40, t, 12.3, fill=GOLD, w=600, ls=10, out=out))
        items = [('refined', 'Not refined', 'No bleaching, no deodorising'), ('additives', 'No additives', 'Only seeds, pressed into oil'),
                 ('seed', 'Single seed', 'One kind of seed per bottle'), ('slow', 'Slow, as nature', 'intended. Pressed and settled')]
        for k, (kind, a1, a2) in enumerate(items):
            cx, cy = (300 if k % 2 == 0 else 780), (560 if k < 2 else 940)
            st = 12.6 + 0.65 * k
            a = eo(P(t, st, 0.5)) * (1 - eio(P(t, out, 0.35)))
            if a <= 0: continue
            pop = 0.7 + 0.3 * a + 0.12 * math.sin(math.pi * cl((t - st) / 0.5))
            o.append(f'<g opacity="{a:.3f}"><rect x="{cx-215}" y="{cy-165}" width="430" height="340" rx="26" fill="{BOX}"/>')
            o.append(icon(kind, cx, cy - 55, pop))
            o.append(f'<text x="{cx}" y="{cy+70}" font-family="Barlow Condensed" font-weight="700" font-size="54" text-anchor="middle" fill="{BROWN}">{a1}</text>')
            o.append(f'<text x="{cx}" y="{cy+120}" font-family="Barlow" font-size="28" text-anchor="middle" fill="#6A4A3A">{a2}</text></g>')
    # ===== scene 5: the bottle fills; same oil we use =====
    if 16.2 < t < 19.6:
        out = 19.1
        by = 1350 - 1000 * eo(P(t, 16.3, 0.9))
        fa = 1 - eio(P(t, out, 0.4))
        o.append(f'<g opacity="{fa:.3f}">' + bottle(300, by - 20, 780, eio(P(t, 17.0, 1.6))) + '</g>')
        for k, ln in enumerate(['The oil we bottle', 'for your kitchen', 'is the same oil', 'we use in ours.']):
            o.append(txt(540, 650 + k * 100, ln, 76, t, 17.2 + 0.35 * k, anchor='start', fill=GOLD if k == 3 else BROWN, out=out))
    # ===== scene 6: end card =====
    if t > 19.0:
        wy = H * (1 - eio(P(t, 19.0, 0.7)))
        o.append(f'<rect y="{wy:.1f}" width="{W}" height="{H}" fill="{DEEP}"/>')
        (u, (w0, h0)) = WMC; ww = 560; wh = ww * h0 / w0; a = eo(P(t, 19.7, 0.6))
        if a > 0: o.append(f'<image href="{u}" x="{540-ww/2}" y="{430+30*(1-a):.1f}" width="{ww}" height="{wh:.1f}" opacity="{a:.3f}"/>')
        o.append(txt(540, 470 + wh + 40, 'FOOD, UNTOUCHED.', 40, t, 20.0, fill=TAN, w=600, ls=12))
        o.append(txt(540, 790, 'COLD-PRESSED OILS', 36, t, 20.3, fill=SUN, w=600, ls=10))
        o.append(txt(540, 850, 'WHITE SESAME · YELLOW MUSTARD · SAFFLOWER · PEANUT', 30, t, 20.5, fill='#CDB89A', w=600, ls=5))
        a = eo(P(t, 20.8, 0.6))
        if a > 0:
            o.append(f'<g opacity="{a:.3f}"><rect x="140" y="930" width="800" height="120" rx="60" fill="{CREAM}"/>')
            o.append(f'<text x="205" y="1004" font-family="Barlow Condensed" font-weight="600" font-size="32" letter-spacing="7" fill="{GOLD}">ORDER ON</text>')
            o.append(f'<text x="400" y="1006" font-family="Barlow Condensed" font-weight="700" font-size="40" fill="{BROWN}">www.groundly.in</text>')
            for j, (u, _) in enumerate([AMZ, FLK]):
                o.append(f'<image href="{u}" x="{720+j*95}" y="955" width="72" height="72"/>')
            o.append('</g>')
    o.append('</svg>')
    return ''.join(o)

if __name__ == '__main__':
    N = int(DUR * FPS)
    for i in range(N):
        open(f'/home/claude/out/br3/f{i:04d}.svg', 'w').write(frame(i / FPS))
    print(N)
