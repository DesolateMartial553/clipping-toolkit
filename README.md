# Clipping Toolkit

Turn long videos and streams into short vertical clips for YouTube Shorts, TikTok and Instagram Reels: download, transcribe, find the moment, cut it to 9:16 with captions, and check it. Free, and everything runs on your own computer (Windows, macOS, Linux). No graphics card needed.

You can type the commands yourself, or open a free AI assistant in this folder, type `/clipper` and tell it what you want.

**New to clipping, or no money for tools? Read the [Free Clipping Guide](docs/free-clipping-guide.md).** It goes step by step from an empty computer to your first posted clip, and has a route that only uses free apps.

## Quick start

You need [git](https://git-scm.com), [ffmpeg](https://ffmpeg.org) and [uv](https://docs.astral.sh/uv/). The guide has the [install commands for each system](docs/free-clipping-guide.md#step-1-install-four-things). Then:

```bash
git clone https://github.com/DesolateMartial553/clipping-toolkit.git
cd clipping-toolkit
uv run tools/doctor.py --test
```

The first run downloads Python and the other parts into this folder (about 500 MB, once). `doctor.py` then checks everything, tells you how to fix what's missing, and builds a small test clip.

Now make a clip:

```bash
uv run tools/get.py "https://www.youtube.com/watch?v=VIDEO_ID" ep1
uv run tools/transcribe.py raw/ep1.mp4
uv run tools/clip.py raw/ep1.mp4 14:18 14:44 clips/ep1-turkey.mp4 --hook "He thought it was Turkey" --draft
```

Look at the draft, change what you don't like, then run the last line again without `--draft`.

## What's in the box

| | |
| --- | --- |
| [`tools/doctor.py`](#doctorpy-check-the-setup) | Checks your setup and says how to fix it. |
| [`tools/get.py`](#getpy-download) | Downloads a source video into `raw/`, in a format every tool here can use. |
| [`tools/transcribe.py`](#transcribepy-speech-to-text) | Speech to text, on your computer. Gives you a transcript to search and the word times for captions. |
| [`tools/clip.py`](#clippy-build-the-clip) | Builds the finished 1080x1920 clip: layout, word-by-word captions, hook, zooms, your voice, watermark, even loudness. |
| [`tools/look.py`](#lookpy-check-a-clip-at-a-glance) | Puts eight pictures from a video on one page, to check a clip or to see what a part of the source shows. |
| [`tools/jumpcut.py`](#jumpcutpy-cut-out-the-dead-bits) | Joins the good parts of a moment and drops the rest. |
| [`tools/chatwatch.py`](#chatwatchpy-find-moments-from-live-chat) | Watches a live stream's chat and writes down when it goes wild. |
| [`tools/cut.sh`](tools/cut.sh) | A plain, fast 9:16 cut with simple subtitles (macOS and Linux). |
| [`.claude/skills/clipper/`](.claude/skills/clipper/SKILL.md) | The `/clipper` instructions for [AI assistants](#clipper-with-an-ai-assistant). |
| [`docs/`](docs/) | The [beginner guide](docs/free-clipping-guide.md), the [clip playbook](docs/clip-playbook.md) (choosing moments, quality checklist, posting) and [notes on what works in other people's clips](docs/reference-video-learnings.md). |

Your footage (`raw/`), clips (`clips/`) and notes (`notes/`) stay on your computer. Git ignores those folders.

## The tools

Every tool explains itself with `--help`. Times can be written as `858.5`, `14:18.5` or `0:14:18.5`, and always count from the start of the video you give it. All commands here are one line, so they work the same in PowerShell, macOS and Linux.

**Text with a `$` in it needs single quotes**, for example `--hook 'He lost $500'`. In double quotes the terminal removes the `$500`.

### doctor.py: check the setup

```bash
uv run tools/doctor.py --test
```

Run it first, and again whenever something stops working. `--test` also builds a 4-second clip.

### get.py: download

```bash
uv run tools/get.py "URL" ep1
```

Saves `raw/ep1.mp4`, up to 1080p. It works with YouTube, Twitch recordings and [many other sites](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md).

| Option | What it does |
| --- | --- |
| `--section 1:10:00-1:40:00` | Only that part. The new file's times start at 0 again. Cutting it out exactly takes time: about twice the length of the part on a slow laptop. |
| `--audio` | Only the sound, as `raw/ep1.m4a`. Quick way to transcribe a very long stream before you download any picture. |
| `--cookies firefox` | Uses the login from that browser, for a video that needs one. Sites can limit or ban an account that downloads a lot, so use it only when you must. On Windows it works with Firefox but usually not with Chrome or Edge. |

### transcribe.py: speech to text

```bash
uv run tools/transcribe.py raw/ep1.mp4
```

Writes three files next to the video: `ep1.segments.txt` (the transcript with times: read or search this one), `ep1.words.json` (the time of every word, for the captions) and `ep1.srt` (ordinary subtitles). On a cheap two-core laptop an hour of video takes about 17 minutes. Long videos are done in pieces and saved along the way, so they don't fill the memory.

| Option | What it does |
| --- | --- |
| `--from 14:00 --to 19:00` | Only that part. It is added to the same three files, in the full video's time. |
| `small.en` (after the file name) | A more accurate model, about 3 times slower. `tiny.en` is the fastest, `base.en` the normal one, `medium.en` the slowest. |
| `--lang es` | For speech that isn't English. |

### clip.py: build the clip

```bash
uv run tools/clip.py INPUT START END OUTPUT [options]
```

A wide video is shown whole, over a blurred copy of itself. A tall one fills the frame. The captions come from the `.words.json` that `transcribe.py` made; you don't have to name it. Text stays out of the areas where the apps put their own buttons.

| Option | What it does |
| --- | --- |
| `--draft` | Quick quarter-size preview. Never post this one. |
| `--hook "TEXT"` | Big card over the first 2.2 seconds. `--hook-dur 3` changes how long, and `\n` starts a new line. |
| `--tag "TEXT"` | Small label at the top left for the first 2.5 seconds: who or what this is. |
| `--namecard "14:31.5:PARIS, FRANCE"` | Card at a reveal. The time, a colon, then the text. |
| `--emphasize 14:31,14:32` | Makes the caption words spoken between these times bigger. |
| `--cta "TEXT"` | End card over the last 2.5 seconds. |
| `--watermark "@you"` | Your handle, faint, under the captions, for the whole clip. |
| `--voice FILE` | Your own recorded comment, from the start of the clip. The clip gets quieter while you speak. |
| `--zoom-at 14:22,14:31.5` | Punches in at these moments. Without it there's a gentle zoom every 6 seconds; `--zoom-period 4` changes that, `--no-zoom` turns it off. |
| `--no-sfx` | No whoosh sound on the zooms. **Use this when a campaign doesn't allow added sound.** |
| `--loudnorm` | Evens the loudness out to -14 LUFS, about what the apps play at. |
| `--layout blur` or `--layout crop` | Whole picture over a blurred copy, or fill the frame. Crop can cut off game HUDs and face cams, so look first. |
| `--image-watermark FILE` | A picture shown for the whole clip, for campaigns that give you a watermark file. Works with transparent PNGs and with logos on solid black. `--image-watermark-pos center,900` moves it, `--image-watermark-scale 0.55` sizes it. |
| `--words FILE`, `--no-captions` | Another word file, or no captions at all. |
| `--font NAME` | Another font. The default is Arial on Windows and macOS, DejaVu Sans on Linux. The `CLIP_FONT` variable sets it for good. |

All of it together:

```bash
uv run tools/clip.py raw/ep12.mp4 14:18 14:44 clips/ep12-paris.mp4 --hook "He was sure it was Italy" --tag "STREAMER x GUEST" --watermark "@YourChannel" --zoom-at 14:31.5 --namecard "14:31.5:PARIS, FRANCE" --emphasize 14:31,14:32 --cta "Would you have got it?" --loudnorm
```

### look.py: check a clip at a glance

```bash
uv run tools/look.py clips/ep1-paris.mp4
uv run tools/look.py raw/ep1.mp4 14:18 14:44
```

Makes `clips/ep1-paris.look.jpg`, one page with eight pictures from the whole video, or only from the part you name. You see at once whether the text is right and nothing is cut off. An AI assistant that can open pictures uses it to check its own work.

### jumpcut.py: cut out the dead bits

```bash
uv run tools/jumpcut.py raw/ep1.mp4 raw/ep1.words.json raw/ep1-tight.mp4 "14:18-14:22.5,14:26-14:33"
```

Lists the parts to **keep**, in the order they should play. It writes the joined video and a word file to match, then prints the `clip.py` command to use next (times start at 0 again).

### chatwatch.py: find moments from live chat

```bash
uv run tools/chatwatch.py twitch:somestreamer --uptime 1:32:00
```

Leave it running while the stream is live. It writes a list to `notes/moments/`, each with the time to start clipping from. `--uptime` is how long the stream has been live when you start (Twitch shows it under the player); with it you also get the times in the recording.

| Option | What it does |
| --- | --- |
| `--ratio 4` | How many times the usual chat level counts as a moment. On two busy streams 2.5 (the default) found 10 to 14 an hour, 4 found 4 to 6, 5 found 3 to 4. |
| `--hours 4` | Stops by itself after 4 hours. |
| `--out FOLDER` | Writes the lists somewhere else. |
| `--yt-interval 45` | Seconds between checks of a YouTube chat. |

Twitch works without a login. YouTube (`youtube:@Handle`) needs a free API key; run it once and it tells you how to get one. Kick refuses the connection at the moment.

## /clipper with an AI assistant

Start [OpenCode](https://opencode.ai) (free, has free models) or [Claude Code](https://claude.com/claude-code) **in this folder** and type `/clipper`. There is nothing to install: both find the instructions here by themselves.

```bash
cd clipping-toolkit
opencode
```

It downloads, transcribes, suggests moments, builds clips and writes titles, and keeps track of everything in `notes/progress.md`. Put your channel name and handles in that file (or just tell it) and it will use them. It never presses Publish for you.

In OpenCode, [`opencode.json`](opencode.json) lets it run these tools and write in `notes/` freely. For anything else on your computer it has to ask you first.

## Updating

```bash
git pull
uv sync --upgrade
```

Do this when downloads stop working: sites change often, and the downloader has to keep up.

## If something goes wrong

Run `uv run tools/doctor.py --test` first. Other things that happen:

| Problem | Fix |
| --- | --- |
| `uv`, `git` or `ffmpeg` "not found" right after installing | Close the terminal and open a new one. |
| `no word timings for ep1.mp4` | Run `uv run tools/transcribe.py raw/ep1.mp4` first. |
| `ep1.words.json has no words between ...` | You transcribed another part. Do this part too, with `--from` and `--to`. |
| Part of your text is missing | It had a `$` in double quotes. Use single quotes. |
| Emoji come out as outlines or empty boxes | Caption fonts have no colour emoji. Put emoji in the post's text instead. |
| The captions have wrong words | Use a better model: `uv run tools/transcribe.py raw/ep1.mp4 small.en --from 14:00 --to 15:00`. Or correct the word in the `.words.json` file. |
| A download fails, or is only 360p | `uv sync --upgrade-package yt-dlp`, then try again. |

**Without uv:** `./setup.sh` does the same with your own Python (3.11 or newer). Then write `.venv/bin/python` wherever this page says `uv run`.

## Use it responsibly

Only clip footage you have permission to use. Copyright systems can claim clips for background music alone, and sports, films and TV are the riskiest. A campaign's own rules always come before any default here. Say so when a clip is paid for.

## Related

[`youtube-agent-skill`](https://github.com/Jakeschincariol/youtube-agent-skill) by Jake Schincariol (MIT): eleven Claude skills for scripts, titles, retention and Shorts planning. It goes well with this toolkit and isn't copied here.

## Changing the tools

`uv run python -m unittest discover tests` runs the tests. GitHub runs them on Windows, macOS and Linux for every change, along with the guide's own install commands.
