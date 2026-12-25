"""Part 1: unboxing and parts. python3 part1.py RAW_DIR PHOTO WORK OUT.mp4
Source is 100 fps HLG, delivered as 50 fps Rec.709, so 1x and 0.5x are both exact frame steps."""
import json, os, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
RAW, PHOTO, W, OUT = map(lambda p: Path(p).resolve(), sys.argv[1:5]); HERE = Path(__file__).resolve().parent; (W / "cards").mkdir(parents=True, exist_ok=True)
FPS = 50
# name, clip, in, out, speed, crop (x, y, width as share of frame), quiet=[source seconds with talking]
SHOTS = [
 ("a1", "0432", 2.9, 4.7, 1, (0, 0, 1), []), ("a2", "0432", 4.7, 5.5, .5, (0, 0, 1), []),
 ("a3", "0432", 6.2, 7.9, 1, (0, 0, 1), []), ("a4", "0432", 8.0, 11.7, 1, (.08, 0, .8), []),
 ("b1", "0433", 4.5, 11.2, 1, (0, 0, 1), [(6.3, 7.7)]), ("c1", "0434", 0, 3.34, .5, (0, 0, 1), []),
 ("d1", "0438", 1.0, 3.6, 1, (0, 0, 1), [(1, 2.5)]), ("d2", "0438", 6.7, 8.7, 1, (.13, .2, .6), [(6.7, 8.08)]),
 ("d3", "0438", 14.4, 17.4, 1, (0, .22, .78), [(14, 17.5)]), ("e1", "0442", 0, 3.6, .5, (0, 0, 1), [])]
CAPS = [("a1", "a2", "Unbox", "Cut the white straps with a cutter", "कटर से सफेद पट्टियां काटें"),
 ("a3", "a4", "Unbox", "Slit the tape lightly, so nothing inside gets cut", "टेप हल्के हाथ से काटें, ताकि अंदर कुछ न कटे"),
 ("b1", "b1", "Unbox", "Open all four flaps", "बॉक्स के चारों फ्लैप खोलें"),
 ("c1", "c1", "Unbox", "Take out the assembly guide", "असेंबली गाइड बाहर निकालें"),
 ("d1", "d2", "Parts", "Keep the rods and small fittings together", "रॉड और छोटे पार्ट्स एक साथ रखें"),
 ("d3", "d3", "Parts", "Keep the guide beside you", "गाइड अपने पास रखें"),
 ("e1", "e1", "Parts", "Remove the plastic from all the panels", "सभी पैनल से प्लास्टिक हटाएं")]
LABELS = [("3 drawers", 215, 540), ("Side panels", 335, 345), ("2 hanging rods", 850, 215), ("Fittings", 660, 395), ("Middle panel", 905, 405),
 ("Support frames", 1390, 330), ("Top cover", 565, 760), ("2 doors", 955, 600), ("3 drawer fronts", 1290, 700), ("Back panels", 1610, 560)]
PHOTO_S, END_S = 11.0, 3.5
def ff(*a): sp.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True, cwd=W)
TM = "zscale=t=linear:npl=235,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.4:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.03:saturation=0.97"
def shot(s):
    n, c, i, o, sp_, (x, y, w), _ = s; d = (o - i) / sp_
    ff("-threads", 2, "-ss", i, "-t", o - i, "-i", RAW / f"IMG_{c}.MOV", "-an", "-vf",
       f"setpts=(PTS-STARTPTS)/{sp_},fps={FPS},crop=iw*{w}:ih*{w}:iw*{x}:ih*{y},scale=1920:1080:flags=lanczos,{TM}", "-frames:v", round(d * FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, f"{n}_0.mp4")
    ff("-i", f"{n}_0.mp4", "-vf", f"vidstabdetect=shakiness=4:accuracy=9:result={n}.trf", "-f", "null", "-")
    ff("-i", f"{n}_0.mp4", "-vf", f"vidstabtransform=input={n}.trf:smoothing=40:optzoom=1:interpol=bicubic,unsharp=3:3:0.3", "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, f"{n}.mp4")
if "--reuse" not in sys.argv:
    with ThreadPoolExecutor(3) as ex: list(ex.map(shot, SHOTS))
t = 0; at = {}
for s in SHOTS: d = round((s[3] - s[2]) / s[4] * FPS) / FPS; at[s[0]] = (t, t + d); t += d
photo0 = t; end0 = t + PHOTO_S; total = end0 + END_S
cards = [dict(id=f"cap{k}", type="step", badge=c[2], text=c[3]) for k, c in enumerate(CAPS)] + [dict(id=f"lab{k}", type="label", text=l[0], x=l[1], y=l[2]) for k, l in enumerate(LABELS)] + [dict(id="end", type="end", text="Shop at samdiya.com")]
(W / "cards.json").write_text(json.dumps(cards)); sp.run(["node", HERE / "cards.mjs", W / "cards.json", W / "cards"], check=True)
# picture
(W / "list.txt").write_text("".join(f"file {s[0]}.mp4\n" for s in SHOTS))
inp = ["-f", "concat", "-safe", 0, "-i", "list.txt", "-loop", 1, "-framerate", FPS, "-t", PHOTO_S, "-i", PHOTO, "-loop", 1, "-framerate", FPS, "-t", END_S, "-i", "cards/end.png"]
f = [f"[0:v]fps={FPS},setsar=1,format=yuv420p[v0]", f"[1:v]crop=iw:iw*9/16:0:ih*.22,scale=1920:1080,setsar=1,format=yuv420p,fade=in:d=0.3[v1]", f"[2:v]format=yuv420p,setsar=1,fade=in:d=0.4:color=white[v2]", "[v0][v1][v2]concat=n=3[base]"]
last = "base"; k = 3; times = []
for j, c in enumerate(CAPS): times.append((f"cap{j}", at[c[0]][0] + .15, at[c[1]][1] - .1))
for j in range(len(LABELS)): times.append((f"lab{j}", photo0 + .5 + j * .6, end0))
for n, a, b in times:
    d = b - a; inp += ["-loop", 1, "-framerate", FPS, "-t", f"{d:.3f}", "-i", f"cards/{n}.png"]
    f.append(f"[{k}:v]format=rgba,fade=in:d=0.2:alpha=1,fade=out:st={d-.2:.3f}:d=0.2:alpha=1,setpts=PTS+{a:.3f}/TB[o{k}];[{last}][o{k}]overlay=eof_action=pass:format=auto[x{k}]"); last = f"x{k}"; k += 1
# sound: real clip sound at 1x only, silent wherever someone talks, plus the light music
na = []; ai = []
for s in SHOTS:
    n, c, i, o, v, _, q = s
    if v != 1: continue
    ai += ["-ss", i, "-t", o - i, "-i", RAW / f"IMG_{c}.MOV"]; m = "".join(f",volume=0:enable='between(t,{a-i:.2f},{b-i:.2f})'" for a, b in q); z = len(na)
    f.append(f"[{k+z}:a:0]aresample=48000,aformat=channel_layouts=stereo,highpass=f=110{m},afade=in:d=0.04,afade=out:st={o-i-.06:.2f}:d=0.06,volume=.5,adelay={int(at[n][0]*1000)}:all=1[n{z}]"); na.append(f"[n{z}]")
mi = k + len(na)
f.append(f"[{mi}:a]aresample=48000,atrim=0:{total},afade=out:st={total-2.5}:d=2.5,volume=.8[m];{''.join(na)}[m]amix=inputs={len(na)+1}:normalize=0:duration=longest,alimiter=limit=.8,apad,atrim=0:{total}[a]")
ff(*inp, *ai, "-i", HERE / "light-music.mp3", "-filter_complex", ";".join(f), "-map", f"[{last}]", "-map", "[a]", "-t", total, "-r", FPS, "-c:v", "libx264", "-preset", "fast", "-crf", 18, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT)
ts = lambda x: f"{int(x//3600):02}:{int(x//60)%60:02}:{int(x)%60:02},{int(x*1000)%1000:03}"
rows = [(at[c[0]][0], at[c[1]][1], c[4]) for c in CAPS] + [(photo0, end0, "बॉक्स में ये सभी पार्ट्स हैं"), (end0, total, "samdiya.com से खरीदें")]
OUT.with_suffix(".hi.srt").write_text("".join(f"{n}\n{ts(a)} --> {ts(b)}\n{x}\n\n" for n, (a, b, x) in enumerate(rows, 1)), encoding="utf-8")
print("total", total, at, photo0, end0)
