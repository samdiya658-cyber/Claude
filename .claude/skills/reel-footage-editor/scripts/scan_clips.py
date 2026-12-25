#!/usr/bin/env python3
"""Scan a folder of raw clips. Originals are only read, never changed.

  scan_clips.py FOLDER --out WORKDIR

Writes WORKDIR/sheets/<id>.jpg (9 timestamped frames per clip) and
WORKDIR/clips.json with measurements and blank fields for the editor to fill in.
Running it again keeps the filled-in fields and scans only new or changed clips.
"""
import argparse, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".3gp", ".mts"}
BLANK = {"contains": "", "stage": "", "order": None, "slug": "", "best_in": None, "best_out": None, "use": None, "note": ""}

def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
        "format=duration:format_tags=creation_time:stream=codec_type,width,height,avg_frame_rate:stream_side_data=rotation",
        "-of", "json", str(p)], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s["codec_type"] == "video"), None)
    if not v or not d.get("format", {}).get("duration"):
        raise ValueError((r.stderr.strip() or "no readable video").splitlines()[-1])
    a, b = map(int, v["avg_frame_rate"].split("/"))
    rot = next((abs(int(s["rotation"])) for s in v.get("side_data_list", []) if "rotation" in s), 0)
    w, h = v["width"], v["height"]
    if rot in (90, 270): w, h = h, w
    return {"seconds": round(float(d["format"]["duration"]), 2), "width": w, "height": h, "fps": round(a / b, 2) if b else 0,
            "filmed_at": d["format"].get("tags", {}).get("creation_time"),
            "has_audio": any(s["codec_type"] == "audio" for s in d["streams"])}

def grab(p, t, width=360):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(p), "-frames:v", "1",
        "-vf", f"scale={width}:-2", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    if not r.stdout: return None
    from io import BytesIO
    return Image.open(BytesIO(r.stdout)).convert("RGB")

def sharpness(img):
    g = np.asarray(img.convert("L"), float)
    return float((4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]).var())

def scan(p, cid, out, shape):
    m = probe(p); n = 9
    shots = [(t, grab(p, t)) for t in [m["seconds"] * (i + .5) / n for i in range(n)]]
    shots = [s for s in shots if s[1]]
    if not shots: raise ValueError("no frame could be decoded")
    m["sharpness"] = round(float(np.median([sharpness(i) for _, i in shots])), 1)
    m["brightness"] = round(float(np.mean([np.asarray(i.convert("L")).mean() for _, i in shots])), 1)
    warn = []
    if m["brightness"] < 60: warn.append("dark")
    if m["brightness"] > 215: warn.append("overexposed")
    if (m["width"] > m["height"]) != (shape == "16:9"): warn.append("wrong orientation")
    if min(m["width"], m["height"]) < 720: warn.append("low resolution")
    if m["seconds"] < 1: warn.append("very short")
    m["warnings"] = warn
    m["slow_motion_ok"] = m["fps"] >= 50
    w, h = shots[0][1].size
    sheet = Image.new("RGB", (w * len(shots), h + 26), "black"); d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(shots):
        sheet.paste(im.resize((w, h)), (i * w, 26)); d.text((i * w + 6, 7), f"{cid}  {t:.1f}s", fill="white")
    sheet.thumbnail((2200, 2200)); sheet.save(out / "sheets" / f"{cid}.jpg", quality=85)
    return m

def main():
    a = argparse.ArgumentParser(); a.add_argument("folder", type=Path); a.add_argument("--out", type=Path, required=True)
    a.add_argument("--shape", choices=["9:16", "16:9"], default="9:16", help="shape of the finished video")
    o = a.parse_args()
    if not o.folder.is_dir(): sys.exit(f"Not a folder: {o.folder}")
    (o.out / "sheets").mkdir(parents=True, exist_ok=True)
    f = o.out / "clips.json"; old = json.loads(f.read_text()) if f.exists() else []
    known = {c["file"]: c for c in old}
    files = sorted(p for p in o.folder.rglob("*") if p.suffix.lower() in EXT and not p.name.startswith("."))
    if not files: sys.exit("No video files found.")
    num = max([int(c["id"][1:]) for c in old], default=0); jobs, clips = [], []
    for p in files:
        rel, size = str(p.relative_to(o.folder)), p.stat().st_size
        c = known.get(rel)
        if c and c["bytes"] == size and not c.get("error"): clips.append(c); continue
        if c: cid = c["id"]
        else: num += 1; cid = f"C{num:03d}"
        c = {"id": cid, "file": rel, "bytes": size, **BLANK}; clips.append(c); jobs.append((p, c))
    def run(j):
        try: j[1].update(scan(j[0], j[1]["id"], o.out, o.shape))
        except Exception as e: j[1]["error"] = str(e)
    with ThreadPoolExecutor(max(1, min(4, os.cpu_count() or 1))) as ex: list(ex.map(run, jobs))
    ok = [c["sharpness"] for c in clips if "sharpness" in c]
    for c in clips:  # sharpness only means something against the rest of the same shoot
        if "sharpness" in c:
            c["warnings"] = [w for w in c["warnings"] if w != "maybe blurry"]
            if len(ok) >= 5 and c["sharpness"] < .35 * float(np.median(ok)): c["warnings"].append("maybe blurry")
    f.write_text(json.dumps(clips, indent=1, ensure_ascii=False))
    print(f"{len(files)} clips, {len(jobs)} scanned now")
    for c in clips: print(c["id"], c["file"], "ERROR " + c["error"] if c.get("error") else f'{c["seconds"]}s {c["width"]}x{c["height"]} {c["fps"]}fps {",".join(c["warnings"])}')
main()
