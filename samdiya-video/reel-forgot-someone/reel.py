"""python3 reel.py FRAMES a.npy b.npy FONT EMOJI OUT.mp4 [frame ...]   (with frame numbers: one picture of stills)"""
import cv2, numpy as np, subprocess as sp, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ThreadPoolExecutor
from times import A, B, N, CUT
fr, ta, tb, font, emoji, out = sys.argv[1:7]; only = [int(x) for x in sys.argv[7:]]; cv2.setNumThreads(2)
def smooth(v, s):
    k = np.exp(-.5 * (np.arange(-4 * s, 4 * s + 1) / s) ** 2); k /= k.sum(); return np.convolve(np.pad(v, 4 * s, "reflect", reflect_type="odd") if len(v) > 4 * s else np.pad(np.pad(v, len(v) - 1, "reflect", reflect_type="odd"), 4 * s - len(v) + 1, "edge"), k, "valid")
M = [None] * N; need = 1
for path, want, ids, soft in ((tb, B, range(CUT), 80), (ta, A, range(CUT, N), 44)):
    P = np.load(path); w = [want[i] for i in ids]; q = [np.interp(w, np.arange(len(P)), P[:, k]) for k in range(4)]; g = [smooth(v, soft) for v in q]; mats = []
    for j in range(len(w)):  # move each frame from its shaky place to the smooth path
        s = g[2][j] / q[2][j]; a = g[3][j] - q[3][j] - (g[3][j] - np.mean(g[3])) * 1.0; c, d = np.cos(a) * s, np.sin(a) * s; R = np.array([[c, -d], [d, c]]); mats.append(np.column_stack([R, np.array([g[0][j], g[1][j]]) - R @ [q[0][j], q[1][j]]]))
    z = 1.0
    while z < 1.12:  # smallest zoom without empty edges
        Z = np.array([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)], [0, 0, 1]]); ok = True
        for m in mats:
            inv = cv2.invertAffineTransform((Z @ np.vstack([m, [0, 0, 1]]))[:2]); p = inv @ np.array([[0, 0, 1], [1080, 0, 1], [0, 1920, 1], [1080, 1920, 1]]).T; ok &= p.min() >= 0 and p[0].max() <= 1080 and p[1].max() <= 1920
        if ok: break
        z += .005
    print(path, "zoom", round(z, 3), "largest steadying move", round(float(max(np.abs(g[0] - q[0]).max(), np.abs(g[1] - q[1]).max())), 1), "px")
    for i, m in zip(ids, mats): M[i] = (Z @ np.vstack([m, [0, 0, 1]]))[:2]
def label(text, emo, y, size=57):  # white serif, black outline, soft shadow, emoji
    f = ImageFont.truetype(font, size); ef = ImageFont.truetype(emoji, 109); im = Image.new("RGBA", (1080, 1920)); d = ImageDraw.Draw(im); w = d.textlength(text, font=f); e = 66; x = 540 - (w + 4 + e * len(emo)) / 2
    sh = Image.new("RGBA", im.size); ImageDraw.Draw(sh).text((x + 2, y + 4), text, font=f, fill=(0, 0, 0, 190), stroke_width=5, stroke_fill=(0, 0, 0, 190), anchor="ls"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d.text((x, y), text, font=f, fill="black", stroke_width=5, stroke_fill="black", anchor="ls"); d.text((x, y), text, font=f, fill="white", stroke_width=1, stroke_fill="white", anchor="ls")
    for k, ch in enumerate(emo):
        t = Image.new("RGBA", (136, 128)); ImageDraw.Draw(t).text((0, 0), ch, font=ef, embedded_color=True); t = t.crop(t.getbbox()); t.thumbnail((e - 4, e - 4), Image.LANCZOS); im.alpha_composite(t, (int(x + w + 6 + k * e), int(y - 22 - t.height / 2)))
    a = np.array(im).astype(np.float32); return a[..., 2::-1], a[..., 3:] / 255
L1, L2 = label("Forgot my PATAKA", ["\U0001F9E8"], 376), label("MY PATAKA", ["\u2764", "\U0001F60D"], 430)
def look(o, part):  # warm light, rich reds and greens, deep blacks; second part slightly richer
    x = o.astype(np.float32) / 255; x = x * np.float32([.95, 1.0, 1.005]); g = x @ np.float32([.114, .587, .299]); x = g[..., None] + (x - g[..., None]) * (1.13 if part else 1.09)
    x = x.clip(0, 1); k = .26 if part else .20; x = x * (1 - k) + (x * x * (3 - 2 * x)) * k; x = x ** (1.12 if part else 1.16); return x * 255
def frame(i):
    if i == CUT: return np.zeros((1920, 1080, 3), np.uint8)
    o = cv2.warpAffine(cv2.imread(f"{fr}/{i:04d}.png"), M[i], (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); k = .25 if i < CUT else .16 if A[i] % 1 == 0 else .34; o = cv2.addWeighted(o, 1 + k, cv2.GaussianBlur(o, (0, 0), 1.2), -k, 0)  # created frames are a little softer: even them out
    o = look(o, i > CUT); c, a = L1 if i < CUT else L2; o = o * (1 - a) + c * a
    if i > CUT: o = o * min(1, (i - CUT) / 13)
    return o.clip(0, 255).round().astype(np.uint8)
if only: cv2.imwrite(out, np.hstack([cv2.resize(frame(i), (450, 800), interpolation=cv2.INTER_AREA) for i in only]), [cv2.IMWRITE_JPEG_QUALITY, 92]); sys.exit()
e = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=sp.PIPE)
with ThreadPoolExecutor(3) as ex:
    for k in range(0, N, 12):
        for o in ex.map(frame, range(k, min(N, k + 12))): e.stdin.write(o.tobytes())
e.stdin.close(); sys.exit(e.wait())
