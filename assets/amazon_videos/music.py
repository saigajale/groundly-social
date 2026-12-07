import numpy as np, wave, sys
from scipy.signal import fftconvolve
SR = 44100; DUR = float(sys.argv[1]); out = sys.argv[2]
sweeps = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else []
N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
def note(m): return 440.0 * 2 ** ((m - 69) / 12)
mix = np.zeros((N, 2))
BPM = 70; beat = 60 / BPM; bar = 4 * beat
# warm, open progression: Dmaj9 - Bm7 - Gmaj7 - A6sus
prog = [[50, 57, 62, 64, 66, 69], [47, 54, 59, 62, 66, 69], [43, 50, 55, 59, 62, 66], [45, 52, 57, 59, 62, 64]]
nb = int(DUR / bar) + 1
# soft pad
for i in range(nb):
    ch = prog[i % 4]; s0 = i * bar
    n0, n1 = int(s0 * SR), min(N, int((s0 + bar * 1.15) * SR))
    if n0 >= N: break
    tt = np.arange(n1 - n0) / SR
    env = np.minimum(1, tt / 1.6) * np.clip((bar * 1.15 - tt) / 1.2, 0, 1)
    for m in ch[:4]:
        for det, pan in [(-0.12, 0.3), (0.12, 0.7)]:
            f = note(m) * 2 ** (det / 12)
            sig = 0.6 * np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(4 * np.pi * f * tt)
            mix[n0:n1, 0] += 0.018 * sig * env * (1 - pan); mix[n0:n1, 1] += 0.018 * sig * env * pan
# plucked arpeggio (vectorised Karplus-Strong-like: decaying harmonics)
def pluck(f, dur, amp):
    n = int(SR * dur); tt = np.arange(n) / SR
    s = sum((0.7 ** k) * np.sin(2 * np.pi * f * (k + 1) * tt) * np.exp(-tt * (1.6 + 1.4 * k)) for k in range(6))
    return s * np.minimum(1, tt / 0.006) * amp
patt = [0, 2, 3, 4, 3, 2, 4, 5]
for i in range(nb):
    ch = prog[i % 4]
    for j, idx in enumerate(patt):
        st = i * bar + j * beat / 2
        if st < 1.2 or st > DUR - 3.0: continue
        n0 = int(st * SR); s = pluck(note(ch[idx] + 12), 2.4, 0.10 if j % 2 == 0 else 0.07)
        n1 = min(N, n0 + len(s)); pan = 0.35 + 0.15 * (j % 3)
        mix[n0:n1, 0] += s[:n1 - n0] * (1 - pan); mix[n0:n1, 1] += s[:n1 - n0] * pan
# soft low root
for i in range(nb):
    st = i * bar; n0 = int(st * SR); n1 = min(N, int((st + bar) * SR))
    if n0 >= N: break
    tt = np.arange(n1 - n0) / SR; env = np.exp(-tt * 0.9) * np.minimum(1, tt / 0.05)
    mix[n0:n1] += (0.06 * np.sin(2 * np.pi * note(prog[i % 4][0] - 12) * tt) * env)[:, None]
# shimmer on each light sweep
for st in sweeps:
    n0 = int(st * SR); n1 = min(N, n0 + int(SR * 2.4)); tt = np.arange(n1 - n0) / SR
    env = np.sin(np.pi * np.minimum(1, tt / 2.4)) ** 2
    s = sum(np.sin(2 * np.pi * note(m) * tt) * a for m, a in [(86, 0.5), (90, 0.35), (93, 0.25)])
    mix[n0:n1] += (0.012 * s * env)[:, None]
# reverb
L = int(SR * 2.2); ir = rng.normal(0, 1, (L, 2)) * np.exp(-np.arange(L) / (SR * 0.55))[:, None]; ir[0] = 0
wet = np.stack([fftconvolve(mix[:, c], ir[:, c])[:N] for c in range(2)], 1)
wet /= np.abs(wet).max() + 1e-9; dry = mix / (np.abs(mix).max() + 1e-9)
y = 0.62 * dry + 0.38 * wet
y *= (np.minimum(1, t / 1.5) * np.clip((DUR - t) / 2.5, 0, 1))[:, None]
y = y / (np.abs(y).max() + 1e-9) * 0.7
with wave.open(out, 'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
print('ok', out)
