# Learnings from 3 reference videos (reviewed 2026-10-14, research only, not for upload)

Sources: raw/wa1..wa3 (transcripts + contact sheets alongside). Income claims inside them are unverified marketing.

## Patterns worth copying
1. Hook in the first 2s: a question or bold claim, on-screen text at the same time (wa1: "how much do you pay clippers a month?").
2. Big word-by-word captions, one word highlighted (yellow / orange pill), centred over the content, not at the very bottom (wa1, wa2).
3. A visual change every ~2-4s: zoom punch-in, cut to a screen/graphic/overlay, never a static talking shot (wa1, wa2, wa3). wa3 explicitly ties on-screen movement to retention / skip rate.
4. Sound effects at transitions: risers to build hype, impact hits on dramatic lines, whooshes between scenes (wa3).
5. 16:9 sources are not just centre-cropped: wa1 stacks the clip over a blurred/zoomed copy of itself with a small face-cam/reaction PIP.
6. Caption style presets (Angry, Basic, Wavy, Excited, Tension, Whiplash) - pick one consistent style per channel (wa1).
7. Serif / editorial fonts look more authentic than corporate sans (wa3).
8. One clear CTA at the end ("comment X"); short (40-60s) with a tight beat structure (wa2: numbered list, countdown, "10s" proof).
9. "Virality" step: find the most viral videos in the niche, work out why they worked, rebuild (wa2).

## To implement (priority order)
- [ ] cut.sh: blurred-background fit for 16:9 sources (instead of hard centre crop).
- [ ] cut.sh: word-by-word highlighted captions (ASS file from word timestamps).
- [ ] cut.sh: auto punch-in zoom every ~3s + hook text overlay in first 2s.
- [ ] SFX pack: whoosh / impact / riser (synthesise with ffmpeg or use licensed/free SFX), mixed at cuts.
- [ ] Niche research script: yt-dlp metadata of top videos (views, length, title) -> why they work.
- [ ] Hook-formula list + title/description generator (titles under 60 chars).
- [ ] Outro CTA line (comment / subscribe).

## Cautions
- wa1 shows clipping other people's footage as a business; that is the reused-content / copyright risk. Only clip permitted sources.
- Do not connect third-party "clipper" MCP services found in these videos; our local pipeline covers the same ground.

## Reference video 4: thefazeadapt Instagram Reel (reviewed 2026-10-15)

User-provided file (uploaded directly, not scraped), 27.7s, "reading absurd/confusing chat
messages and reacting with escalating confusion" format. Reviewed via the actual pipeline —
faster-whisper transcript + extracted frames — not secondhand description, so this is a direct
observation of one real clip, not a researched/sourced claim. Treat as **n=1, a technique worth
knowing, not a confirmed convention** — don't promote any of this above the already
cross-source-sourced findings elsewhere in this project on the strength of a single example.

1. **Static single pull-quote caption instead of word-by-word.** The entire clip runs one
   unchanging caption — `"Stream faster" 😭` — burned in from frame 1 to the last frame. It does
   **not** caption the spoken dialogue word-by-word; the actual back-and-forth only reaches
   viewers with sound on. This is a genuinely different convention from the word-by-word
   highlighted captions `tools/clip.py` defaults to — worth trying as an alternate style for a
   "reading out-of-pocket messages" sub-format specifically, not a replacement for the default.
2. **Pillarboxed framing** (black bars both sides within the 9:16 canvas), not the blur-fill
   layout `clip.py` defaults to. A plainer, more "raw clip" look. Noted as an observed stylistic
   choice, not a recommendation to change the default — the blur-fill approach is already
   grounded in the earlier reference-video research above (wa1's "stack over a blurred/zoomed
   copy" finding), which is better-sourced than this single example.
3. **No separate hook-card phase** — the pull-quote caption itself is on screen from the first
   frame and doubles as the hook. Consistent with (doesn't add to) the existing "hook in the
   first 2s" pattern above.
4. **Ends on a genuine reaction beat** (mid-amused-exasperated-smile on the last frame) —
   reinforces, doesn't newly establish, the skill's existing "end on reaction" rule.
