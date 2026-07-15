# Retention science + platform differences, in depth

Loaded by `super-editor` when a task needs more than the summary. Caveat: the
specific numbers here (3s hook window, 15-30s promise window, 3-8s pattern
interrupt cadence) are widely-documented, stable creator-economy heuristics
already load-bearing elsewhere in this codebase (`creator-taste`'s hook rules,
`scriptwright`'s open-loop ledger) — they weren't freshly re-verified this
session (research budget was exhausted mid-session), so treat them as solid
working defaults, not laboratory-precise constants. Re-verify with fresh
research before quoting them as hard facts to a client.

## The first 3 seconds
Platforms (YouTube Shorts, TikTok, Reels) make the keep-watching decision
almost immediately — a viewer who doesn't see or hear something that grabs
them in the first ~3 seconds swipes away, and that swipe is a strong negative
signal to the recommendation algorithm, not a neutral non-event. Practical
consequences: no logo bumper, no "hey guys welcome back," no slow fade-in —
the hook line must be BOTH visible (on-screen text/caption) and spoken by
the moment the video starts, because a meaningful fraction of viewers watch
muted first and decide whether to unmute based on the caption alone.

## The 15-30 second window
A hook creates an open question or promise ("here's why," "you won't believe
what happened next," "the thing nobody tells you about X"). If that promise
doesn't show visible movement toward payoff within roughly the next 15-30
seconds, the viewer concludes the video isn't actually going to deliver and
leaves — an open loop that STALLS loses people almost as fast as a video that
never opened one. This is the direct justification for `scriptwright`'s
open-loop ledger rule ("every loop you open must close by the payoff, or
rewrite it") — it's not a stylistic nicety, it's the mechanism that keeps a
promised video honest to its own hook.

## Pattern interrupts
A pattern interrupt is any deliberate break in the established visual or
audio rhythm — a new camera angle, a sound cue, a text card, a sudden pace
change, a joke. It resets the viewer's attention clock. Short-form content
generally wants one roughly every 3-8 seconds to sustain a scroll-trained
attention span; long-form YouTube content can sustain much longer holds
between interrupts IF the content itself (a compelling narrative, a strong
personality, genuine stakes) is doing the retention work instead. The
mistake is applying short-form pattern-interrupt density to long-form content
(exhausting) or long-form patience to short-form content (loses the audience
before minute one).

## Reading a retention graph like an editor, not a stats dashboard
The overall shape of a retention curve is expected to decline — that's
normal and not itself a problem. What a professional editor looks for
specifically is a **cliff**: a short, steep vertical drop at one exact
timestamp. A cliff means something specific happened right there that lost a
disproportionate number of viewers at once — dead air, a transition that
felt like an ending, a joke that fell flat, a promise from the hook that
still hasn't paid off by that point. **The fix is to re-cut that specific
moment, not to re-cut the whole video** — a gradual, expected decline
elsewhere in the video is not the problem.

## Thumbnail/title and the edit are one system
The thumbnail and title exist to create a curiosity gap (a question the
viewer wants answered) without giving away the answer. But once that gap is
open, the edit's job is to close it FAST — if the video's actual pacing is
slow to arrive at what the thumbnail/title implied, it reads as a
bait-and-switch, and viewers who feel baited both leave immediately and are
less likely to click that channel's next thumbnail. The thumbnail/title
isn't a separate marketing artifact from the edit — it's the first beat of
the edit's own promise structure.

## Platform differences (and why one edit shouldn't serve every platform unadapted)
- **YouTube long-form**: rewards total session duration across the platform,
  not just this video's watch time — so "what plays next" (end screens,
  suggested videos, series continuity) matters, and pacing can breathe more
  because the format itself signals "settle in."
- **YouTube Shorts / TikTok / Reels**: reward completion rate and
  rewatchability more heavily — tighter pacing, loop-friendly endings (the
  last beat should make sense as a segue back to the first beat), vertical-
  native framing (not a cropped horizontal shot), and near-mandatory captions
  since a large share of the audience watches muted in-feed.
- **Cross-posting the identical edit across platforms under-performs**
  relative to adapting pacing, aspect ratio, and hook timing per platform —
  the same content re-cut for its platform's actual viewing context
  consistently does better than a one-size-fits-all export. This is the
  reasoning behind this studio's multi-aspect support (`ASPECTS`:
  9:16/16:9/1:1/4:5) being a first-class EDL field rather than an
  afterthought crop.
