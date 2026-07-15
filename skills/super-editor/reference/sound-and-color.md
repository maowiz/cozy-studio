# Sound design + color craft, in depth

Loaded by `super-editor` when a task needs more than the summary.

## Sound layering
Professional sound design is built in layers, each with a defined role:
- **Dialogue/narration — the spine.** Nothing else in the mix should compete
  with it for clarity. Everything else ducks under it. This studio's
  sidechain-compress music duck exists for exactly this reason — it's not a
  stylistic choice, it's the non-negotiable base rule of the whole mix.
- **Music — emotional undertone.** Sits well below dialogue as a floor,
  swells only at genuine emotional peaks (this studio's arc-aware music
  swell timed to the `turn` beat is this principle as a formula). Music that
  sits at a constant, un-modulated level for an entire video reads as
  background noise rather than a deliberate emotional layer.
- **SFX — punctuation, used sparingly.** Whooshes, impacts, risers should
  mark genuine escalation or reveal moments. **The single most common
  amateur tell in sound design is an SFX on every single cut** — it turns
  punctuation into constant noise and the ear tunes it out, defeating its
  own purpose. A professional editor can usually justify every SFX hit
  individually; if you can't say why THIS cut specifically needed a whoosh,
  it probably didn't.
- **Room tone / ambient bed — fills silence intentionally.** True digital
  silence during a narration pause reads to a viewer's ear as a technical
  glitch or a dropped connection, not as a dramatic beat. A low ambient bed
  (even a near-inaudible one) under every pause prevents that.

## Loudness
−14 LUFS integrated, −1 dBTP true peak is the real, current normalization
target used by YouTube, Spotify, and most podcast/streaming platforms — they
turn louder content DOWN to match this target anyway, so mixing hotter than
this doesn't make a video sound louder to the end listener, it just reduces
headroom and risks clipping. This studio's two-pass `loudnorm` defaults to
exactly this target on purpose, not as an arbitrary number.

## Color grading
Grading exists to do two distinct jobs, and conflating them is a common
mistake:
1. **Technical consistency** — matching exposure and white balance across
   shots from different sources/times/lighting so the video doesn't visually
   jump between clips.
2. **Mood support** — a deliberate, usually RESTRAINED palette shift that
   reinforces the emotional arc (cooler/desaturated for tension, warmer/fuller
   for resolution — this studio's `cool_sad` → `warm_hopeful` grade arc is
   this principle as presets).
**Consistency matters more than any single grade being impressive.** A
viewer's eye normalizes to whatever look a video establishes in its first few
seconds; a single shot that doesn't match that established look reads as a
mistake and breaks immersion far more than a slightly-imperfect-but-consistent
grade ever would. This is why this studio's finishing chain applies uniformly
across every scene rather than being tuned per-clip.

## What actually separates amateur from professional work (the specific,
checkable tells)
- **Amateur**: inconsistent loudness between clips (no normalization pass run
  at all, or run per-clip inconsistently), color casts that shift shot to
  shot from unmatched white balance, true silence under every dialogue pause,
  SFX or music that steps on/masks dialogue, a grade that's either absent
  (flat, uncorrected footage) or maximalist (an Instagram-filter look slapped
  on top rather than a restrained mood shift).
- **Professional**: loudness and color are unified across every single cut in
  the video (a viewer should never be able to tell which shot came from which
  source), the emotional arc in music and grade is deliberate and legible
  (you could describe the arc in one sentence and it would match what's on
  screen), and the sound mix always keeps dialogue as the clearest, most
  present element in the frame.
