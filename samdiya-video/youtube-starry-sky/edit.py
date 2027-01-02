"""Cut one section. python3 edit.py edits/partN.json RAW_DIR PHOTO WORK OUT.mp4 [--reuse]
Source is 100 fps HLG, delivered as 50 fps Rec.709, so 1x and 0.5x are both exact frame steps."""
import json, os, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
RAW, PHOTO, W, OUT = map(lambda p: Path(p).resolve(), sys.argv[2:6]); HERE = Path(__file__).resolve().parent; (W / "cards").mkdir(parents=True, exist_ok=True)
FPS = 50
# shots: name, clip, in, out, speed, crop (x, y, width as share of frame), quiet=[source seconds with talking]
# captions: first shot, last shot, badge, English, Hindi, optional place: left (default), right, top; keep it off the action
E = json.loads(Path(sys.argv[1]).read_text()); SHOTS, CAPS, LABELS = E["shots"], E["captions"], E.get("labels", [])
PHOTO_S, END_S = E.get("photo_seconds", 0), E.get("end_seconds", 0)
def ff(*a): sp.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True, cwd=W)
TM = "zscale=t=linear:npl=235,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.4:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.03:saturation=0.97"
def tm(n): return TM.replace("npl=235", f"npl={E.get('exposure', {}).get(n, 235)}")  # higher number = darker, for very white shots
cards = [dict(id=f"cap{k}", type="step", badge=c[2], text=c[3], pos=(c + ["left"])[5]) for k, c in enumerate(CAPS)] + [dict(id=f"lab{k}", type="label", text=l[0], x=l[1], y=l[2]) for k, l in enumerate(LABELS)] + [dict(id="ring", type="ring"), dict(id="end", type="end", text="Shop at samdiya.com")]
(W / "cards.json").write_text(json.dumps(cards)); sp.run(["node", HERE / "cards.mjs", W / "cards.json", W / "cards"], check=True)
def zoom(x, y, z, n): e = f"min(1,on/{n})"; q = f"(1-1/(1+{z-1}*{e}*{e}*(3-2*{e})))"; a, b = f"{x}*W*{q}", f"{y}*H*{q}"; c, d = f"{a}+W-W*{q}", f"{b}+H-H*{q}"; return f"perspective=x0='{a}':y0='{b}':x1='{c}':y1='{b}':x2='{a}':y2='{d}':x3='{c}':y3='{d}':interpolation=cubic:sense=source:eval=frame"  # smooth push-in towards x, y
ZOOM = E.get("zoom", {}); LOOK = E.get("look", {}); TRIPOD = E.get("tripod", [])  # zoom: {shot: [x, y, size, frames]}; tripod: shots held completely still
def shot(s):
    n, c, i, o, sp_, (x, y, w), _ = s; d = (o - i) / sp_
    if (W / f"{n}.mp4").exists() and "--reuse" in sys.argv: return
    if c.startswith("draw:"):  # a finished 1920x1080, 50 fps picture file, used as it is (drawings, moving photos)
        return ff("-ss", i, "-i", RAW / c[5:], "-an", "-vf", f"setpts=(PTS-STARTPTS)/{sp_},fps={FPS}", "-frames:v", round(d * FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, f"{n}.mp4")
    if n == "ph" and n in ZOOM:  # parts photo with its labels, slowly growing
        inp = ["-loop", 1, "-framerate", FPS, "-t", d, "-i", RAW / c[6:]]; g = f"[0:v]crop=iw:iw*9/16:0:ih*{y},scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv,setsar=1,{E.get('photo_look', 'null')},format=yuv420p[b0]"
        for z in range(len(LABELS)): a = .5 + z * .5; inp += ["-loop", 1, "-framerate", FPS, "-t", d - a, "-i", f"cards/lab{z}.png"]; g += f";[{z+1}:v]format=rgba,fade=in:d=0.2:alpha=1,setpts=PTS+{a}/TB[l{z}];[b{z}][l{z}]overlay=eof_action=pass[b{z+1}]"
        return ff(*inp, "-filter_complex", g + f";[b{len(LABELS)}]{zoom(*ZOOM[n])},format=yuv420p[v]", "-map", "[v]", "-t", d, "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, f"{n}.mp4")
    if c.startswith("photo:"):  # crop is (0, start y, end y) as share of height: a slow vertical move
        return ff("-loop", 1, "-framerate", FPS, "-t", d, "-i", RAW / c[6:], "-vf", f"crop=iw:iw*9/16:0:'ih*({y}+({w}-{y})*t/{d})',scale=1920:1080:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,{LOOK.get(n, E.get('photo_look', 'null'))}" + ("" if E.get("slide_frames") else ",fade=in:d=0.3"), "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, f"{n}.mp4")
    if not ((W / f"{n}_0.mp4").exists() and "--reuse" in sys.argv): ff("-threads", 2, *(["-display_rotation", 0] if n in E.get("native", []) else []), "-ss", i, "-t", o - i, "-i", RAW / f"IMG_{c}.MOV", "-an", "-vf",
       f"setpts=(PTS-STARTPTS)/{sp_},fps={FPS},crop=iw*{w}:'min(ih,iw*{w}*9/16)':iw*{x}:ih*{y},scale={'3840:2160' if n in ZOOM else '1920:1080'}:flags=lanczos,{tm(n)}", "-frames:v", round(d * FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, f"{n}_0.mp4")
    if n in E.get("plain", []) and n in LOOK: return ff("-i", f"{n}_0.mp4", "-vf", f"{LOOK[n]},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, f"{n}.mp4")
    if n in E.get("plain", []): (W / f"{n}_0.mp4").replace(W / f"{n}.mp4"); return  # not stabilised: keeps the join smooth when one clip is split in two
    if n in TRIPOD:
        ff("-i", f"{n}_0.mp4", "-vf", f"vidstabdetect=shakiness=8:accuracy=15:stepsize=4:mincontrast=0.2:tripod=1:result={n}.trf", "-f", "null", "-")
        return ff("-i", f"{n}_0.mp4", "-vf", f"vidstabtransform=input={n}.trf:tripod=1:optzoom=1:interpol=bicubic,unsharp=3:3:0.3,{LOOK.get(n, 'null')},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, f"{n}.mp4")
    ff("-i", f"{n}_0.mp4", "-vf", f"vidstabdetect=shakiness=4:accuracy=9:result={n}.trf", "-f", "null", "-")
    ff("-i", f"{n}_0.mp4", "-vf", f"vidstabtransform=input={n}.trf:smoothing=40:optzoom=1:interpol=bicubic,unsharp=3:3:0.3,{zoom(*ZOOM[n]) + ',scale=1920:1080:flags=lanczos,' if n in ZOOM else ''}{LOOK.get(n, 'null')},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, f"{n}.mp4")
BAL = E.get("balance", {})  # balance: {"target": [r, g, b], "patch": {shot: [x, y, w, h]}}, a patch of plain panel that stays in view
def finish(s):
    n = s[0]; done = W / f"{n}.mp4"
    if done.exists() and "--reuse" in sys.argv: return
    raw = W / f"{n}_b.mp4"  # the shot before balancing; delete only NAME.mp4 to try another colour quickly
    if not (raw.exists() and "--reuse" in sys.argv):
        shot(s)
        if n in BAL.get("patch", {}): done.replace(raw)
    if n in BAL.get("patch", {}):
        from balance import balance
        print(n, balance(raw, done, BAL["patch"][n], BAL.get("targets", {}).get(n, BAL["target"]), even=n in BAL.get("even", [])), flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(finish, SHOTS))
if "--shots" in sys.argv: sys.exit()
t = 0; at = {}
N = E.get("slide_frames", 0)
STEP = {c[0] for a, c in zip([[0, 0, ""]] + CAPS, CAPS) if a[2] != c[2]}  # first shot of each new step
SLIDE = ((STEP if E.get("slide_on") == "step" else {c[0] for c in CAPS}) | set(E.get("slides", []))) - set(E.get("cuts", [])) - {SHOTS[0][0]} if N else set()  # a slide at every new instruction, plain cuts inside one
for s in SHOTS:
    if s[0] in SLIDE: t -= N / FPS
    d = round((s[3] - s[2]) / s[4] * FPS) / FPS; at[s[0]] = (t, t + d); t += d
photo0 = t; end0 = t + PHOTO_S; total = end0 + END_S; lab0, lab1 = at.get("ph", (photo0, end0))
# picture
if N and "--sound" not in sys.argv:
    from slides import join
    join(W, SHOTS, SLIDE, N, W / "base.mp4")
(W / "list.txt").write_text("".join(f"file {s[0]}.mp4\n" for s in SHOTS))
inp = ["-i", "base.mp4"] if N else ["-f", "concat", "-safe", 0, "-i", "list.txt"]; f = [f"[0:v]fps={FPS},setsar=1,format=yuv420p[v0]"]; k = 1; times = []
if PHOTO_S:
    inp += ["-loop", 1, "-framerate", FPS, "-t", PHOTO_S, "-i", PHOTO]; f.append(f"[{k}:v]crop=iw:iw*9/16:0:ih*.22,scale=1920:1080,setsar=1,format=yuv420p,fade=in:d=0.3[v{k}]"); k += 1
if END_S:
    inp += ["-loop", 1, "-framerate", FPS, "-t", END_S, "-i", "cards/end.png"]; f.append(f"[{k}:v]format=yuv420p,setsar=1,fade=in:d=0.4:color=white[v{k}]"); k += 1
f.append("".join(f"[v{n}]" for n in range(k)) + f"concat=n={k}[base]"); last = "base"
NX = {a[0]: b[0] in SLIDE for a, b in zip(SHOTS, SHOTS[1:])}; gap = N / FPS
for j, c in enumerate(CAPS): times.append((f"cap{j}", at[c[0]][0] + (gap - .1 if c[0] in SLIDE else .06), at[c[1]][1] - (gap - .1 if NX.get(c[1]) else .04)))  # captions stay still while the picture slides
if "ph" not in ZOOM:
  for j in range(len(LABELS)): times.append((f"lab{j}", lab0 + .5 + j * .6, lab1 - (gap if NX.get("ph") else 0)))
if E.get("clean_whites"):  # whites.cube takes the blue or yellow tint out of the white panels, not in the listed shots
    off = "+".join(f"between(t,{at[n][0]:.2f},{at[n][1]:.2f})" for n in E["clean_whites"]["skip"]) or "0"
    f.append(f"[{last}]scale=in_color_matrix=bt709,format=gbrp,lut3d=file='{HERE / 'whites.cube'}':enable='not({off})',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[clean]"); last = "clean"
for n, pts in E.get("rings", {}).items():  # a ring that follows a small part: [[second, x, y], ...]
    a = at[n][0]; b = at[n][1] - (gap if NX.get(n) else 0)
    def path(i): return "+".join(f"between(t,{a+p[0]:.3f},{a+q[0]:.3f}-0.0001)*({p[i]}+({q[i]-p[i]})*(t-{a+p[0]:.3f})/{q[0]-p[0]:.3f})" for p, q in zip(pts, pts[1:]))
    inp += ["-loop", 1, "-framerate", FPS, "-t", f"{b-a-.1:.3f}", "-i", "cards/ring.png"]
    f.append(f"[{k}:v]format=rgba,crop=200:200:0:0,fade=in:d=0.2:alpha=1,setpts=PTS+{a+.1:.3f}/TB[o{k}];[{last}][o{k}]overlay=x='{path(1)}-100':y='{path(2)}-100':eof_action=pass:format=auto[x{k}]"); last = f"x{k}"; k += 1
for n, a, b in times:
    d = b - a; inp += ["-loop", 1, "-framerate", FPS, "-t", f"{d:.3f}", "-i", f"cards/{n}.png"]
    f.append(f"[{k}:v]format=rgba,fade=in:d=0.2:alpha=1,fade=out:st={d-.2:.3f}:d=0.2:alpha=1,setpts=PTS+{a:.3f}/TB[o{k}];[{last}][o{k}]overlay=eof_action=pass:format=auto[x{k}]"); last = f"x{k}"; k += 1
# sound: real clip sound at 1x only, silent wherever someone talks, plus the light music
na = []; ai = []
for s in SHOTS:
    n, c, i, o, v, _, q = s
    if v != 1 or c.startswith(("photo", "draw")): continue
    ai += ["-ss", i, "-t", o - i, "-i", RAW / f"IMG_{c}.MOV"]; m = "".join(f",volume=0:enable='between(t,{a-i:.2f},{b-i:.2f})'" for a, b in q); z = len(na)
    f.append(f"[{k+z}:a:0]aresample=48000,aformat=channel_layouts=stereo,highpass=f=110{m},afade=in:d=0.04,afade=out:st={o-i-.06:.2f}:d=0.06,volume=.5,adelay={int(at[n][0]*1000)}:all=1[n{z}]"); na.append(f"[n{z}]")
mi = k + len(na)
f.append(f"[{mi}:a]aresample=48000,atrim=0:{total},afade=out:st={total-1.5}:d=1.5,volume=.8[m];{''.join(na)}[m]amix=inputs={len(na)+1}:normalize=0:duration=longest,alimiter=limit=.8,apad,atrim=0:{total}[a]")
if "--sound" in sys.argv:  # new sound only, on the finished picture in OUT
    parts = [x.replace(f"[{k+z}:a:0]", f"[{1+z}:a:0]") for z, x in enumerate(f[-1-len(na):-1])] + [f[-1].replace(f"[{mi}:a]", f"[{1+len(na)}:a]")]
    tmp = OUT.with_suffix(".tmp.mp4"); ff("-i", OUT, *ai, "-i", HERE / "light-music.mp3", "-filter_complex", ";".join(parts), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp); tmp.replace(OUT); sys.exit()
ff(*inp, *ai, "-i", HERE / "light-music.mp3", "-filter_complex", ";".join(f), "-map", f"[{last}]", "-map", "[a]", "-t", total, "-r", FPS, "-c:v", "libx264", "-preset", "veryfast", "-crf", 17, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT)
ts = lambda x: f"{int(x//3600):02}:{int(x//60)%60:02}:{int(x)%60:02},{int(x*1000)%1000:03}"
rows = [(at[c[0]][0], at[c[1]][1] - (gap if NX.get(c[1]) else 0), c[4]) for c in CAPS]
rows += [(at[a][0], at[b][1], x) for a, b, x in E.get("srt", [])]  # subtitles for shots that carry their own text
if LABELS: rows.append((lab0, lab1 - N / FPS, "बॉक्स में ये सभी पार्ट्स हैं"))
rows.sort()
if END_S: rows.append((end0, total, "samdiya.com से खरीदें"))
OUT.with_suffix(".hi.srt").write_text("".join(f"{n}\n{ts(a)} --> {ts(b)}\n{x}\n\n" for n, (a, b, x) in enumerate(rows, 1)), encoding="utf-8")
print("total", total, at, photo0, end0)
