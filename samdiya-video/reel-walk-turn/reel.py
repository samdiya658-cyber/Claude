"""Vertical reel: python3 reel.py FRAMES plate.npz track.npy FONT OUT.mp4 [frame ...]  (with frame numbers: stills only)"""
import cv2, numpy as np, subprocess as sp, sys
from PIL import Image, ImageDraw, ImageFont
import slowmo as sm
fr, pl, tr, font, out = sys.argv[1:6]; only = [int(x) for x in sys.argv[6:]]; D = np.load(pl); plate, HH = D["plate"], D["H"]; P = np.load(tr); N = sm.N; cv2.setNumThreads(3)
W = np.array(sm.WANT); UP, DOWN = 900, 720
interp = lambda A, step: np.array([[np.interp(w / step, np.arange(len(A)), A.reshape(len(A), -1)[:, k]) for k in range(A[0].size)] for w in W]).reshape((N,) + A.shape[1:])
Q = interp(P, 2); Hs = interp(HH, 1)
def smooth(v, s):
    k = np.exp(-.5 * (np.arange(-4 * s, 4 * s + 1) / s) ** 2); k /= k.sum(); return np.convolve(np.pad(v, 4 * s, "reflect", reflect_type="odd"), k, "valid")
size = np.linalg.norm(Q[:, 2] - Q[:, 1], axis=1) / 1000; ang = np.arctan2(*(Q[:, 2] - Q[:, 1]).T[::-1]); px, py = Q[:, 0].T; ks = smooth(size, 14) / size; kx, ky = smooth(px, 14), smooth(py, 14); ka = smooth(ang, 14) - ang
t = np.arange(N) / 30; zoom = np.interp(t, [0, 2.4, 5.6, 12.1], [1.20, 1.145, 1.11, 1.085]); zoom = smooth(zoom, 10); SC = zoom * .75; TOP = 700
shift = max(abs(kx - px).max(), abs(ky + 0 - py).max()); print("steadying moves at most", round(float(shift), 1), "px")
def canvas(f, i):
    c = np.empty((UP + 810 + DOWN, 1440, 3), np.float32); c[UP:UP + 810] = f
    base = cv2.GaussianBlur(f[3:33].astype(np.float32).mean(0, keepdims=True), (0, 0), sigmaX=2.5, sigmaY=.1); wall = f[:120].astype(np.float32); hp = wall - cv2.GaussianBlur(wall, (0, 0), 18)
    tex = cv2.resize(hp, (1440, 300), interpolation=cv2.INTER_CUBIC)[::-1]; tex = np.concatenate([tex[::-1], tex, tex[::-1], tex])[-UP:].clip(-9, 9); up = np.linspace(1, 0, UP)[:, None, None]; soft = cv2.GaussianBlur(base, (0, 0), sigmaX=38, sigmaY=.1); keep = (1 - up) ** 2.2 * .75 + .25 * (up < .999)
    c[:UP] = (base * keep + soft * (1 - keep)) * (1 - .10 * up ** 1.3) + tex * .7
    y = np.arange(24, dtype=np.float32)[:, None, None] / 24; c[UP:UP + 24] = c[UP:UP + 24] * y + (base + hp[:24]) * (1 - y) 
    yy, xx = np.mgrid[782:810 + DOWN, 0:1440].astype(np.float32); m = Hs[i]; d = m[2, 0] * xx + m[2, 1] * yy + m[2, 2]; u, v = (m[0, 0] * xx + m[0, 1] * yy + m[0, 2]) / d, (m[1, 0] * xx + m[1, 1] * yy + m[1, 2]) / d
    g = cv2.remap(plate, (u + 200).astype(np.float32), (v - 400).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    # same light as this frame
    a = np.median(f[784:808].reshape(-1, 3), 0); b = np.median(g[2:26].reshape(-1, 3), 0); g *= np.clip(a / b, .93, 1.07)
    k = np.clip(np.arange(28) / 22, 0, 1)[:, None, None]; c[UP + 782:UP + 810] = f[782:] * (1 - k) + g[:28] * k; c[UP + 810:] = g[28:]
    return c.clip(0, 255).astype(np.uint8)
def look(o):  # strong greens and gold, clean whites, a little darker at the very bottom
    x = o.astype(np.float32) / 255; g = x @ np.float32([.114, .587, .299]); x = g[..., None] + (x - g[..., None]) * 1.10; x = x + .10 * (x - .5) * (1 - np.abs(2 * x - 1).clip(0, 1)); x[1500:] *= (1 - .16 * np.linspace(0, 1, 420) ** 1.5)[:, None, None]; return (x.clip(0, 1) * 255)
def word(s, px):  # heavy, slanted, worn letters
    k = 3; im = Image.new("L", (900 * k, 160 * k)); ImageDraw.Draw(im).text((60 * k, 20 * k), s, font=ImageFont.truetype(font, px * k), fill=255); im = im.transform(im.size, Image.AFFINE, (1, .22, -20 * k, 0, 1, 0), Image.BICUBIC); a = np.array(im)
    r = np.random.default_rng(4); n = cv2.GaussianBlur(r.standard_normal(a.shape).astype(np.float32), (0, 0), 5); n /= n.std(); a[n > 2.0] = 0
    for _ in range(26): x, y = r.integers(60 * k, 560 * k), r.integers(20 * k, 100 * k); cv2.polylines(a, [np.int32([[x + j * 9 * k + r.integers(-6, 7), y - j * 6 * k + r.integers(-6, 7)] for j in range(5)])], False, 0, int(r.integers(2, 5)))
    return np.array(Image.fromarray(a).resize((900, 160), Image.LANCZOS)).astype(np.float32) / 255
TYPE = {1: "_", 2: "_", 7: "_", 8: "_", 11: "_", 12: "C_", 13: "CH_", 14: "CHE_", 15: "CHE_", 16: "CHEY_", 17: "CHEYT_", 18: "CHEYT_", 19: "CHEYTH", 20: "CHEYTHE", 21: "CHEYTHE_", 22: "CHEYTHE_", **{i: "CHEYTHE" for i in range(23, 29)}}
rng = np.random.default_rng(1); grain = [cv2.GaussianBlur(rng.standard_normal((1920, 1080, 1)).astype(np.float32), (0, 0), .7)[..., None] * 2.4 for _ in range(6)]
def frame(i):
    c = canvas(cv2.imread(f"{fr}/{i:04d}.png"), i); s = SC[i] * ks[i]; ca, sa = np.cos(ka[i]) * s, np.sin(ka[i]) * s; cx = 742
    A = np.float64([[ca, -sa, 0], [sa, ca, 0]]); p = A[:, :2] @ [px[i], py[i] + 150 + UP]; goal = np.array([540 + (kx[i] - cx) * SC[i], TOP + (ky[i] + 150) * SC[i]]); A[:, 2] = goal - p
    o = cv2.warpAffine(c, A, (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); b = cv2.GaussianBlur(o, (0, 0), 1.4); o = cv2.addWeighted(o, 1.45, b, -.45, 0); o = look(o) + grain[i % 6]
    w = {3: ("STAR", 84), 4: ("START", 84)}.get(i) or ((TYPE[i], 68) if i in TYPE else None)
    if w: a = word(*w)[..., None]; y, x = 745, 320; o[y:y + 160, x:x + 760] = o[y:y + 160, x:x + 760] * (1 - a[:, :760]) + np.float32([60, 240, 242]) * a[:, :760]
    return o.clip(0, 255).astype(np.uint8)
if only:
    cv2.imwrite(out, np.hstack([cv2.resize(frame(i), (540, 960), interpolation=cv2.INTER_AREA) for i in only]), [cv2.IMWRITE_JPEG_QUALITY, 92]); sys.exit()
e = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=sp.PIPE)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex:
    for k in range(0, N, 12):
        for o in ex.map(frame, range(k, min(N, k + 12))): e.stdin.write(o.tobytes())
e.stdin.close(); sys.exit(e.wait())
