"""Keeps the colour of one shot steady and the same as the other shots. The camera drifts between blue and yellow on its own.
A patch of plain panel is measured in every frame; the picture is shifted so that patch always has the target colour. With even=True brightness drift is evened out too; only for shots where no shadow falls on the patch."""
import subprocess as sp, numpy as np
def balance(src, dst, patch, target, fps=50, size=(1920, 1080), even=False):
    w, h = size; fb = w * h * 3; x, y, pw, ph = patch[:4]; start = round(patch[4] * fps) if len(patch) > 4 else 0;  # a fifth number: seconds until the panel is in place
    x0, x1, y0, y1 = int(x*w), int((x+pw)*w), int(y*h), int((y+ph)*h)
    small = sp.run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"scale=in_color_matrix=bt709,format=rgb24,crop={x1-x0}:{y1-y0}:{x0}:{y0},scale=32:32:flags=area", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    m = np.median(np.frombuffer(small, np.uint8).reshape(-1, 1024, 3).astype(np.float32), axis=1); n = len(m); k = 12; m[:start] = m[start]
    m = np.stack([np.convolve(np.pad(m[:, c], k, "edge"), np.ones(2*k+1) / (2*k+1), "valid") for c in range(3)], 1)
    lum = m @ [.2126, .7152, .0722]; goal = np.median(lum) if even else lum; t = np.array(target, float); t = t / (t @ [.2126, .7152, .0722])
    gain = np.clip(t[None] * (np.ones(n) * goal)[:, None] / m, .75, 1.33)
    dec = sp.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", "scale=in_color_matrix=bt709,format=rgb24", "-f", "rawvideo", "-"], stdout=sp.PIPE)
    enc = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(dst)], stdin=sp.PIPE)
    ramp = np.arange(256, dtype=np.float32)
    for i in range(n):
        f = np.frombuffer(dec.stdout.read(fb), np.uint8).reshape(h, w, 3); out = np.empty_like(f)
        for c in range(3):  # bright tones roll off softly instead of clipping
            g = ramp * gain[i, c]; g = np.where(g > 235, 235 + 20 * (1 - np.exp(-(g - 235) / 20)), g) if gain[i, c] > 1 else g; out[..., c] = g.round().astype(np.uint8)[f[..., c]]
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); dec.stdout.close(); dec.wait(); assert enc.wait() == 0
    r = m / m.mean(1, keepdims=True); return f"before {np.round(r[0],2)} to {np.round(r[-1],2)}, brightness {lum.min():.0f}-{lum.max():.0f}"
