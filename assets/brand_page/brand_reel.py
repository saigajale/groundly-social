import subprocess, numpy as np
from PIL import Image, ImageDraw
SRC = Image.open('/home/claude/groundly-social/posts/01_Thu-03-Dec_7.30pm_Brand_page.png').convert('RGB')
CREAM, BOX = (244, 236, 222), (232, 220, 196)
W, H, FPS, DUR = 1080, 1350, 30, 17.0
S = W / 2000; PY = int((H - 2120 * S) / 2)          # page placed centred on a cream canvas
def cl(v): return max(0.0, min(1.0, v))
def ease(v): v = cl(v); return 1 - (1 - v) ** 3
def crop(b): return SRC.crop(b)
# elements: (box, start, duration, kind)
E = []
E.append(((0, 0, 2000, 284), 0.0, 0.8, 'fade'))                                # header
E.append(((0, 284, 2000, 800), 0.5, 1.6, 'farm'))                              # farm band
E.append(((100, 900, 820, 945), 2.2, 0.6, 'up'))                               # WHAT WE STAND FOR
E.append(((100, 950, 820, 1060), 2.6, 0.7, 'up'))                              # Back to what
E.append(((100, 1060, 820, 1150), 3.1, 0.7, 'up'))                             # food was.
for k, y in enumerate([912, 964, 1015, 1066]):
    E.append(((820, y, 1900, y + 52 if k < 3 else 1145), 3.9 + 0.35 * k, 0.7, 'up'))   # paragraph lines
E.append(((128, 1212, 1872, 1437), 5.8, 0.5, 'boxbg'))
for k in range(4):
    x0 = 140 + 434 * k
    E.append(((x0, 1226, x0 + 430, 1424), 6.1 + 0.55 * k, 0.6, 'up'))          # promise tiles
E.append(((600, 1484, 1400, 1514), 8.7, 0.6, 'fade'))                          # OUR WAY label
CX = [334, 778, 1222, 1666]
for k, cx in enumerate(CX):
    E.append(((cx - 60, 1536, cx + 60, 1652), 9.1 + 0.7 * k, 0.45, 'pop'))     # step circles
    E.append(((cx - 190, 1668, cx + 190, 1718), 9.3 + 0.7 * k, 0.5, 'up'))     # step labels
E.append(((0, 1730, 2000, 2000), 12.1, 0.8, 'rise'))                           # deep footer
E.append(((0, 2000, 2000, 2120), 12.9, 0.7, 'fade'))                           # order strip
LINE = (CX[0] + 60, 1585, CX[3] - 60, 1604); LS, LD = 9.2, 2.2                 # dotted connector wipe
cache = {e[0]: crop(e[0]) for e in E}; linec = crop(LINE)

def frame(t):
    pg = Image.new('RGB', (2000, 2120), CREAM)
    p = cl((t - LS) / LD)
    if p > 0:
        w = int(linec.width * p); pg.paste(linec.crop((0, 0, w, linec.height)), LINE[:2]) if w > 0 else None
    for box, st, du, kind in E:
        a = ease((t - st) / du)
        if a <= 0: continue
        im = cache[box]; x, y = box[0], box[1]
        if kind == 'boxbg':
            ov = Image.new('RGB', pg.size, CREAM); ImageDraw.Draw(ov).rounded_rectangle(box, 22, fill=BOX)
            m = Image.new('L', pg.size, 0); ImageDraw.Draw(m).rounded_rectangle(box, 22, fill=int(255 * a))
            pg.paste(ov, (0, 0), m); continue
        if kind == 'farm':
            z = 1.06 - 0.06 * ease((t - st) / 4.0)
            w2, h2 = int(im.width * z), int(im.height * z)
            big = im.resize((w2, h2), Image.LANCZOS)
            big = big.crop(((w2 - im.width) // 2, h2 - im.height, (w2 - im.width) // 2 + im.width, h2))
            pg.paste(Image.blend(Image.new('RGB', im.size, CREAM), big, a), (x, y)); continue
        if kind == 'pop':
            sc = 0.6 + 0.4 * a + 0.08 * np.sin(np.pi * a) 
            w2, h2 = max(1, int(im.width * sc)), max(1, int(im.height * sc))
            sm = im.resize((w2, h2), Image.LANCZOS)
            m = Image.new('L', sm.size, int(255 * cl(a * 1.5)))
            pg.paste(sm, (x + (im.width - w2) // 2, y + (im.height - h2) // 2), m); continue
        dy = {'up': int(24 * (1 - a)), 'rise': int(60 * (1 - a)), 'fade': 0}[kind]
        pg.paste(im, (x, y + dy), Image.new('L', im.size, int(255 * a)))
    out = Image.new('RGB', (W, H), CREAM)
    out.paste(pg.resize((W, int(2120 * S)), Image.LANCZOS), (0, PY))
    return out

p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                      '/home/claude/out/Brand_page_Reel_4x5.mp4'], stdin=subprocess.PIPE)
N = int(DUR * FPS)
for i in range(N):
    f = frame(i / FPS)
    if i in (45, 120, 200, 300, N - 1): f.save(f'/home/claude/out/brandreel/p{i}.jpg')
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('done', p.returncode)
