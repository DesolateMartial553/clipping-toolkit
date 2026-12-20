#!/usr/bin/env python3
"""Jump-cut: jumpcut.py IN.mp4 IN.words.json OUT.mp4 "s-e,s-e,..." [--drop w1,w2]
Writes OUT.mp4 and OUT.words.json (words remapped to the new timeline)."""
import json, subprocess, sys
src, wj, out, segs = sys.argv[1:5]
segs = [tuple(map(float, s.split("-"))) for s in segs.split(",")]
words = json.load(open(wj)); nw = []; t = 0.0; parts = []
for i, (s, e) in enumerate(segs):
    parts.append(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS[a{i}]")
    for w in words:
        if w["s"] >= s - 0.02 and w["e"] <= e + 0.05:
            nw.append({"w": w["w"], "s": round(w["s"] - s + t, 2), "e": round(min(w["e"], e) - s + t, 2)})
    t += e - s
cat = "".join(f"[v{i}][a{i}]" for i in range(len(segs)))
fc = ";".join(parts) + f";{cat}concat=n={len(segs)}:v=1:a=1[v][a]"
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",src,"-filter_complex",fc,"-map","[v]","-map","[a]",
  "-c:v","libx264","-preset","veryfast","-crf","18","-c:a","aac",out], check=True)
json.dump(nw, open(out.rsplit(".",1)[0]+".words.json","w"))
print(f"{t:.2f}s, {len(nw)} words")
