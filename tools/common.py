"""Shared helpers for the clipping tools: finding ffmpeg, readable errors, times and word files.

Not a command. The other tools import it, so keep them together in the same folder.
"""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

# On Windows a pipe or file defaults to an old code page, so one emoji or music note would crash a
# print() or a write. Everything these tools read, write and print is UTF-8.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

EXE = ".exe" if sys.platform == "win32" else ""
ROOT = Path(__file__).resolve().parent.parent

# Homebrew's plain `ffmpeg` has no libass, so it can't burn in captions. `ffmpeg-full` can, but brew
# installs it without putting it on the PATH, so look there as well.
_BREW = ("/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin",
         "/home/linuxbrew/.linuxbrew/opt/ffmpeg-full/bin")


def die(message):
    """Stop with one readable line instead of a Python traceback."""
    sys.exit(f"error: {message}")


# ---------------- times ----------------
def parse_time(text):
    """'858', '858.5', '14:18.5' or '0:14:18' -> seconds."""
    m = re.fullmatch(r"\s*(?:(?:(\d+):)?(\d+):)?(\d+(?:\.\d+)?)\s*", str(text))
    if not m:
        raise ValueError(f"{text!r} is not a time. Use seconds (858.5) or minutes (14:18.5)")
    h, mi, s = m.groups()
    return int(h or 0) * 3600 + int(mi or 0) * 60 + float(s)


def time_arg(text):
    """parse_time for argparse, which shows its own message only for ArgumentTypeError."""
    import argparse
    try:
        return parse_time(text)
    except ValueError as e:
        raise argparse.ArgumentTypeError(str(e)) from None


def clock(t):
    """858.5 -> '14:18.5' (for messages)."""
    t = round(max(t, 0), 1)
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    s = f"{s:04.1f}".removesuffix(".0")
    return f"{h}:{m:02}:{s}" if h else f"{m}:{s}"


# ---------------- ffmpeg ----------------
def _candidates():
    env = os.environ.get("CLIP_FFMPEG")
    if env:
        p = Path(env).expanduser()
        yield str(p / f"ffmpeg{EXE}") if p.is_dir() else str(p)
    if shutil.which("ffmpeg"):
        yield shutil.which("ffmpeg")
    for d in _BREW:
        if (Path(d) / "ffmpeg").exists():
            yield str(Path(d) / "ffmpeg")


@lru_cache(maxsize=None)
def filters(exe):
    """Names of the filters this ffmpeg was built with."""
    try:
        out = subprocess.run([exe, "-hide_banner", "-filters"], capture_output=True, stdin=subprocess.DEVNULL).stdout
    except OSError:
        return frozenset()
    return frozenset(re.findall(r"^\s*[A-Z.|]{2,3}\s+(\w+)\s+\S*->", out.decode("utf-8", "replace"), re.M))


def install_hint():
    if sys.platform == "darwin" and platform.machine() == "x86_64":  # Homebrew has nothing ready-made for Intel Macs
        return "curl -fsSL https://pixi.sh/install.sh | sh; ~/.pixi/bin/pixi global install ffmpeg   (then open a NEW terminal)"
    if sys.platform == "darwin":
        return "brew install ffmpeg-full   (the plain `ffmpeg` package can't draw captions)"
    if sys.platform == "win32":
        return "winget install -e --id Gyan.FFmpeg -s winget   (then open a NEW terminal)"
    return "sudo apt install ffmpeg   or   sudo pacman -S ffmpeg"


@lru_cache(maxsize=None)
def ffmpeg(captions=False):
    """Path of an ffmpeg to use. With captions=True, one that can burn in text (libass)."""
    found = list(dict.fromkeys(_candidates()))
    if not found:
        die(f"ffmpeg isn't installed, or this terminal can't see it. Install it with:\n  {install_hint()}")
    if not captions:
        return found[0]
    for exe in found:
        if "ass" in filters(exe):
            return exe
    die(f"your ffmpeg ({found[0]}) was built without libass, so it can't draw captions. Fix:\n  {install_hint()}")


def ffprobe():
    beside = Path(ffmpeg()).with_name(f"ffprobe{EXE}")
    exe = str(beside) if beside.exists() else shutil.which("ffprobe")
    return exe or die(f"ffprobe isn't installed (it normally comes with ffmpeg). Fix:\n  {install_hint()}")


def run(cmd, doing, cwd=None):
    """Run a command, return (stdout bytes, stderr text). On failure, stop and show why.

    stdin is closed on purpose: ffmpeg reads the keyboard, and would otherwise swallow the input of
    whatever script or loop called it."""
    try:
        r = subprocess.run([str(c) for c in cmd], capture_output=True, stdin=subprocess.DEVNULL, cwd=cwd)
    except FileNotFoundError:
        die(f"{doing}: can't run {cmd[0]!r}, it isn't installed")
    err = r.stderr.decode("utf-8", "replace")
    if r.returncode:
        tail = "\n  ".join([ln for ln in err.strip().splitlines() if ln.strip()][-6:])
        die(f"{doing} failed:\n  {tail or f'exit code {r.returncode}'}")
    return r.stdout, err


def existing(path):
    """The path if it's a file, else stop and list what is in that folder."""
    p = Path(path).expanduser()
    if p.is_file():
        return p
    folder = p.parent if p.parent.is_dir() else Path(".")
    near = sorted(f.name for f in folder.iterdir() if f.is_file() and not f.name.startswith("."))[:8]
    die(f"can't find {path}" + (f"\n  files in {folder}: {', '.join(near)}" if near else ""))


def probe(path):
    """What a media file holds:
    w, h, video   picture size (as shown) and video stream number, None without a picture
    late          seconds between the start of the file and the first picture
    audio         True if it has sound
    duration      seconds, or None if the file doesn't say
    early         seconds to start reading before a cut (see below)"""
    p = existing(path)
    out, _ = run([ffprobe(), "-v", "error", "-show_streams", "-show_format", "-of", "json", p], f"reading {path}")
    d = json.loads(out)
    info = {"w": None, "h": None, "video": None, "late": 0.0, "audio": False}
    whole = d.get("format", {})
    lengths = [whole.get("duration")]
    for s in d.get("streams", []):
        lengths.append(s.get("duration"))
        if s.get("codec_type") == "audio":
            info["audio"] = True
        elif s.get("codec_type") == "video" and not info["w"] and not s.get("disposition", {}).get("attached_pic"):
            w, h, info["video"] = s.get("width"), s.get("height"), s["index"]
            turn = next((x["rotation"] for x in s.get("side_data_list", []) if "rotation" in x), 0)
            info["w"], info["h"] = (h, w) if abs(int(turn)) % 180 == 90 else (w, h)  # phone video
            info["late"] = (_number(s.get("start_time")) or 0) - (_number(whole.get("start_time")) or 0)
    info["duration"] = next((n for n in map(_number, lengths) if n), None)
    # Stream recordings (.ts) have no list of keyframes, so ffmpeg can land between two of them and
    # show no picture until the next one. Reading from a bit earlier and throwing that away fixes it.
    info["early"] = 12 if "mpegts" in whole.get("format_name", "") else 0
    return info


def _number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def read_from(path, info, start, length):
    """ffmpeg input options that read [start, start + length) of a file, and the two filter prefixes
    (picture, sound) that make the result begin exactly at start."""
    early = min(start, info["early"])
    args = ["-ss", start - early, "-t", length + early, "-i", Path(path).absolute()]
    if not early:
        return args, "", ""
    return args, f"trim=start={early},setpts=PTS-{early}/TB,", f"atrim=start={early},asetpts=PTS-{early}/TB,"


# ---------------- word files ----------------
def load_words(path):
    """The word timings written by transcribe.py / jumpcut.py, in time order."""
    p = existing(path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        words = [{"w": str(x["w"]).strip(), "s": float(x["s"]), "e": max(float(x["e"]), float(x["s"]))} for x in data]
    except (ValueError, KeyError, TypeError):
        die(f"{path} isn't a word-timings file. It should be the .words.json that transcribe.py writes")
    return sorted((x for x in words if x["w"]), key=lambda x: x["s"])


def save_text(path, text):
    """Write UTF-8 whatever the system default is, replacing the file in one step."""
    path = Path(path)
    part = path.with_name(path.name + ".part")
    part.write_text(text, encoding="utf-8")
    part.replace(path)
