#!/usr/bin/env python3
"""Cut one moment out of a video and finish it as a vertical clip: 1080x1920, word-by-word captions,
hook card, punch-in zooms, sound effects, watermark.

  uv run tools/clip.py raw/video.mp4 14:18 14:44 clips/name.mp4 --hook "He thought it was Turkey" --draft

Times are positions in the source video. 858.5, 14:18.5 and 0:14:18.5 all mean the same moment.
Captions come from raw/video.words.json, which transcribe.py writes next to the video.
--draft makes a quick quarter-size preview. Run it again without --draft for the file you post.
"""
import argparse
import json
import os
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

from common import clock, die, existing, ffmpeg, load_words, parse_time, probe, read_from, run, time_arg

# All text sizes and positions are for a 1080x1920 picture; a draft is the same thing scaled down.
# The apps cover roughly the top 130 px, the bottom 350 px and the right 130 px with their own
# buttons and captions, so nothing is placed there.
CAPTION_SIZE, TEXT_WIDTH = 86, 840
MIN_WORD = 0.12  # seconds a word stays highlighted, at least
PAUSE = 0.6      # a longer silence than this starts a new caption line
HOLD = 0.3       # how long a line stays up after its last word when a pause follows

STYLES = """\
[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,{font},86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,2,5,40,40,0,1
Style: Card,{font},72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H60000000,1,0,0,0,100,100,0,0,4,0,22,8,60,60,270,1
Style: Tag,{font},38,&H00FFFFFF,&H00FFFFFF,&H00000000,&H60000000,1,0,0,0,100,100,0,0,4,0,12,7,72,60,152,1
Style: Handle,{font},34,&H60FFFFFF,&H60FFFFFF,&H60000000,&H60000000,1,0,0,0,100,100,0,0,1,4,0,2,60,60,570,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""

# How wide each character is drawn, as a fraction of the font size (the wider of DejaVu Sans Bold
# and Arial Bold). Used to keep text inside the picture before anything is rendered.
WIDTHS = {ch: w for chars, w in (
    ("'", .26), ("ijl", .29), (" ", .30), ("/\\|", .31), ("I", .32), (",.", .33), (":;", .34), ("-", .36),
    ("f", .37), ("!()[]", .39), ("t", .41), ("r", .42), ('"*', .45), ("J_z", .50), ("cs", .51), ("?Lx", .55),
    ("vy", .56), ("k", .57), ("ae", .58), ("FTo", .59), ("$0123456789E", .60), ("bdghnpqu{}", .61), ("SYZ", .62),
    ("P", .63), ("C", .65), ("BRX", .66), ("AKV", .67), ("GU", .70), ("D", .71), ("#+<=>HN", .72), ("OQ", .73),
    ("&", .75), ("w", .79), ("M", .85), ("%", .86), ("@", .87), ("m", .90), ("W", .95)) for ch in chars}


# ---------------- text ----------------
def text_width(text, size):
    """Width in pixels, near enough to lay text out."""
    total = 0
    for ch in unicodedata.normalize("NFD", text):  # é counts as e plus an accent that takes no room
        if not unicodedata.combining(ch):
            total += WIDTHS.get(ch) or (1.0 if unicodedata.east_asian_width(ch) in "WF" else 0.72)
    return total * size


def wrap(text, size, max_width):
    r"""Break text into lines no wider than max_width. A typed \n forces a break."""
    lines = []
    for part in re.split(r"\\[nN]|\n", text):
        line = ""
        for word in part.split():
            longer = f"{line} {word}".strip()
            if line and text_width(longer, size) > max_width:
                lines.append(line)
                line = word
            else:
                line = longer
        if line:
            lines.append(line)
    return lines


def fit(text, size, max_width, max_lines):
    """Wrap text, shrinking it until it fits. Returns (font size, lines)."""
    smallest = size * 0.6  # below this it's unreadable on a phone, so use more lines instead
    while True:
        lines = wrap(text, size, max_width)
        too_wide = any(text_width(x, size) > max_width for x in lines)
        if size <= 14 or not too_wide and (len(lines) <= max_lines or size <= smallest):
            return size, lines
        size = int(size * 0.95)


def esc(text):
    """Keep { } and \\ as plain characters. ASS would read them as style codes and hide the text."""
    return text.replace("\\", "\\\u2060").replace("{", "\\{").replace("}", "\\}")


def ass_time(t):
    cs = round(max(t, 0) * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def event(start, end, style, codes, text):
    return f"Dialogue: {0 if style == 'Cap' else 1},{ass_time(start)},{ass_time(end)},{style},,0,0,0,,{{{codes}}}{text}"


def card(start, end, style, text, size, codes="", lines=3):
    size, text = fit(text, size, TEXT_WIDTH, lines)
    return event(start, end, style, f"\\fs{size}{codes}", "\\N".join(esc(x) for x in text))


# ---------------- captions ----------------
def caption_words(words, start, end, big=None):
    """The words spoken between start and end, timed from the start of the clip, in order and with
    no two on top of each other (Whisper gives about 1 word in 16 no length at all)."""
    out = []
    for x in words:
        text = x["w"].upper().strip(".,!?…;:\"“”")
        if not text or not start <= (x["s"] + x["e"]) / 2 < end:
            continue
        s = max(x["s"] - start, out[-1]["s"] + MIN_WORD if out else 0)
        if s >= end - start:
            break
        out.append({"text": text, "s": s, "e": min(max(x["e"] - start, s + MIN_WORD), end - start),
                    "stop": x["w"].rstrip("\"”'’)").endswith((".", "?", "!", "…")),
                    "big": big is not None and big[0] <= x["s"] <= big[1]})
    return out


def caption_lines(words):
    """Group words into lines of up to three. A sentence end, a pause or lack of room starts a new one."""
    lines = []
    for x in words:
        line = lines[-1] if lines else []
        if (line and len(line) < 3 and not line[-1]["stop"] and x["s"] - line[-1]["e"] <= PAUSE
                and text_width(" ".join(y["text"] for y in (*line, x)), CAPTION_SIZE) <= TEXT_WIDTH * 1.15):
            line.append(x)
        else:
            lines.append([x])
    return lines


def caption_events(lines, dur):
    """One event per word: the whole line, with the word being spoken in yellow."""
    out = []
    for i, line in enumerate(lines):
        following = lines[i + 1][0]["s"] if i + 1 < len(lines) else dur
        spoken = line[-1]["e"]
        off = following if following - spoken <= PAUSE else spoken + HOLD
        width = text_width(" ".join(x["text"] for x in line), CAPTION_SIZE)
        width += max((text_width(x["text"], CAPTION_SIZE) / 2 for x in line if x["big"]), default=0)
        codes = "\\an5\\pos(540,1180)"
        if width > TEXT_WIDTH:
            codes += f"\\fs{int(CAPTION_SIZE * TEXT_WIDTH / width)}"
        for j, x in enumerate(line):
            until = line[j + 1]["s"] if j + 1 < len(line) else min(off, following, dur)
            shown = [esc(y["text"]) for y in line]
            bigger = ("\\fscx150\\fscy150", "\\fscx100\\fscy100") if x["big"] else ("", "")
            shown[j] = f"{{\\c&H00D7FF&{bigger[0]}}}{shown[j]}{{\\c&HFFFFFF&{bigger[1]}}}"
            out.append(event(x["s"], until, "Cap", codes, " ".join(shown)))
    return out


# ---------------- options ----------------
def options(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="source video")
    ap.add_argument("start", type=time_arg, help="where the clip starts, e.g. 14:18.5")
    ap.add_argument("end", type=time_arg, help="where it ends, e.g. 14:44")
    ap.add_argument("output", help="file to write, e.g. clips/name.mp4")
    ap.add_argument("--draft", action="store_true", help="quick 540x960 preview. Not for posting")

    g = ap.add_argument_group("captions")
    g.add_argument("--words", metavar="FILE", help="word timings (default: the .words.json next to INPUT)")
    g.add_argument("--no-captions", action="store_true", help="leave the captions out")
    g.add_argument("--emphasize", metavar="T0,T1", help="make the words spoken between these two times bigger")
    g.add_argument("--font", default=os.environ.get("CLIP_FONT") or
                   ("Arial" if sys.platform in ("win32", "darwin") else "DejaVu Sans"),
                   help="font for all text (default here: %(default)s; the CLIP_FONT variable also sets it)")

    g = ap.add_argument_group("text on screen")
    g.add_argument("--hook", metavar="TEXT", help=r"big card at the start. \n starts a new line")
    g.add_argument("--hook-dur", metavar="SEC", type=float, default=2.2, help="seconds the hook stays (default 2.2)")
    g.add_argument("--tag", metavar="TEXT", help="small label for who or what this is, top left, first 2.5 s")
    g.add_argument("--namecard", metavar="TIME:TEXT", help='card at a reveal, e.g. "14:31.5:PARIS, FRANCE"')
    g.add_argument("--cta", metavar="TEXT", help="end card over the last 2.5 s")
    g.add_argument("--watermark", metavar="TEXT", help="your handle, faint, under the captions, whole clip")

    g = ap.add_argument_group("picture")
    g.add_argument("--layout", default="auto", choices=["auto", "blur", "crop"],
                   help="blur: whole picture over a blurred copy. crop: fill the frame. auto: blur unless it's tall")
    g.add_argument("--zoom-at", metavar="T1,T2", help="punch in at these moments instead of on a timer")
    g.add_argument("--zoom-period", metavar="SEC", type=float, default=6.0, help="seconds between zooms (default 6)")
    g.add_argument("--no-zoom", action="store_true", help="no zooms (and so no whooshes)")
    g.add_argument("--image-watermark", metavar="FILE", help="a PNG shown for the whole clip, e.g. from a campaign")
    g.add_argument("--image-watermark-pos", metavar="X,Y", default="center,900",
                   help="its top-left corner in 1080x1920 pixels, or center (default %(default)s)")
    g.add_argument("--image-watermark-scale", metavar="N", type=float, default=0.55,
                   help="its width as a fraction of the picture (default 0.55)")

    g = ap.add_argument_group("sound")
    g.add_argument("--voice", metavar="FILE", help="your own spoken comment, from the start of the clip. The clip gets quieter under it")
    g.add_argument("--no-sfx", action="store_true", help="no whoosh on the zooms")
    g.add_argument("--loudnorm", action="store_true", help="even the loudness out to -14 LUFS")
    a = ap.parse_args(argv)
    if a.zoom_period <= 0 or a.hook_dur <= 0 or a.image_watermark_scale <= 0:
        ap.error("--zoom-period, --hook-dur and --image-watermark-scale must be more than 0")
    return a


def times(option, text, count=None):
    try:
        out = [parse_time(x) for x in text.split(",")]
    except ValueError as e:
        die(f"{option}: {e}")
    if count and len(out) != count:
        die(f"{option} needs {count} times with a comma between them, not {text!r}")
    return out


def words_for(a, src):
    path = Path(a.words) if a.words else src.with_suffix(".words.json")
    if not a.words and not path.is_file():
        die(f"no word timings for {src.name}, so there is nothing to caption. Make them with:\n"
            f"  uv run tools/transcribe.py \"{a.input}\"\nor add --no-captions to go without")
    words = load_words(path)
    big = times("--emphasize", a.emphasize, 2) if a.emphasize else None
    clip = caption_words(words, a.start, a.end, big)
    if not clip:
        covers = f"{clock(words[0]['s'])} to {clock(words[-1]['e'])}" if words else "nothing"
        die(f"{path.name} has no words between {clock(a.start)} and {clock(a.end)} (it covers {covers}).\n"
            "  Is it from the same video? Add --no-captions if nobody speaks here")
    if big and not any(x["big"] for x in clip):
        die(f"--emphasize {a.emphasize}: no word starts between those times")
    return clip


def on_black(exe, image):
    """Is this a logo on a solid black background? Then the black has to disappear, not cover the clip."""
    raw, _ = run([exe, "-loglevel", "error", "-i", image, "-vf", "scale=64:64,format=rgba", "-frames:v", "1",
                  "-f", "rawvideo", "-"], f"reading {image.name}")
    if min(raw[3::4]) < 250:
        return False  # it has real transparency
    corners = [raw[4 * i:4 * i + 3] for i in (0, 63, 64 * 63, 64 * 64 - 1)]
    if max(max(c) for c in corners) < 24:
        return True
    print(f"note: {image.name} has no transparency, so its background will show in the clip")
    return False


def mark_position(text, scale):
    m = re.fullmatch(r"\s*(center|-?\d+)\s*,\s*(center|-?\d+)\s*", text)
    if not m:
        die(f'--image-watermark-pos needs two pixel numbers, or center: "center,900". Got {text!r}')
    x, y = m.groups()
    return ("(W-w)/2" if x == "center" else round(int(x) * scale)), ("(H-h)/2" if y == "center" else round(int(y) * scale))


# ---------------- build ----------------
def main():
    a = options()
    src, out = existing(a.input), Path(a.output).expanduser()
    if out.suffix.lower() != ".mp4":
        die(f"OUTPUT must end in .mp4, not {out.name!r}")
    if out.exists() and out.samefile(src):
        die("OUTPUT is the same file as INPUT")
    info = probe(src)
    if not info["w"]:
        die(f"{src.name} has sound but no picture")
    if a.end <= a.start:
        die(f"END ({clock(a.end)}) has to be later than START ({clock(a.start)})")
    if info["duration"] and a.start >= info["duration"]:
        die(f"START ({clock(a.start)}) is past the end: {src.name} is {clock(info['duration'])} long")
    if info["duration"] and a.end > info["duration"] + 0.05:
        print(f"note: {src.name} ends at {clock(info['duration'])}, so the clip stops there")
        a.end = info["duration"]
    dur = a.end - a.start

    def inside(option, t):
        if not a.start <= t < a.end:
            die(f"{option}: {clock(t)} isn't in the clip ({clock(a.start)} to {clock(a.end)}). Use the source video's times")
        return t - a.start

    # ---- text ----
    lines = [] if a.no_captions else caption_lines(words_for(a, src))
    text = caption_events(lines, dur)
    if a.hook:
        text.append(card(0, a.hook_dur, "Card", a.hook.upper(), 72, "\\fad(120,200)"))
    if a.tag:
        text.append(card(0, 2.5, "Tag", a.tag, 38, "\\fad(100,250)", lines=1))
    if a.namecard:
        m = re.fullmatch(r"\s*((?:\d+:){0,2}\d+(?:\.\d+)?):(.*\S.*)", a.namecard, re.S)
        if not m:
            die(f'--namecard needs a time, a colon and the text: "14:31.5:PARIS, FRANCE". Got {a.namecard!r}')
        t = inside("--namecard", parse_time(m[1]))
        text.append(card(t, t + 2.5, "Card", m[2].upper(), 66, "\\an5\\pos(540,700)\\fad(150,250)"))
    if a.cta:
        text.append(card(dur - 2.5, dur, "Card", a.cta.upper(), 56, "\\fad(150,150)"))
    if a.watermark:
        text.append(card(0, dur, "Handle", a.watermark, 34, lines=1))
    exe = ffmpeg(captions=bool(text))

    # ---- picture ----
    w, h = (540, 960) if a.draft else (1080, 1920)
    layout = a.layout if a.layout != "auto" else ("blur" if info["w"] / info["h"] > 0.7 else "crop")
    inputs, skip_v, skip_a = read_from(src, info, a.start, dur)
    video, last = [], "v0"

    def then(chain):
        nonlocal last
        new = f"v{len(video)}"
        video.append(f"[{last}]{chain}[{new}]")
        last = new

    if layout == "blur":  # the background is blurred small and scaled up: same look, 3x faster
        video.append(f"[0:{info['video']}]{skip_v}fps=30,split[a][b];"
                     "[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=10:2,"
                     f"scale={w}:{h}[bg];"
                     f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2[fg];"
                     "[bg][fg]overlay=(W-w)/2:(H-h)/2[v0]")
    else:
        video.append(f"[0:{info['video']}]{skip_v}fps=30,"
                     f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}[v0]")
    beats = []
    if not a.no_zoom:
        if a.zoom_at:  # a quick punch in and out around each moment
            beats = [inside("--zoom-at", t) for t in times("--zoom-at", a.zoom_at)]
            zoom = "1+0.12*min(1," + "+".join(f"exp(-pow(t-{b:.3f},2)/0.18)" for b in beats) + ")"
        else:          # closer for the first half of every period
            p = a.zoom_period
            beats = [k * p for k in range(1, int(dur // p) + 1) if k * p < dur - 0.5]
            zoom = f"1+0.07*lt(mod(t,{p}),{p / 2})"
        then(f"scale=w='trunc({w}*({zoom})/2)*2':h=-2:eval=frame,crop={w}:{h}")
    if text:
        then("ass=text.ass")
    voice = marks = None
    if a.voice:
        voice = existing(a.voice)
        if not probe(voice)["audio"]:
            die(f"--voice: {voice.name} has no sound in it")
        inputs += ["-i", voice.absolute()]
    if a.image_watermark:
        marks = 2 if voice else 1  # which input it is
        # A plain -i gives one frame, which stays up for the whole clip. (-loop 1 makes ffmpeg stall.)
        mark = existing(a.image_watermark)
        inputs += ["-i", mark.absolute()]
        x, y = mark_position(a.image_watermark_pos, w / 1080)
        size = max(2, round(w * a.image_watermark_scale))
        if on_black(exe, mark.absolute()):
            # "screen" adds light: black adds nothing, the logo shines through. It only works in RGB.
            video.append(f"color=black:s={w}x{h}:r=1:d=1,format=gbrp[k];[{marks}:v]scale={size}:-1,format=gbrp[m];"
                         f"[k][m]overlay={x}:{y}:format=gbrp[mark];[{last}]format=gbrp[rgb]")
            last = "rgb"
            then("[mark]blend=all_mode=screen")
        else:
            video.append(f"[{marks}:v]format=rgba,scale={size}:-1[mark]")
            then(f"[mark]overlay={x}:{y}")
    then("format=yuv420p,setsar=1")

    # ---- sound: always 48 kHz stereo ----
    stereo = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"
    if info["audio"]:
        sound = [f"[0:a:0]{skip_a}aresample=48000:async=1:first_pts=0,{stereo},"
                 f"afade=t=in:d=0.02,afade=t=out:st={max(dur - 0.05, 0):.3f}:d=0.05[s0]"]
    else:
        print(f"note: {src.name} has no sound, so the clip is silent")
        sound = [f"anullsrc=r=48000:cl=stereo,atrim=0:{dur:.3f}[s0]"]
    heard = "s0"
    whooshes = [] if a.no_sfx else beats
    if whooshes:
        n = len(whooshes)
        sound.append("anoisesrc=d=0.5:c=pink:a=0.6:r=48000:seed=1,highpass=f=500,lowpass=f=6000,afade=t=in:d=0.25,"
                     f"afade=t=out:st=0.25:d=0.25,volume=0.5,{stereo},asplit={n}" + "".join(f"[n{i}]" for i in range(n)))
        sound += [f"[n{i}]adelay={max(int(b * 1000) - 80, 0)}:all=1[w{i}]" for i, b in enumerate(whooshes)]
        sound.append("[s0]" + "".join(f"[w{i}]" for i in range(n)) +
                     f"amix=inputs={n + 1}:duration=first:normalize=0,alimiter=limit=0.95:level=0[s1]")
        heard = "s1"
    if voice:
        # Bring the voice to a normal level, and push the clip down while it speaks.
        sound.append(f"[1:a:0]loudnorm=I=-16:TP=-2,{stereo},apad,atrim=0:{dur:.3f},asplit[me1][me2];"
                     f"[{heard}][me1]sidechaincompress=threshold=0.01:ratio=12:attack=30:release=500[under];"
                     "[under][me2]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95:level=0[s3]")
        heard = "s3"
    if a.loudnorm:
        # Two passes: measure the whole clip, then apply that. One pass has to guess as it goes.
        aim = "loudnorm=I=-14:TP=-1.5:LRA=11"
        _, report = run([exe, "-hide_banner", "-nostats", *inputs, "-filter_complex",
                         ";".join([*sound, f"[{heard}]{aim}:print_format=json[s]"]), "-map", "[s]", "-f", "null", "-"],
                        "measuring the loudness")
        m = json.loads(report[report.rindex("{"):report.rindex("}") + 1])
        if float(m["input_i"]) > -70:  # -70 or lower means silence
            sound.append(f"[{heard}]{aim}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                         f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
                         f"offset={m['target_offset']}:linear=true,aresample=48000,{stereo}[s2]")
            heard = "s2"

    # ---- render to a .part file, so a failed or interrupted run never leaves a broken clip behind ----
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_name(out.stem + ".part.mp4").absolute()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "text.ass").write_text(STYLES.format(font=a.font) + "\n".join(text) + "\n", encoding="utf-8")
            run([exe, "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(video + sound),
                 "-map", f"[{last}]", "-map", f"[{heard}]", "-t", dur, "-c:v", "libx264",
                 "-preset", "ultrafast" if a.draft else "veryfast", "-crf", 28 if a.draft else 20,
                 "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", part],
                "rendering", cwd=tmp)  # runs in tmp, so the text file needs no path in the filter
        made = probe(part)
        if not made["w"] or made["late"] > 0.2 or (made["duration"] or 0) < min(dur * 0.9, dur - 0.5):
            die(f"{src.name} can't be cut cleanly at {clock(a.start)}: part of the picture is missing. "
                f"Convert it first, then clip the new file:\n  ffmpeg -i \"{a.input}\" -c copy \"{src.with_suffix('')}-fixed.mp4\"")
        part.replace(out)
    finally:
        part.unlink(missing_ok=True)
    print(f"{'DRAFT, not for posting: ' if a.draft else ''}{out} is ready: {made['duration']:.1f} s, "
          f"{made['w']}x{made['h']}, {out.stat().st_size / 1e6:.1f} MB, {layout} layout, "
          f"{len(lines)} caption line{'s' * (len(lines) != 1)}, {len(whooshes)} whoosh{'es' * (len(whooshes) != 1)}")


if __name__ == "__main__":
    main()
