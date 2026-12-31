#!/usr/bin/env python3
"""Download a source video into raw/ under a short name, in a format every tool here can use.

  uv run tools/get.py "https://www.youtube.com/watch?v=VIDEO_ID" ep1
  uv run tools/get.py "https://www.twitch.tv/videos/123456789" stream --section 1:10:00-1:40:00

The first one writes raw/ep1.mp4: up to 1080p, H.264 if there is a choice (the easiest to edit).
--section fetches only that part. Times in the new file start at 0 again.
Only download what you are allowed to clip: a campaign's own source, or with the creator's permission.
"""
import argparse
import importlib.util
import re
import shutil
import sys
from pathlib import Path
from subprocess import run

from common import ROOT, clock, die, ffmpeg, parse_time, probe


def downloader():
    """yt-dlp from this toolkit's own environment if it's there (kept up to date by uv), else the system's."""
    if importlib.util.find_spec("yt_dlp"):
        return [sys.executable, "-m", "yt_dlp"]
    return [shutil.which("yt-dlp") or die("yt-dlp isn't installed. Start the tool with `uv run tools/get.py ...`")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="address of the video. Keep the quotes around it")
    ap.add_argument("name", help="short name without spaces, e.g. ep1")
    ap.add_argument("--section", metavar="START-END", help="only this part, e.g. 1:10:00-1:40:00")
    ap.add_argument("--audio", action="store_true", help="sound only, to transcribe a long video before getting the picture")
    ap.add_argument("--cookies", metavar="BROWSER", help="use the login from this browser, e.g. firefox. Only for a video that "
                    "needs one: the site can limit an account that downloads a lot")
    a = ap.parse_args()
    if not re.fullmatch(r"[\w-]+", a.name):
        die(f"NAME can have letters, numbers, - and _ in it, not {a.name!r}")
    ext = "m4a" if a.audio else "mp4"
    out = ROOT / "raw" / f"{a.name}.{ext}"
    if out.exists():
        die(f"raw/{out.name} already exists. Pick another name, or delete it first")
    out.parent.mkdir(exist_ok=True)

    cmd = [*downloader(), "--no-playlist", "--ffmpeg-location", str(Path(ffmpeg()).parent),
           "-o", str(out.with_suffix("")).replace("%", "%%") + ".%(ext)s"]
    if a.audio:
        cmd += ["-f", "ba[ext=m4a]/ba/b", "-x", "--audio-format", "m4a"]
    else:
        cmd += ["-S", "res:1080,vcodec:h264,acodec:aac", "--merge-output-format", "mp4", "--remux-video", "mp4"]
    if a.section:
        try:
            start, end = (parse_time(x) for x in a.section.split("-"))
        except ValueError:
            die(f"--section needs START-END, e.g. 1:10:00-1:40:00, not {a.section!r}")
        if end <= start:
            die("--section: END has to be later than START")
        cmd += ["--download-sections", f"*{start}-{end}", "--force-keyframes-at-cuts"]
        if not a.audio:  # an exact cut has to be encoded again. ffmpeg's own settings for that are slow
            cmd += ["--downloader-args", "ffmpeg_o:-preset veryfast -crf 18"]
    if a.cookies:
        cmd += ["--cookies-from-browser", a.cookies]
    failed = run([*cmd, "--", a.url]).returncode
    if failed or not out.exists():
        die("the download failed (see above). Things to try, in this order:\n"
            "  1. uv sync --upgrade-package yt-dlp   (sites change often, and an old yt-dlp stops working)\n"
            "  2. open the link in your browser: is the video public?\n"
            "  3. add --cookies firefox, if the video needs a login")
    info = probe(out)
    size = f", {info['w']}x{info['h']}" if info["w"] else ""
    print(f"\nraw/{out.name} is ready: {clock(info['duration'] or 0)} long{size}. Next:\n  uv run tools/transcribe.py raw/{out.name}")
    if info["w"] and min(info["w"], info["h"]) < 700:
        print("note: that is low quality. If the site shows it sharper, run `uv sync --upgrade-package yt-dlp`,\n"
              "  delete the file and download it again")


if __name__ == "__main__":
    main()
