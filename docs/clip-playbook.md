# Clip playbook

A working method, in the order you use it. The [beginner guide](free-clipping-guide.md) explains the basics; this page is the detail behind it. Part of it comes from the numbers of one small channel, where a few clips got most of the views. Treat those parts as good guesses, not laws.

## 1. Choose the moment (before you cut anything)

Cut a moment only if it has at least one of:

1. **An argument** between two people ("who's right?"). People pick a side in the comments.
2. **A bold opinion or number**, said outright: something people can disagree with.
3. **An honest or surprising admission** ("I'm still scared of falling off").
4. **A wrong guess with a payoff** ("he thought Italy... it's France").

Leave out explanations, long stories, "here's how X works", and anything whose hook is only a label.

Don't trust other people's timestamps, and don't trust an AI's quotes. Find the words in the transcript, and read a minute before and after them. The hook has to be supported by what is really said.

## 2. Add something of your own

YouTube (since 1 October 2026) and Instagram (since 30 April 2026) show a clip to fewer people if it only reuses someone else's video. Captions, hook cards, zooms, borders and watermarks don't count as your own work. These do:

| What | How |
| --- | --- |
| **Your voice**: what's about to happen, why it matters, why you disagree | Record 5 to 10 seconds on your phone, then `--voice raw/me1.m4a` |
| **A fact the viewer doesn't have** | In your voice, or in the hook |
| **Your opinion**, so people can argue with it | `--hook` or `--cta` |
| **A comparison** with something said earlier | Build one video out of the two parts in a free editor |
| **Your reaction** on camera | Film yourself, and combine the two in a free editor |

Some campaigns forbid added sound or changes. Follow them, and expect less reach.

## 3. Hook and title

- A hook is **a gap or an admission, never a label.** "He admits..." / "He thought X... it's Y" / the quote itself / "Who's right?"
- A bare label ("The #9 travel spot of 2027") did far worse than clips with a gap or an admission.
- Titles: hook first, under 60 characters, the person's name where it fits.
- Don't write "you'll NEVER guess". It says nothing.
- Write the title and choose the cover picture before you call a clip ready.

## 4. Quality checklist (every clip, before it's done)

A campaign's own rules always beat this list.

1. **Cut the pauses inside the clip**, not only at the ends (`jumpcut.py`).
2. **Stop on the payoff.** End on the whole reaction or punchline, never in the middle of a sentence. Read the transcript past your end point to be sure.
3. **15 to 40 seconds.** Shorter is usually better: on the small channel people watched for 16 to 21 seconds on average, however long the clip was. Go to 60 only if every second earns it.
4. **Something of your own** is in it (part 2).
5. **Say who or what this is** in the first seconds (`--tag`), for people who don't know the creator.
6. **Zoom on the real beat** (`--zoom-at`), not on a timer.
7. **Make the payoff words bigger** (`--emphasize`).
8. **A name card at a reveal** (`--namecard`), if there's a name to show. Check that it's right.
9. **Even loudness** (`--loudnorm`).
10. **Countdowns and reveals:** try half a second of the payoff at the very start. Skip it for arguments; their hook is already on the screen.
11. **End with a question**, not "follow me" (`--cta`). "WHO'S RIGHT?" beats "FOLLOW FOR MORE".
12. **Your handle, small** (`--watermark`). It sits under the captions, where the apps don't cover it.
13. **Captions are correct.** Read them all, names above all.
14. **Game footage:** check that the HUD, killfeed and face cam are still there. `--layout crop` can cut them off.
15. **No emoji in the text on the video.** They come out as outlines or empty boxes. Put them in the post's text.
16. **Paid clip?** It says so (part 5).
17. **Watch the final file once on a phone**, first without sound, then with.

## 5. Paid campaigns

- **Read the rules first, then compare.** Pay per 1,000 views times the views your clips really get (not what you hope for), the smallest number of views that pays, budget left, how many others clip it, how strict the rules are, how good the footage is, the risk of a copyright claim, and the work per clip. If it doesn't pay for your time, drop it.
- **One broken rule can mean $0.** Typical ones: viewers from the wrong country, too few likes and comments for the views, AI voice or video, footage from another source, a missing watermark or hashtag, a link sent in too late, a post that was edited or deleted.
- **No added sound allowed?** `clip.py` puts a soft whoosh on every zoom, so use `--no-sfx`, and leave out `--voice`.
- **Use the watermark file you were given** (`--image-watermark`). Don't make your own version.
- **Say that it's paid**, at the start of the post's text ("Ad"), and turn on the app's own paid-promotion switch. Content Rewards also wants it at the start of the clip (`--tag "Ad"`).
- **Send in the link right after posting.** Content Rewards gives you 30 minutes.

## 6. Posting

1. Use the same file on every app. `clip.py` already makes what they all accept (1080x1920, H.264, 48 kHz sound), so there's nothing to convert. Post it separately on each one; don't share a download that has another app's logo on it.
2. Post in the evening of the people you want to reach. For the US, Canada and the UK together that's about noon to 9pm in New York.
3. **One or two clips a day.** Several at once share the same small test audience.
4. Check that the post is public. TikTok can show "under review" for a while: look again later.
5. Pin a comment with a question, and answer every comment in the first hour.
6. Write down the clip, the time and the link.

If a browser tab froze during an upload, open a new one for the next try.

## 7. Once a week

For every clip, write down views, how many kept watching, average watch time, comments, where the views came from, and countries. Compare the kind of moment and the hook with the views. Stay modest: one clip can get many times the views of others made the same way, so a lot of it is luck. Don't change your whole recipe because of one hit.

## 8. Risks

- **Reused content.** Several clips in a row with almost no views can mean the app sees them as copies. Instagram shows it under **Settings > Account Status**. The answer is part 2, not more effects.
- **Copyright claims.** YouTube's Content ID recognises music and video by itself, and it doesn't care about fair use. Background music in a stream is enough. A claim isn't a strike; a strike comes when an owner has a video removed. Sports, films and TV are the riskiest.
- **Never** pretend to be the creator, clip without permission, or use AI voices where they aren't allowed.
