#!/usr/bin/env python3
"""Keep only the good bits of a moment and join them up. Cuts pauses and side-chat out of the middle.

  uv run tools/jumpcut.py raw/video.mp4 raw/video.words.json raw/moment.mp4 "14:18-14:22.5,14:26-14:33"

The last argument lists the parts to KEEP, in the source video's times, in the order they should play.
Writes raw/moment.mp4 and raw/moment.words.json (the word times moved to match), ready for clip.py.
"""
import argparse
import json
from pathlib import Path

from common import clock, die, existing, ffmpeg, load_words, parse_time, probe, read_from, run, save_text

FPS = 30  # the same as the finished clip


def parts(text):
    """'14:18-14:22.5,866-873' -> [(start, end), ...] with whole numbers of frames."""
    out = []
    for item in text.split(","):
        try:
            s, e = (parse_time(x) for x in item.split("-"))
        except ValueError:
            die(f'can\'t read the part {item.strip()!r}. Write start-end, like "14:18-14:22.5,14:26-14:33"')
        frames = round((e - s) * FPS)
        if frames < 1:
            die(f"the part {item.strip()} ends before it starts")
        out.append((s, s + frames / FPS))
    return out


def move_words(words, keep):
    """The words inside the kept parts, on the new timeline."""
    out, at = [], 0.0
    for s, e in keep:
        out += [{"w": x["w"], "s": round(max(x["s"], s) - s + at, 2), "e": round(min(x["e"], e) - s + at, 2)}
                for x in words if s <= (x["s"] + x["e"]) / 2 < e]
        at += e - s
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="source video")
    ap.add_argument("words", help="its .words.json from transcribe.py")
    ap.add_argument("output", help="file to write, e.g. raw/moment.mp4")
    ap.add_argument("keep", help='parts to keep: "start-end,start-end,..."')
    a = ap.parse_args()

    src, out, words = existing(a.input), Path(a.output).expanduser(), load_words(a.words)
    if out.suffix.lower() != ".mp4":
        die(f"OUTPUT must end in .mp4, not {out.name!r}")
    if out.exists() and out.samefile(src):
        die("OUTPUT is the same file as INPUT")
    info, keep = probe(src), parts(a.keep)
    if not info["w"]:
        die(f"{src.name} has sound but no picture")
    for s, e in keep:
        if info["duration"] and e > info["duration"] + 1 / FPS:
            die(f"the part {clock(s)}-{clock(e)} goes past the end: {src.name} is {clock(info['duration'])} long")

    # Each part is its own input, so ffmpeg jumps straight to it instead of reading the whole video.
    inputs, graph, joined, total = [], [], "", 0.0
    for i, (s, e) in enumerate(keep):
        n = e - s
        args, skip_v, skip_a = read_from(src, info, s, n)
        inputs += args
        graph.append(f"[{i}:{info['video']}]{skip_v}fps={FPS},trim=end_frame={round(n * FPS)},setsar=1[v{i}]")
        joined += f"[v{i}]"
        if info["audio"]:  # 10 ms fades, so the joins don't click
            graph.append(f"[{i}:a:0]{skip_a}aresample=48000:async=1:first_pts=0,"
                         f"aformat=sample_fmts=fltp:channel_layouts=stereo,apad,atrim=0:{n:.4f},"
                         f"afade=t=in:d=0.01,afade=t=out:st={max(n - 0.01, 0):.4f}:d=0.01[a{i}]")
            joined += f"[a{i}]"
        total += n
    sound = int(info["audio"])
    graph.append(f"{joined}concat=n={len(keep)}:v=1:a={sound}[v]" + "[a]" * sound)

    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_name(out.stem + ".part.mp4")
    try:
        run([ffmpeg(), "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(graph), "-map", "[v]",
             *(["-map", "[a]", "-c:a", "aac", "-b:a", "192k"] if sound else []),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", 18, "-pix_fmt", "yuv420p", part], "joining the parts")
        made = probe(part)
        if made["late"] > 0.2 or abs((made["duration"] or 0) - total) > 0.5:
            die(f"the result is {made['duration'] or 0:.1f} s long instead of {total:.1f} s, so part of the picture is missing")
        part.replace(out)
    finally:
        part.unlink(missing_ok=True)
    moved = move_words(words, keep)
    save_text(out.with_suffix(".words.json"), json.dumps(moved, ensure_ascii=False))
    print(f"{out} is ready: {len(keep)} parts, {total:.1f} s, {len(moved)} words. Its times start at 0 again:\n"
          f"  uv run tools/clip.py \"{out}\" 0 {total:.2f} clips/{out.stem}.mp4 --draft")


if __name__ == "__main__":
    main()
