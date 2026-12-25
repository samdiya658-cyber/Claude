"""Soft background track, made from scratch for this video: 80 BPM, about 8 minutes.
Usage: python3 music.py out.wav"""
import sys, wave
import numpy as np
SR, BEAT, BARS = 44100, 60 / 80, 160
N = int(SR * (BARS * 4 * BEAT + 4)); L, R = np.zeros(N), np.zeros(N); rng = np.random.default_rng(3)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(s, t, g, pan=0.):
    i = int(t * SR); s = s[:N - i]; L[i:i + len(s)] += s * g * (1 - pan) / 2; R[i:i + len(s)] += s * g * (1 + pan) / 2
def keys(m, d):
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    return (np.sin(2*np.pi*f*t + .8*np.exp(-t*4)*np.sin(4*np.pi*f*t)) + .18*np.sin(6*np.pi*f*t)*np.exp(-t*6)) * np.minimum(1, t/.012) * np.exp(-t*1.5) * np.minimum(1, (d-t)/.08)
def pad(m, d):
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    return (np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*f*1.003*t)) * np.sin(np.pi*np.clip(t/d, 0, 1)) ** .6
def shaker():
    n = int(.07 * SR); s = rng.normal(0, 1, n); return np.diff(s, prepend=0) * np.hanning(n)
A = [[48, 64, 67, 71], [45, 60, 64, 67], [41, 57, 60, 64], [43, 59, 62, 69]]
B = [[41, 57, 60, 64], [43, 59, 62, 67], [40, 55, 59, 62], [45, 60, 64, 67]]
tune = [76, None, 74, 72, None, 71, 72, None, 69, None, 72, 74, None, 71, None, 67]
for b in range(BARS):
    t, sec = b * 4 * BEAT, (b // 8) % 4; ch = (B if sec == 2 else A)[b % 4]
    put(keys(ch[0], 3.6*BEAT), t, .30)
    for m in ch[1:]: put(pad(m, 4.3*BEAT), t, .045)
    for i, k in enumerate([1, 2, 3, 2, 1, 3, 2, 1]):
        put(keys(ch[k], 1.4), t + i*BEAT/2 + rng.normal(0, .006), .13 + rng.uniform(-.02, .02), (-.4, .4)[i % 2])
    if sec in (1, 3) and b >= 8:
        for i in range(4):
            m = tune[(b % 4)*4 + i]
            if m: put(keys(m, 2), t + i*BEAT, .11, .15)
    if 4 <= b < BARS - 4:
        for i in range(8): put(shaker(), t + i*BEAT/2, .02 if i % 2 else .011, .3)
put(keys(48, 4), BARS*4*BEAT, .3); [put(keys(m, 4), BARS*4*BEAT, .13) for m in (64, 67, 71)]
x = np.stack([L, R], 1); d = int(.31 * SR); e = np.zeros_like(x); e[d:] = x[:-d, ::-1] * .16; x += e
x[:SR] *= np.linspace(0, 1, SR)[:, None]; x[-3*SR:] *= np.linspace(1, 0, 3*SR)[:, None]; x *= .7 / np.abs(x).max()
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype("<i2").tobytes())
