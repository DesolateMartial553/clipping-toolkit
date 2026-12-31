"""Everything that can be checked without rendering a clip. Run: uv run python -m unittest discover tests"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

TOOLS = Path(__file__).resolve().parent.parent / "tools"
sys.path.insert(0, str(TOOLS))
import chatwatch
import clip
import common
import jumpcut
import transcribe


def w(text, s, e):
    return {"w": text, "s": s, "e": e}


def seconds(ass):
    h, m, s = ass.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


class Times(unittest.TestCase):
    def test_every_way_of_writing_a_time(self):
        for text, want in {"858": 858, "858.5": 858.5, "14:18.5": 858.5, "0:14:18.5": 858.5, "00:14:18.500": 858.5,
                           "1:02:03": 3723, " 5 ": 5}.items():
            self.assertEqual(common.parse_time(text), want)
        for text in ("", "abc", "1:2:3:4", "-5", "5s", "1:"):
            self.assertRaises(ValueError, common.parse_time, text)

    def test_clock(self):
        for t, want in {0: "0:00", 5.25: "0:05.2", 59.96: "1:00", 858.5: "14:18.5", 3723: "1:02:03"}.items():
            self.assertEqual(common.clock(t), want)

    def test_ass_time_never_says_60_seconds(self):
        self.assertEqual(clip.ass_time(59.996), "0:01:00.00")
        self.assertEqual(clip.ass_time(3723.5), "1:02:03.50")


class Captions(unittest.TestCase):
    def shown(self, words, start, end, big=None):
        """[(from, to, line, highlighted word)] as they appear on screen."""
        lines = clip.caption_lines(clip.caption_words(words, start, end, big))
        out = []
        for ev in clip.caption_events(lines, end - start):
            _, s, e, _, _, _, _, _, _, text = ev.split(",", 9)
            hot = text.split("{\\c&H00D7FF&", 1)[1].split("}", 1)[1].split("{", 1)[0]
            plain = "".join(p.split("}", 1)[-1] for p in text.split("{"))
            out.append((seconds(s), seconds(e), plain, hot))
        return out

    def test_a_pause_never_gives_away_the_next_word(self):
        got = self.shown([w("He", 1, 1.2), w("guessed", 1.2, 1.6), w("France", 5, 5.5)], 0, 7)
        self.assertEqual([x[2] for x in got], ["HE GUESSED", "HE GUESSED", "FRANCE"])
        self.assertLess(got[1][1], 2.0)  # and the first line doesn't hang around either

    def test_a_short_gap_does_not_flicker(self):
        got = self.shown([w("one", 0, .3), w("two", .3, .6), w("three", .6, .9), w("four", 1.2, 1.5)], 0, 2)
        self.assertEqual(got[2][1], got[3][0])

    def test_words_without_length_still_take_turns(self):
        same = [w(c, 1.0, 1.0) for c in "abcdefg"] + [w("later", 3, 3.4)]
        got = self.shown(same, 0, 5)
        self.assertEqual([x[3] for x in got], [*"ABCDEFG", "LATER"])
        for a, b in zip(got, got[1:]):
            self.assertLessEqual(a[1], b[0] + 1e-6)  # never two lines at once
            self.assertGreaterEqual(b[0] - a[0], clip.MIN_WORD - 0.011)

    def test_only_words_spoken_inside_the_clip(self):
        words = [w("before", 8, 9), w("cut", 9.7, 10.4), w("in", 11, 11.3), w("end", 19.7, 19.9), w("after", 20.05, 20.2)]
        self.assertEqual([x[3] for x in self.shown(words, 10, 20)], ["CUT", "IN", "END"])
        self.assertEqual(self.shown(words, 10, 20)[0][0], 0)

    def test_sentences_get_their_own_line(self):
        got = self.shown([w("Gotcha.", 0, .3), w("Rot", .4, .6), w("it.\"", .6, .9), w("Next", 1, 1.3)], 0, 2)
        self.assertEqual([x[2] for x in got], ["GOTCHA", "ROT IT", "ROT IT", "NEXT"])

    def test_long_lines_fit_the_picture(self):
        words = [w(x, i * .3, i * .3 + .3) for i, x in enumerate("internationally misunderstood WWWWWWWWWWWWWWWWWWWW".split())]
        for ev in clip.caption_events(clip.caption_lines(clip.caption_words(words, 0, 2, (0, 9))), 2):
            size = int(ev.split("\\fs", 1)[1].split("\\")[0].split("}")[0])
            plain = "".join(p.split("}", 1)[-1] for p in ev.split(",", 9)[9].split("{"))
            self.assertLessEqual(clip.text_width(plain, size) * 1.0, clip.TEXT_WIDTH + 1)

    def test_text_that_looks_like_style_codes(self):
        self.assertEqual(clip.esc("{b}"), "\\{b\\}")
        self.assertIn("\\{WAIT\\}", clip.card(0, 1, "Card", "{WAIT}", 72))
        self.assertEqual(clip.wrap(r"one\ntwo", 72, 840), ["one", "two"])

    def test_cards_fit(self):
        for text in ("WHO DO YOU THINK IS RIGHT ABOUT THIS ONE? COMMENT BELOW", "SUPERCALIFRAGILISTICEXPIALIDOCIOUS", "A"):
            size, lines = clip.fit(text, 72, clip.TEXT_WIDTH, 3)
            self.assertTrue(all(clip.text_width(x, size) <= clip.TEXT_WIDTH for x in lines), (size, lines))
            self.assertEqual("".join(lines).replace(" ", ""), text.replace(" ", ""))


class JumpCut(unittest.TestCase):
    def test_parts(self):
        self.assertEqual(jumpcut.parts("10-14.5, 0:16-0:22"), [(10, 14.5), (16, 22)])
        for bad in ("5-3", "5", "a-b", "", "5-5"):
            with self.assertRaises(SystemExit):
                jumpcut.parts(bad)

    def test_words_move_with_the_picture(self):
        words = [w("a", 1, 1.4), w("gone", 5, 5.4), w("b", 10, 10.4), w("edge", 11.8, 12.6)]
        self.assertEqual(jumpcut.move_words(words, [(10, 12), (1, 2)]), [w("b", 0, .4), w("a", 2, 2.4)])


class FakeWhisper:
    """Finds the beeps in the sound. Like the real one, it misses speech that is cut off by the end."""
    text = "beep"

    def __init__(self, *a, **k):
        pass

    def transcribe(self, audio, **k):
        loud = np.abs(audio[:len(audio) // 160 * 160].reshape(-1, 160)).max(axis=1) > 0.05  # 10 ms steps
        edges = np.flatnonzero(np.diff(np.concatenate([[0], loud.astype(int), [0]])))
        out = []
        for s, e in zip(edges[::2] / 100, edges[1::2] / 100):
            if e < len(audio) / 16000 - 0.05:
                word = types.SimpleNamespace(word=f" {self.text}", start=np.float64(s), end=np.float64(e))
                out.append(types.SimpleNamespace(start=np.float64(s), end=np.float64(e), text=f" {self.text} ♪", words=[word]))
        return out, None


class Transcribe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.src = Path(cls.tmp.name, "ta lk.é.m4a")
        # a half-second beep every 3 s, for 100 s
        subprocess.run([common.ffmpeg(), "-nostdin", "-loglevel", "error", "-f", "lavfi", "-i",
                        "sine=400:d=100,volume='lt(mod(t,3),0.5)*2':eval=frame", "-c:a", "aac", str(cls.src)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_tool(self, *args, text="beep"):
        # pieces of 42.2 s, so that one ends in the middle of the beep at 0:42
        fake = types.SimpleNamespace(WhisperModel=type("M", (FakeWhisper,), {"text": text}))
        with mock.patch.dict(sys.modules, faster_whisper=fake), mock.patch.object(sys, "argv", ["x", str(self.src), *args]), \
                mock.patch.multiple(transcribe, WINDOW=42.2, MARGIN=20), contextlib.redirect_stdout(io.StringIO()) as out:
            transcribe.main()
        return out.getvalue(), json.loads(self.src.with_suffix(".words.json").read_text(encoding="utf-8"))

    def test_pieces_join_up_and_part_runs_add_to_the_file(self):
        _, words = self.run_tool()
        self.assertEqual([round(x["s"] / 3) for x in words], list(range(34)))  # every beep once, none lost at the joins
        self.assertLess(max(abs(x["s"] - 3 * i) for i, x in enumerate(words)), 0.1)

        _, words = self.run_tool("--from", "0:30", "--to", "0:45", text="again")
        self.assertEqual(len(words), 34)
        self.assertEqual([x["s"] // 3 for x in words if x["w"] == "again"], [10, 11, 12, 13, 14])
        lines = self.src.with_suffix(".segments.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual((len(lines), sum("again ♪" in x for x in lines)), (34, 5))
        self.assertTrue(self.src.with_suffix(".srt").read_text(encoding="utf-8").startswith("1\n00:00:0"))

    def test_silence_is_cut_off_the_right_side(self):
        rate, quiet = transcribe.RATE, np.zeros(16000 * 10, np.float32)
        late, early = quiet.copy(), quiet.copy()
        late[int(3.6 * rate):4 * rate] = 0.3    # spoken at the end of a 3-second "word"
        early[1 * rate:int(1.4 * rate)] = 0.3   # spoken at the start of it
        self.assertGreater(transcribe.tighten(w("France", 101, 104), late, 100)["s"], 103)
        self.assertLess(transcribe.tighten(w("France", 101, 104), early, 100)["e"], 102)
        self.assertEqual(transcribe.tighten(w("France", 101, 104), quiet, 100), w("France", 101, 104))
        self.assertEqual(transcribe.tighten(w("ok", 1, 1.5), late, 0), w("ok", 1, 1.5))


class ChatWatch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(mock.patch.stopall)
        mock.patch.object(chatwatch, "log").start()

    def watch(self, seconds, ratio=2.5):
        """seconds: a list of (messages, text) for each second. Returns the detector, stopped."""
        det = chatwatch.Detector("twitch", "x", self.tmp.name, ratio, went_live=1_000_000 - 3600)
        det.cur_sec = 1_000_000
        for i, (n, text) in enumerate(seconds):
            for _ in range(n):
                det.add("someone", text, 1_000_000 + i)
            det.tick(1_000_000 + i + 1)
        det.finish()
        return det

    def notes(self):
        return "".join(p.read_text(encoding="utf-8") for p in Path(self.tmp.name).glob("*.md"))

    def test_a_burst_is_one_moment(self):
        self.assertEqual(self.watch([(2, "hello")] * 120 + [(12, "KEKW 😂")] * 8 + [(2, "hello")] * 40).n_moments, 1)
        self.assertIn("into the stream", self.notes())
        self.assertIn("😂", self.notes())

    def test_a_chat_full_of_hype_words_is_not_a_moment(self):
        # The usual level has to count hype words too, or this looks like one endless spike.
        self.assertEqual(self.watch([(2, "KEKW")] * 200).n_moments, 0)

    def test_stopping_in_the_middle_of_a_burst_keeps_it(self):
        self.assertEqual(self.watch([(2, "hello")] * 120 + [(12, "KEKW")] * 6).n_moments, 1)

    def test_kick_refusal_stops_the_watcher(self):
        refused = json.dumps({"event": "pusher:error", "data": json.dumps({"code": 4001, "message": "no"})}).encode()
        with mock.patch.multiple(chatwatch, kick_chatroom_id=lambda slug: 1, ws_connect=lambda *a: (mock.Mock(), b""),
                                 ws_send=mock.Mock(), ws_frames=lambda s, rest: iter([(1, refused)])):
            chatwatch.run_kick("x", chatwatch.Detector("kick", "x", self.tmp.name), mock.Mock(is_set=lambda: False))


class Files(unittest.TestCase):
    def test_word_files(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "x.words.json")
            common.save_text(p, json.dumps([w("♪ b", 2, 1), w("a", 0, 1), w(" ", 3, 4)], ensure_ascii=False))
            self.assertEqual(common.load_words(p), [w("a", 0, 1), w("♪ b", 2, 2)])
            for bad in ("", "{}x", '[{"w": "a"}]', '["a"]'):
                p.write_text(bad)
                with self.assertRaises(SystemExit):
                    common.load_words(p)

    def test_output_survives_an_old_windows_code_page(self):
        code = f"import sys; sys.path.insert(0, {str(TOOLS)!r}); import common; print('♪ 😂 é')"
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"})
        self.assertEqual((out.returncode, out.stdout.decode("utf-8").strip()), (0, "♪ 😂 é"))


if __name__ == "__main__":
    unittest.main()
