"""The whole route, from the address of a video to a finished clip, with speech made by the computer.

  uv run tests/end_to_end.py FOLDER     also puts pictures of the clip in FOLDER, to look at

It downloads a speech model (about 150 MB), so it isn't one of the normal tests. GitHub runs it on every system.
On Linux it needs espeak-ng.
"""
import functools
import http.server
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from common import ffmpeg, load_words, probe

SPEECH = "I was sure this was Italy. The signs, the cars, everything looked like Italy. But it was Paris the whole time."
RAW = ROOT / "raw" / "end-to-end-test.mp4"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class Site(http.server.ThreadingHTTPServer):
    def handle_error(self, *_):
        pass    # yt-dlp hangs up after a first look at the file


def speak(folder):
    if sys.platform == "darwin":
        out = folder / "speech.aiff"
        cmd = ["say", "-o", out, SPEECH]
    elif sys.platform == "win32":
        out = folder / "speech.wav"
        cmd = ["powershell", "-NoProfile", "-Command", "Add-Type -AssemblyName System.Speech; "
               "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
               f"$s.SetOutputToWaveFile('{out}'); $s.Speak('{SPEECH}'); $s.Dispose()"]
    else:
        out = folder / "speech.wav"
        cmd = ["espeak-ng", "-s", "150", "-w", out, SPEECH]
    subprocess.run(cmd, check=True)
    return out


def tool(name, *args):
    print(f"\n> tools/{name}.py", *args, flush=True)
    subprocess.run([sys.executable, str(ROOT / "tools" / f"{name}.py"), *map(str, args)], check=True)


def main():
    pictures = Path(sys.argv[1])
    pictures.mkdir(parents=True, exist_ok=True)
    ff = [ffmpeg(captions=True), "-nostdin", "-loglevel", "error", "-y"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        speech = speak(tmp)
        length = probe(speech)["duration"] + 2
        subprocess.run([*ff, "-f", "lavfi", "-i", f"testsrc2=s=1280x720:r=30:d={length}", "-i", speech, "-af", "adelay=1000:all=1,apad",
                        "-t", str(length), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                        tmp / "source.mp4"], check=True)
        site = Site(("127.0.0.1", 0), functools.partial(Quiet, directory=tmp))
        threading.Thread(target=site.serve_forever, daemon=True).start()
        try:
            tool("get", f"http://127.0.0.1:{site.server_port}/source.mp4", RAW.stem)
            tool("transcribe", RAW)
            text = RAW.with_suffix(".segments.txt").read_text(encoding="utf-8")
            print(text)
            heard = [x for x in ("sure", "italy", "signs", "cars", "everything", "paris", "whole", "time") if x in text.lower()]
            assert len(heard) >= 5, f"only heard {heard}"
            words = load_words(RAW.with_suffix(".words.json"))
            assert 0.4 < words[0]["s"] < 1.6 and length - 3 < words[-1]["e"] < length, words    # the voice starts at 1 s
            end = words[-1]["e"] + 0.4
            tool("clip", RAW, "0:00.8", end, tmp / "clip.mp4", "--hook", "He was sure it was Italy", "--tag", "STREAMER x GUEST",
                 "--watermark", "@YourChannel", "--zoom-at", "3", "--cta", "Would you have got it?", "--loudnorm")
            clip = probe(tmp / "clip.mp4")
            assert (clip["w"], clip["h"]) == (1080, 1920) and abs(clip["duration"] - (end - 0.8)) < 0.2, clip
            for name, at in {"1-hook": 1, "2-captions": 4, "3-end": clip["duration"] - 0.5}.items():
                subprocess.run([*ff, "-ss", str(at), "-i", tmp / "clip.mp4", "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3",
                                pictures / f"{name}.jpg"], check=True)
        finally:
            site.shutdown()
            for ending in (".mp4", ".srt", ".segments.txt", ".words.json"):
                RAW.with_suffix(ending).unlink(missing_ok=True)
    print(f"\nall good. Pictures of the clip are in {pictures}")


if __name__ == "__main__":
    main()
