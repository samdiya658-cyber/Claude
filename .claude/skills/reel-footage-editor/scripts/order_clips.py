#!/usr/bin/env python3
"""Turn a filled-in clips.json into a clip log and an ordered set of copies.

  order_clips.py FOLDER --work WORKDIR [--copy]

Always writes WORKDIR/clip-log.csv. --copy also fills WORKDIR/ordered/ with
001_opening_name.mp4 and so on (hard links where possible). Originals keep their names.
"""
import argparse, csv, json, os, re, shutil, sys
from pathlib import Path
STAGES = ["opening", "box", "unbox", "build", "together", "reveal", "fill", "ending", "extra"]
a = argparse.ArgumentParser(); a.add_argument("folder", type=Path); a.add_argument("--work", type=Path, required=True); a.add_argument("--copy", action="store_true")
o = a.parse_args(); clips = json.loads((o.work / "clips.json").read_text()); bad = []
for c in clips:
    if c.get("error"): continue
    if not c["contains"] or not c["slug"]: bad.append(f'{c["id"]}: contains or slug is empty')
    if c["stage"] not in STAGES: bad.append(f'{c["id"]}: stage "{c["stage"]}" is not one of {", ".join(STAGES)}')
    if c["use"] not in (True, False): bad.append(f'{c["id"]}: use must be true or false')
    i, e = c["best_in"], c["best_out"]
    if c["use"] and (i is None or e is None or not 0 <= i < e <= c["seconds"] + .05): bad.append(f'{c["id"]}: best_in/best_out outside the clip')
if bad: sys.exit("Fix clips.json first:\n" + "\n".join(bad))
good = [c for c in clips if not c.get("error")]
good.sort(key=lambda c: (not c["use"], STAGES.index(c["stage"]), c["order"] if c["order"] is not None else 999, c["filmed_at"] or "", c["file"]))
for n, c in enumerate(good, 1):
    c["new_name"] = f'{n:03d}_{c["stage"]}_{re.sub(r"[^a-z0-9]+", "-", c["slug"].lower()).strip("-")}{Path(c["file"]).suffix.lower()}'
cols = ["new_name", "file", "contains", "stage", "use", "best_in", "best_out", "seconds", "fps", "warnings", "note"]
with open(o.work / "clip-log.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh); w.writerow(["New name", "Original name", "What it contains", "Stage", "Use", "Best from (s)", "Best to (s)", "Length (s)", "FPS", "Warnings", "Note"])
    for c in good: w.writerow([", ".join(c[k]) if k == "warnings" else ("yes" if c[k] else "no") if k == "use" else c[k] for k in cols])
    for c in clips:
        if c.get("error"): w.writerow(["", c["file"], "", "", "no", "", "", "", "", "cannot be read", c["error"]])
if o.copy:
    d = o.work / "ordered"
    if d.exists() and any(p.is_dir() or not re.match(r"\d{3}_", p.name) for p in d.iterdir()): sys.exit(f"{d} holds other files; move them first")
    if d.exists():
        for p in d.iterdir(): p.unlink()
    d.mkdir(exist_ok=True)
    for c in good:
        try: os.link(o.folder / c["file"], d / c["new_name"])
        except OSError: shutil.copy2(o.folder / c["file"], d / c["new_name"])
have = {c["stage"] for c in good if c["use"]}
for c in good: print(c["new_name"], "<-", c["file"], "" if c["use"] else "(not used)")
print("Missing stages:", ", ".join(s for s in STAGES[:-1] if s not in have) or "none")
