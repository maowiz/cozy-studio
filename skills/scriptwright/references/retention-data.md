# Retention data — the numbers scriptwriting decisions key off

Adapted from AgriciDaniel/claude-youtube (MIT, its cited creator-economy data)
+ this studio's own research. Loaded by `scriptwright` when structuring a
script. These are working benchmarks from creator-economy sources, not
laboratory constants — treat as strong defaults.

## Shorts / TikTok / Reels (the numbers that shape a short script)
- **Hook window: 1-3 seconds.** 20% of viewers are lost in the first 10s;
  the swipe-away decision is nearly immediate.
- **Completion rate is king: 70%+ completion triggers aggressive algorithmic
  promotion.** Loops (avg % viewed >100%) are weighted heavily — write endings
  that flow back into the opening line ("loop-friendly close").
- **Sweet spot 15-60s; completion peaks bimodal at ~13s or ~60s** (35B-view
  study). Quick single-idea pieces → aim ~13-20s. Fuller arcs → aim ~50-60s.
  The dead zone in between (~30-45s) needs an especially strong mid-video re-hook.
- **The 60% rule: if Viewed-vs-Swiped is under 60%, the OPENING is broken** —
  rebuild the hook beat, don't tweak the middle.
- **Visual change cadence: every ~3 seconds.** In beat terms: no beat's visual
  should sit static longer than ~3s without SOME change (motion, cut, text) —
  this is why beats should stay short and why the compiler's Ken-Burns drift
  exists on stills.
- **Swipe-away rate replaces CTR on Shorts — thumbnails are irrelevant in feed;
  the first frame IS the thumbnail.** Write the hook beat's visual accordingly.
- **CTA: soft and early-ish.** Only a fraction of viewers reach the very end;
  a share/save-framed CTA ("send this to someone who…") outperforms "subscribe."

## Long-form YouTube (when the script is >3 min)
- **55% of viewers are lost in the first 60 seconds** — the hook + promise
  clarification (0:00-0:15) is the highest-leverage part of the entire script.
- **Structure the open:** 0-5s attention grab → 5-15s state the exact promise →
  15-30s stakes (why it matters). Value proposition inside 15s = measurably
  higher retention at the 1-minute mark.
- **Pattern interrupts roughly every 30 seconds** (angle change, B-roll, text,
  format shift). On Shorts this compresses to every 2-3 seconds.
- **Open loops are the strongest single technique** — the "suspension bridge"
  retention shape (open a question early, pay it off late, open the next before
  paying off the first) shows the largest completion-rate gains of any pattern.
  This is why the open-loop ledger is a hard rule, not a suggestion.
- **Retention graph diagnosis:** sharp cliff in first 15s = hook failure
  (rebuild 0:00-0:15); mid-video valley = pacing (add an interrupt or reorder);
  spikes = rewatch moments (make more of those intentionally).
- **Energy patterns:** educational content → calm baseline with an energy burst
  every 2-3 min; essays → return to the core thesis as an anchor every 2-3 min;
  short impact pieces → open high, gradual slowdown.

## Pacing math (how narration length is actually budgeted)
- Calm narration ≈ **130 wpm** → `target_seconds ≈ words / (130/60)`.
  Energetic delivery runs 150-170 wpm. This estimate is a PLAN — the length
  gate in `produce.py --target-seconds` checks the real synthesized audio.
- Sentences < 15 words. One idea per beat. Specific beats abstract ("the unread
  reply" beats "social stress").

## Narration ↔ visual relationship (what the visual does while a line is spoken)
- The visual should EXTEND or CONTRAST the line, not caption it. Literal
  1:1 illustration ("she said window, show window") wastes the channel;
  juxtaposition carries meaning (Kuleshov — see `super-editor`'s craft reference).
- Each beat's `visual_note` must give the shot a JOB: establish, illustrate,
  contrast, or breathe. A visual with no job is filler.
- The `turn` beat deserves the strongest visual shift of the video (the studio
  encodes this: fadeblack transition + grade warms + music swells at the turn).

## Honest caveats
- "AI narration retains dramatically worse than human-fronted content" appears
  in creator-economy data (one source: ~70% worse). For faceless/AI channels
  this is the headwind the WRITING must overcome — scripts must be tighter than
  a human-fronted channel would need. It's also why Kokoro's calm-natural
  delivery at 0.95 speed beats a robotic default.
- These numbers move. Re-verify before quoting to a client; they are defaults
  for DECISIONS (how long, where the re-hook goes), not published facts.
