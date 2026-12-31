"""Clean carpet picture (no people) and its extension towards the camera. python3 plate.py SDR.mkv H.npy OUT.npz"""
import cv2, numpy as np, sys
LOW = int(sys.argv[4]) if len(sys.argv) > 4 else 4
cv2.setNumThreads(2); c = cv2.VideoCapture(sys.argv[1]); F = []
while True:
    ok, f = c.read()
    if not ok: break
    F.append(f)
raw = np.load(sys.argv[2]); idx = np.arange(0, 6 * len(raw), 6); C = np.float32([[[60, 600]], [[1380, 600]], [[60, 800]], [[1380, 800]]])
P = np.array([cv2.perspectiveTransform(C, h).ravel() for h in raw]); t = np.arange(len(F)); S = np.zeros((len(F), 8))
for k in range(8):  # smooth each tracked corner; ignore outliers
    y = P[:, k]; med = np.array([np.median(y[max(0, i - 3):i + 4]) for i in range(len(y))]); ok = np.abs(y - med) < 6
    v = np.interp(t, idx[ok], y[ok]); g = np.exp(-.5 * (np.arange(-20, 21) / 7) ** 2); g /= g.sum(); S[:, k] = np.convolve(np.pad(v, 20, "reflect", reflect_type="odd"), g, "valid")
H = np.array([cv2.getPerspectiveTransform(C[:, 0], np.float32(s.reshape(4, 2))) for s in S])  # frame -> frame 330
f_, hz, cam = 1040., 405., 1.09; X0, X1, Z0, Z1, r = -3.2, 3.2, 1.0, 6.4, 220  # metres, pixels a metre
gw, gh = int((X1 - X0) * r), int((Z1 - Z0) * r); xs = X0 + (np.arange(gw) + .5) / r; zs = Z1 - (np.arange(gh) + .5) / r; XX, ZZ = np.meshgrid(xs, zs)
gx, gy = 720 + f_ * XX / ZZ, hz + f_ * cam / ZZ  # ground -> frame 330
def people(f):  # shoes, legs and cloth, with a wide margin
    a = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); h, s, v = a[..., 0], a[..., 1], a[..., 2]; m = ((v < 140) | ((h < 13) & (s > 95) & (v < 215)) | ((s < 28) & (v > 226))).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m); keep = np.isin(lab, [k for k in range(1, n) if st[k, 4] > 120])
    return cv2.dilate(keep.astype(np.uint8), np.ones((39, 39), np.uint8))
def look(i):
    q = cv2.perspectiveTransform(np.float32(np.stack([gx, gy], -1)).reshape(1, -1, 2), np.linalg.inv(H[i]))[0].reshape(gh, gw, 2)
    v = (q[..., 0] > 4) & (q[..., 0] < 1435) & (q[..., 1] > 300) & (q[..., 1] < 806); o = cv2.remap(F[i], q[..., 0].astype(np.float32), q[..., 1].astype(np.float32), cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT).astype(np.float32); v &= cv2.remap(people(F[i]), q[..., 0].astype(np.float32), q[..., 1].astype(np.float32), cv2.INTER_NEAREST) == 0; o[~v] = np.nan; return o
def med(ids, to=None):
    A = [look(i) for i in ids]
    if to is not None:  # same light in every frame as in the first group
        for a in A:
            d = (to / np.maximum(a, 1))[~np.isnan(a[..., 0]) & ~np.isnan(to[..., 0])]
            if len(d) > 5000: a *= np.median(d, 0)
    A = np.stack(A); out = np.empty(A.shape[1:], np.float32)
    for a in range(0, gh, 100): out[a:a + 100] = np.nanmedian(A[:, a:a + 100], 0)
    out[(~np.isnan(A[..., 0])).sum(0) < (LOW if to is not None else 2)] = np.nan  # seen too rarely to trust
    return out
import warnings; warnings.filterwarnings("ignore")
A = med(range(0, 100, 7)); B = med(range(100, 372, 6), A)
def feather(ok, d): return np.clip(cv2.distanceTransform(ok.astype(np.uint8), cv2.DIST_L2, 5) / d, 0, 1)[..., None]
wa = feather(~np.isnan(A[..., 0]), 45); wa[np.isnan(B[..., 0])] = 1; wa[np.isnan(A[..., 0])] = 0; G = np.nan_to_num(A) * wa + np.nan_to_num(B) * (1 - wa); G[np.isnan(A[..., 0]) & np.isnan(B[..., 0])] = np.nan; have = ~np.isnan(G[..., 0])
seen = np.zeros((gh, gw), bool)
for i in range(0, 372, 30):
    q = cv2.perspectiveTransform(np.float32(np.stack([gx, gy], -1)).reshape(1, -1, 2), np.linalg.inv(H[i]))[0].reshape(gh, gw, 2); seen |= (q[..., 0] > 4) & (q[..., 0] < 1435) & (q[..., 1] > 300) & (q[..., 1] < 806)
hole = seen & ~have; print("never visible without feet:", round(hole.sum() / seen.sum() * 100, 1), "%"); near = np.zeros_like(seen); near[int((Z1 - 6.0) * r):] = True
hole = cv2.dilate((hole & near).astype(np.uint8), np.ones((9, 9), np.uint8)); good = ~np.isnan(G[..., 0]) & (hole == 0); G = np.nan_to_num(G)
for poly in ([(878, 560), (940, 570), (912, 696), (860, 696)], [(1056, 560), (1084, 560), (1058, 665), (1036, 665)], [(788, 706), (856, 706), (856, 732), (788, 732)], [(754, 645), (772, 645), (772, 684), (754, 684)], [(860, 662), (884, 662), (884, 690), (860, 690)]):
    m = np.zeros_like(hole); cv2.fillPoly(m, [np.int32(poly)], 1); hole |= m; good &= m == 0  # marks left by moving cloth in this clip, found by eye
n, lab, st, _ = cv2.connectedComponentsWithStats(hole)
for k in range(1, n):  # fill each spot hidden by feet with the piece of carpet whose surroundings fit best
    x, y, w, h, ar = st[k]; pad = 26; y0, y1, x0, x1 = max(0, y - pad), min(gh, y + h + pad), max(0, x - pad), min(gw, x + w + pad); m = lab[y0:y1, x0:x1] == k; ring = (cv2.dilate(m.astype(np.uint8), np.ones((41, 41), np.uint8)) > 0) & ~m & good[y0:y1, x0:x1]; best = None
    if ring.sum() < 50: continue
    ry, rx = np.nonzero(ring); ry, rx = ry[::11], rx[::11]; my, mx = np.nonzero(m); my, mx = my[::17], mx[::17]; T = G[y0:y1, x0:x1][ry, rx]
    for fl in (0, 1):
        GG, gg = (G[:, ::-1], good[:, ::-1]) if fl else (G, good)
        for yy in range(int((Z1 - 5.7) * r), gh - (y1 - y0), 7):
            for xx in range(0, gw - (x1 - x0), 7):
                if not gg[yy + my, xx + mx].all() or not gg[yy + ry, xx + rx].all(): continue
                d = float(np.abs(GG[yy + ry, xx + rx] - T).mean())
                if best is None or d < best[0]: best = (d, fl, yy, xx)
    if best is None or best[0] > 45: print("plain fill for", st[k]); G = cv2.inpaint(G.clip(0, 255).astype(np.uint8), (lab == k).astype(np.uint8), 9, cv2.INPAINT_TELEA).astype(np.float32); continue
    d, fl, yy, xx = best; GG = G[:, ::-1] if fl else G; src = GG[yy:yy + y1 - y0, xx:xx + x1 - x0].copy(); a = cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(np.float32), (0, 0), 5); a = np.where(m, 1, a)[..., None]
    src += np.median(T - GG[yy + ry, xx + rx], 0); G[y0:y1, x0:x1] = G[y0:y1, x0:x1] * (1 - a) + src * a
have = seen & (near | good)
row = np.where(have[:, gw // 2 - 200:gw // 2 + 200].all(1))[0].max(); print("real carpet reaches", round(Z1 - row / r, 2), "m; grid", G.shape)
G = np.where(np.isnan(G), 0, G); e = row - 6; ov = 70; best = None  # copy a piece of real carpet to the near side, where it joins best
small = lambda a: cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
need = gh - (e - ov); mid = slice(gw // 2 - 330, gw // 2 + 330); T = small(G[e - ov:e, mid])
for flip in (0, 1):
    S_ = G[:, ::-1] if flip else G; hv = have[:, ::-1] if flip else have
    for top in range(int((Z1 - 6.0) * r), e - need, 10):
        for dx in range(-240, 241, 10):
            m = slice(gw // 2 - 330 + dx, gw // 2 + 330 + dx)
            if not hv[top:top + need, m].all(): continue
            d = float(np.abs(small(S_[top:top + ov, m]) - T).mean()) 
            if best is None or d < best[0]: best = (d, flip, top, dx)
print("best join", best); d, flip, top, dx = best; S_ = G[:, ::-1] if flip else G; N = S_[top:top + need].copy(); N = np.roll(N, -dx, 1)
wgt = np.clip((np.arange(need) - 8) / (ov - 16), 0, 1); 
# wavy seam that follows the best match
diff = cv2.GaussianBlur(np.abs(N[:ov] - G[e - ov:e]).sum(2), (0, 0), 3); cost = diff.copy()
for x in range(1, gw): cost[:, x] += np.minimum(np.minimum(cost[:, x - 1], np.roll(cost[:, x - 1], 1)), np.roll(cost[:, x - 1], -1))
y = int(cost[8:-8, -1].argmin()) + 8; M = np.zeros((need, gw), np.float32)
for x in range(gw - 1, -1, -1):
    M[y:, x] = 1
    if x: a, b = max(8, y - 1), min(ov - 8, y + 2); y = a + int(cost[a:b, x - 1].argmin())
M = cv2.GaussianBlur(M, (0, 0), 3)[..., None]; G[e - ov:e - ov + need] = G[e - ov:e - ov + need] * (1 - M) + N * M
yy, xx = np.mgrid[400:1700, -200:1640].astype(np.float32); Z = f_ * cam / np.maximum(yy - hz, 1); X = (xx - 720) * Z / f_
plate = cv2.remap(G, ((X - X0) * r - .5).astype(np.float32), ((Z1 - Z) * r - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 255).astype(np.uint8)
np.savez(sys.argv[3], plate=plate, H=H); cv2.imwrite(sys.argv[3] + ".jpg", np.vstack([cv2.resize(plate, (920, 650)), cv2.resize(G.clip(0, 255).astype(np.uint8), (920, 805))]))
