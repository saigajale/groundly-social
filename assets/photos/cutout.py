import sys, cv2, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert('RGB')).astype(np.int16)
h, w, _ = im.shape
border = np.concatenate([im[:30].reshape(-1, 3), im[-30:].reshape(-1, 3), im[:, :30].reshape(-1, 3), im[:, -30:].reshape(-1, 3)])
bg = np.median(border, 0)
diff = np.abs(im - bg).sum(2)
lab = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.int16)
blab = cv2.cvtColor(bg.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2LAB)[0, 0].astype(np.int16)
de = np.sqrt(((lab - blab) ** 2).sum(2))
m = (de > 9).astype(np.uint8) * 255
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
x, y, cw, ch = cv2.boundingRect(c)
# cut the floor shadow: rows below the bottle base where the shape spreads beyond the body width
full = np.zeros_like(m); cv2.drawContours(full, [c], -1, 255, -1)
sat = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2HSV)[:, :, 1]
low = y + int(ch * 0.9)
full[low:][sat[low:] < int(sys.argv[3]) if len(sys.argv) > 3 else 45] = 0
cs, _ = cv2.findContours(full, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
full = np.zeros_like(m); cv2.drawContours(full, [c], -1, 255, -1)
full = cv2.erode(full, np.ones((3, 3), np.uint8)); full = cv2.GaussianBlur(full, (5, 5), 0)
ys, xs = np.where(full > 10)
Image.fromarray(np.dstack([im.astype(np.uint8), full])).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)).save(out)
print(out, xs.min(), ys.min(), xs.max(), ys.max())
