# Clip playbook

A working method, in the order you use it. It comes from watching a small channel's numbers, where a few clips got most of the views. Treat it as strong hypotheses from a small sample, not laws.

## 1. Choose the moment (before you cut anything)

Cut a moment only if it has at least one of:

1. **An argument or disagreement** between two people ("who's right?"). This is the biggest lever for comments.
2. **A take or a number** said outright: a figure or claim someone could disagree with.
3. **A vulnerable or contrarian admission** ("I'm still scared of falling off").
4. **A wrong guess with a payoff** ("he thought Italy... it's France").

Reject pure explanations, long stories, "here's how X works", and anything whose hook is only a label. The top performers shared tension, an admission, or a wrong guess with a payoff.

Don't trust a source guide's timestamps. Transcribe a wider window, then confirm the quote really exists before you build. The hook text must be supported by what is actually said.

## 2. Hook and title

- A hook is **a gap or an admission, never a label.** "He admits..." / "He thought X... it's Y" / the quote itself / "Who's right?"
- A bare label ("The #9 travel spot of 2027") did far worse than clips with a gap or admission.
- Titles: hook first, under about 60 characters, subject's name where it fits.
- Don't write "you'll NEVER guess". It's a label with extra steps.
- Draft the title and the cover frame before you call a clip ready.

## 3. Quality checklist (every clip, before it's done)

A campaign's own rules always beat this list.

1. **Trim dead air inside the clip**, not just at the ends (use `jumpcut.py`).
2. **Land on the payoff and stop.** End on the complete reaction or punchline, never mid-sentence. Read the transcript past your end point to be sure.
3. **Favour 15 to 30 seconds.** Average view time was about 16 to 21 seconds whatever the clip length, so a longer clip just loses more of its audience.
4. **Creator/context tag in the first second** (`--tag`) so cold scrollers know the source.
5. **Zoom on the real hype beat** (`--zoom-at`), not a fixed timer.
6. **Make the payoff word bigger** (`--emphasize`).
7. **Name card on the reveal** (`--namecard`) when there's a named subject. Keep it accurate.
8. **Normalise audio** (`--loudnorm`).
9. **Pattern-interrupt in the first 1 to 3 seconds**, such as a half-second flash of the payoff, for reveal and countdown formats. Skip it for argument clips whose hook is already on screen.
10. **End with a question**, not "follow me". "WHO'S RIGHT? COMMENT" beats "FOLLOW FOR MORE". Save follow prompts for a real numbered series.
11. **A small persistent channel watermark** (`--watermark`), once per channel, separate from the source-creator tag.
12. **Disclosure.** Check each campaign's rules and your country's advertising rules on paid promotion.
13. **Loops** only suit static backgrounds and match cuts. Judge a loop by retention, not view count.
14. **Gaming footage:** check that the HUD, killfeed and face cam survive the 9:16 layout. `--layout crop` can delete them.
15. **No emoji in burned-in text.** DejaVu draws them as empty boxes. Extract a frame and read it.

## 4. Campaign work (paid clipping programmes)

- **Read the rules first and score the campaign:** payout per 1,000 views multiplied by the views your account really gets (not what you hope for), minimum payout, budget left, how many creators compete, how strict the rules are, source quality, Content ID risk, and effort per clip. Drop a campaign if earnings per hour are poor.
- **One failed hard rule can mean $0.** Typical ones: audience geography split, minimum likes plus comments per view, no AI voice or video, a supplied watermark shown the whole clip, an approved caption closer.
- **Never put audio over the dialogue** if the campaign says so. `clip.py` adds a whoosh at each zoom by default, so pass `--no-sfx`.
- **Use the supplied watermark file** with `--image-watermark`. Don't recreate it.
- Check each clip's audience geography before you submit.

## 5. Posting routine

1. Check the clip is Public in your list and save its real link.
2. Pin a comment that asks an opinion question, and reply to every comment in the first hour.
3. Post in your target audience's evening. For a US/CA/UK split that's roughly 12pm to 9pm Eastern.
4. **Pace it: 1 to 2 clips a day**, not the campaign's maximum. Several at once split the feed's small test audience across weaker clips.
5. Record the clip, caption closer, post time and link in your tracker.
6. Each platform has its own upload daily limit. A big same-day batch can use it up.

## 6. Weekly review

For every Short, pull views, comments, engaged views, average view duration, traffic sources and top geographies. Compare each clip's hook type against its views and write down what you see. Keep it humble: one clip can get many times the views of siblings made with the same recipe, so much of success is the feed's test-audience lottery. Don't over-tune the edit because of one hit.

## 7. Risks you must know about

- **Reused content.** From October 2026 YouTube began reducing recommendation reach for Shorts that reuse others' footage without original transformation. Captions, hook cards, zooms and watermarks are overlays and may not count. What counts: your own voice, a distinct point of view, reaction or breakdown. Watch for runs of single-digit views.
- **Content ID** is audio fingerprinting with no fair-use weighing. Background music (stream music, game soundtracks, bar ambience) can trigger a claim. A claim alone isn't a strike; manual takedowns are. Sports and TV are the highest risk.
- **Don't do these:** impersonate the source creator, clip without permission, or use AI voices where banned.

## 8. Platforms

Build one clip at 1080x1920, then make a compressed copy per platform (48 kHz audio). Don't re-edit per platform unless a campaign demands it.

- **YouTube Shorts:** upload through Studio. Use a fresh browser tab for each upload (a tab that has frozen once can stay broken).
- **TikTok:** web composer. New posts show "content under review" for a while. Recheck that they went public. Write the caption without the `@` when the brief says to.
- **Instagram Reels:** if instagram.com is blocked by an ads-consent screen, use Meta Business Suite's Reels composer.
- Log each platform's own analytics side by side per clip.
