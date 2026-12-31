#!/usr/bin/env python3
"""Put eight pictures from a video on one page, to check a clip or to see what a part of the source shows.

  uv run tools/look.py clips/name.mp4
  uv run tools/look.py raw/video.mp4 14:18 14:44

Writes the page next to the video (clips/name.look.jpg) and prints the time of every picture on it.
"""
import argparse
import shutil
import tempfile
from pathlib import Path

from common import clock, die, existing, ffmpeg, probe, read_from, run, time_arg

COLUMNS, ROWS = 4, 2


def moments(start, end):
    """Eight times: just after the start, just before the end, and evenly spread in between."""
    edge = min(1, (end - start) / 16)
    step = (end - start - 2 * edge) / (COLUMNS * ROWS - 1)
    return [start + edge + i * step for i in range(COLUMNS * ROWS)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="a clip or a source video")
    ap.add_argument("start", type=time_arg, nargs="?", default=0, help="look only at the part from here, e.g. 14:18")
    ap.add_argument("end", type=time_arg, nargs="?", help="to here, e.g. 14:44")
    a = ap.parse_args()

    src = existing(a.input)
    info = probe(src)
    if not info["w"]:
        die(f"{src.name} has sound but no picture")
    end = min(x for x in (a.end, info["duration"], float("inf")) if x is not None)
    if end == float("inf"):
        die(f"{src.name} doesn't say how long it is. Give a START and an END")
    if end <= a.start:
        die(f"END ({clock(end)}) has to be later than START ({clock(a.start)})")

    exe, out, shown = ffmpeg(), src.with_suffix(".look.jpg"), []
    size = "360:-2" if info["h"] > info["w"] else "480:-2"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for t in moments(a.start, end):
            picture = tmp / f"{len(shown)}.png"
            args, skip, _ = read_from(src, info, t, 5)
            run([exe, "-loglevel", "error", *args, "-map", f"0:{info['video']}", "-vf", f"{skip}scale={size},setsar=1",
                 "-frames:v", 1, picture], f"taking the picture at {clock(t)}")
            if picture.exists():  # not if the picture stops before the sound does
                shown.append(clock(t))
        if not shown:
            die(f"{src.name} has no picture between {clock(a.start)} and {clock(end)}")
        run([exe, "-loglevel", "error", "-framerate", 1, "-i", tmp / "%d.png", "-vf", f"tile={COLUMNS}x{ROWS}:padding=8:color=white",
             "-frames:v", 1, "-q:v", 3, tmp / "page.jpg"], "putting the pictures on one page")
        shutil.copyfile(tmp / "page.jpg", out)
    print(f"{out} shows, row by row:")
    for i in range(0, len(shown), COLUMNS):
        print("  " + "   ".join(shown[i:i + COLUMNS]))


if __name__ == "__main__":
    main()
