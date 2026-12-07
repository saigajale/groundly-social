"""Original soft fingerpicked acoustic-guitar track (Karplus-Strong strings + body resonance)."""
import numpy as np, wave, sys
from scipy.signal import lfilter, fftconvolve, butter
SR = 44100; DUR = float(sys.argv[1]); out = sys.argv[2]
sweeps = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else []
N = int(SR * DUR); rng = np.random.default_rng(11)
mix = np.zeros((N, 2))
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def string(f, dur, vel, bright=0.5, decay=0.996):
    n = int(SR * dur); D = SR / f - 0.5; L = int(np.floor(D)); fr = D - L
    if fr < 0.1: L -= 1; fr += 1
    c = (1 - fr) / (1 + fr)
    exc = rng.uniform(-1, 1, L)
    b, a = butter(2, min(0.99, 0.04 + 0.18 * bright))                        # pick brightness
    exc = lfilter(b, a, exc)
    p = max(1, int(L * 0.14)); exc = exc - np.r_[np.zeros(p), exc[:-p]]     # pick position (comb)
    x = np.zeros(n); x[:L] = exc * vel
    g = decay ** (110.0 / f) if f > 110 else decay                          # low strings ring a bit longer
    # loop: y = x + g*avg(allpass(y[n-L]))  -> exact tuning with a fractional-delay allpass
    den = np.zeros(L + 3); den[0] = 1; den[1] = c
    loop = 0.5 * g * np.convolve([1, 1], [c, 1])                               # (1+z^-1)(c+z^-1)
    den[L:L + 3] -= loop
    y = lfilter([1.0, c], den, x)
    env = np.minimum(1, np.arange(n) / (SR * 0.002))
    return y * env

# body resonance of a small acoustic guitar: a few gentle peaks
def body(sig):
    outp = sig * 0.7
    for fc, q, gain in [(105, 6, 0.35), (210, 5, 0.25), (420, 4, 0.12), (2500, 1.5, 0.08)]:
        w = 2 * np.pi * fc / SR; alpha = np.sin(w) / (2 * q)
        b = [alpha, 0, -alpha]; a = [1 + alpha, -2 * np.cos(w), 1 - alpha]
        outp += gain * lfilter(b, a, sig)
    return outp

BPM = 68; beat = 60 / BPM; bar = 4 * beat; eighth = beat / 2
# open-position voicings (low E .. high e), None = string not played. Gmaj7 - Em7 - Cadd9 - Dsus4/D
E2 = 40
CH = [
    ('G',     [43, 47, 50, 55, 59, 66]),   # G B D G B F#  (Gmaj7 colour on top)
    ('Em7',   [40, 47, 50, 55, 59, 62]),   # E B D G B D
    ('Cadd9', [None, 48, 52, 55, 62, 64]), # C E G D E
    ('Dsus',  [None, None, 50, 57, 62, 67]),
]
# travis-style fingerpicking: (eighth index, string index); bass alternates
PATT = [(0, 'B1'), (1, 4), (2, 'B2'), (3, 3), (4, 'B1'), (5, 5), (6, 'B2'), (7, 4)]
def bass(ch, which):
    notes = [m for m in ch if m is not None]
    return notes[0] if which == 'B1' else notes[1]

gtr = np.zeros(N)
nb = int(DUR / bar) + 1
start = 0.35
for i in range(nb):
    name, ch = CH[i % 4]
    last = i == nb - 1
    for j, (e, s) in enumerate(PATT):
        st = start + i * bar + e * eighth + rng.normal(0, 0.008)
        if st > DUR - 2.6: break
        if isinstance(s, str): m = bass(ch, s); vel = 0.55 + rng.uniform(-0.05, 0.05); br = 0.35
        else:
            m = ch[s] if ch[s] is not None else ch[-1]; vel = 0.38 + rng.uniform(-0.06, 0.06); br = 0.55
        sig = string(hz(m), 3.0, vel, br)
        n0 = int(st * SR); n1 = min(N, n0 + len(sig)); gtr[n0:n1] += sig[:n1 - n0]
# final soft strum on the tonic, let it ring under the end card
st = start + (int((DUR - 2.6 - start) / bar) + 0) * bar
st = min(st, DUR - 5.5)
for k, m in enumerate(CH[0][1]):
    sig = string(hz(m), 5.0, 0.42, 0.45, 0.998)
    n0 = int((DUR - 5.2 + k * 0.035) * SR); n1 = min(N, n0 + len(sig)); gtr[n0:n1] += sig[:n1 - n0]
# natural harmonic "chime" on each light sweep (12th-fret harmonic: octave, soft and bell-like)
for sw in sweeps:
    if sw > DUR - 1: continue
    t = np.arange(int(SR * 2.5)) / SR
    h = (np.sin(2 * np.pi * hz(79) * t) + 0.3 * np.sin(2 * np.pi * hz(91) * t)) * np.exp(-t * 2.2) * np.minimum(1, t / 0.004)
    n0 = int((sw + 0.15) * SR); n1 = min(N, n0 + len(h)); gtr[n0:n1] += 0.10 * h[:n1 - n0]

g = body(gtr)
bl, al = butter(2, 5200 / (SR / 2)); g = lfilter(bl, al, g)          # soften the top end
# stereo: a slightly delayed, darker copy on the right for width (like a second mic)
b, a = butter(2, 0.35); right = np.r_[np.zeros(int(SR * 0.012)), lfilter(b, a, g)][:N]
mix[:, 0] = g; mix[:, 1] = 0.85 * g + 0.35 * right
# warm room reverb
L = int(SR * 1.8); ir = rng.normal(0, 1, (L, 2)) * np.exp(-np.arange(L) / (SR * 0.42))[:, None]; ir[:int(SR * 0.01)] = 0
b, a = butter(2, 0.25); ir = lfilter(b, a, ir, axis=0)
wet = np.stack([fftconvolve(mix[:, c], ir[:, c])[:N] for c in range(2)], 1)
dry = mix / (np.abs(mix).max() + 1e-9); wet = wet / (np.abs(wet).max() + 1e-9)
y = 0.72 * dry + 0.28 * wet
t = np.arange(N) / SR
y *= (np.minimum(1, t / 0.8) * np.clip((DUR - t) / 2.2, 0, 1))[:, None]
y = y / (np.abs(y).max() + 1e-9) * 0.72
with wave.open(out, 'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
print('ok', out)
