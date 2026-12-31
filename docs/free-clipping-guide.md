# The Free Clipping Guide

How to start clipping videos for YouTube Shorts, TikTok and Instagram Reels without paying for anything. It starts from zero: no editing experience, no paid apps, no followers.

There are two routes, and you can switch or mix them whenever you like:

- **Route A: the toolkit with a free AI assistant.** For a Windows, Mac or Linux computer. You say what you want, the assistant finds moments and builds the clips.
- **Route B: free apps only.** For a phone, a Chromebook, or if you don't want to touch a terminal.

The facts here were checked on 31 December 2026, and [section 13](#13-where-the-facts-come-from) lists the sources. Rules, prices and free plans change, so check the page itself before you rely on a number.

**Contents**

1. [Read this first](#1-read-this-first)
2. [How clipping makes money](#2-how-clipping-makes-money)
3. [Add something of your own, or few people will see it](#3-add-something-of-your-own-or-few-people-will-see-it)
4. [Route A: the toolkit with a free AI assistant](#4-route-a-the-toolkit-with-a-free-ai-assistant)
5. [Route B: free apps only](#5-route-b-free-apps-only)
6. [Set up your accounts](#6-set-up-your-accounts)
7. [Find a campaign](#7-find-a-campaign)
8. [Use footage you're allowed to use](#8-use-footage-youre-allowed-to-use)
9. [Choose moments people watch](#9-choose-moments-people-watch)
10. [Post, then learn from the numbers](#10-post-then-learn-from-the-numbers)
11. [Stay out of trouble](#11-stay-out-of-trouble)
12. [Your first week](#12-your-first-week)
13. [Where the facts come from](#13-where-the-facts-come-from)

---

## 1. Read this first

**Clipping** is cutting the best 15 to 60 seconds out of a long video or stream and posting it as a vertical video. Creators and brands pay people to do it because it brings them viewers.

**Most clips get very few views.** On one small channel, 3 of the first 17 Shorts got about 90% of all the views, and most of the others stayed under 25. That is normal. Treat your first 20 clips as practice.

**The money is small at first.** At $1 per 1,000 views, a clip with 1,000 views earns $1. It adds up only when one clip takes off, or when you post good clips steadily for months.

**Your age matters.** The platforms want you to be at least 13. Most paid campaigns want 18: Content Rewards, one of the biggest places to find them, makes no exception even with a parent's permission. Klippify takes people from 13 if a parent or guardian agrees. If you're too young to be paid, you can still learn all of this and build up an account.

**It never costs money to start.** If anyone asks you to pay to join, to "unlock" payouts or to get verified, it's a scam.

## 2. How clipping makes money

| Way | What you need | What it pays |
| --- | --- | --- |
| **Campaigns.** A creator or brand offers money per 1,000 views. You post clips on your own accounts and send in the links. | An account on YouTube, TikTok or Instagram. Often no followers. Usually 18+. | The ones checked for this guide mostly paid $0.50 to $3 per 1,000 views, after a minimum number of views. |
| **The platforms themselves.** A share of the ad money. | A big audience and original videos (see below). | Changes every month. |
| **Working for one creator.** | Good clips to show them. | Whatever you agree. |

**Start with campaigns.** The platforms' own programmes are out of reach for a new account:

| Platform | What it asks for |
| --- | --- |
| **YouTube**, for tips and memberships | 500 subscribers, 3 public uploads in 90 days, and either 3,000 watch hours in a year or 3 million Shorts views in 90 days |
| **YouTube**, for ad money | 1,000 subscribers, and either 4,000 watch hours in a year or 10 million Shorts views in 90 days. **From 1 February 2027 that becomes 8,000 hours or 20 million Shorts views.** |
| **TikTok** Creator Rewards | 18+, 10,000 followers, 100,000 views in 30 days, and videos of at least a minute that are your own work. Clips of other people don't fit. |

## 3. Add something of your own, or few people will see it

This is the biggest change of 2026, and most clipping advice online is older than it.

- **YouTube**, since 1 October 2026, shows Shorts to fewer people if they reuse someone else's video "without adding anything of your own". It counts "your own original commentary, unique edits, or storytelling". It doesn't count "minor technical edits or template-based changes".
- **Instagram**, since 30 April 2026, stops recommending your account if too many of your posts from the last 30 days are unoriginal. Captions, borders, watermarks, speed changes and crediting the creator don't count as original. A voice-over, a storyline, or text that adds information does.

So a clip with only captions and zooms is now the weakest kind. **Add at least one of these to every clip:**

1. **Your voice.** Five to ten seconds is enough: what's about to happen, why it matters, or why you disagree. Your phone's voice recorder will do.
2. **A fact the viewer doesn't have.** "He says 2019. It was 2021."
3. **A side.** Put your opinion on the screen and invite people to argue with it.
4. **A comparison.** What someone said in January next to what they say now.
5. **Your reaction**, on camera.

Some campaigns forbid added sound or changes to the footage. Then follow the campaign, and expect less reach from the apps. On Instagram, **Settings > Account Status** shows whether your account is still being recommended.

---

## 4. Route A: the toolkit with a free AI assistant

**What you need:** a computer with Windows 10 or 11, macOS or Linux, about 10 GB of free space, and internet. No graphics card. On a cheap two-core laptop, an hour of video takes about 17 minutes to turn into text, and a 25-second clip takes about 45 seconds to build.

You'll work in a **terminal**: a window where you type commands.

- **Windows:** press the Windows key, type `PowerShell`, press Enter.
- **Mac:** press Cmd+Space, type `Terminal`, press Enter.
- **Linux:** open the app called Terminal or Console.

Copy a command from here, paste it (Ctrl+V, on a Mac Cmd+V, in many Linux terminals Ctrl+Shift+V), press Enter, and wait until it's done before the next one.

If it asks for your password, type it and press Enter. Nothing shows up while you type; that's normal. If it asks anything else, press Enter to accept what it suggests. If Windows opens a window that asks whether an app may make changes to your device, click **Yes**.

### Step 1: install four things

**Git** fetches the toolkit, **ffmpeg** does the cutting and drawing, **uv** takes care of Python and everything else, and **OpenCode** is the AI assistant.

**Windows**

<!-- test: windows -->
```powershell
winget install -e --id Git.Git -s winget
winget install -e --id Gyan.FFmpeg -s winget
winget install -e --id astral-sh.uv -s winget
winget install -e --id Anomaly.OpenCode -s winget
```

If Windows doesn't know `winget`, install **App Installer** from the Microsoft Store and try again.

**Mac with an Apple chip**

That's an M1 or newer (most Macs since the end of 2020). Not sure? Click the Apple logo at the top left, then **About This Mac**. If it says **Intel**, use the next block.

The same window shows your macOS version. If it's older than 15, update it first (free): Homebrew has nothing ready-made for older versions and would spend hours building everything.

Then you need [Homebrew](https://brew.sh): copy the one command from its front page. When it finishes it shows a few "Next steps" commands; run those too. After that:

<!-- test: macos -->
```bash
brew install git ffmpeg-full uv
curl -fsSL https://opencode.ai/v2/install | bash
```

It has to be `ffmpeg-full`. The normal `ffmpeg` from Homebrew can't draw captions.

**Mac with an Intel processor**

You need macOS 13 or newer. Don't use Homebrew on these Macs: it has nothing ready-made for them any more.

<!-- test: intel-mac -->
```bash
curl -fsSL https://pixi.sh/install.sh | sh
~/.pixi/bin/pixi global install git ffmpeg
curl -LsSf https://astral.sh/uv/install.sh | sh
curl -fsSL https://opencode.ai/v2/install | bash
```

**Ubuntu, Debian or Linux Mint**

<!-- test: debian -->
```bash
sudo apt update && sudo apt install -y git curl ffmpeg fonts-dejavu-core
curl -LsSf https://astral.sh/uv/install.sh | sh
curl -fsSL https://opencode.ai/v2/install | bash
```

**Fedora**

<!-- test: fedora -->
```bash
sudo dnf install -y https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm
sudo dnf install -y --allowerasing git ffmpeg uv dejavu-sans-fonts
curl -fsSL https://opencode.ai/v2/install | bash
```

**Arch, CachyOS or Manjaro**

<!-- test: arch -->
```bash
sudo pacman -S --needed git ffmpeg uv ttf-dejavu
curl -fsSL https://opencode.ai/v2/install | bash
```

**Now close the terminal and open a new one.** Otherwise it doesn't know the new programs yet.

### Step 2: get the toolkit and check it

```bash
git clone https://github.com/DesolateMartial553/clipping-toolkit.git
cd clipping-toolkit
uv run tools/doctor.py --test
```

The last command downloads the rest (about 500 MB, only this first time), checks everything and builds a small test clip. You want a list of lines that start with `ok` and then **"Everything needed is here."** If a line says `FIX`, do what it says below it and run the command again. Lines that say `note` are only for your information.

You now have a folder called `clipping-toolkit` in your home folder. To see it, type `explorer .` on Windows, `open .` on a Mac, or `xdg-open .` on Linux. Three folders inside it matter, and they appear when they're needed:

| Folder | What goes in it |
| --- | --- |
| `raw` | the long videos |
| `clips` | your finished clips |
| `notes` | your list of campaigns, clips and results |

All three stay on your computer. Nothing is uploaded.

### Step 3: start the assistant

Always start it inside the toolkit folder. In a new terminal that means:

```bash
cd clipping-toolkit
opencode
```

1. Type `/models`, press Enter, and pick one marked **Free**. You need no account and no card. Good ones right now are **DeepSeek V4.1 Flash** and **Hy4.1 flash**: both made correct clips when we tested them (31 December 2026), and neither keeps what you type. Several of the other free ones may use it for training. The list changes often.
2. Type `/clipper` and press Enter. That loads the clipping instructions. It answers with a short status and asks what to do.

Tell it your channel name and handles once. It saves them in `notes/progress.md`.

| Key or command | What it does |
| --- | --- |
| Esc | Stops what it's doing |
| `/new` | Starts a fresh chat. Do this for every new video: free models get muddled in long chats. Then type `/clipper` again. |
| `/undo` | Takes back the last step |
| `/sessions` | Goes back to an earlier chat |
| Ctrl+C | Closes it |

The assistant can use the clipping tools freely. For anything else on your computer it asks first. Read what it wants to do. If you don't understand it, say no and ask what the command does. Never paste passwords or login codes into it.

### Step 4: make your first clip

Type these one at a time, with your own video and names. Wait for each to finish.

1. *Download "https://www.youtube.com/watch?v=VIDEO_ID" as ep1.* It has to be a video you're [allowed to use](#8-use-footage-youre-allowed-to-use). If a campaign gives you a file, put it in the `raw` folder yourself and tell the assistant its name.
2. *Transcribe it.* An hour of video takes 5 to 20 minutes. The first time it also downloads the speech model (about 150 MB).
3. *Find the 5 best moments. For each one give me the start, the end, the exact words and a hook.*
4. **Check them yourself.** Open the video at those times. Free models sometimes make up quotes. If the words aren't in `raw/ep1.segments.txt`, the moment isn't real.
5. *Make a draft of number 2.* Watch it in the `clips` folder.
6. *Start 2 seconds later and change the hook to "He was sure it was Italy".* Repeat until it's right.
7. *Now the final version, with my watermark and even loudness.*
8. *Write a title under 60 characters and a caption that ends with a question.*
9. **You upload it.** The assistant never publishes for you.
10. *Log it: posted on YouTube today, this is the link: ...*

**Very long stream?** Say *"Download only the sound first"*, let it find the moments, then have it download only those parts of the video.

**Clipping someone who is live right now?** *"Watch the chat of twitch.tv/NAME for the next 3 hours, the stream has been going for 1 hour 32 minutes."* It writes down when the chat goes wild.

### Step 5: add your voice

This is what makes the clip yours ([section 3](#3-add-something-of-your-own-or-few-people-will-see-it)).

1. Record 5 to 10 seconds with your phone's voice recorder, in a quiet room, close to the phone.
2. Send the file to your computer (email, Google Drive, a cable, or the free app [LocalSend](https://localsend.org)) and put it in the `raw` folder.
3. *Build it again with my voice from raw/me1.m4a at the start.*

The clip gets quieter while you speak and comes back when you stop.

### The same thing without the assistant

The assistant only types commands, and you can type them too:

```bash
uv run tools/get.py "https://www.youtube.com/watch?v=VIDEO_ID" ep1
uv run tools/transcribe.py raw/ep1.mp4
uv run tools/clip.py raw/ep1.mp4 14:18 14:44 clips/ep1-paris.mp4 --hook "He was sure it was Italy" --draft
uv run tools/clip.py raw/ep1.mp4 14:18 14:44 clips/ep1-paris.mp4 --hook "He was sure it was Italy" --tag "STREAMER x GUEST" --watermark "@YourChannel" --voice raw/me1.m4a --cta "Would you have got it?" --loudnorm
```

After the second one, open `raw/ep1.segments.txt` and look for your moment. Its times can go straight into the third. Every option is in the [README](../README.md#clippy-build-the-clip).

### When something goes wrong

Run `uv run tools/doctor.py --test` first: it finds most problems and tells you the fix. You can also paste the error into the assistant.

| Problem | Fix |
| --- | --- |
| `git`, `uv`, `ffmpeg` or `opencode` "not found" or "not recognized" | Close the terminal and open a new one. Still there? Run that install line again. |
| "No such file or directory" for `tools/...` | You're not in the toolkit folder. Type `cd clipping-toolkit`. |
| `/clipper` isn't in the list | Start `opencode` inside the toolkit folder and give it a few seconds. If it's still missing, close it, run `opencode reload`, and start it again. |
| The assistant is slow, repeats itself or gets confused | `/new`, then `/clipper`. If that doesn't help, pick another free model with `/models`. |
| Part of your text is missing in the clip | It had a `$` in it. In your own commands, put that text in single quotes: `'He lost $500'`. |
| A download fails or looks blurry | `uv sync --upgrade-package yt-dlp`, then try again. |
| The video needs a login | Add `--cookies firefox` (log in with Firefox first). On Windows, Chrome and Edge usually don't work for this. Sites can ban accounts that download a lot, so only do it when you have to, and not with your main account. |
| Wrong words in the captions | Ask for the `small.en` model for that part. It's slower and makes fewer mistakes. |
| Emoji show up as outlines or boxes | Leave them out of the video and put them in the post's text. |

**To update everything:** `git pull`, then `uv sync --upgrade`, then `opencode upgrade`.

---

## 5. Route B: free apps only

### Which app

| You have | Use | Free captions | Watermark |
| --- | --- | --- | --- |
| **iPhone or Android** | **Edits**, by Instagram | Yes | No |
| **Windows PC, Mac or Chromebook** | **Clipchamp**, by Microsoft: an app on Windows, [app.clipchamp.com](https://app.clipchamp.com) in Chrome or Edge on the others | Yes | No, up to 1080p. Stay away from items marked premium. |
| **Linux**, or a computer without good internet | **[Shotcut](https://shotcut.org)** | Yes: **View > Subtitles**, then **Detect speech** | No |

**YouTube Create** (phone, some countries) is a good second choice. **CapCut** is popular, but its automatic captions now need the paid plan. **OpusClip** and **Vizard** find moments for you, but their free plans are only good for a try: OpusClip adds a watermark and deletes exports after 3 days, Vizard stops at 720p and 60 credits a month.

### Find the moment without watching everything

1. Open the video on YouTube on a computer. In the description, click **Show transcript**.
2. Select all of it, copy it, and paste it into any free AI chat (ChatGPT, Gemini, Claude), with this:

> This is a transcript with times. Find the 5 best moments for a 15 to 40 second clip. Each needs an argument, a bold opinion or number, an honest admission, or a wrong guess with a payoff. For each, give the start and end time, the exact words, and a hook of at most 8 words. Only use words that are really in the transcript.

3. **Check every one in the video.** AI chats make up quotes and times.

### Edit it

The steps are the same in every app:

1. Get the video file from the campaign or the creator ([section 8](#8-use-footage-youre-allowed-to-use)).
2. Start a project in **9:16** (vertical) and put the video in.
3. **Cut to the moment.** Start at the first interesting word. Cut out pauses. Stop right after the payoff.
4. **Fill the frame.** If the video is wide, keep all of it in the middle with a blurred copy behind it (Clipchamp calls this **blur fill**), or zoom in on the person who talks.
5. **Turn on automatic captions**, then read them all and fix the mistakes, names above all. Make them big and put them a little below the middle.
6. **Add the hook**: one line of large text for the first 2 seconds.
7. **Record your voice** over the start: 5 to 10 seconds. This is what makes it yours.
8. Add your @handle, small. Keep all text out of the top, the bottom third and the right edge: the apps put their buttons there.
9. Export at **1080p**. Watch it once on a phone without sound. Do you still get it?

---

## 6. Set up your accounts

- **Make separate accounts for clipping**, not your personal ones: YouTube, TikTok and Instagram. The same name, picture and short bio on all three.
- **Pick one subject** (one game, one kind of podcast, one creator) and stay with it. The apps learn who to show you to, and campaigns want accounts that fit.
- Turn on **two-factor login** everywhere.
- Don't look like the creator you clip. No copied name or profile picture. "Clips of X, fan page" is fine if the campaign agrees.
- Post a few normal clips before you apply to campaigns. Many look at your account first.

## 7. Find a campaign

| Where | Posts on | Good to know |
| --- | --- | --- |
| **[Content Rewards](https://contentrewards.com)** (used to be part of Whop, which still handles the payments) | YouTube, TikTok, Instagram; each campaign chooses | 18+, no exceptions. **Send in your link within 30 minutes of posting.** One campaign per post. Takes 10% on most campaigns. An approved clip pays about every 10 days, usually for 30 days. You can withdraw from $10, after an ID check. |
| **[Klippify](https://klippify.com)** | TikTok and Instagram only | From 13 with a guardian's consent. Pays out from $20. |
| **[Vyro](https://vyro.com)** | Each campaign chooses | Other sites say most campaigns need about 5,000 views on a clip before it pays. That's a lot for a new account. |

There are others, such as Clipping.io, Promote.fun and Vues. They weren't checked for this guide, so read their terms first.

**How to choose one.** Take the pay per 1,000 views, and multiply it by the views your clips really get. A $3 campaign that needs 10,000 views pays you nothing if your clips get 800. Then look at:

- the smallest number of views that pays, and the most one clip can earn
- how much of the budget is left
- how many people already clip it
- whether there's plenty of good footage
- the rules

**Rules that often mean $0 if you break one:** viewers from the wrong country, too few likes and comments for the views, a missing watermark or hashtag, AI voices, footage from the wrong source, sending the link too late, and changing or deleting the post afterwards.

**Routine for every paid post:**

1. Open the campaign's page and read the rules again.
2. Say that it's paid (see below).
3. Post it, and check that it's public.
4. Copy the link and send it in straight away.
5. Leave the post alone. Don't edit or delete it.
6. Write it down: date, app, campaign, link.

Approval can take a while. Don't count on money until it's in your account.

**Say that it's paid.** The law asks for it in many countries, and so do the platforms and most campaigns. In the UK, start with "Ad" or "#ad", where people see it without tapping "more". In the US it has to be clear and easy to notice. Then use the app's own switch as well:

- **YouTube:** in the video's details, **Show more**, then **Paid promotion**.
- **TikTok:** before posting, **More options > Content disclosure and ads > Disclose commercial content**.
- **Content Rewards** wants it at the start of the clip itself. In the toolkit, `--tag "Ad"` does that.

## 8. Use footage you're allowed to use

- **What a campaign gives you.** Use exactly the videos or folder it names, and nothing else.
- **What a creator allowed in writing.** A message is enough. Save a screenshot. Small streamers often say yes, because it helps them.
- **Creative Commons videos.** YouTube's search filters can show only these. Credit the creator.
- **Your own videos and streams.**

"No copyright intended" and "credit to the owner" don't give you any rights. The riskiest things to clip are films, TV, music and big sports.

Asking a creator can be this short:

> Hi! I'd like to post short clips of your streams on my page [name]. I'll tag you in every one, and take down anything you don't like. Is that OK?

## 9. Choose moments people watch

Cut a moment only if it has at least one of these:

| It has | Example |
| --- | --- |
| **An argument.** People pick a side in the comments. | Two guests who can't agree on what's fair |
| **A bold opinion or number** | "Nobody under 25 should buy a car" |
| **An honest admission** | "I'm still scared of losing it all" |
| **A wrong guess with a payoff** | He's sure it's Italy. It's France. |

Leave out explanations, long stories, and anything you'd have to introduce first.

**The hook** is the text (and your voice) in the first 2 seconds. It should open a question, not describe the video.

| Weak | Better |
| --- | --- |
| "Geoguessr highlights #9" | "He was sure it was Italy" |
| "Interview with a millionaire" | "He admits what still scares him" |
| "You will NEVER guess this" | "Who's right here?" |

The hook has to be true. If the clip doesn't deliver it, people leave, and the app notices.

**Check every clip before you post it:**

- [ ] It starts in the middle of something, not with "so, anyway"
- [ ] It's 15 to 40 seconds long, with the pauses cut out
- [ ] It stops right after the payoff, never in the middle of a sentence
- [ ] It has something of yours in it: voice, fact, opinion
- [ ] The captions are big and correct, names included
- [ ] No text is hidden behind the app's buttons
- [ ] It makes sense without sound
- [ ] The campaign's rules are all met

More detail is in the [clip playbook](clip-playbook.md).

## 10. Post, then learn from the numbers

- **One or two good clips a day**, on each app. Ten at once compete with each other.
- **Post when your viewers are awake.** For the US, Canada and the UK together, that's about 5pm to 2am UK time (noon to 9pm New York).
- **Use the same clip on all three apps**, unless a campaign says otherwise. Post it separately on each. Don't share a TikTok download with its logo to the others.
- **Answer the comments in the first hour**, and pin one with a question.
- **Never post someone else's clip.** Cut your own.

**Once a week**, write down for every clip: views, how many people kept watching instead of swiping away, average watch time, comments, and the countries your viewers are in. Then compare:

- Which kind of moment did best? Make more of those.
- Do people leave in the first 2 seconds? The hook is the problem.
- Do they leave in the middle? It's too long.
- Are most clips stuck at almost no views? Go back to [section 3](#3-add-something-of-your-own-or-few-people-will-see-it) and check your account status.

One hit doesn't prove much, and neither does one flop. Look at ten clips before you change your approach.

## 11. Stay out of trouble

- **Copyright claims and strikes are different.** YouTube's Content ID finds music and video automatically. A *claim* usually means the owner gets the money, or the video is blocked. A *strike* comes when an owner has your video removed, and three within 90 days can end your channel. Even music in the background of a stream can get you a claim.
- **Scams.** Nobody honest needs your password, a login code or a "verification fee". Real sites check your ID on their own website, not in a chat. Be careful with "agencies" that write to you first.
- **Never buy views, likes or followers.** Campaigns check, and they ban you and keep the money.
- **AI voices and AI video** are forbidden in many campaigns. Use your own voice.
- **Tax.** Money from clipping is income. In the UK, the first £1,000 of trading income in a tax year is tax-free; above that you have to register with HMRC. Other countries have their own limits. Keep a list of what you're paid.
- **Look after yourself.** Once a month, work out what you earn per hour. If it stops being worth it, stop or change something.

## 12. Your first week

- [ ] **Day 1.** Pick a route. A: steps 1 to 3 in [section 4](#4-route-a-the-toolkit-with-a-free-ai-assistant). B: install the app. Make your accounts.
- [ ] **Day 2.** Watch 30 good clips about your subject. Write down each hook and what happens in the first 2 seconds.
- [ ] **Day 3.** Get footage: read two campaigns completely and pick the simpler one, or ask a small streamer.
- [ ] **Day 4.** Make 3 clips. Don't post them yet. Go through the checklist in [section 9](#9-choose-moments-people-watch), and show them to someone who tells you the truth.
- [ ] **Day 5.** Post the best one on all three apps. Answer every comment.
- [ ] **Day 6.** Post the next one. Change one thing, for example the hook or your voice.
- [ ] **Day 7.** Look at the numbers and write down what you learned. Plan next week: one or two clips a day.

Then keep going until you have 20 clips. Only after that can you tell whether it works for you.

## 13. Where the facts come from

**Money and rules on the platforms**
- YouTube: [changes to the partner programme in 2027](https://support.google.com/youtube/answer/12843009), [fan funding](https://support.google.com/youtube/answer/13429240), [original content on Shorts](https://support.google.com/youtube/blog/470890423/prioritizing-original-content-on-shorts) (quotes from [Social Media Today](https://www.socialmediatoday.com/news/youtube-updates-shorts-algorithm-to-put-more-focus-on-original-content/831976/) and [Android Authority](https://www.androidauthority.com/youtube-shorts-promoting-original-content-reposts-3718668/)), [paid promotion](https://support.google.com/youtube/answer/154235)
- Instagram: [rewarding original creators](https://creators.instagram.com/blog/rewarding-original-creators-on-instagram), [original content guidelines](https://creators.instagram.com/original-content-guidelines)
- TikTok: [Creator Rewards](https://support.tiktok.com/en/business-and-creator/creator-rewards-program/creator-rewards-program), [paid content](https://ads.tiktok.com/resources/help/article/how-to-turn-on-the-commercial-content-disclosure-setting-in-tiktok)

**Campaign sites:** [Content Rewards FAQ](https://contentrewards.com/faqs) and [terms](https://contentrewards.com/terms), [Klippify terms](https://app.klippify.com/terms-of-service)

**Apps:** [Edits](https://creators.instagram.com/blog/edits-video-creation-app), [Clipchamp plans](https://support.microsoft.com/en-us/clipchamp/what-are-the-clipchamp-paid-plans-and-how-do-they-work), [Shotcut speech to text](https://forum.shotcut.org/t/subtitles-speech-to-text/46306), [YouTube Create](https://support.google.com/youtube/answer/13952912), [OpusClip prices](https://www.opus.pro/pricing), [Vizard prices](https://vizard.ai/pricing), [OpenCode's free models](https://opencode.ai/docs/zen), [yt-dlp on using your account](https://github.com/yt-dlp/yt-dlp/wiki/Extractors)

**Law:** [UK advertising rules, October 2026](https://www.lewissilkin.com/insights/2026/10/23/new-influencer-guidance-from-the-asa-cap-and-cma-what-has-changed-and-what-to-d-102o6ar), [UK trading allowance](https://www.gov.uk/guidance/tax-free-allowances-on-property-and-trading-income). This guide isn't legal or tax advice.

The view numbers in section 1 come from one small clipping channel. They show what can happen, not what will.
