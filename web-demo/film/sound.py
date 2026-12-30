"""Synthesizes the film's soundtrack (music bed and sound effects) to film/out/soundtrack.wav.
Event times follow the animation in film.html, so sounds land on what is on screen."""
import numpy as np, wave

SR, DUR = 48000, 49.0
N = int(SR * DUR)
L, R = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(3)
t_all = np.arange(N) / SR


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 - pan))
    R[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 + pan))


def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def tone(f, dur, d=0.3, a=0.004, parts=((1, 1.0),)):
    n = int(dur * SR); t = np.arange(n) / SR
    return sum(w * np.sin(2 * np.pi * f * k * t) for k, w in parts) * env(n, a, d)


def sweep(f0, f1, dur, d=0.2):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, d)


def bandnoise(dur, lo, hi, shape=None):
    n = int(dur * SR); x = rng.standard_normal(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0
    y = np.fft.irfft(X, n); y /= np.abs(y).max() + 1e-9
    return y * (shape(np.arange(n) / n) if shape else 1)


NOTE = lambda m: 440.0 * 2 ** ((m - 69) / 12)

# ---------- music bed: slow pad chords, minor and tense, resolving at the end ----------
CHORDS = [  # (start, end, midi notes)
    (0, 6, [45, 57, 60, 64]), (6, 9.5, [45, 57, 60, 64]), (9.5, 13, [41, 53, 57, 60]),
    (13, 16.5, [38, 50, 57, 62]), (16.5, 20, [45, 57, 60, 64]), (20, 23.5, [41, 53, 57, 60]),
    (23.5, 27, [43, 55, 59, 62]), (27, 30.5, [45, 57, 60, 64]), (30.5, 34, [40, 52, 56, 59]),
    (34, 37.5, [38, 50, 53, 57]), (37.5, 41, [40, 52, 56, 59]), (41, 45.6, [45, 57, 60, 64]),
    (45.6, 47.2, [41, 53, 57, 60, 65]), (47.2, 49, [48, 55, 60, 64, 67]),
]
pad = np.zeros(N)
for a, b, notes in CHORDS:
    i0, i1 = int(a * SR), int(min(DUR, b + 1.2) * SR)
    t = np.arange(i1 - i0) / SR
    e = np.minimum(1, t / 1.0) * np.clip((b + 1.2 - a - t) / 1.2, 0, 1)
    for m in notes:
        f = NOTE(m)
        for det in (-0.12, 0.12):
            ff = f * 2 ** (det / 12)
            pad[i0:i1] += e * (np.sin(2 * np.pi * ff * t) + 0.35 * np.sin(4 * np.pi * ff * t) + 0.12 * np.sin(6 * np.pi * ff * t)) * (0.6 if m < 48 else 0.32)
pad *= 0.08 * (1 + 0.15 * np.sin(2 * np.pi * 0.2 * t_all))
L += pad * 1.0; R += pad * 0.94

# heartbeat pulse through the money and trap chapters
for k, bt in enumerate(np.arange(27.0, 40.8, 60 / 84)):
    add(sweep(70, 42, 0.32, 0.12), bt, 0.55 + 0.25 * (bt > 34))
    add(sweep(64, 40, 0.25, 0.1), bt + 0.17, 0.3)

# ---------- 1. world ----------
add(sweep(60, 32, 2.2, 0.9) + 0.4 * bandnoise(2.2, 30, 300, lambda u: np.exp(-u * 5)), 0.45, 0.9)       # title impact
add(bandnoise(3.6, 300, 4000, lambda u: np.sin(np.pi * u) ** 2), 0.3, 0.12)                                 # arcs whoosh
for k in range(16):
    add(tone(NOTE(84 + (k % 5) * 2), 0.5, 0.18, parts=((1, 1), (2, 0.3))), 1.55 + k * 0.17, 0.08, pan=np.sin(k) * 0.7)  # arrivals
for k, pt in enumerate(np.arange(1.5, 6.0, 1 / 1.2)):
    add(tone(1250, 1.0, 0.45, parts=((1, 1), (2.01, 0.25))), pt, 0.12)                                       # target sonar ping

# ---------- 2. hook ----------
for k in range(4):
    st = 6.6 + k * 1.25
    add(tone(1568, 0.4, 0.12) + tone(2093, 0.4, 0.15) * 0.8, st, 0.22, pan=0.15)                             # message arrives
for k in range(3):
    add(sweep(900, 320, 0.09, 0.05), 8.0 + k * 0.6, 0.25, pan=(-0.5, 0.5, -0.5)[k])                          # tags pop
add(bandnoise(5.5, 3000, 9000, lambda u: (np.sin(np.pi * u) ** 2) * 0.5), 7.2, 0.025)                         # coin shimmer

# ---------- 3. fake group ----------
for k in range(4):
    add(tone(1568, 0.4, 0.12) + tone(2093, 0.4, 0.15) * 0.8, 13.4 + k * 1.1, 0.2, pan=-0.1)
for k in range(10):
    add(sweep(1400, 380, 0.12, 0.06), 17.6 + k * 0.07, 0.12, pan=np.cos(k * 1.3) * 0.8)                      # avatars flip
add(sweep(520, 90, 0.9, 0.5), 17.6, 0.35)                                                                   # reveal: fake

# ---------- 4. fake app ----------
scale = [69, 72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96]
t0, k = 20.4, 0
while t0 < 24.6:
    add(tone(NOTE(scale[k % len(scale)]), 0.35, 0.1, parts=((1, 1), (2, 0.25))), t0, 0.16, pan=((k % 2) * 2 - 1) * 0.3)
    k += 1; t0 += max(0.11, 0.36 - k * 0.012)
add(bandnoise(1.4, 200, 6000, lambda u: u ** 2) , 23.7, 0.14)                                                # swell
add(sweep(700, 60, 1.6, 0.8), 25.0, 0.4); add(bandnoise(1.6, 80, 1200, lambda u: np.exp(-u * 3)), 25.0, 0.2)  # hollow drop

# ---------- 5. money trail ----------
for k in range(26):
    f = 2200 + (k * 137) % 900
    add(tone(f, 0.25, 0.07, parts=((1, 1), (1.47, 0.6), (2.31, 0.35), (3.1, 0.2))), 27.4 + k * 0.2, 0.09, pan=-0.6 + (k % 5) * 0.1)
    add(tone(f * 1.1, 0.2, 0.05, parts=((1, 1), (1.5, 0.5))), 28.9 + k * 0.2, 0.05, pan=0.0)
    add(tone(f * 0.9, 0.2, 0.05, parts=((1, 1), (1.5, 0.5))), 30.4 + k * 0.2, 0.04, pan=0.5)
add(bandnoise(4.0, 25, 220, lambda u: u ** 1.5), 30.0, 0.35, pan=0.6)                                         # portal rumble

# ---------- 6. the trap ----------
add(sweep(1800, 900, 0.05, 0.03), 35.2, 0.3)                                                                 # tap
for k in range(2):
    add(tone(880, 0.14, 0.08, parts=((1, 1), (3, 0.3))), 36.0 + k * 0.28, 0.25)
    add(tone(660, 0.14, 0.08, parts=((1, 1), (3, 0.3))), 36.14 + k * 0.28, 0.25)
add(sweep(95, 45, 0.6, 0.25) + 0.3 * bandnoise(0.6, 60, 600, lambda u: np.exp(-u * 8)), 36.15, 0.75, pan=0.3)  # lock
gl = bandnoise(0.85, 200, 6000) * np.repeat(rng.random(int(0.85 * 1000 / 20) + 1) > 0.45, int(SR * 0.02))[: int(0.85 * SR)]
add(np.round(gl * 6) / 6, 38.6, 0.16)                                                                         # glitch
for k in range(18):
    add(tone(3000 + rng.random() * 3500, 0.3, 0.08), 38.75 + rng.random() * 1.2, 0.05, pan=rng.random() * 1.6 - 0.8)  # shards

# ---------- 7. InvestGuard ----------
for k, rt in enumerate((42.37, 42.79, 43.24)):
    add(tone(NOTE(76 - k), 0.5, 0.2, parts=((1, 1), (2, 0.4), (3, 0.15))), rt, 0.28, pan=-0.4 + k * 0.3)      # flag raised
add(sweep(140, 60, 1.0, 0.5) + 0.4 * bandnoise(1.0, 40, 500, lambda u: np.exp(-u * 6)), 44.1, 0.8)            # blocked
n = int(0.5 * SR); tt = np.arange(n) / SR
add(np.sign(np.sin(2 * np.pi * 110 * tt)) * 0.3 * env(n, 0.01, 0.25) * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * tt)), 44.15, 0.1)
for k, m in enumerate((72, 76, 79, 84)):
    add(tone(NOTE(m), 2.8, 1.2, a=0.02, parts=((1, 1), (2, 0.3), (3, 0.1))), 45.8 + k * 0.09, 0.12, pan=(-0.3, 0.3, -0.15, 0.15)[k])  # end card
add(bandnoise(3.0, 5000, 12000, lambda u: np.sin(np.pi * np.minimum(1, u * 1.5)) ** 2), 45.8, 0.05)

# ---------- master ----------
mix = np.stack([L, R], 1)
fade = np.minimum(1, t_all / 0.4) * np.clip((DUR - t_all) / 1.6, 0, 1)
mix *= fade[:, None]
mix /= np.abs(mix).max() + 1e-9
mix = np.tanh(mix * 1.4) / np.tanh(1.4) * 0.89
pcm = (mix * 32767).astype("<i2")
with wave.open("/home/claude/investguard/web-demo/film/out/soundtrack.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("soundtrack.wav", round(len(pcm) / SR, 2), "s")
