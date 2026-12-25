"""Joins finished shots into one picture file. A shot listed in SLIDE pushes in from the right over N shared frames, eased, with motion blur."""
import subprocess as sp, numpy as np
def join(W, shots, slide, n, out, size=(1920, 1080), fps=50):
    w, h = size; fb = w * h * 3 // 2
    enc = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(out)], stdin=sp.PIPE)
    ease = lambda t: t * t * (3 - 2 * t)
    def planes(f): return f[:w*h].reshape(h, w), f[w*h:w*h*5//4].reshape(h//2, w//2), f[w*h*5//4:].reshape(h//2, w//2)
    def push(a, b, k):
        outp = []; times = [min(max((k + 1 + s) / (n + 1), 0), 1) for s in np.linspace(-.25, .25, 12)]
        for pa, pb in zip(planes(a), planes(b)):
            c = np.hstack([pa, pb]); pw = pa.shape[1]; acc = np.zeros(pa.shape, np.uint16)
            for t in times: o = round(ease(t) * w / 2) * 2 * pw // w; acc += c[:, o:o + pw]
            outp.append(((acc + 6) // 12).astype(np.uint8).ravel())
        return np.concatenate(outp)
    tail = []; total = 0
    for i, s in enumerate(shots):
        want = round((s[3] - s[2]) / s[4] * fps); keep = n if i + 1 < len(shots) and shots[i + 1][0] in slide else 0
        dec = sp.Popen(["ffmpeg", "-v", "error", "-i", str(W / f"{s[0]}.mp4"), "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=sp.PIPE); last = None; new = []
        for k in range(want):
            raw = dec.stdout.read(fb)
            if len(raw) == fb: last = np.frombuffer(raw, np.uint8)  # a clip one or two frames short holds its last frame
            f = push(tail[k], last, k) if k < len(tail) else last
            if k >= want - keep: new.append(f)
            else: enc.stdin.write(f.tobytes()); total += 1
        dec.stdout.close(); dec.wait(); tail = new
    enc.stdin.close()
    if enc.wait(): raise SystemExit("joining failed")
    return total / fps
