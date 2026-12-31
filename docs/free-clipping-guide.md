# The Free Clipping Guide

Start clipping short videos (YouTube Shorts, TikTok, Instagram Reels) with **£0 / $0 in tools**. This guide covers what clipping is, which free tools and platforms to use, and two ways to work:

- **Path A: OpenCode + the `/clipper` toolkit.** An AI assistant in your terminal drives the toolkit for you (transcribe, find the moment, cut, caption, package). Best results, least manual work.
- **Path B: free apps only.** No terminal, no AI assistant. Slower, works on a phone or any laptop.

You can mix them: use Path B for editing and Path A's checklists for choosing moments.

> **Read [section 1](#1-be-realistic-first) before anything else.** Most clips get almost no views. That is normal and fixable, but it should shape your plans.

**Contents**
1. [Be realistic first](#1-be-realistic-first)
2. [How clipping makes money](#2-how-clipping-makes-money)
3. [The free toolbox](#3-the-free-toolbox)
4. [Where to post, and where the jobs are](#4-where-to-post-and-where-the-jobs-are)
5. [Path A: OpenCode + /clipper](#5-path-a-opencode--clipper)
6. [Path B: free apps only](#6-path-b-free-apps-only)
7. [Getting source footage legally](#7-getting-source-footage-legally)
8. [Choosing moments that work](#8-choosing-moments-that-work)
9. [Posting and growing](#9-posting-and-growing)
10. [Risks and scams](#10-risks-and-scams)
11. [Your first week](#11-your-first-week)

---

## 1. Be realistic first

From a real clipping channel's own numbers: out of 17 Shorts, **three got about 90% of all the views**. The other 14 sat between 2 and 25 views. What the three winners had in common: tension, an admission, or a wrong guess with a payoff. The losers were explainers, long stories and clips whose hook was just a label.

What that means for you:

- Expect your first 10 to 20 clips to get little. Judge the **method**, not one clip.
- Volume without quality hurts. Two good clips a day beat ten rushed ones.
- One clip can get 60x its near-identical siblings. A lot of this is the feed's test-audience lottery. Don't over-tune the edit because of one hit or one miss.
- Nobody can promise you earnings. Treat the first month as learning and building an account. Never pay anyone to "unlock" clipping income (see [section 10](#10-risks-and-scams)).

## 2. How clipping makes money

There are three routes. Start with the first, because it needs no existing audience.

| Route | How it works | Bar to start |
| --- | --- | --- |
| **Clipping campaigns** | A creator or brand posts a campaign: "clip this content, we pay $X per 1,000 views". You post clips on your own account and submit the links. | Usually none, but each campaign has strict rules and many have a minimum views per post before they pay. |
| **Platform monetisation** | YouTube Partner Program, TikTok creator programmes, etc. pay a share of ad revenue once you hit their thresholds. | A real audience. YouTube counts *Engaged Views* and has thresholds that change, so read the current "YouTube Partner Program eligibility" page rather than trusting a blog. |
| **Direct deals** | A streamer or creator hires you to clip their content. | A portfolio of clips that performed. Route 1 builds it. |

## 3. The free toolbox

Everything below is free to start. A few have paid upgrades; you don't need them.

| Job | Best free tool | Notes |
| --- | --- | --- |
| **Download source video** | [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) | Command line. Only download what you're allowed to clip ([section 7](#7-getting-source-footage-legally)). |
| **Convert, trim, compress** | [`ffmpeg`](https://ffmpeg.org) | The engine behind almost every tool here. [HandBrake](https://handbrake.fr) is a point-and-click alternative for compressing. |
| **Speech to text (captions, searching a transcript)** | [`faster-whisper`](https://github.com/SYSTRAN/faster-whisper) via this toolkit; or [Buzz](https://github.com/chidiwilliams/buzz) (desktop app, runs Whisper locally) | Runs on your own computer, free, no upload. |
| **Build the finished 9:16 clip automatically** | This toolkit's `clip.py` | Captions, hook, zooms, watermark, end card. See Path A. |
| **Manual video editor (desktop)** | [CapCut desktop](https://www.capcut.com) (easiest), [DaVinci Resolve](https://www.blackmagicdesign.com/products/davinciresolve) (powerful, needs a decent PC), [Kdenlive](https://kdenlive.org) or [Shotcut](https://shotcut.org) (open source, lighter) | CapCut's free tier is the quickest to learn, but some effects, templates and exports sit behind a paywall and that line moves. Check before relying on a feature. |
| **Manual video editor (phone)** | [CapCut](https://www.capcut.com) or [VN](https://www.vlognow.me) | VN has no watermark on its free exports. InShot's free tier adds a watermark. |
| **Find moments with AI** | Free tiers of OpusClip or Vizard | Free tiers are limited (minutes per month, watermarks, caps on export). Good for finding candidate moments in long videos; check the clip yourself. |
| **Finding moments from live chat** | `chatwatch.py` in this toolkit | Logs chat hype spikes during a live stream. |
| **Covers and thumbnails** | [Canva](https://canva.com) free, [Photopea](https://photopea.com) (free, in the browser, Photoshop-like) | |
| **Scheduling posts** | YouTube Studio, TikTok's web uploader and Meta Business Suite all schedule posts for free | |
| **Tracking** | A Google Sheet or a plain `progress.md` | Log every clip: date, platform, hook, link, views after 48 hours. |
| **AI assistant (Path A)** | [OpenCode](https://opencode.ai) with its free models | No credit card. Free model names change, so pick one marked `free` in the model list. |

## 4. Where to post, and where the jobs are

### Platforms to post on
Post the **same 1080x1920 clip** on all three. It costs almost nothing extra.

| Platform | Why | Watch out for |
| --- | --- | --- |
| **YouTube Shorts** | Clearest monetisation path; Shorts keep getting shown for a long time; most clipping campaigns that pay for YouTube views use it. | Reused-content rules ([section 10](#10-risks-and-scams)). A daily upload limit per channel. |
| **TikTok** | Biggest short-form audience, quick feedback. | New posts often show "content under review" for a while. Recheck they went public. |
| **Instagram Reels** | Big reach, good for campaigns that accept it. | instagram.com can show an ads-consent screen; Meta Business Suite's Reels composer works around that. |

Use a **separate account** for clipping (not your personal one) with a generic name ("best clips", "funny moments", "highlights") so you can clip many creators.

### Clipping marketplaces (where campaigns are listed)
Figures below are from vendor and competitor sites (mid-November 2026), not from each platform's own terms. **Read every campaign's rules yourself before cutting anything.**

| Platform | Typical rate per 1,000 views | Things to know |
| --- | --- | --- |
| **Whop "Content Rewards"** | around $1 is common ($0.10 to $3 range) | The biggest list of campaigns, including many that pay for YouTube. Each campaign sets its own minimum payout and rules. Whop takes a fee on payouts. |
| **Vyro** | about $1 to $2.50 | Often needs around 5,000 views *per post* to pay, which is a high bar for a new account. Payouts after the campaign ends. |
| **Clipping.io** | about $1 to $3 | Per-campaign limits. Check the live boards. |
| **Klippify** | advertised around $1, live campaigns varied | TikTok and Instagram only (no YouTube). KYC and a minimum withdrawal apply. |
| **Promote.fun** | about $0.20 to $2.25 | Rates vary a lot. |

**Golden rule: never pay to join.** If a "campaign" or "course" asks for money up front, skip it.

How to pick a campaign (in order): rate per 1,000 views, **times the views your account actually gets** (not what you hope for); minimum payout; budget left; how many other clippers there are; how strict the rules are; how good the source footage is; copyright risk; effort per clip. Drop any campaign where earnings per hour of work are poor.

Typical hard rules where **failing one means $0**: a required audience split (e.g. 40% of viewers from US, Canada and the UK), a minimum likes-plus-comments ratio, no AI video or AI voice, a supplied watermark you must show for the whole clip, an approved closing line in the caption, a minimum view count, and "only this one episode".

## 5. Path A: OpenCode + /clipper

OpenCode is a free, open-source AI assistant that lives in your terminal. The `/clipper` command loads a full clip-channel operating manual into it (selection rules, quality checklist, posting routine, analytics). You then say things like *"transcribe raw/ep1.mp4 and find me three clips with an argument in them"* and it runs the tools.

You need a computer (Windows 10/11, macOS or Linux) with about 5 GB of free disk. A GPU is not needed.

### 5.1 Open a terminal
- **Windows:** press the Windows key, type `PowerShell`, press Enter. (Windows Terminal also works.)
- **macOS:** open **Terminal** from Applications > Utilities.
- **Linux:** open your terminal app.

Every command below is typed or pasted into this window and run with Enter.

### 5.2 Install the basics: Git, Python, ffmpeg, yt-dlp, Node.js

**Windows (PowerShell):**
```powershell
winget install -e --id Git.Git
winget install -e --id Python.Python.3.12
winget install -e --id Gyan.FFmpeg
winget install -e --id yt-dlp.yt-dlp
winget install -e --id OpenJS.NodeJS.LTS
```
**Close PowerShell and open a new one** (so it sees the new programs), then check:
```powershell
git --version
python --version
ffmpeg -version
yt-dlp --version
node --version
```
Each should print a version. If `python` opens the Microsoft Store instead, install Python from <https://python.org/downloads> and tick **"Add python.exe to PATH"** in the installer.

**macOS** (needs [Homebrew](https://brew.sh)):
```bash
brew install git python ffmpeg yt-dlp node
```

**Debian / Ubuntu / Mint:**
```bash
sudo apt update && sudo apt install -y git python3 python3-venv ffmpeg nodejs npm
pip install --user yt-dlp
```
**Arch / CachyOS:** `sudo pacman -S git python ffmpeg yt-dlp nodejs npm`

### 5.3 Install OpenCode
Pick one:

```bash
# macOS / Linux / WSL
curl -fsSL https://opencode.ai/install | bash
```
```powershell
# Windows (works anywhere Node.js is installed)
npm install -g opencode-ai
```
Open a **new** terminal and check: `opencode --version`.

> **Want a fuller beginner setup on Windows?** The author's [OpenCode starter kit for Windows](https://github.com/DesolateMartial553/opencode-starter-windows) installs OpenCode plus a pile of extra skills and agents with one line. It's optional. For clipping, only the steps in this guide are needed, and this toolkit's `clip.py` is newer than the copy inside that kit, so use the toolkit below.

### 5.4 Get a free model
OpenCode ships with free models that need **no account and no key**.

1. Start it once: `opencode`
2. Type `/models` and press Enter.
3. Pick any model whose name ends in **`-free`** (for example `opencode/...-free`). The list changes over time; any free one works to start.
4. Quit with `Ctrl+C` (or type `/exit`).

For stronger models, `opencode auth login` lets you add a provider. Google's Gemini API and OpenRouter both have free tiers (<https://aistudio.google.com/apikey>, <https://openrouter.ai/keys>). Free models can be slower or less smart; if one stalls, switch with `/models`.

### 5.5 Get the toolkit
```bash
git clone https://github.com/DesolateMartial553/clipping-toolkit.git
cd clipping-toolkit
```

**Linux / macOS / WSL:**
```bash
./setup.sh
```
This checks your programs, creates a Python virtual environment in `.venv/` and installs the transcriber. It also makes the `raw/` and `clips/` folders.

**Windows (PowerShell)**, from inside the `clipping-toolkit` folder:
```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
mkdir raw, clips
```
From here on, **replace `.venv/bin/python` with `.venv\Scripts\python`** in any command you read. (`cut.sh` is a bash script and won't run in PowerShell; you don't need it, `clip.py` does the same job better.)

### 5.6 Install `/clipper`
From inside the `clipping-toolkit` folder.

**Linux / macOS / WSL:**
```bash
./install-skill.sh
```
**Windows (PowerShell):**
```powershell
$cfg = "$env:USERPROFILE\.config\opencode"
New-Item -ItemType Directory -Force "$cfg\skills\clipper", "$cfg\commands" | Out-Null
Copy-Item claude-skill\clipper\SKILL.md "$cfg\skills\clipper\SKILL.md" -Force
Copy-Item opencode\commands\clipper.md "$cfg\commands\clipper.md" -Force
```
That puts the skill (the manual) and the `/clipper` command in OpenCode's config folder. If you use Claude Code instead of OpenCode, `./install-skill.sh` also installs it to `~/.claude/skills/clipper/`.

Then **open the skill file and edit the first few lines** with your own brand name, handles and channel ID (or just tell the assistant in your first message).

### 5.7 Your first clip, with the assistant
Always start OpenCode from inside the toolkit folder so it can see `tools/`, `raw/` and `clips/`:
```bash
cd clipping-toolkit
opencode
```
Then type `/clipper` and press Enter. It will read (or create) `notes/progress.md`, give you a short status and offer a next step.

1. **Get a source** (one you're allowed to use):
   *"Download https://www.youtube.com/watch?v=VIDEO_ID into raw/ with yt-dlp."*
   If you only get a low-quality file, ask it to use your browser cookies (`--cookies-from-browser chrome`). That is what the manual steps below do.
2. **Transcribe:** *"Transcribe raw/<file>.mp4 in 5-minute pieces."*
   Transcribing a whole long video in one go can run out of memory on a weak laptop, so it does it in windows.
3. **Find moments:** *"Search the transcript for 3 moments that pass the clip selection filter, with start and end times and a hook for each."*
4. **Preview:** *"Build a --draft preview of moment 1."* A draft renders at a quarter of the size in seconds.
5. **Final render:** *"Looks good. Render the final, with loudness normalised."*
6. **Package:** *"Write a title under 60 characters, a caption that asks a question, and three hashtags."*
7. **Post it yourself.** The assistant stages things; **you** click Publish. That is deliberate.
8. **Log it:** it updates `notes/progress.md` for you.

### 5.8 The same thing by hand (no assistant)
Everything the assistant does is just these commands, so you can always run them yourself:
```bash
# 1. download
yt-dlp -o "raw/%(title)s.%(ext)s" "https://www.youtube.com/watch?v=VIDEO_ID"

# 2. transcribe (writes video.segments.txt, video.words.json, video.srt next to the video)
.venv/bin/python tools/transcribe.py raw/video.mp4

# 3. read raw/video.segments.txt, pick START and END in seconds, then preview
.venv/bin/python tools/clip.py raw/video.mp4 858 884 clips/test.mp4 \
  --words raw/video.words.json --hook "He thought it was Turkey" --draft

# 4. final render
.venv/bin/python tools/clip.py raw/video.mp4 858 884 clips/final.mp4 \
  --words raw/video.words.json --hook "He thought it was Turkey" \
  --tag "STREAMER x GUEST" --watermark "@YourChannel" \
  --loudnorm --cta "Who's right? Comment"
```
On Windows, put the whole command on one line (PowerShell's line-continuation character is a backtick, not `\`), and use `.venv\Scripts\python`.

Every option is explained in the [README](../README.md#clippy-the-main-clip-builder).

### 5.9 Troubleshooting
| Problem | Fix |
| --- | --- |
| `ffmpeg` / `yt-dlp` / `python` "not found" | Close the terminal and open a new one. If it still fails, the install didn't finish; rerun the install line. |
| `opencode` "not found" | New terminal. If it still fails, run `npm install -g opencode-ai` again, or on Windows check that `%AppData%\npm` is on your PATH. |
| `/clipper` isn't listed | Re-run step 5.6 and restart OpenCode. The command file must be at `~/.config/opencode/commands/clipper.md`. |
| Free model is slow, loops or refuses | `/models` and pick a different `-free` model. Keep tasks small and specific. |
| Transcribing freezes or crashes the computer | Cut the video into pieces first: `ffmpeg -ss 0 -t 300 -i in.mp4 -c copy part1.mp4` (5-minute pieces), then transcribe each. Or use the `tiny.en` model: `tools/transcribe.py file tiny.en`. |
| Captions show as empty boxes | You used an emoji. Remove it. Or pick another font: `--font "Arial"`. |
| Caption font looks wrong on Windows/macOS | Pass `--font "Arial"` (or set the `CLIP_FONT` environment variable). |
| YouTube download is only 360p | Use `--extractor-args "youtube:player_client=tv_embedded" --cookies-from-browser chrome`. |
| Upload says "daily limit reached" | Each platform limits uploads per day. Wait 24 hours or verify the account yourself. Don't batch-upload ten at once. |

## 6. Path B: free apps only

No terminal, no AI assistant. Works on a phone or any laptop.

### B1. Desktop workflow (Windows, macOS, Linux)
1. **Download the source** with `yt-dlp` (one command) or an app front end. If you can't use the terminal, a browser extension or a reputable downloader site works, but only for sources you're allowed to use.
2. **Watch and take notes.** Write down timestamps of moments with an argument, a number or take, an admission, or a wrong guess with a payoff ([section 8](#8-choosing-moments-that-work)). Faster: paste a transcript into a free AI chat and ask it to list quotable moments. To get a transcript: YouTube's own transcript (video description > "Show transcript") or Buzz.
3. **Edit in CapCut desktop** (or DaVinci Resolve / Kdenlive if you want fully free with no paywalled features):
   - New project, ratio **9:16**.
   - Drag the source in. Put the full 16:9 video in the middle and a **blurred, zoomed copy** behind it (duplicate the clip, scale to fill, add Blur). Or crop to fill if the subject is centred.
   - Trim to the 15 to 30 second moment. Cut dead air inside it.
   - **Auto captions**, then fix the spelling by hand. Make them big, centred in the lower-middle, and highlight the key word.
   - Add a **hook text** in the first 2 seconds, and a small **creator tag** ("STREAMER x GUEST").
   - Add a **small watermark** with your handle, bottom-right, low opacity.
   - Add a final line that asks a question ("Who's right?").
   - Export **1080x1920, 30 fps**, MP4.
4. **Check on your phone** before posting. Watch it muted: do the captions carry it?
5. **Upload** to YouTube Shorts, TikTok and Reels ([section 9](#9-posting-and-growing)).

### B2. Phone-only workflow (Android / iPhone)
1. Source: screen-record or use a downloader app **only if the source permits it**. Many campaigns hand you a source link or a Drive folder.
2. Edit in **CapCut** or **VN**: new project, 9:16, import, trim, **auto captions**, hook text, small watermark. VN exports without a watermark on the free tier.
3. Export 1080p, post from the platform's app.
4. Schedule posts in each app so you can batch your edits and post at the best times.

### B3. Let a free AI find the moments
OpusClip and Vizard (free tiers) take a long video link and propose clips with captions. They save time finding moments, but:
- Free tiers are capped and may watermark. Check the current limits.
- Their picks are often generic. Run each pick through the [selection filter](#8-choosing-moments-that-work).
- Their auto captions have mistakes. Proofread.
- Automated output across many accounts looks the same and can trigger reduced reach. Make each clip your own with a real hook and tighter trim.

### B4. Free tools cheat-sheet by device
| You have | Use |
| --- | --- |
| Windows PC, weak | CapCut desktop, Clipchamp (built into Windows), Shotcut |
| Windows/Mac PC, decent | DaVinci Resolve + Buzz for transcripts |
| Linux | Kdenlive + Buzz, or Path A |
| iPhone / Android | CapCut or VN |
| Only a school Chromebook | CapCut web editor in the browser |

## 7. Getting source footage legally

Only clip footage you have permission to use:
- **A clipping campaign's own source** (the brief links the allowed episodes or streams).
- **Written permission** from the creator (a DM or email is enough; save a screenshot).
- **Creative Commons** videos (YouTube's search filter: Features > Creative Commons) when you credit the creator.
- Your own footage.

Be careful with: movies and TV, music (even playing in the background), and big-network sports. They have the highest copyright risk (see [section 10](#10-risks-and-scams)). Never pretend to be the original creator.

## 8. Choosing moments that work

Before cutting, ask: **does this moment have at least one of these?**
1. **An argument or disagreement** between two people ("who's right?"). It drives comments.
2. **A take or a number** said outright, which someone could disagree with.
3. **A vulnerable or contrarian admission** ("I'm still scared of falling off").
4. **A wrong guess with a payoff** ("He thought Turkey... it's the USA").

Skip pure explanations, long stories, "here's how X works", and anything where the hook is only a label.

**Hooks and titles**
- The hook is a **gap or an admission, never a label**. "He admits..." beats "The #9 best travel spot".
- Titles: hook first, under about 60 characters.
- The hook must be supported by what's actually said.

**Quality bar** (every clip)
- 15 to 30 seconds. Viewers drop off whatever the length, so shorter wins unless the payoff is at the end.
- Cut dead air inside the clip, not just the ends.
- End on the payoff and stop. Never mid-sentence.
- A creator tag in the first second.
- Big, readable, **correctly spelled** captions.
- Even loudness (about -14 LUFS).
- End on a **question** ("Who's right? Comment"), not "follow for more".
- No emoji in burned-in text (they can render as boxes).
- On gaming footage, check the HUD and face cam survive the vertical crop.

More detail: [`clip-playbook.md`](clip-playbook.md).

## 9. Posting and growing

1. **Post 1 to 2 clips a day** per platform, not ten. Several at once split the small test audience the feed gives each new clip across your weaker clips.
2. **Post in your audience's evening.** For a US/Canada/UK audience that is roughly 12pm to 9pm US Eastern (5pm to 2am UK).
3. **Pin a comment that asks an opinion question** and **reply to every comment in the first hour.** Comments are the cheapest growth lever you have.
4. **Cross-post** the same clip to all three platforms. Make a compressed copy per platform if needed. Don't re-edit for each unless a campaign says so.
5. **Never reuse another clipper's clip.** Cut your own.
6. **Log it.** Date, platform, hook, link, views at 48 hours and 7 days.
7. **Weekly review:** look at views, average view duration and engaged views per clip, plus where viewers live. Which hook type worked? Do more of that. Treat it as small-sample guesswork, not law.
8. **Each platform has its own daily upload cap**, so a big batch can use it up.

## 10. Risks and scams

- **Reused content.** Since October 2026 YouTube reduces recommendation reach for Shorts that reuse others' footage without original transformation. Captions, hook cards, zooms and watermarks are overlays and may not count as transformation. What does help: your own voice or a clear point of view, reaction or commentary, a distinctive edit. If a run of clips gets single-digit views, this may be why.
- **Content ID.** Audio fingerprinting with no fair-use weighing. Background music (stream music, game soundtracks, bar ambience) can trigger a claim. A claim alone isn't a strike; a manual takedown is. Three strikes in 90 days can end a channel. Sports and TV are the highest risk.
- **Paid-promotion rules.** Posting clips for pay is advertising in many countries (UK ASA, US FTC). Follow each campaign's disclosure rules (usually its hashtag) and your country's rules.
- **AI voices and video.** Many campaigns ban them. Check before adding any.
- **Scams.** Never pay to join a campaign, a "clipping agency", a course that promises income, or a "verification fee". Never give out your password, a login code or your Google/TikTok account access to anyone. Real payout platforms ask for identity verification (KYC) inside their own site, not through random DMs.
- **Don't impersonate the creator.** Always make clear whose content it is.
- **Account safety.** Keep clipping accounts separate from personal ones. Use two-factor login.

## 11. Your first week

- [ ] **Day 1:** pick your path. Path A: do 5.2 to 5.6. Path B: install CapCut/VN. Make the three accounts (YouTube Shorts, TikTok, Instagram) with one generic name, a clean profile picture and a short bio.
- [ ] **Day 2:** read 2 campaign briefs on Whop Content Rewards (join only free ones). Write down the rules. Pick one with simple rules and footage you can use.
- [ ] **Day 3:** make **3 clips** using the selection filter. Don't post yet. Watch them muted on your phone.
- [ ] **Day 4:** post 1 to 2 clips. Pin a question comment, reply to everything.
- [ ] **Day 5 to 6:** post 1 to 2 more per day. Start a tracking sheet.
- [ ] **Day 7:** weekly review. Which hook worked? What would you change? Decide: keep this campaign or look for another.

After the first week, aim for a steady 1 to 2 clips a day per platform, and review weekly. Consistent small improvements beat chasing one viral clip.
