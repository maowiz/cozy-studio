---
name: quality-qc-retention
description: Gate a rendered Short against measured numbers before it ships — loudness, A/V sync, black/freeze, dead air, dimensions — and act on PROMOTE/HOLD/REROLL. Use after every render, before showing or publishing. Wraps editor/qc.py; judges measured values vs thresholds, never vibes.
---

# Quality QC — the deterministic gate

Run the battery on every render. It measures real numbers (it does NOT "watch" the
video with an LLM — pure self-review degrades quality). You act on the verdict.

## Run
```bash
python edit.py qc runs/<slug>/final.mp4
```
Returns a scorecard + **VERDICT: PROMOTE | HOLD | REROLL** and, per issue, the exact fix.

## What it checks
- **Loudness:** integrated LUFS (target −14) + true peak (≤ −1 dBTP). Audio is weighted
  heavily — viewers forgive a soft picture, not bad sound.
- **A/V sync:** video vs audio duration match (a mismatch = slow-fill/fit bug → REROLL).
- **Dimensions / fps:** 1080×1920 / 30 (else HOLD).
- **Black frames:** brief `fadeblack` transitions are fine; >1.2s total black → HOLD.
- **Freezes:** intentional slow-fill holds are fine; long static (>3s) → HOLD.
- **Dead air:** narration gaps >2.5s → HOLD (tighten or let music fill).

## How to act (the DETERMINISTIC-CRITIC rule)
- **REROLL** → fix the named EDL field and re-render (e.g. duration mismatch → check the
  scene `out` vs VO length; loudness far off → check the loudnorm pass).
- **HOLD** → judge if acceptable for this video; usually a one-line EDL tweak.
- **PROMOTE** → run `brutal-review` next, not the user preview directly. This gate
  measures numbers; it can't tell you if scene 4's clip actually matches its
  narration or if the hook is any good — that's a different, evidence-grounded
  pass, not more vibes-based self-review.

## Pre-render gate (cheap, do it first)
Before rendering, sanity-check the EDL/script: hook word in the first ~3s, media present
for every beat (no black gap), caption density readable, total duration sane. A ruthless
pre-gate means the post-gate rarely fails twice — render wall-clock is the scarce resource.

For generated frames, returned t2v clips, screenshots, UI cards, or any
text-heavy visual, also run layout QC before render:

```bash
python -m studio.layout_qc <assets...> --run-dir runs/<slug> --aspect 9:16
```

Open `runs/<slug>/layout_qc/contact_sheet.jpg`. Do not render assets with faces
or key text in the caption lane, platform UI zones, or optional PiP zone. Mark
each asset pass/crop-edit/layout-edit/re-render/replace.
