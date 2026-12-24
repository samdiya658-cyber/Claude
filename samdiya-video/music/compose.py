"""Synthesize the film's soundtrack: an upbeat 120 BPM pop groove, 34 s.
Structure (bars of 4 beats, 2 s each):
  bars 1-2  intro: pad + hats + soft kick
  bars 3-8  groove: four-on-the-floor kick, snare on 2 and 4, bass, pad
  bars 9-15 lift: adds a pluck arpeggio and claps
  bar 16    final chord hit, then ring out
"""
import numpy as np, wave, sys
SR = 44100; BPM = 120; BEAT = 60 / BPM; BARS = 17
N = int(SR * BEAT * 4 * BARS)
out = np.zeros(N)
rng = np.random.default_rng(7)

def add(sig, t, gain=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i < N: out[i:j] += sig[: j - i] * gain

def env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def kick():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)

def snare():
    n = int(0.25 * SR); t = np.arange(n) / SR
    return (rng.normal(0, 1, n) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.5) * np.exp(-t * 18)

def clap():
    n = int(0.2 * SR); t = np.arange(n) / SR
    s = rng.normal(0, 1, n) * np.exp(-t * 25)
    return np.convolve(s, np.ones(30) / 30, "same")

def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR); t = np.arange(n) / SR
    s = rng.normal(0, 1, n)
    s = s - np.convolve(s, np.ones(4) / 4, "same")  # crude high-pass
    return s * np.exp(-t * (12 if open_ else 60))

def tone(freq, dur, shape="saw", a=0.01, d=0.6):
    n = int(dur * SR); t = np.arange(n) / SR
    if shape == "saw":
        s = sum(np.sin(2 * np.pi * freq * k * t) / k for k in range(1, 8))
    elif shape == "sine":
        s = np.sin(2 * np.pi * freq * t)
    else:  # pluck
        s = sum(np.sin(2 * np.pi * freq * k * t) * (0.6 ** k) for k in range(1, 6))
    return s * env(n, a, d)

midi = lambda m: 440 * 2 ** ((m - 69) / 12)
# C - G - Am - F, one chord per bar
chords = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
roots = [36, 43, 45, 41]

for bar in range(BARS):
    t0 = bar * 4 * BEAT
    ch = chords[bar % 4]; root = roots[bar % 4]
    last = bar == BARS - 2  # final hit bar
    if bar >= BARS - 1:
        break
    # pad
    padg = 0.10 if bar < 2 else 0.12
    for m in ch:
        add(tone(midi(m), 4 * BEAT if not last else 6, "saw", a=0.25, d=2.5 if not last else 2.0), t0, padg / 3)
    if last:
        add(kick(), t0, 0.9); add(clap(), t0, 0.5); add(hat(True), t0, 0.25)
        add(tone(midi(root), 3, "sine", d=1.2), t0, 0.35)
        continue
    for b in range(4):
        tb = t0 + b * BEAT
        add(kick(), tb, 0.55 if bar < 2 else 0.9)
        if bar >= 2 and b in (1, 3):
            add(snare(), tb, 0.45)
            if bar >= 8: add(clap(), tb, 0.35)
        for e in range(2):
            add(hat(open_=(e == 1 and bar >= 8)), tb + e * BEAT / 2, 0.12 if e == 0 else 0.09)
        if bar >= 2:  # bass on 8ths
            for e in range(2):
                add(tone(midi(root + (12 if e else 0)), BEAT / 2, "sine", a=0.005, d=0.18), tb + e * BEAT / 2, 0.32)
        if bar >= 8:  # pluck arpeggio on 8ths
            for e in range(2):
                m = ch[(b * 2 + e) % 3] + 12
                add(tone(midi(m), 0.3, "pluck", a=0.002, d=0.15), tb + e * BEAT / 2, 0.12)

# gentle compression and normalize
out = np.tanh(out * 1.4)
out /= np.max(np.abs(out)) * 1.05
fade = int(0.05 * SR); out[:fade] *= np.linspace(0, 1, fade)
stereo = np.stack([out, out], 1)
pcm = (stereo * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("seconds", len(out) / SR)
