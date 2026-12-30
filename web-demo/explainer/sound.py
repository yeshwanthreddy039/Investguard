"""Music bed for the explainer: calm pad chords, a soft pulse, whooshes between parts and clicks
where the pointer clicks. Usage: python sound.py <duration> <out.wav> [clicks.txt]"""
import sys, wave
import numpy as np

DUR, OUT = float(sys.argv[1]), sys.argv[2]
SR = 48000; N = int(SR * DUR); t = np.arange(N) / SR
L, R = np.zeros(N), np.zeros(N); rng = np.random.default_rng(5)
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)

def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    sig = sig[: N - i] * g; L[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 - pan)); R[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 + pan))

def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)

# chord loop (C, Am, F, G, warm and steady), 4 s per chord
loop = [[48, 60, 64, 67], [45, 57, 60, 64], [41, 57, 60, 65], [43, 55, 59, 62]]
for k, a in enumerate(np.arange(0, DUR, 4.0)):
    notes = loop[k % 4]; i0, i1 = int(a * SR), min(N, int((a + 5.2) * SR)); x = np.arange(i1 - i0) / SR
    e = np.minimum(1, x / 1.2) * np.clip((5.2 - x) / 1.2, 0, 1)
    for m in notes:
        f = NOTE(m)
        for det in (-0.08, 0.08):
            ff = f * 2 ** (det / 12); s = e * (np.sin(2 * np.pi * ff * x) + 0.3 * np.sin(4 * np.pi * ff * x)) * (0.55 if m < 50 else 0.3)
            L[i0:i1] += s * 0.07; R[i0:i1] += s * 0.066
# soft pulse and arpeggio
for b in np.arange(0.5, DUR - 2, 0.5):
    n = int(0.25 * SR); add(np.sin(2 * np.pi * 55 * np.arange(n) / SR) * env(n, 0.005, 0.08), b, 0.18)
for k, b in enumerate(np.arange(2.0, DUR - 3, 0.25)):
    chord = loop[int(b // 4) % 4]; m = chord[1:][k % 3] + 12
    n = int(0.3 * SR); add(np.sin(2 * np.pi * NOTE(m) * np.arange(n) / SR) * env(n, 0.003, 0.09), b, 0.035, pan=0.4 * np.sin(k))
# whooshes at the joins between parts
for at in map(float, sys.argv[4].split(",")) if len(sys.argv) > 4 else []:
    n = int(1.0 * SR); x = rng.standard_normal(n); X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR); X[(fr < 300) | (fr > 5000)] = 0
    y = np.fft.irfft(X, n); y /= np.abs(y).max(); add(y * np.sin(np.pi * np.arange(n) / n) ** 2, at - 0.5, 0.12)
# pointer clicks
if len(sys.argv) > 3:
    for line in open(sys.argv[3]):
        at = float(line.split()[0]); n = int(0.06 * SR)
        add(np.sin(2 * np.pi * 1900 * np.arange(n) / SR) * env(n, 0.001, 0.012) + 0.4 * rng.standard_normal(n) * env(n, 0.001, 0.004), at, 0.35)
mix = np.stack([L, R], 1); mix *= (np.minimum(1, t / 1.0) * np.clip((DUR - t) / 2.5, 0, 1))[:, None]
mix /= np.abs(mix).max() + 1e-9; mix = np.tanh(mix * 1.3) / np.tanh(1.3) * 0.85
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print(OUT, DUR)
