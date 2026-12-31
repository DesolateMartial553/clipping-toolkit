"""The whole route, from the address of a video to a finished clip, with a real voice.

  uv run tests/end_to_end.py FOLDER     also puts a page with pictures of the clip in FOLDER, to look at

It downloads a speech model (about 150 MB), so it isn't one of the normal tests. GitHub runs it on every system.
"""
import functools
import http.server
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from common import ffmpeg, load_words, probe

# President Kennedy, 1961: 11 seconds, free of copyright. Whisper's own tests use it too.
SPEECH = "https://github.com/openai/whisper/raw/v20250625/tests/jfk.flac"
WORDS = "ask not what your country can do for you ask what you can do for your country"
RAW = ROOT / "raw" / "end-to-end-test.mp4"
PART = RAW.with_name("end-to-end-part.mp4")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class Site(http.server.ThreadingHTTPServer):
    def handle_error(self, *_):
        pass    # yt-dlp hangs up after a first look at the file


def tool(name, *args):
    print(f"\n> tools/{name}.py", *args, flush=True)
    subprocess.run([sys.executable, str(ROOT / "tools" / f"{name}.py"), *map(str, args)], check=True)


def main():
    pictures = Path(sys.argv[1])
    pictures.mkdir(parents=True, exist_ok=True)
    ff = [ffmpeg(captions=True), "-nostdin", "-loglevel", "error", "-y"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        speech = tmp / "speech.flac"
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", speech, SPEECH], check=True)
        length = probe(speech)["duration"] + 2
        subprocess.run([*ff, "-f", "lavfi", "-i", f"testsrc2=s=1280x720:r=30:d={length}", "-i", speech, "-af", "adelay=1000:all=1,apad",
                        "-t", str(length), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                        "-movflags", "+faststart", tmp / "source.mp4"], check=True)
        site = Site(("127.0.0.1", 0), functools.partial(Quiet, directory=tmp))
        threading.Thread(target=site.serve_forever, daemon=True).start()
        try:
            url = f"http://127.0.0.1:{site.server_port}/source.mp4"
            tool("get", url, PART.stem, "--section", "0:02-0:06.5")
            assert abs(probe(PART)["duration"] - 4.5) < 0.1, probe(PART)
            tool("get", url, RAW.stem)
            tool("transcribe", RAW)
            text = RAW.with_suffix(".segments.txt").read_text(encoding="utf-8")
            print(text)
            words = load_words(RAW.with_suffix(".words.json"))
            heard = re.sub(r"[^a-z ]", "", " ".join(x["w"] for x in words).lower())
            assert WORDS in heard, heard
            assert 0.4 < words[0]["s"] < 1.6 and length - 3 < words[-1]["e"] < length, words    # the voice starts at 1 s
            end = words[-1]["e"] + 0.4
            tool("clip", RAW, "0:00.8", end, tmp / "clip.mp4", "--hook", "Ask what you can do", "--tag", "JFK, 1961",
                 "--watermark", "@YourChannel", "--zoom-at", "5", "--cta", "Would you do it?", "--loudnorm")
            clip = probe(tmp / "clip.mp4")
            assert (clip["w"], clip["h"]) == (1080, 1920) and abs(clip["duration"] - (end - 0.8)) < 0.2, clip
            tool("look", tmp / "clip.mp4")
            shutil.copy(tmp / "clip.look.jpg", pictures)
        finally:
            site.shutdown()
            for ending in (".mp4", ".srt", ".segments.txt", ".words.json"):
                RAW.with_suffix(ending).unlink(missing_ok=True)
            PART.unlink(missing_ok=True)
    print(f"\nall good. Pictures of the clip are in {pictures}")


if __name__ == "__main__":
    main()
