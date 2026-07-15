# Editing craft — the fundamentals, in depth

Loaded by the `super-editor` skill when a task needs more than the summary.
This is stable, decades-established film/video editing theory, not fast-moving
fact — safe to rely on without a fresh citation.

## Pacing and rhythm
Average shot length (ASL) is a lever, not a fixed rule. Fast ASL (short holds,
frequent cuts) reads as energy, urgency, or anxiety — use it for hype,
action, or a beat that should feel unsettled. Slow ASL (long holds) reads as
calm, weight, or importance — use it for a moment that should breathe, a
punchline that needs a beat to land, or a resolution the video wants the
viewer to sit in. **Match ASL to the content's actual emotional energy, not to
"keep it fast because short-form."** A hopeful resolution cut as fast as the
anxious opening reads as rushed and undercuts the emotional payoff — this is
exactly why this studio's existing convention (anxious beats ~1.5-2.5s,
calm/hopeful beats ~4-6s) exists.

## Cutting on action
Cut in the middle of a movement (a hand reaching, a head turning, a door
opening) rather than on a static moment. The eye is tracking motion and
doesn't register the cut — it reads as continuous. Cutting between two static
holds is what makes an edit feel like a slideshow.

## J-cuts and L-cuts
- **J-cut**: the next clip's AUDIO starts before its VIDEO does — you hear a
  reaction, a line, or a sound before you see its source. This is what makes
  interview/dialogue content feel like a conversation instead of a
  question-then-answer ping-pong of hard cuts.
- **L-cut**: the CURRENT clip's audio continues after its video has already
  cut away — lets a reaction shot play under a line that's still finishing,
  or lets narration continue over a cutaway.
Both exist for the same reason: a hard cut where audio AND video change at
the exact same frame is the most jarring possible transition. Staggering them
smooths it.

## Match cuts
A cut where composition, shape, motion direction, or subject position carries
across the edit — the two shots visually "rhyme." This makes a transition feel
motivated (the story is moving somewhere) rather than arbitrary (we just
needed a new shot). Useful for time jumps, location changes, and thematic
connections ("this Tuesday" cutting to "that Tuesday").

## The Kuleshov effect
Soviet montage theory's central finding: the SAME shot is interpreted
differently depending on what's cut next to it — a neutral face read as
"hungry" when preceded by a bowl of soup, "sad" when preceded by a coffin.
**Meaning is constructed by juxtaposition, not contained in a single shot.**
Practical use: when pairing a visual to a line of narration, the visual
doesn't need to literally depict the words — it needs to be juxtaposed so the
combination lands the intended feeling. This is also why a genuine
clip↔narration MISMATCH (the thing `brutal-review`'s sync check catches) is a
real defect and not a nitpick: it's not "wrong content," it's broken meaning.

## Montage (sequence as compression)
A sequence of short shots can compress time, effort, or process into a single
felt beat — a training montage, a "getting ready" sequence, a montage of
tiny moments building to a feeling. More effective for conveying "this took
a long accumulated effort" than any single long take could be, because the
ACCUMULATION across cuts is the content, not any one shot.

## Structure in a short video
Even a 20-90 second video has a shape:
- **Cold open** — start mid-feeling or mid-action, no logo, no "hey guys,"
  no setup. The viewer arrives already inside the moment.
- **Tension / build** — the "why should I keep watching" engine: an unresolved
  question, an escalating stakes, a promise not yet paid off.
- **Turn** — the pivot where the video's actual point reveals itself. This is
  where grade/music/pacing should shift (this studio's `beat_role: turn` +
  `fadeblack` transition + music-arc swell target is this principle, encoded).
- **Payoff** — deliver on the promise made at the open, concretely.
- **Soft close / CTA** — land the feeling, don't hard-sell. A loop-closing
  line or a gentle invitation outperforms an aggressive ask.

## B-roll and cutaways
B-roll exists to do ONE of three jobs: cover a jump cut (two takes of the
same shot with a gap, hidden by cutting away and back), illustrate what's
being said (show, don't just tell), or give the eye a rest from a talking
head. **If a cutaway doesn't do one of these three things, it's filler — cut
it.** Excessive b-roll with no story information is a common amateur tell; it
signals "I had extra footage" rather than "this moment needed this shot."

## Cut vs. hold — the actual judgment call
Ask: has the shot delivered everything it's going to deliver? If information
(new content, a changing expression, a developing action) is still arriving,
hold. If the shot has said what it needs to say and is now just occupying
time, cut. A hold that's too long past its useful life reads as "nothing is
happening, is this broken?" A cut that arrives before the shot has landed its
point reads as anxious or incoherent — the viewer doesn't get to finish
processing before the next thing arrives. Neither extreme is "safe" — both
are real failures, and they're the two most common notes a professional
editor gives on an amateur cut.
