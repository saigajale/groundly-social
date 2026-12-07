"""Peanut listing photos: plain + artwork versions, same system as the other oils.
Real photo pixels kept for the bottle; only the background is recoloured (shadow kept),
bottle centred at the same height as Peanut_0_front on a 2000x2000 square."""
import sys, os, cv2, numpy as np
from PIL import Image
REF = '/home/claude/zipin/03_Bottle_photos/Peanut/'
OUT = '/home/claude/out/peanut_listing/'; os.makedirs(OUT, exist_ok=True)
JOBS = [('/home/claude/photos/peanut/a6beb141-image.jpg', 'Peanut_1_angle_front'),
        ('/home/claude/photos/peanut/0f7c79d4-image.jpg', 'Peanut_2_angle_left'),
        ('/home/claude/photos/peanut/c605ffaf-image.jpg', 'Peanut_3_side_info'),
        ('/home/claude/photos/peanut/83c9c279-image.jpg', 'Peanut_4_side_story'),
        ('/home/claude/photos/peanut/aa76f40b-image.jpg', 'Peanut_5_back')]
S = 2000
def lab(a): return cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
def lum(a): return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
def bg_surface(im):
    H, W = im.shape[:2]
    hsv = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    ok = (hsv[..., 1] < 30) & (lum(im) > 190)
    ys, xs = np.where(ok); idx = np.random.default_rng(0).choice(len(ys), min(60000, len(ys)), replace=False); ys, xs = ys[idx], xs[idx]
    u, v = xs / W, ys / H; A = np.c_[np.ones_like(u), u, v, u * u, v * v, u * v]
    yy, xx = np.mgrid[0:H, 0:W]; U, V = xx / W, yy / H; M = np.stack([np.ones_like(U), U, V, U * U, V * V, U * V], -1)
    out = np.zeros_like(im)
    for c in range(3):
        coef = np.linalg.lstsq(A, im[ys, xs, c], rcond=None)[0]; out[..., c] = M @ coef
    return out
def bottle_mask(im, bgcol):
    ref = bgcol if np.ndim(bgcol) == 3 else np.array(bgcol, np.float32).reshape(1, 1, 3)
    de = np.sqrt(((lab(im) - lab(ref)) ** 2).sum(2))
    m = (de > 14).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
    f = np.zeros(m.shape, np.uint8); cv2.drawContours(f, [c], -1, 255, -1)
    x, y, w, h = cv2.boundingRect(c)
    sat = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)[:, :, 1]
    low = y + int(h * 0.9); f[low:][sat[low:] < 60] = 0                      # shadow at the base
    yr = y + int(h * 0.55); cols = np.where(f[yr] > 0)[0]
    if len(cols):
        mg = int((cols.max() - cols.min()) * 0.05); f[yr:, :max(0, cols.min() - mg)] = 0; f[yr:, cols.max() + mg:] = 0
    cs, _ = cv2.findContours(f, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
    f = np.zeros(m.shape, np.uint8); cv2.drawContours(f, [c], -1, 255, -1)
    return f, cv2.boundingRect(c), de

# ---------- reference: the existing Peanut_0_front plain + artwork ----------
rp = np.array(Image.open(REF + 'Peanut_0_front_plain.jpg').convert('RGB')).astype(np.float32)
ra = np.array(Image.open(REF + 'Peanut_0_front_artwork.jpg').convert('RGB')).astype(np.float32)
rowbg = np.median(rp[:, 20:300], axis=1)                                     # plain backdrop colour per row
PLAIN = np.repeat(rowbg[:, None, :], S, axis=1)
rmask, (rx, ry, rw, rh), _ = bottle_mask(rp, rowbg[S // 2])
REF_TOP, REF_BOT, REF_H = ry, ry + rh, rh
hide = cv2.dilate(rmask, np.ones((25, 25), np.uint8)) > 0
# artwork plate = the reference artwork image, de-shadowed and with its bottle removed (inpainted)
ratio_ref = np.clip(lum(rp) / np.maximum(lum(PLAIN), 1), 0.3, 1.0)
ART = ra / ratio_ref[..., None]
hmask = cv2.dilate(rmask, np.ones((31, 31), np.uint8))
ART = cv2.inpaint(np.clip(ART, 0, 255).astype(np.uint8), hmask, 9, cv2.INPAINT_TELEA).astype(np.float32)
# keep the sun round where the bottle used to cover it
warm = (ra[..., 0] - ra[..., 2] > 22) & (ra[..., 1] > 200) & (hmask == 0)
nl, lab_, st, _ = cv2.connectedComponentsWithStats(warm.astype(np.uint8))
if nl > 1:
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); sun = (lab_ == k).astype(np.uint8)
    edge = (sun - cv2.erode(sun, np.ones((3, 3), np.uint8))) > 0
    edge &= cv2.dilate(hmask, np.ones((9, 9), np.uint8)) == 0
    ys, xs = np.where(edge); keep = ys < np.percentile(ys, 70)
    A = np.c_[2 * xs[keep], 2 * ys[keep], np.ones(keep.sum())]; bb = xs[keep] ** 2 + ys[keep] ** 2
    cx, cy, cc = np.linalg.lstsq(A, bb, rcond=None)[0]; r = np.sqrt(cc + cx ** 2 + cy ** 2)
    sy, sx = np.where(sun > 0); suncol = np.median(ra[sy, sx], 0)
    yy, xx = np.mgrid[0:S, 0:S]
    inside = ((xx - cx) ** 2 + (yy - cy) ** 2 < r ** 2) & (hmask > 0)
    near_sun = np.abs(ART - suncol).sum(-1) < np.abs(ART - PLAIN).sum(-1)
    hill_free = yy < (cy + 0.35 * r)
    ART[inside & (near_sun | hill_free)] = suncol
    print('sun', int(cx), int(cy), int(r))

def make(src, name):
    im = np.array(Image.open(src).convert('RGB')).astype(np.float32); H, W = im.shape[:2]
    Bq = bg_surface(im); bg0 = np.median(Bq.reshape(-1, 3), 0)
    solid, (x, y, w, h), _ = bottle_mask(im, Bq)
    # smooth background field (for the shadow ratio): normalised blur of definite background
    bgm = (cv2.dilate(solid, np.ones((61, 61), np.uint8)) == 0).astype(np.float32)
    sm = lambda a: cv2.GaussianBlur(a, (0, 0), 45)
    B = np.stack([sm(im[..., c] * bgm) for c in range(3)], -1) / (sm(bgm)[..., None] + 1e-4)
    B = np.where(sm(bgm)[..., None] > 0.05, B, Bq)
    ratio = np.clip(lum(im) / np.maximum(lum(B), 1), 0.45, 1.0)
    # alpha: solid body + soft edge taken from the photo itself (no redrawn outline)
    deB = np.sqrt(((lab(im) - lab(B)) ** 2).sum(2))
    band = cv2.dilate(solid, np.ones((9, 9), np.uint8)) > 0
    soft = np.clip((deB - 6) / 16, 0, 1) * band
    alpha = np.maximum(cv2.erode(solid, np.ones((5, 5), np.uint8)) / 255.0, soft)
    alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), 0.8)
    e = (alpha > 0.02) & (alpha < 0.98); a3 = alpha[..., None]
    col = im.copy(); col[e] = np.clip((im[e] - (1 - a3[e]) * B[e]) / np.maximum(a3[e], 0.2), 0, 255)
    # place: same bottle height and base line as the reference, centred
    s = REF_H / h; nw, nh = int(W * s), int(H * s)
    rs = lambda a, interp=cv2.INTER_LANCZOS4: cv2.resize(a, (nw, nh), interpolation=interp)
    col_r, al_r, ra_r = rs(col), np.clip(rs(alpha, cv2.INTER_LINEAR), 0, 1), rs(ratio, cv2.INTER_LINEAR)
    ox = int(S / 2 - (x + w / 2) * s); oy = int(REF_BOT - (y + h) * s)
    canvas_col = np.zeros((S, S, 3), np.float32); canvas_a = np.zeros((S, S), np.float32); canvas_r = np.ones((S, S), np.float32)
    sx0, sy0 = max(0, -ox), max(0, -oy); dx0, dy0 = max(0, ox), max(0, oy)
    cw, ch = min(nw - sx0, S - dx0), min(nh - sy0, S - dy0)
    canvas_col[dy0:dy0 + ch, dx0:dx0 + cw] = col_r[sy0:sy0 + ch, sx0:sx0 + cw]
    canvas_a[dy0:dy0 + ch, dx0:dx0 + cw] = al_r[sy0:sy0 + ch, sx0:sx0 + cw]
    canvas_r[dy0:dy0 + ch, dx0:dx0 + cw] = ra_r[sy0:sy0 + ch, sx0:sx0 + cw]
    for plate, tag in [(PLAIN, 'plain'), (ART, 'artwork')]:
        out = plate * canvas_r[..., None] * (1 - canvas_a[..., None]) + canvas_col * canvas_a[..., None]
        Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f'{OUT}{name}_{tag}.jpg', quality=93)
    print(name, 'scale', round(s, 3))

if __name__ == '__main__':
    only = sys.argv[1:] or None
    for src, name in JOBS:
        if only and name not in only: continue
        make(src, name)
