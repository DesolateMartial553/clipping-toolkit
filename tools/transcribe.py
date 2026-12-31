#!/usr/bin/env python3
"""Turn the speech in a video into text, on your own computer. Free, and nothing is uploaded.

  uv run tools/transcribe.py raw/video.mp4                            the whole video
  uv run tools/transcribe.py raw/video.mp4 --from 14:00 --to 19:00    just that part

Writes three files next to the video:
  video.segments.txt   the transcript, with times. Read or search this one to find moments
  video.words.json     the time of every word. clip.py makes the captions from it
  video.srt            ordinary subtitles
Times always count from the start of the video, also with --from. A second run with other times adds
to the same files. Long videos are done in 5-minute pieces, saved as it goes, so memory use stays low.
"""
import argparse
import json
import os
import re
import time

from common import clock, die, existing, ffmpeg, load_words, parse_time, probe, run, save_text, time_arg

RATE = 16000    # samples per second, what Whisper expects
WINDOW = 300    # seconds per piece
MARGIN = 20     # seconds at the end of a piece that the next one does again (Whisper drops cut-off speech)
LONG_WORD = 1.2  # seconds. Longer than this and Whisper has counted silence as part of the word


def stamp(t, comma=False):
    ms = round(t * 1000)
    text = f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"
    return text.replace(".", ",") if comma else text


def read_audio(exe, src, start, length):
    import numpy as np
    raw, _ = run([exe, "-loglevel", "error", "-ss", start, "-t", length, "-i", src, "-vn",
                  "-af", f"aresample={RATE}:async=1:first_pts=0", "-ac", "1", "-f", "s16le", "-"],
                 f"reading the sound of {src.name}")
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def tighten(word, audio, start):
    """Cut the silence off a word that is far too long to be one word. It can be on either side, so
    listen: keep the end that is clearly louder. If neither is, leave the word alone."""
    if word["e"] - word["s"] <= LONG_WORD:
        return word
    spoken = min(0.25 + 0.06 * len(word["w"]), 0.9)
    first, last = int((word["s"] - start) * RATE), int((word["e"] - start) * RATE)
    n = int(spoken * RATE)
    loud = [float((part ** 2).mean() ** 0.5) if len(part) else 0.0 for part in (audio[first:first + n], audio[last - n:last])]
    if loud[1] > 1.6 * loud[0]:
        return {**word, "s": round(word["e"] - spoken, 2)}
    if loud[0] > 1.6 * loud[1]:
        return {**word, "e": round(word["s"] + spoken, 2)}
    return word


def saved(base):
    """What an earlier run wrote: (segments, words)."""
    text, words = base.with_suffix(".segments.txt"), base.with_suffix(".words.json")
    if not (text.is_file() and words.is_file()):
        return [], []
    found = re.findall(r"^\[([\d:.]+) -> ([\d:.]+)\] ?(.*)$", text.read_text(encoding="utf-8", errors="replace"), re.M)
    return [(parse_time(s), parse_time(e), t) for s, e, t in found], load_words(words)


def save(base, segments, words):
    segments, words = sorted(segments), sorted(words, key=lambda x: x["s"])
    save_text(base.with_suffix(".segments.txt"), "".join(f"[{stamp(s)} -> {stamp(e)}] {t}\n" for s, e, t in segments))
    save_text(base.with_suffix(".srt"), "".join(
        f"{i}\n{stamp(s, True)} --> {stamp(e, True)}\n{t}\n\n" for i, (s, e, t) in enumerate(segments, 1)))
    save_text(base.with_suffix(".words.json"), json.dumps(words, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="video or audio file")
    ap.add_argument("model", nargs="?", default="base.en",
                    help="tiny.en (fastest), base.en (default), small.en or medium.en (slower, fewer mistakes)")
    ap.add_argument("--from", dest="start", metavar="TIME", type=time_arg, default=0, help="start here, e.g. 14:00")
    ap.add_argument("--to", dest="end", metavar="TIME", type=time_arg, help="stop here, e.g. 19:00")
    ap.add_argument("--lang", metavar="CODE", help="spoken language if it isn't English, e.g. es, fr, de")
    a = ap.parse_args()

    src = existing(a.file)
    info = probe(src)
    if not info["audio"]:
        die(f"{src.name} has no sound, so there is nothing to transcribe")
    length = info["duration"] or die(f"can't tell how long {src.name} is. It may be damaged or still downloading")
    end = min(a.end or length, length)
    if a.start >= end:
        die(f"nothing to do between {clock(a.start)} and {clock(end)} ({src.name} is {clock(length)} long)")
    exe = ffmpeg()

    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    os.environ.setdefault("HF_HUB_VERBOSITY", "error")    # it would ask for a login that nobody needs
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        die("faster-whisper isn't installed for this Python. Start the tool with `uv run tools/transcribe.py ...`,\n"
            "  or run ./setup.sh once and use .venv/bin/python tools/transcribe.py ...")
    name = a.model.removesuffix(".en") if a.lang and a.lang != "en" else a.model
    print(f"loading the {name} speech model (the first time it has to download it)", flush=True)
    try:
        model = WhisperModel(name, device="cpu", compute_type="int8")
    except Exception as e:
        die(f"can't load the speech model {name!r}: {e}")

    # A run on part of the video keeps what earlier runs found outside that part.
    whole = a.start == 0 and end == length
    old_segments, old_words = ([], []) if whole else saved(src)
    segments, words = [], []

    def store(upto):
        outside = lambda s, e: not a.start <= (s + e) / 2 < upto
        save(src, [x for x in old_segments if outside(x[0], x[1])] + segments,
             [x for x in old_words if outside(x["s"], x["e"])] + words)

    began, at = time.time(), a.start
    while at < end - 0.05:
        span = min(WINDOW, end - at)
        audio = read_audio(exe, src, at, span)
        found, _ = model.transcribe(audio, language=a.lang, vad_filter=True, word_timestamps=True)
        found = list(found)
        done = at + span
        if done < end:
            redo = [s for s in found if s.end > span - MARGIN]
            found = found[:len(found) - len(redo)]
            edge = max(redo[0].start - 0.3, found[-1].end if found else 0) if redo else span - MARGIN
            done = at + max(float(edge), span / 2)
        for s in found:
            segments.append((at + s.start, at + s.end, s.text.strip()))
            for w in s.words or []:
                word = {"w": w.word.strip(), "s": round(at + float(w.start), 2), "e": round(at + float(w.end), 2)}
                words.append(tighten(word, audio, at))
        at = done
        store(at)
        speed = (at - a.start) / max(time.time() - began, 0.1)
        print(f"  {clock(at)} of {clock(end)} done, about {(end - at) / speed / 60:.0f} min left", flush=True)

    if not segments:
        print(f"no speech found in {src.name}. If people do talk in it, try a bigger model: small.en")
    print(f"{len(segments)} line{'s' * (len(segments) != 1)} of speech, {len(words)} words. Read {src.with_suffix('.segments.txt')} to find your moment")


if __name__ == "__main__":
    main()
