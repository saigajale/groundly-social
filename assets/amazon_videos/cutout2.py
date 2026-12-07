import sys, cv2, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
box = tuple(map(int, sys.argv[3].split(','))) if len(sys.argv) > 3 and sys.argv[3] != '-' else None
img = Image.open(src).convert('RGB')
if box: img = img.crop(box)
im = np.array(img).astype(np.float32)
# local background estimate (handles gradients/vignettes): heavy blur of the border-filled image
border = np.concatenate([im[:25].reshape(-1, 3), im[-25:].reshape(-1, 3), im[:, :25].reshape(-1, 3), im[:, -25:].reshape(-1, 3)])
bg0 = np.median(border, 0)
lab = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
blab = cv2.cvtColor(bg0.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2LAB)[0, 0].astype(np.float32)
if len(sys.argv) > 5 and sys.argv[5] == 'surface':
    H_, W_ = im.shape[:2]
    hsv_ = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2HSV); lum_ = im @ np.array([0.299, 0.587, 0.114])
    ok = (hsv_[..., 1] < 30) & (lum_ > 190); ys_, xs_ = np.where(ok)
    sel = np.random.default_rng(0).choice(len(ys_), min(60000, len(ys_)), replace=False); ys_, xs_ = ys_[sel], xs_[sel]
    u, v = xs_ / W_, ys_ / H_; A = np.c_[np.ones_like(u), u, v, u * u, v * v, u * v]
    yy_, xx_ = np.mgrid[0:H_, 0:W_]; U, V = xx_ / W_, yy_ / H_; M = np.stack([np.ones_like(U), U, V, U * U, V * V, U * V], -1)
    Bs = np.zeros_like(im)
    for c_ in range(3): Bs[..., c_] = M @ np.linalg.lstsq(A, im[ys_, xs_, c_], rcond=None)[0]
    blab = cv2.cvtColor(np.clip(Bs, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    BGF = Bs
else:
    BGF = None
de = np.sqrt(np.maximum(((lab - blab) ** 2).sum(2), 0))
# 1) solid silhouette: threshold, close, fill, then smooth the outline
m = (de > 10).astype(np.uint8) * 255
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
fill = np.zeros(m.shape, np.uint8); cv2.drawContours(fill, [c], -1, 255, -1)
x, y, w, h = cv2.boundingRect(c)
# floor shadow: low-saturation pixels in the bottom 10% are not bottle
sat = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2HSV)[:, :, 1]
low = y + int(h * 0.9); thr = int(sys.argv[4]) if len(sys.argv) > 4 else 60
fill[low:][sat[low:] < thr] = 0
cs, _ = cv2.findContours(fill, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
fill = np.zeros(m.shape, np.uint8); cv2.drawContours(fill, [c], -1, 255, -1)
# clamp the lower part to the body's width (kills floor bands / shadows spreading sideways)
x, y, w, h = cv2.boundingRect(c)
yr = y + int(h * 0.55); cols = np.where(fill[yr] > 0)[0]
if len(cols):
    bx0, bx1 = cols.min(), cols.max(); mg = int((bx1 - bx0) * 0.045)
    fill[yr:, :max(0, bx0 - mg)] = 0; fill[yr:, bx1 + mg:] = 0
    cs, _ = cv2.findContours(fill, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
    fill = np.zeros(m.shape, np.uint8); cv2.drawContours(fill, [c], -1, 255, -1)
smooth = cv2.GaussianBlur(fill.astype(np.float32), (0, 0), 6)            # rounds off pixel-stair edges
hard = (smooth > 140).astype(np.float32)
# 2) soft, anti-aliased alpha: inside an edge band use the smoothed silhouette as a ramp
inner = cv2.erode(hard, np.ones((7, 7), np.uint8))
ramp = cv2.GaussianBlur(hard, (0, 0), 1.6)
alpha = np.maximum(inner, ramp)
alpha = np.clip(alpha, 0, 1)
# clear glass (neck/shoulder, top 30%): let the backdrop show through where the pixel is just background seen through glass
gl = np.zeros_like(alpha); gl[y:y + int(h * 0.30)] = 1
seethru = (de < 22) & (gl > 0) & (inner > 0)
alpha[seethru] = np.minimum(alpha[seethru], 0.30 + 0.70 * (de[seethru] / 22.0))
# glass walls along the whole outline: pale pixels near the edge are backdrop seen through glass
band = (hard > 0) & (cv2.erode(hard, np.ones((31, 31), np.uint8)) == 0)
pale = band & (de < 30)
alpha[pale] = np.minimum(alpha[pale], 0.25 + 0.75 * (de[pale] / 30.0))
# 3) remove background spill from the edge colours (un-premultiply against the bg)
a3 = alpha[..., None]
edge = (alpha > 0.02) & (alpha < 0.98)
col = im.copy()
bgref = BGF[edge] if BGF is not None else bg0
col[edge] = np.clip((im[edge] - (1 - a3[edge]) * bgref) / np.maximum(a3[edge], 0.15), 0, 255)
# darken the outermost rim very slightly so the bottle sits in the scene instead of glowing
rim = np.clip((1 - cv2.erode(hard, np.ones((5, 5), np.uint8))) * hard, 0, 1)
col = col * (1 - 0.12 * rim[..., None])
ys, xs = np.where(alpha > 0.02)
outimg = np.dstack([col, alpha * 255]).astype(np.uint8)
Image.fromarray(outimg).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)).save(out)
print(out, 'ok')
