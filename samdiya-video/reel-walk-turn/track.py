"""Wall movement of every second raw frame, for steadying. python3 track.py SDR.mkv OUT.npy"""
import cv2, numpy as np, sys
from concurrent.futures import ThreadPoolExecutor
c = cv2.VideoCapture(sys.argv[1]); G = []
while True:
    ok, f = c.read()
    if not ok: break
    if len(G) % 2 == 0: G.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[150:470])
    else: G.append(None)
G = G[:380]
def feat(i): return cv2.SIFT_create(2500, contrastThreshold=.02).detectAndCompute(G[i], None)
with ThreadPoolExecutor(2) as p: K = dict(zip(range(0, 380, 2), p.map(feat, range(0, 380, 2))))
def pair(a, b):
    m = [x for x, y in cv2.BFMatcher().knnMatch(K[a][1], K[b][1], k=2) if x.distance < .7 * y.distance]
    A, q = cv2.estimateAffinePartial2D(np.float32([K[a][0][x.queryIdx].pt for x in m]), np.float32([K[b][0][x.trainIdx].pt for x in m]), ransacReprojThreshold=1.2, maxIters=5000); return np.vstack([A, [0, 0, 1]]), int(q.sum())
T = {0: np.eye(3)}; low = 999
for i in range(2, 380, 2):
    A, q = pair(i, i - 2); low = min(low, q); T[i] = T[i - 2] @ A
O = np.array([[720., 265 - 150, 1], [220, 265 - 150, 1], [1220, 265 - 150, 1]]).T  # where these fixed picture points of frame 0 sit now
P = np.array([(np.linalg.inv(T[i]) @ O)[:2].T for i in range(0, 380, 2)]); print("fewest matches", low); np.save(sys.argv[2], P)
d = P[:, 0]; print("size", [round(float(np.linalg.norm(p[2] - p[1]) / 1000), 3) for p in P[::20]], "x", d[::20, 0].round(1), "y", d[::20, 1].round(1))
