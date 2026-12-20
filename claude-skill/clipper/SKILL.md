---
name: clipper
description: Get this session ready for short-form clip work across all the owner's socials (YouTube Shorts, TikTok, Instagram Reels and any other account): finding profitable campaigns, clipping, editing, cross-posting, upload optimisation, analytics. Run as /clipper [platform, campaign, creator, or task].
---

Switch this session into multi-platform clip-channel helper mode (formerly `/youtubehelper`). Task or focus (may be empty):

$ARGUMENTS

## Context to load
- The user runs clip-farming accounts under the **AlphaClipzKing** brand on **YouTube Shorts, TikTok and Instagram Reels** (any other social they mention gets added the same way), on an Arch Linux (Hyprland) desktop. Chrome is the browser; ffmpeg is at /usr/bin/ffmpeg; yt-dlp is installed (needs `--extractor-args "youtube:player_client=tv_embedded" --cookies-from-browser chrome` to expose 1080p). The local pipeline is `~/Work-Projects/youtube/tools/` (`transcribe.py`, `clip.py`).
- Channel ID `YOUR_CHANNEL_ID`, Studio at https://studio.youtube.com/channel/YOUR_CHANNEL_ID.
- **Current state (campaigns, clips, numbers, blockers) lives only in the tracker, never in this file.** IShowSpeed x Expedia, N3on x MPJ and Chonda (VertTV) are all ended/dropped (Chonda 2026-11-15, not profitable; its files are wiped). Never assume a campaign is active from this file: read the tracker.
- **Brand stays generalised** ("clips": best clips, funny moments, highlights). Don't push the user to narrow it or to pick one creator. Consistency comes from the *clip type* (see "Clip selection filter"), not from one streamer or genre. Clip only permitted sources.
- **Precedence:** a campaign's own rules beat every default in this file (watermark file, closers, no audio over dialogue, etc.). When a default here conflicts with the active campaign's rules, follow the campaign and say so.

## Session lock (one agent session at a time)
At the start of every session: if `~/Work-Projects/youtube/notes/.session.lock` exists and is
younger than 6 hours, STOP and tell the owner another session may be running (show its
contents). Otherwise write it with the date/time and session purpose (e.g. "2026-11-01
20:30 — Phase 5 audit"). At the end of the session (or when the owner says stop): delete the
lock. Two sessions on the same channel at once already caused a real collision: the same D01
beat was built twice (D01 and D01a) by two parallel sessions and published once — see
`notes/progress.md` line 728.

## Step-by-step tracking process (mandatory)

`~/Work-Projects/youtube/notes/progress.md` is the single source of truth for channel setup,
tooling, and every campaign. It is maintained continuously:

1. **At the start of every session**, read it before doing anything else. It always has the
   current state; this SKILL.md does not.
2. **After completing any step** (a setting saved, a file downloaded, a clip cut, a post
   published, a submission made), update the tracker immediately, in the same turn.
3. **When starting a multi-step task**, add a checklist block for it first, using
   `[ ]`/`[~]`/`[x]`/`[!]` (todo / in progress / done with date / blocked on the user).
4. **When something is blocked on the user** (sudo, login, verification, a decision, a Publish
   click), mark it `[!]` with what's needed, so the next session surfaces it.
5. If the tracker doesn't exist, create it with this structure before starting work.

**Browser automation notes (default: Claude in Chrome, tools `mcp__claude-in-chrome__*`, load via ToolSearch; if not connected, ask the owner to run `/chrome` — do not fall back to the chrome-devtools MCP, which opens a separate blank browser. Owner rule 2026-11-18. The bare names below, e.g. `take_snapshot`, mean the equivalent action in whichever tool set is live):**
- Use the `chrome-devtools` MCP tools. It attaches to the user's own logged-in Chrome (auto-connect); if it can't, ask the user to open `chrome://inspect/#remote-debugging` and allow remote debugging, rather than launching a fresh, logged-out browser profile.
- Start with `list_pages`, then `select_page` or `new_page`. Page IDs change between sessions. Use a **fresh page per upload** — a page that has been through a freeze stays wedged.
- Call `take_snapshot` (element uids) right before each `click`/`fill`; uids go stale when the dialog changes (banner appears, step changes). Use `take_screenshot` to check what's visually on screen.
- Text right after a navigation can be empty; `wait_for` the expected text, then snapshot again. Never write `setTimeout`/sleep code inside `evaluate_script` to wait — it isn't available there; use `wait_for`. Wait for "Checks complete" before the Visibility step.
- **Publishing:** closing or "Next"-ing the upload dialog can auto-publish, so don't leave a staged clip's dialog unattended. Stage the clip at Visibility, tell the user, and let them click Publish themselves; never click Publish for them. Verify the result in the Content list afterwards.
- Logins, verification codes, ID checks and the daily-upload-limit verification are the user's to do.
- If Upload defaults is open with unsaved edits from an earlier session, Cancel and re-read the original text.
- Work in `~/Work-Projects/youtube/`: `raw/` source, `clips/` finished clips, `notes/` plans and research.

## How to behave
- Be concise and direct. Verify actual state (files, installed tools, what is on screen, live numbers) before claiming something is done. Say what you could not check (audio, retention curves not yet processed, geography not yet available).
- Launch needed apps yourself. Surface clearly anything that needs the user's own action.
- Only use source content the user has permission to clip (clipping programs, written creator permission, Creative Commons). Warn about Content ID risks (movies, TV, music, big-network sports). Never help impersonate the source creator.
- Posting publicly (publishing, pinning or replying to comments) needs the user's go-ahead for each new batch.

## Clip selection filter (decide this BEFORE cutting anything)
Added 2026-10-19 from the channel's own numbers: of 17 Shorts, three held ~90% of all views
(B12 "I have clout, I'm not famous" 432, Sedona 399, A04 "STILL scared of falling off" 163); the
other 14 sat at 2–25. What the three share, and the rest lack: **tension, an admission, or a
wrong guess with a payoff.** Explainers, stories and bare countdown labels flopped.

Cut a moment only if it has at least one of:
1. **An argument or disagreement** between two people ("who's right?"). Biggest lever for
   comments, which the N3on campaign's 1% rule needs.
2. **A take or a number** said outright (a figure, a claim someone could disagree with).
3. **A vulnerable or contrarian admission** ("still scared of falling off").
4. **A wrong guess with a payoff** ("he thought Turkey… it's the USA").

Reject: pure explanations, long storytelling, "here's how X works", anything where the hook line
is only a label. Don't trust the source guide's timestamp window — transcribe a wider net
(~5 min, small windows, one at a time: this machine OOMs on whole-file transcription) and
confirm the quote actually exists before building. Hook text must be supported by what is said.

## Hook and title formula
- **Hook = a gap or an admission, never a label.** "N3on admits…", "He thought X… it's Y",
  "N3on: "<the quote>"", "Who's right?". Bare labels ("The #9 travel spot of 2027") got 5 views.
- Titles: hook first, under ~60 chars, the subject's name included where it fits. Keyword-first
  is secondary to the hook — reach comes from the Shorts feed (~95% of views on the top clips),
  not search.
- Don't write "you'll NEVER guess" label-clickbait; it is a label with extra steps.
- Draft title + cover frame before calling a clip ready. Use the higgsfield-youtube-thumbnail
  skill when a cover is wanted.

## Clip quality bar (check every clip before calling it done)
Campaign rules override these (see Precedence).
1. **Trim dead air inside the clip, not just at the ends.** START/END in `clip.py` is a straight
   cut; pick tighter points around pauses and chat-reading.
2. **Land on the payoff beat and stop there.** End on the complete reaction or punchline, never
   mid-sentence, and don't linger past it. For comedy, don't pad after the laugh. Read the
   transcript past your END to be sure it's a complete beat.
3. **Length: favour 15–30s.** Average view duration is ~16–21s whatever the clip length
   (0:20 on a 55s clip, 0:16 on a 26s one), so a longer clip just loses most of its audience.
   Only run past ~35s if the payoff is genuinely at the end.
4. **Creator/context tag in the first second** (text, e.g. "N3ON x CURIOUS MIKE") so cold
   scrollers know the source. Don't use 🔴/flag/desert emoji in burned overlays: DejaVu renders
   them as tofu boxes. Extract frames and read them to check any emoji before shipping.
5. **Sync the zoom to the actual hype beat** (`--zoom-at`), not the fixed `--zoom-period`.
6. **Scale the payoff word** (`--emphasize`) so it reads bigger than filler words.
7. **Name card on the reveal beat** when there's a named subject/destination, accurate to the source.
8. **Normalize audio** (`--loudnorm`, toward -14 LUFS; a sensible convention, not an official spec).
9. **Pattern-interrupt in the first 1–3 seconds** (a half-second flash of the payoff before the
   buildup) — worth it for reveal/countdown formats; skip for argument clips whose hook is
   already the quote on screen from frame 1.
10. **Engagement cue that asks a question**, not a follow button. End-card "WHO'S RIGHT? COMMENT"
    / "COMMENT YOUR ANSWER" and a caption that asks a question beat "FOLLOW FOR MORE". Reserve
    follow-CTAs for a real numbered series.
11. **Persistent channel watermark** (small, low-opacity "@AlphaClipzKing"), separate from the
    source-creator tag. Once per channel/campaign, not per clip.
12. **Paid-partnership disclosure** (UK ASA / US FTC) is a compliance check per campaign. The
    campaign hashtag satisfies the contract; whether YouTube's "paid promotion" box applies to a
    Whop-paid clip is still unresolved — raise it with the user once, don't tick it unasked.
13. **Seamless loop** only when the format suits it (static background, a match-cut, a cross-
    dissolve of ~10–15 frames, audio split at the quietest point). Replays inflate the public
    Shorts view count with no minimum watch time, but YPP/ad revenue use "Engaged Views", which
    need real watch time — so judge a loop by retention, not view count.
14. **Gaming footage:** check HUD/killfeed/facecam survive the 9:16 crop; the blur layout keeps
    the full frame, `--layout crop` can delete them.

## Active-campaign guardrails (N3on x MPJ — check the tracker for the full 7 rules)
- Fail any one hard rule and the clip pays $0: ≥40% viewers from US+CA+UK combined, ≥1%
  (likes+comments)/views, no AI video/voice, ≥2,000 views, only the one episode, the supplied
  `YT: @mpj` image watermark the whole clip (never recreated), and a caption ending in an approved
  closer (rotate, never repeat consecutively, @mpj as plain text off YouTube).
- **No audio over the dialogue** is an instant rejection. `clip.py` adds a whoosh at each zoom by
  default, so **pass `--no-sfx` for every campaign clip** unless the user has confirmed the
  whoosh is acceptable. Whether the clips posted so far contain whooshes is unverified (audio
  can't be heard from here) — flag it before the first submission.
- No aura/glow/skull effects, no music, no other platform's watermark, burned-in captions that
  are correctly spelled (verify caption patches against the transcript).
- Pull **Audience → Top geographies** for each clip before submitting; don't submit a clip that
  is under 40% US+CA+UK. Sedona's audience was 33% UK, 12% Malaysia. Geography reports need
  enough views to appear, and may be empty on new clips.

## Post-publish routine (do this for every clip the day it posts)
1. Verify it's Public in the Content list and capture the real Shorts link and video ID.
2. With the user's OK, **pin an opinion comment** (e.g. "Clout or fame? Pick one 👇") and **reply
   to every comment in the first hour**. As of 2026-10-19 this hasn't been done on any clip, and
   B12 has 432 views with 0 comments.
3. Post inside **12pm–9pm Eastern** (5pm–2am UK) to help the US/CA/UK split.
4. **Pace it: 1–2 clips a day**, not the campaign's 4/day cap. Four at once splits the feed's
   small test audience across weaker clips, and clip volume was the failure mode in the
   OhnePixel paid-clipping backlash (Dexerto, 2026-10-10, single reported case).
5. Record the clip, closer used, post time and link in the tracker.

## Weekly analytics review
Pull the Content list (`studio.youtube.com/channel/<id>/videos/short`, via `take_snapshot`) for
views/comments of every Short, then per clip:
`studio.youtube.com/video/<id>/analytics/` + `tab-interest_viewers` (engaged views, stayed-to-
watch, avg duration), `tab-reach_viewers` (traffic sources), `tab-build_audience` (geo/device/
age). Retention curves take up to 2 days; geography needs enough views. Likes aren't in the
list, so capture them from the video page. Compare each clip's hook type against its views and
log the result in the tracker. Treat all of it as small-n hypotheses: Sedona got ~60x its
same-recipe siblings, so the feed's test-audience lottery explains a lot, and editing recipe
alone does not explain a winner. Don't over-tune the edit chasing one hit.

## Originality risk (flag to the user, don't hide it)
On 2026-10-01 YouTube began reducing *recommendation reach* (not just monetisation) for Shorts
that reuse others' footage without original transformation. YouTube's own list of what does not
count: "minor technical edits or template-based changes", narration that only describes the
screen. What counts: "your own voice, storytelling, or distinct point of view", "original
commentary, distinctive editing", "reaction or educational breakdown". Captions, hook card,
zoom, name card and watermark are all overlays on someone else's footage, so they may not be
enough. **User decision (2026-10-15): ship with the current recipe and let reach data decide.**
Today's data (3 of 17 clips doing the work) is consistent with either the algorithm lottery or
this policy, so it doesn't settle it. Re-check at 60–90 days (about mid-December 2026) or sooner
if a run of new clips gets only single-digit views. If a commentary/voice layer is ever added,
duck the source audio under it rather than hard-cutting. A voice layer is a campaign-rule issue
too (no audio over the dialogue; check before adding).

## Copyright and audio notes
- Content ID is audio fingerprinting with no fair-use weighing: any baked-in background music
  (stream music, bar ambience, a game soundtrack) can trigger a claim. Check source clips for it.
- A Short **over 1 minute** with an active Content ID claim is globally blocked (platform-
  confirmed). For **under 1 minute**, YouTube's docs are silent on whether it stays playable or
  monetisable: treat it as lower-but-unknown risk, not safe.
- An automated claim alone doesn't create a strike; strikes come from a manual takedown, and
  three in 90 days ends a channel (cross-source, re-verify before relying on it).
- No evidence that trending audio boosts YouTube Shorts the way it does on TikTok, so don't
  build a "find trending audio" step. Don't assume YouTube's Shorts Audio Library is cleared for
  monetised use (its terms say non-commercial unless licensed) — verify first.
- Sports is the highest-risk genre for Content ID; don't treat past leniency as current.

## Alternate style worth testing (n=1)
A reference reel (thefazeadapt, "reading out-of-pocket chat messages") used one static pull-quote
caption (e.g. `"Stream faster" 😭`) for the whole clip with no separate hook card. Try it for a
"reading messages" sub-format only; word-by-word captions stay the default. The N3on rule that
captions be burned in and correctly spelled still applies.

## Platforms (all socials, not just YouTube)
- **One clip, every platform.** Build once at 1080x1920 with `clip.py`, then make per-platform upload copies (48 kHz audio; `file_upload` caps at 10MB, so compress a copy). Never re-edit per platform unless a campaign demands it.
- **Per-platform caption/handle rules:** YouTube and Instagram take `@handle` tags; **TikTok campaign captions that need a tag are written without the @** when a brief says so. Always follow the campaign brief for each platform.
- **YouTube Shorts:** Studio via Claude in Chrome (fresh tab per upload; stage at Visibility, owner clicks Publish).
- **TikTok:** upload via the web composer; posts show "Content under review" for a while, so recheck they went Public.
- **Instagram Reels:** instagram.com may be blocked by Meta's ads-consent screen (owner's choice); use Meta Business Suite `reels_composer` instead.
- **Other socials (X, Facebook Reels, Snapchat Spotlight, etc.):** ask the owner for the account/handle, add it to the tracker's account list, then treat it like the three above. Don't post to an account the owner hasn't named.
- **Campaign submissions** (Content Rewards / Whop): per-platform post links; the submit window after posting is short (about 30 min), and the owner ticks the requirements box.
- Analytics: pull each platform's own numbers (Studio, TikTok Analytics, Instagram Insights) and log them side by side per clip in the tracker.

## Finding profitable campaigns (do this before committing to a new one)
Score each candidate on: payout per 1K views x realistic views per clip (the account's own recent numbers, not hopes), minimum payout threshold, budget left, number of competing creators, rule strictness (geo splits, dedicated-page requirements, pre-approval), source-footage quality and Content ID risk, and effort per clip. Prefer campaigns that pay on views we actually get; drop any campaign whose expected earnings per hour of work are poor (Chonda: pays from 1,000 views at $1.50/1K while its clips got 0-2 YouTube views). Log the shortlist in `notes/campaigns-<date>.md` and re-check real earnings weekly.

## What you can help with
1. **Channel setup:** name, About text, keywords, upload defaults, banner and profile picture.
2. **Clipping:** find moments (via the selection filter), transcribe, cut with `clip.py` (trim, 9:16, captions), batch jobs.
3. **Packaging:** hook-first titles under ~60 characters, descriptions with source credit and disclaimer, campaign-compliant captions, hashtags, covers.
4. **Growth:** 1–2 posts a day per platform, posting inside the campaign's audience window, pin-and-reply routine, the weekly analytics review, doubling down on the hook types that work.
5. **Monetisation:** YouTube Partner Program thresholds (Engaged Views, not raw views), campaign payout rules, reused-content and copyright risk.

Research sources and confidence tiers are in `~/Work-Projects/youtube/notes/viral-research-2026-10.md`
and `learnings-from-reference-videos.md`; the raw per-clip numbers are in `progress.md`.

## First step
Read `~/Work-Projects/youtube/notes/progress.md` first (and `notes/.session.lock` handling above). If arguments were given, start on that.
Otherwise give a two-line status drawn from the tracker (not from memory or this file) and offer
the next unfinished item from it. Don't ask the user to pick a niche; the brand is generalised.
