"""Background movement of a clip against its first frame. python3 track.py SDR.mkv OUT.npy  (points: x, y, size, turn for each raw frame)"""
import cv2, numpy as np, sys
cv2.setNumThreads(1); c = cv2.VideoCapture(sys.argv[1]); T = np.eye(3); out = []; p = None; low = 9999
while True:
    ok, f = c.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(f, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    if p is not None:
        m = np.zeros_like(g); m[250:760] = 255  # hedge, tree, flower bed; the hanging leaves above move by themselves
        a = cv2.goodFeaturesToTrack(p, 900, .01, 7, mask=m); b, s, _ = cv2.calcOpticalFlowPyrLK(p, g, a, None, winSize=(21, 21)); k = s.ravel() == 1
        A, q = cv2.estimateAffinePartial2D(a[k], b[k], ransacReprojThreshold=.6, maxIters=4000, confidence=.999); low = min(low, int(q.sum())); T = np.vstack([A, [0, 0, 1]]) @ T
    c0 = T @ [270, 480, 1]; out.append([c0[0] * 2, c0[1] * 2, np.hypot(T[0, 0], T[1, 0]), np.arctan2(T[1, 0], T[0, 0])]); p = g
out = np.array(out); np.save(sys.argv[2], out); print(sys.argv[1], len(out), "fewest matches", low, "\n", out[::25].round(3).tolist())
