#!/usr/bin/env python3
"""Check that this computer has everything the clipping tools need, and say how to fix what's missing.

  uv run tools/doctor.py          just check
  uv run tools/doctor.py --test   also build a small test clip, to prove it works
"""
import argparse
import importlib.metadata
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

from common import EXE, ROOT, _candidates, filters, install_hint

problems = 0


def report(ok, what, fix=""):
    """ok: True, False (must be fixed) or None (works, but worth knowing)."""
    global problems
    problems += ok is False
    print(f"{'  ok ' if ok else ' note' if ok is None else '  FIX'}  {what}" + (f"\n         {fix}" if fix else ""))


def output(*cmd):
    """What a command prints, or '' if it isn't there or fails."""
    try:
        r = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL, timeout=30)
        return r.stdout.decode("utf-8", "replace").strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def check_ffmpeg():
    found = list(dict.fromkeys(_candidates()))
    exe = next((x for x in found if "ass" in filters(x)), None)
    if not found:
        return report(False, "ffmpeg isn't installed, or this terminal can't see it", install_hint())
    if not exe:
        return report(False, f"{found[0]} can't draw captions (it was built without libass)", install_hint())
    version = re.search(r"version (\S+)", output(exe, "-version"))
    if "libx264" not in output(exe, "-hide_banner", "-encoders"):
        return report(False, f"{exe} can't write H.264 video", install_hint())
    if not Path(exe).with_name(f"ffprobe{EXE}").exists() and not shutil.which("ffprobe"):
        return report(False, "ffprobe is missing (it normally comes with ffmpeg)", install_hint())
    report(True, f"ffmpeg {version[1] if version else ''} ({exe})")


def check_python():
    v = ".".join(map(str, sys.version_info[:3]))
    fix = "start the tools with `uv run tools/...`, or run ./setup.sh and use .venv/bin/python"
    report(True if sys.version_info >= (3, 11) else False, f"Python {v}", "" if sys.version_info >= (3, 11) else f"needs 3.11 or newer: {fix}")
    if importlib.util.find_spec("faster_whisper"):
        report(True, f"faster-whisper {importlib.metadata.version('faster-whisper')} (speech to text)")
    else:
        report(False, "faster-whisper (speech to text) isn't installed for this Python", fix)


def check_downloader():
    try:
        version = importlib.metadata.version("yt-dlp")
    except importlib.metadata.PackageNotFoundError:
        version = output("yt-dlp", "--version")
    if not version:
        return report(False, "yt-dlp (the downloader) isn't installed", "start the tools with `uv run tools/...`")
    y, m, d = (int(x) for x in re.match(r"(\d+)\.(\d+)\.(\d+)", version).groups())
    age = (date.today() - date(y, m, d)).days
    report(True if age <= 60 else None, f"yt-dlp {version}", "" if age <= 60 else
           f"that's {age} days old. If downloads fail, update it: uv sync --upgrade-package yt-dlp")
    # YouTube needs a JavaScript runtime. yt-dlp finds deno on its own, in this environment or on the PATH.
    if (Path(sys.executable).parent / f"deno{EXE}").exists() or shutil.which("deno"):
        report(True, "deno (YouTube downloads need it)")
    else:
        report(None, "no deno, so some YouTube videos won't download in full quality", "start the tools with `uv run tools/...`")


def check_font():
    if sys.platform in ("win32", "darwin") or not shutil.which("fc-match"):
        return
    font = output("fc-match", "-f", "%{family}", "DejaVu Sans:bold")
    if "DejaVu Sans" in font:
        report(True, "caption font: DejaVu Sans")
    else:
        report(None, f"caption font: {font or 'none found'}", "for the normal look: sudo apt install fonts-dejavu-core   or   sudo pacman -S ttf-dejavu")


def check_rest():
    free = shutil.disk_usage(ROOT).free / 1e9
    report(True if free > 5 else None, f"{free:.0f} GB of free disk space", "" if free > 5 else "an hour of 1080p video takes 1 to 4 GB")
    version = re.search(r"(\d+)\.[\d.]+", output(shutil.which("opencode") or "opencode", "--version"))
    if version:
        report(True, f"OpenCode {version[0]}", "" if int(version[1]) >= 2 else "that's the old version 1. The guide shows how to get version 2")
    elif not shutil.which("claude"):
        report(None, "no AI assistant found (OpenCode or Claude Code)", "optional: every tool here also works by hand")
    ours = ROOT / ".claude/skills/clipper/SKILL.md"
    for mine in (Path.home() / ".config/opencode/skills/clipper/SKILL.md", Path.home() / ".claude/skills/clipper/SKILL.md"):
        if ours.is_file() and mine.is_file() and mine.read_text(encoding="utf-8").split() != ours.read_text(encoding="utf-8").split():
            report(None, f"you have your own /clipper: {mine}", "it is used instead of the one in this folder. Fine if you wrote it yourself; if an older version\n         of this toolkit put it there, remove it")


def test_clip():
    """Build a 4-second clip from a made-up video, with every kind of text and sound on it."""
    exe = next(x for x in _candidates() if "ass" in filters(x))
    began = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run([exe, "-nostdin", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=4",
                        "-f", "lavfi", "-i", "sine=300:d=4", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac",
                        tmp / "test.mp4"], check=True)
        (tmp / "test.words.json").write_text(json.dumps(
            [{"w": w, "s": 0.3 + i * 0.4, "e": 0.65 + i * 0.4} for i, w in enumerate("This is a quick test clip.".split())]), encoding="utf-8")
        r = subprocess.run([sys.executable, Path(__file__).with_name("clip.py"), tmp / "test.mp4", "0", "4", tmp / "clip.mp4", "--draft",
                            "--hook", "It works", "--tag", "TEST", "--watermark", "@test", "--cta", "Right?", "--zoom-at", "2", "--loudnorm"],
                           capture_output=True)
        said = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
        report(r.returncode == 0, f"test clip built in {time.time() - began:.0f} s" if r.returncode == 0 else "the test clip failed", "" if r.returncode == 0 else said)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--test", action="store_true", help="also build a small test clip")
    a = ap.parse_args()
    check_python()
    check_ffmpeg()
    check_downloader()
    check_font()
    check_rest()
    if a.test and not problems:
        test_clip()
    if problems:
        sys.exit(f"\n{problems} thing{'s' * (problems > 1)} to fix. Do what it says under FIX, then run this again.")
    print("\nEverything needed is here." + ("" if a.test else " Add --test to build a small test clip."))


if __name__ == "__main__":
    main()
