"""Builds real (tiny) clips with ffmpeg and looks at the result. Run: uv run python -m unittest discover tests"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from common import ffmpeg, ffprobe

FF = [ffmpeg(captions=True), "-nostdin", "-loglevel", "error", "-y"]
WORDS = [{"w": x, "s": 0.2 + i * 0.4, "e": 0.55 + i * 0.4} for i, x in enumerate("This is a quick test of the captions okay.".split())]
RED, GREEN = "0xc82828", "0x28b43c"


def tool(name, *args, cwd=None):
    r = subprocess.run([sys.executable, str(ROOT / "tools" / name), *map(str, args)], capture_output=True, stdin=subprocess.DEVNULL, cwd=cwd)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace").replace("\r\n", "\n")


def streams(path):
    out = subprocess.run([ffprobe(), "-v", "error", "-count_frames", "-show_streams", "-of", "json", str(path)], capture_output=True, check=True).stdout
    found = json.loads(out)["streams"]
    return next(x for x in found if x["codec_type"] == "video"), next((x for x in found if x["codec_type"] == "audio"), None)


def pixels(path, t, *points):
    """Average colour of 8x8 squares of the frame at time t (None for a still picture)."""
    v = streams(path)[0]
    raw = subprocess.run([*FF, *([] if t is None else ["-ss", str(t)]), "-i", str(path), "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    out = []
    for x, y in points:
        square = [raw[3 * ((y + dy) * v["width"] + x + dx) + c] for c in range(3) for dy in range(8) for dx in range(8)]
        out.append(tuple(sum(square[c * 64:c * 64 + 64]) // 64 for c in range(3)))
    return out


class Render(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.dir = Path(cls.tmp.name)
        cls.src = cls.dir / "src.mp4"
        # left half red, right half green, 48 fps, one keyframe a second, stereo sound at different pitches
        subprocess.run([*FF, "-f", "lavfi", "-i", f"color={RED}:s=640x360:r=48:d=5,drawbox=320:0:320:360:{GREEN}:fill", "-f", "lavfi", "-i",
                        "aevalsrc=0.2*sin(2*PI*300*t)|0.2*sin(2*PI*500*t):s=44100:d=5", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                        "-g", "48", "-c:a", "aac", str(cls.src)], check=True)
        cls.words = cls.dir / "src.words.json"
        cls.words.write_text(json.dumps(WORDS), encoding="utf-8")

    def clip(self, name, *args, src=None, start=0, end=4):
        out = self.dir / name
        code, said = tool("clip.py", src or self.src, start, end, out, *args)
        self.assertEqual(code, 0, said)
        self.assertEqual(list(self.dir.glob("*.part*")), [])
        return out

    def check(self, path, seconds, size=(540, 960), sound=True):
        v, a = streams(path)
        self.assertEqual((v["width"], v["height"], v.get("sample_aspect_ratio", "1:1"), v["pix_fmt"], v["r_frame_rate"]), (*size, "1:1", "yuv420p", "30/1"))
        self.assertLess(float(v["start_time"]), 0.1)
        self.assertAlmostEqual(int(v["nb_read_frames"]) / 30, seconds, delta=0.1)
        if sound:
            self.assertEqual((a["sample_rate"], a["channels"]), ("48000", 2))
            self.assertAlmostEqual(float(a["duration"]), seconds, delta=0.1)

    def test_everything_at_once(self):
        out = self.clip("all.mp4", "--draft", "--hook", r"It's {50%}: a \"test\"\nline two", "--tag", "A x B", "--watermark", "@me", "--cta", "Who's right?",
                        "--namecard", "0:01.5:PARIS, FRANCE", "--emphasize", "0.9,1.1", "--zoom-at", "1.5,3", "--loudnorm")
        self.check(out, 4)
        said = subprocess.run([ffmpeg(), "-nostdin", "-hide_banner", "-i", str(out), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True).stderr.decode()
        loud = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", said)[-1])
        self.assertAlmostEqual(loud, -14, delta=1.5)

    def test_full_size(self):
        self.check(self.clip("full.mp4", "--no-sfx", end=1), 1, (1080, 1920))

    def test_captions_appear_and_stay_in_frame(self):
        plain, text = self.clip("plain.mp4", "--draft", "--no-captions", "--no-zoom", end=2), self.clip("text.mp4", "--draft", "--no-zoom", end=2)
        band = [(x, y) for x in range(60, 480, 8) for y in range(570, 610, 8)]
        edges = [(x, y) for x in (0, 8, 520, 528) for y in range(570, 610, 8)]
        far = lambda a, b: sum(max(abs(i - j) for i, j in zip(p, q)) > 40 for p, q in zip(a, b))
        self.assertGreater(far(pixels(plain, 0.8, *band), pixels(text, 0.8, *band)), 20)
        self.assertEqual(far(pixels(plain, 0.8, *edges), pixels(text, 0.8, *edges)), 0)

    def test_no_sound(self):
        silent = self.dir / "silent.mp4"
        subprocess.run([*FF, "-i", str(self.src), "-an", "-c", "copy", str(silent)], check=True)
        self.check(self.clip("fromsilent.mp4", "--draft", "--loudnorm", "--words", self.words, src=silent), 4)

    def test_own_voice(self):
        """A 700 Hz "voice" for the first second: the clip's 300 Hz tone dips under it and comes back."""
        voice, mark = self.dir / "me.wav", self.dir / "m.png"
        subprocess.run([*FF, "-f", "lavfi", "-i", "sine=700:d=1", "-af", "volume=0.05", str(voice)], check=True)
        subprocess.run([*FF, "-f", "lavfi", "-i", "color=black:s=64x64", "-frames:v", "1", str(mark)], check=True)
        out = self.clip("voice.mp4", "--draft", "--no-captions", "--no-zoom", "--voice", voice, "--image-watermark", mark)
        self.check(out, 4)

        def level(t, pitch):
            said = subprocess.run([ffmpeg(), "-nostdin", "-hide_banner", "-ss", str(t), "-t", "0.4", "-i", str(out), "-af",
                                   f"pan=mono|c0=c0,bandpass=f={pitch}:w=40,volumedetect", "-f", "null", "-"], capture_output=True).stderr.decode()
            return float(re.search(r"mean_volume: (-?[\d.]+)", said)[1])
        self.assertGreater(level(0.5, 700), level(0.5, 300) + 6)   # the voice is clearly on top
        self.assertGreater(level(2.5, 300), level(0.5, 300) + 6)   # then the clip is back

    def test_stream_recording(self):
        """.ts files have no list of keyframes: cutting one used to lose the start of the picture."""
        ts = self.dir / "rec.ts"
        subprocess.run([*FF, "-i", str(self.src), "-c", "copy", str(ts)], check=True)
        self.check(self.clip("fromts.mp4", "--draft", "--words", self.words, src=ts, start=1.5, end=3.5), 2)

    def test_phone_video_and_layouts(self):
        phone = self.dir / "phone.mp4"
        if subprocess.run([*FF, "-display_rotation", "90", "-i", str(self.src), "-c", "copy", str(phone)], capture_output=True).returncode:
            subprocess.run([*FF, "-i", str(self.src), "-c", "copy", "-metadata:s:v", "rotate=270", str(phone)], check=True)  # ffmpeg 4 and 5
        self.check(self.clip("fromphone.mp4", "--draft", "--no-captions", src=phone, end=1), 1)  # tall once turned: fills the frame
        top, bottom = pixels(self.dir / "fromphone.mp4", 0.9, (270, 100), (270, 850))
        self.assertGreater(abs(top[0] - bottom[0]), 100)  # the red and green halves are now above each other
        blur, crop = self.clip("b.mp4", "--draft", "--no-captions", "--no-zoom", end=1), self.clip("c.mp4", "--draft", "--no-captions", "--no-zoom", "--layout", "crop", end=1)
        for path in (blur, crop):
            left, right = pixels(path, 0.5, (60, 480), (470, 480))
            self.assertGreater(left[0], 150)
            self.assertGreater(right[1], 130)

    def test_watermark_images(self):
        """Transparent: only the logo shows. On solid black: the black disappears. The rest keeps its colours."""
        clear, black = self.dir / "clear.png", self.dir / "black.png"
        for path, kind, around, block in ((clear, "rgba", b"\xff\xff\xff\0", b"\0\0\xff\xff"), (black, "rgb24", b"\0\0\0", b"\0\0\xff")):
            edge, middle = around * 400 * 50, (around * 100 + block * 200 + around * 100) * 100     # a 400x200 picture, blue in the middle
            subprocess.run([*FF, "-f", "rawvideo", "-pix_fmt", kind, "-s", "400x200", "-i", "-", str(path)], input=edge + middle + edge, check=True)
        base = self.clip("nomark.mp4", "--draft", "--no-captions", "--no-zoom", end=1)
        # 400x200 shown 432 wide at x=54, y=100: the blue part covers x 162-378, y 154-262
        points = [(200, 200), (64, 110), (470, 120), (60, 480), (470, 480), (100, 900)]
        for image in (clear, black):
            marked = self.clip("mark.mp4", "--draft", "--no-captions", "--no-zoom", "--image-watermark", image,
                               "--image-watermark-scale", "0.8", "--image-watermark-pos", "center,200", end=1)
            before, after = pixels(base, 0.5, *points), pixels(marked, 0.5, *points)
            self.assertGreater(after[0][2], 200, image.name)
            for p, a, b in zip(points[1:], before[1:], after[1:]):
                self.assertLess(max(abs(i - j) for i, j in zip(a, b)), 12, (image.name, p, a, b))
        self.clip("edge.mp4", "--draft", "--no-captions", "--image-watermark", black, "--image-watermark-scale", "1.5", "--image-watermark-pos=-100,1800", end=1)

    def test_awkward_names(self):
        folder = self.dir / "it's [50%], é"
        folder.mkdir()
        shutil.copy(self.src, folder / "my video.v2.mp4")
        shutil.copy(self.words, folder / "my video.v2.words.json")
        out = self.clip("it's [50%], é/new folder/clip 1.mp4", "--draft", "--hook", "hi", src=folder / "my video.v2.mp4", end=1)
        self.check(out, 1)

    def test_mistakes_are_explained(self):
        wrong = self.dir / "wrong.words.json"
        wrong.write_text('[{"w": "late", "s": 900, "e": 901}]', encoding="utf-8")
        noise = self.dir / "noise.mp4"
        noise.write_bytes(b"not a video" * 100)
        out = self.dir / "never.mp4"
        for args, expect in [
            ((self.src, 3, 2, out), "later than START"),
            ((self.src, 60, 70, out), "past the end"),
            ((self.src, "1:xx", 2, out), "not a time"),
            ((self.src, 0, 2, self.dir / "clip"), "must end in .mp4"),
            ((self.src, 0, 2, self.src), "same file"),
            ((self.dir / "sorce.mp4", 0, 2, out), "src.mp4"),
            ((noise, 0, 2, out, "--no-captions"), "noise.mp4"),
            ((self.src, 0, 2, out, "--words", wrong), "15:00"),
            ((self.src, 0, 2, out, "--words", self.src), "word-timings"),
            ((self.src, 0, 2, out, "--zoom-at", "3"), "--zoom-at"),
            ((self.src, 0, 2, out, "--namecard", "0:03:PARIS"), "--namecard"),
            ((self.src, 0, 2, out, "--namecard", "PARIS"), "--namecard"),
            ((self.src, 0, 2, out, "--emphasize", "1.9,1.95"), "--emphasize"),
            ((self.src, 0, 2, out, "--image-watermark", self.dir / "no.png"), "no.png"),
            ((self.src, 0, 2, out, "--voice", self.dir / "no.m4a"), "no.m4a"),
            ((self.src, 0, 2, out, "--image-watermark", self.words), "src.words.json"),
        ]:
            code, said = tool("clip.py", *args)
            with self.subTest(expect):
                self.assertNotEqual(code, 0)
                self.assertIn(expect, said)
                self.assertNotIn("Traceback", said)
                self.assertFalse(out.exists())
        code, said = tool("clip.py", self.src, 3, 60, out, "--draft")
        self.assertEqual((code, "stops there" in said), (0, True), said)

    def test_look_at_a_video(self):
        """Two seconds of red, then two of blue: the first row of pictures is red, the second blue."""
        two = self.dir / "two.mp4"
        subprocess.run([*FF, "-f", "lavfi", "-i", "color=red:s=640x360:r=30:d=2[a];color=blue:s=640x360:r=30:d=2[b];[a][b]concat", "-pix_fmt", "yuv420p", str(two)], check=True)
        for args, expect, colors in [((), "0:00.2   0:00.8   0:01.2   0:01.8\n  0:02.2   0:02.8   0:03.2   0:03.8", (0, 2)), ((2.5, 99), "0:02.6", (2, 2))]:
            code, said = tool("look.py", two, *args)
            self.assertEqual(code, 0, said)
            self.assertIn(expect, said)
            page = self.dir / "two.look.jpg"
            self.assertEqual((streams(page)[0]["width"], streams(page)[0]["height"]), (4 * 480 + 3 * 8, 2 * 270 + 8))
            for row, main in enumerate(colors):
                for spot in pixels(page, None, *((x * 488 + 240, row * 278 + 135) for x in range(4))):
                    self.assertEqual(spot.index(max(spot)), main, (row, spot))
        code, said = tool("look.py", two, 5)
        self.assertEqual((code, "later than START" in said), (1, True), said)

    def test_jumpcut_into_clip(self):
        cut = self.dir / "cut.mp4"
        code, said = tool("jumpcut.py", self.src, self.words, cut, "0:02.2-0:03.8,0.2-1")
        self.assertEqual(code, 0, said)
        v, a = streams(cut)
        self.assertEqual(int(v["nb_read_frames"]), 72)
        self.assertAlmostEqual(float(a["duration"]), 2.4, delta=0.05)
        self.assertEqual([x["w"] for x in json.loads(cut.with_suffix(".words.json").read_text(encoding="utf-8"))], ["of", "the", "captions", "okay.", "This", "is"])
        self.check(self.clip("fromcut.mp4", "--draft", src=cut, end=2.4), 2.4)

    @unittest.skipIf(sys.platform == "win32", "cut.sh needs bash")
    def test_quick_cutter(self):
        srt = self.dir / "s.srt"
        srt.write_text("1\n00:00:00,500 --> 00:00:03,000\nhello\n", encoding="utf-8")
        out = self.dir / "quick.mp4"
        subprocess.run(["bash", str(ROOT / "tools/cut.sh"), str(self.src), "1", "2", str(out), str(srt)], check=True, capture_output=True)
        v, _ = streams(out)
        self.assertEqual((v["width"], v["height"], v["sample_aspect_ratio"]), (1080, 1920, "1:1"))


if __name__ == "__main__":
    unittest.main()
