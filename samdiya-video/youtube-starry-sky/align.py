"""Lines up a stop-motion set so only the new part changes. python3 align.py WORK s1 s2 ... (the last one is the reference). Keeps NAME_u.mp4 as the version before."""
import cv2, numpy as np, subprocess as sp, sys, shutil
from pathlib import Path
W = Path(sys.argv[1]); N = sys.argv[2:]; w, h = 1920, 1080
def read(p): return np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", "scale=in_color_matrix=bt709,format=bgr24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, h, w, 3)
for n in N:
    if not (W / f"{n}_u.mp4").exists(): shutil.copy(W / f"{n}.mp4", W / f"{n}_u.mp4")
V = {n: read(W / f"{n}_u.mp4") for n in N}; ref = V[N[-1]][0]; gr = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
def panels(f):  # outer corners of the two panels, from their blue-grey colour
    b, g, r = [f[..., i].astype(int) for i in range(3)]; m = ((b - r > 6) & (g > 60)).astype(np.uint8) * 255; m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15))), cv2.MORPH_CLOSE, np.ones((25, 25)))
    cs = sorted(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[-2:]; cs.sort(key=lambda c: c[:, 0, 0].mean()); out = []
    for c in cs:
        p = c[:, 0].astype(float)
        for a, b_ in ((-1, -2), (1, -2), (1, 2), (-1, 2)): out.append(p[np.argmax(p @ [a, b_])])
    return np.float32(out)
pr = panels(ref); H = {}
for n in N:
    H[n] = np.eye(3) if n == N[-1] else cv2.findHomography(panels(V[n][0]), pr)[0]
    print(n, "corner difference before", round(float(np.abs(panels(V[n][0]) - pr).max()), 1), "px, after", round(float(np.abs(panels(cv2.warpPerspective(V[n][0], H[n], (w, h))) - pr).max()), 1), "px")
def fill(f, n):  # thin empty edges after the shift show the floor of the reference clip, with a soft join
    m = cv2.GaussianBlur(cv2.erode(cv2.warpPerspective(np.full((h, w), 255, np.uint8), H[n], (w, h)), np.ones((41, 41)), borderValue=255), (0, 0), 9)[..., None] / 255.
    return (cv2.warpPerspective(f, H[n], (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * m + ref * (1 - m)).round().astype(np.uint8)
for n in N:
    e = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "50", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(W / f"{n}.mp4")], stdin=sp.PIPE)
    for f in V[n]: e.stdin.write((f if n == N[-1] else fill(f, n)).tobytes())
    e.stdin.close(); e.wait()
