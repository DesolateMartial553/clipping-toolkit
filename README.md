# Clipping Toolkit

Everything needed to turn long videos and streams into short vertical clips (YouTube Shorts, TikTok, Instagram Reels): find the moment, transcribe it, cut it to 9:16 with captions and overlays, and post it. All local, all command line, built on `ffmpeg`.

**New to clipping, or no budget for tools?** Read the **[Free Clipping Guide](docs/free-clipping-guide.md)**: free tools, where to post, how to set up OpenCode + `/clipper` step by step, and a free-apps-only path if you can't.

**Start here:** [What's in the box](#whats-in-the-box) → [Install](#install) → [The workflow, step by step](#the-workflow-step-by-step). Deeper material is in [`docs/`](docs/).

---

## What's in the box

| Path | What it is | Needs |
| --- | --- | --- |
| [`tools/clip.py`](#clippy-the-main-clip-builder) | The main builder. Takes a time range from a video and renders a finished 1080x1920 Short: blurred-background or cropped layout, word-by-word captions, hook card, punch-in zooms, name card, watermark, end card, loudness normalising. | ffmpeg, Python |
| [`tools/transcribe.py`](#transcribepy-speech-to-text) | Speech to text on your machine. Makes the word timings that `clip.py` uses for captions, plus a readable transcript you search for moments. | faster-whisper |
| [`tools/cut.sh`](#cutsh-the-quick-cutter) | A tiny, fast 9:16 cutter with simple burned-in subtitles. For quick tests when you don't need the full treatment. | ffmpeg |
| [`tools/jumpcut.py`](#jumpcutpy-remove-the-dead-bits) | Stitches the parts you keep (and drops the rest) into one video, and re-times the word file to match. | ffmpeg, Python |
| [`tools/chatwatch.py`](#chatwatchpy-find-moments-from-live-chat) | Watches live Twitch / YouTube chat and logs hype spikes, so you know where the best moments were without watching the whole stream. | Python only |
| [`claude-skill/clipper/`](#the-clipper-claude-skill) | A Claude Code skill: a full operating manual (clip selection rules, quality checklist, posting routine, analytics) that Claude loads when you run `/clipper`. | Claude Code |
| [`install-skill.sh`](install-skill.sh) + [`opencode/`](opencode/commands/clipper.md) | Installs `/clipper` into OpenCode (and Claude Code if present). | bash |
| [`docs/`](docs/) | Written guides: the **free beginner guide**, the clip-quality playbook and notes from reference videos. | none |
| [`setup.sh`](setup.sh) | One-time setup script. | bash |

Not included: source footage, finished clips, logins or analytics. Those stay on your own machine.

---

## Install

You need four things: `ffmpeg` (with `ffprobe`), `yt-dlp`, Python 3.10+, and `git`.

**Arch / CachyOS**
```bash
sudo pacman -S ffmpeg yt-dlp python git
```
**Debian / Ubuntu**
```bash
sudo apt install ffmpeg python3 python3-venv git
pip install --user yt-dlp
```
**macOS**
```bash
brew install ffmpeg yt-dlp python git
```
**Windows:** native works: `winget install -e --id Git.Git`, `Python.Python.3.12`, `Gyan.FFmpeg`, `yt-dlp.yt-dlp` (one command each), open a new PowerShell, then `python -m venv .venv`, `.venv\Scripts\pip install -r requirements.txt`, `mkdir raw, clips`, and use `.venv\Scripts\python` wherever this README says `.venv/bin/python`. `cut.sh` is a bash script (use WSL for it, or just use `clip.py`). Captions default to Arial on Windows; change with `--font`. Full walkthrough: [Free Clipping Guide, section 5](docs/free-clipping-guide.md#5-path-a-opencode--clipper).

Then:
```bash
git clone https://github.com/DesolateMartial553/clipping-toolkit.git
cd clipping-toolkit
./setup.sh
```
`setup.sh` checks the four programs, builds a Python virtual environment in `.venv/`, and installs the transcriber.

> **Fonts:** captions use *DejaVu Sans* (installed on most Linux systems). Elsewhere, install it or edit the `Fontname` in the style lines near the top of `tools/clip.py`.
> **Slow computer?** Every command below has a quick preview mode. See `--draft`.

---

## The workflow, step by step

Use a folder called `raw/` for sources and `clips/` for results (both are git-ignored).

### 1. Get the source video
Only use footage you're allowed to clip: a clipping programme's source, written permission from the creator, or Creative Commons.
```bash
yt-dlp -o "raw/%(title)s.%(ext)s" "https://www.youtube.com/watch?v=VIDEO_ID"
```
If you only get low quality, YouTube needs a logged-in session:
```bash
yt-dlp --extractor-args "youtube:player_client=tv_embedded" --cookies-from-browser chrome -o "raw/%(title)s.%(ext)s" URL
```

### 2. (Live streams) find the moments automatically
```bash
python3 tools/chatwatch.py twitch:CHANNEL youtube:@HANDLE
```
Leave it running during the stream. It writes a list of hype spikes to `notes/moments/`, each with a "start clipping from" time. See [chatwatch.py](#chatwatchpy-find-moments-from-live-chat).

### 3. Transcribe
```bash
.venv/bin/python tools/transcribe.py raw/video.mp4
```
This makes three files next to the video: `video.segments.txt` (read this and search it for quotes), `video.words.json` (word timings, used for captions) and `video.srt`.

On a weak CPU, transcribe long videos in small windows rather than all at once. A whole file can run out of memory.

### 4. Choose the moment
Open the `.segments.txt`, find the beat, and note the start and end in seconds. Before you cut, check it passes the **selection filter** in [`docs/clip-playbook.md`](docs/clip-playbook.md): the clip needs an argument, a take or number, an admission, or a wrong guess with a payoff. Explainers and story-telling flop.

### 5. Preview, then render
Preview first (quarter size, a few seconds to render):
```bash
.venv/bin/python tools/clip.py raw/video.mp4 858 884 clips/test.mp4 \
  --words raw/video.words.json --hook "He thought it was Turkey" --draft
```
When timing and text look right, drop `--draft` for the real 1080x1920 render. Full option list: [clip.py](#clippy-the-main-clip-builder).

### 6. Check, post, review
Run the quality checklist in the playbook, post at the right time, and look at the numbers weekly. All of it is in [`docs/clip-playbook.md`](docs/clip-playbook.md).

---

## The tools in detail

### clip.py: the main clip builder
```bash
.venv/bin/python tools/clip.py INPUT START END OUTPUT [options]
```
`START` and `END` are seconds in the **source** video (e.g. `858 884`). The output is always 1080x1920 at 30 fps.

What it does for you:
- **Layout:** if the source is wide (16:9) it puts the full frame over a blurred copy of itself, so nothing is lost. If it's already tall it fills the frame. Force one with `--layout blur` or `--layout crop`. Crop can chop off game HUDs and face cams, so check.
- **Captions:** big word-by-word captions, three words at a time, with the spoken word highlighted in yellow. Needs `--words` from `transcribe.py`.
- **Punch-in zoom:** a gentle zoom every few seconds (with a whoosh sound) so the picture is never static.

| Option | What it does |
| --- | --- |
| `--words FILE` | Word timings from `transcribe.py`. Required unless you pass `--no-captions`. |
| `--hook "TEXT"` | Big card over the first ~2 seconds. `--hook-dur` changes the length. |
| `--tag "TEXT"` | Small creator/context label, top-left, first 2.5s ("STREAMER x GUEST"). |
| `--watermark "TEXT"` | Faint channel handle, bottom-right, the whole clip. |
| `--image-watermark PATH` | Overlay a supplied PNG untouched (when a campaign gives you its own watermark). Also `--image-watermark-pos "x,y"` and `--image-watermark-scale`. |
| `--namecard "TIME:TEXT"` | Title card at a source time, for a reveal ("858.5:PARIS, FRANCE"). |
| `--cta "TEXT"` | End card over the last 2.5s. A question beats "follow for more". |
| `--emphasize T0,T1` | Make the caption word in that source-time window bigger (the payoff word). |
| `--zoom-at T1,T2,...` | Put the zoom (and whoosh) on the real hype beats instead of a fixed timer. |
| `--zoom-period N` / `--no-zoom` | Seconds between zooms (default 6) / turn zooms off. |
| `--no-sfx` | No whoosh sounds. **Use this for any campaign that bans audio over dialogue.** |
| `--loudnorm` | Normalise loudness toward -14 LUFS. |
| `--layout auto/blur/crop` | See above. |
| `--font NAME` | Caption font (default DejaVu Sans; Arial on Windows; also the `CLIP_FONT` env var). |
| `--no-captions` | Skip captions (only for non-campaign clips). |
| `--draft` | Quarter-size fast preview. Not for posting. |

A fully dressed example:
```bash
.venv/bin/python tools/clip.py raw/ep12.mp4 858 884 clips/ep12-a.mp4 \
  --words raw/ep12.words.json --hook "He thought Italy... it's France" \
  --tag "STREAMER x GUEST" --watermark "@YourChannel" \
  --namecard "871.5:PARIS, FRANCE" --emphasize 870,872 \
  --zoom-at 871.5 --loudnorm --no-sfx --cta "Who's right? Comment"
```

### transcribe.py: speech to text
```bash
.venv/bin/python tools/transcribe.py FILE [model]
```
Uses faster-whisper on the CPU. The default model is `base.en` (fast, English only). Pass `small.en` or `medium.en` for better accuracy at the cost of speed. It decodes audio with ffmpeg itself, so it works on any video ffmpeg can open.

### cut.sh: the quick cutter
```bash
tools/cut.sh INPUT START END OUTPUT [subs.srt]
```
Centre-crops to 9:16, adds optional plain subtitles from an `.srt`. No word highlighting, no layouts. Good for checking a moment fast; use `clip.py` for anything you'll post.

### jumpcut.py: remove the dead bits
```bash
.venv/bin/python tools/jumpcut.py IN.mp4 IN.words.json OUT.mp4 "10-14.5,16-22,25-31"
```
Keeps the listed second-ranges, joins them, and writes `OUT.mp4` plus `OUT.words.json` with the word timings shifted to the new timeline. Then feed `OUT.mp4` and `OUT.words.json` to `clip.py`. Use it to cut pauses and chat-reading out of the middle of a clip.

### chatwatch.py: find moments from live chat
```bash
python3 tools/chatwatch.py twitch:somestreamer youtube:@SomeStreamer --ratio 5 --hours 4
```
Counts chat messages per second and compares each second with the channel's own recent baseline, so a huge chat and a small one are judged fairly. Hype words (KEKW, LUL, "clip it", W, ...) count extra. When a burst crosses `--ratio` times the baseline it logs a moment and suggests starting the clip ~25s earlier, because chat reacts 5 to 15 seconds late.

- **Twitch:** works with no login.
- **YouTube live:** needs a free YouTube Data API key. Put it in the `YT_API_KEY` environment variable or in `~/.config/chatwatch/yt_api_key`. The key is never printed or logged.
- **Kick:** currently broken (the key is rejected).
- Output goes to `notes/moments/`. Times are UTC, so map them to the VOD using its start time.

### The `/clipper` Claude skill
`claude-skill/clipper/SKILL.md` is the full playbook as a Claude Code skill. With it installed, typing `/clipper` makes Claude act as a clip-channel assistant: it reads your tracker, applies the selection filter and quality bar, drives the tools above, and follows the posting and analytics routines.

Install (OpenCode, plus Claude Code if you have it):
```bash
./install-skill.sh
```
Windows PowerShell and what to do next are in the [guide, section 5.6](docs/free-clipping-guide.md#56-install-clipper). Then start your assistant **from the toolkit folder** (`cd clipping-toolkit && opencode`) and type `/clipper`. [OpenCode](https://opencode.ai) is free and has free models that need no key.
It's written to be generic: it expects a `progress.md` tracker file in your project (it creates one if missing). Edit the brand name, handle and platform list at the top to match your own accounts.

---

## Docs

- [`docs/free-clipping-guide.md`](docs/free-clipping-guide.md): beginner guide on a zero budget (free tools, platforms, two paths, first week).
- [`docs/clip-playbook.md`](docs/clip-playbook.md): how to choose moments, write hooks, the quality checklist, posting routine, and the copyright and originality risks.
- [`docs/reference-video-learnings.md`](docs/reference-video-learnings.md): what worked in successful reference videos, and what to build next.

## Related

[`youtube-agent-skill`](https://github.com/Jakeschincariol/youtube-agent-skill) by Jake Schincariol (MIT): eleven Claude skills for scripts, titles, retention and Shorts planning. It works well alongside this toolkit but isn't copied here. Install it from its own page.

## Troubleshooting

- **`ffmpeg: command not found`:** install ffmpeg (see Install) and open a new terminal.
- **Transcription crashes or the computer freezes:** the file is too long for your memory. Cut the source into ~5 minute pieces with `ffmpeg -ss START -t 300 -i in.mp4 -c copy part.mp4` and transcribe each.
- **Emoji in text appear as empty boxes:** DejaVu can't draw them. Leave emoji out of burned-in text.
- **Image watermark shows nowhere in a `--draft`:** pass `--image-watermark-pos` as plain pixel numbers for the 1080x1920 canvas; the script scales them.
- **YouTube downloads are only 360p:** use the `--cookies-from-browser` line in step 1.

## Use responsibly

Only clip footage you have permission to use. Audio fingerprinting (Content ID) can claim clips with background music, and sports and TV are the highest risk. Follow each campaign's own rules over any default here.
