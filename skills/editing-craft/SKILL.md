---
name: editing-craft
description: Make the cut feel premium — emotion-driven pacing, eased transitions, the master finishing chain, and arc-aware music — expressed as EDL fields the compiler honors. Use when refining the look/feel/rhythm of a Short, judging a render, or deciding transitions/grade/finishing for cozy mental-health content.
---

# Editing Craft — premium feel as JSON numbers

You beat generic AI editing with deterministic, re-cuttable numbers in the EDL — not
prose. The compiler already applies these; this skill is how to *direct* them.

## What the compiler does automatically
- **Finishing chain** (`finish`, default on): float-pipeline deband (kills banding on
  flat 2D skies) + mild sharpen + optional palette `lut3d` + fine grain + cozy vignette.
  "95% of the pro jump." Turn off per-video with `"finish": false` only if a clip looks
  worse for it.
- **Eased transitions:** `fade`/`dissolve` use a smoothstep ease (cinematic, not linear).
- **Music arc:** the bed swells into the first `warm_hopeful` beat (the turn). On by
  default when music is present.
- **Slow-fill:** a clip shorter than its narration is gently slowed to fill — sync holds.
- **−14 LUFS** loudnorm, 9:16 export.

## Your directing levers (per scene, in the EDL)
- **grade** = the emotion arc. Descend into cool through the low; warm into the
  resolution. Light touch — the art is already stylized.
- **transition:** eased `fade` default; **`fadeblack`** to punctuate the turn; longer
  **`dissolve`** into the resolution; snap a quick beat with a short `fade` (0.2).
- **motion:** `null` for animated clips; gentle `push_in` only on static poster shots.
- **music** `gain_db` (~−18), `duck:true`, `arc:true`; **sfx** transition whooshes
  (subtle, −9 dB) only if the content wants them — cozy content usually doesn't.

## Taste rules (cozy mental-health)
- Calm > kinetic. Soft dissolves, never spins/glitches/whip-zooms.
- Don't over-cut; let emotional beats breathe. Hold the resolution a touch longer.
- One brand accent color; restrained saturation. Make platform re-compression look
  intentional (that's what the deband+grain are for).
