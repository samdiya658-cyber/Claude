"""Speed changes of the reel, with real in-between frames. python3 slowmo.py RAW_SDR.mkv MODEL_DIR OUT_DIR WORKER WORKERS"""
import cv2, ncnn, numpy as np, sys, os
FPS_IN, FPS = 123000 / 2051, 30
SPEED = [(0, 1.0, .55), (1.0, 2.35, .95), (2.35, 5.6, .30), (5.6, 6.9, 1.22), (6.9, 9.0, .30), (9.0, 10.7, .30), (10.7, 12.1, .45)]  # reel seconds from, to, speed
def raw_time(t): return sum(max(0, min(t, b) - a) * s for a, b, s in SPEED)
N = 363; WANT = [raw_time(i / FPS) * FPS_IN for i in range(N)]
class Warp(ncnn.Layer):
    def __init__(self): super().__init__(); self.one_blob_only = False
    def forward(self, bottom, top, opt):
        im, fl = np.array(bottom[0]), np.array(bottom[1]); h, w = im.shape[1:]; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.stack([cv2.remap(c, x + fl[0], y + fl[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for c in im]); top[0].clone_from(ncnn.Mat(np.ascontiguousarray(r)), opt.blob_allocator); return 0
KEEP = []
def make(): KEEP.append(Warp()); return KEEP[-1]
def drop(l): pass
def run(src, model, out, me, n, WANT):  # WANT: the raw frame number (with a fraction) for every reel frame; None = skip
    N = len(WANT); os.makedirs(out, exist_ok=True)
    net = ncnn.Net(); net.opt.num_threads = 2; net.opt.use_fp16_packed = net.opt.use_fp16_storage = net.opt.use_fp16_arithmetic = net.opt.use_bf16_storage = net.opt.use_packing_layout = False; net.register_custom_layer("rife.Warp", make, drop); net.load_param(model + "/flownet.param"); net.load_model(model + "/flownet.bin")
    jobs = [i for i in range(N) if WANT[i] is not None and i % n == me and not os.path.exists(f"{out}/{i:04d}.png")]; need = {int(WANT[i]) + k for i in jobs for k in (0, 1)}; F = {}; c = cv2.VideoCapture(src); k = 0
    while need and k <= max(need):
        ok, f = c.read()
        if not ok: break
        if k in need: F[k] = f
        k += 1
    pad = lambda f: np.ascontiguousarray(cv2.copyMakeBorder(f, 0, -f.shape[0] % 32, 0, -f.shape[1] % 32, cv2.BORDER_REPLICATE)[..., ::-1].transpose(2, 0, 1).astype(np.float32) / 255)
    for i in jobs:
        a = int(WANT[i]); t = WANT[i] - a; f = F[a]
        if t > .95: f = F[a + 1]
        elif t > .05:
            A, B = pad(F[a]), pad(F[a + 1]); T = np.full((1,) + A.shape[1:], t, np.float32); M = [ncnn.Mat(v).clone() for v in (A, B, T)]  # keep these alive while the model runs
            ex = net.create_extractor(); [ex.input(f"in{k}", m) for k, m in enumerate(M)]; r, o = ex.extract("out0")
            f = (np.array(o).transpose(1, 2, 0)[:F[a].shape[0], :F[a].shape[1], ::-1].clip(0, 1) * 255).round().astype(np.uint8)
        cv2.imwrite(f"{out}/{i:04d}.tmp.png", f, [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(f"{out}/{i:04d}.tmp.png", f"{out}/{i:04d}.png")
if __name__ == "__main__": run(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), WANT)
