---
name: image-gen
description: Generate cozy 2D illustrated still frames for a Short from per-beat visual notes — keyless and free (Pollinations/Flux), no GPU. Use when the studio needs to MAKE its own visuals (the user didn't supply clips), or to mint/refine a scene's frame. Wraps studio/image_gen.py; the compiler then Ken-Burns animates the stills.
---

# Image Gen — the studio makes its own visuals (keyless)

When there are no user clips, generate one cozy 2D still per beat. Free, no key,
no GPU (~2–6s/frame at 1080×1920 via Pollinations/Flux). The compiler animates each
still with a gentle push-in so it feels alive — cozy content *prefers* calm drift.

## How
- Automatic: `python produce.py --beats script.json --generate -o runs/<slug>/final.mp4`.
- One-off: `python -m studio.image_gen "a person sitting alone at night" -o frame.jpg --seed 7`.

## Prompting for the house style
- The COZY_STYLE prefix is locked in code (flat 2D, soft muted colors, lo-fi storybook,
  calm mental-health). You supply the **subject** via each beat's `visual_note`.
- Keep subjects simple, concrete, single-focus: "a person curled up under a blanket,"
  "an open window with morning light," "hands holding a warm mug." Avoid text-in-image.
- Use a consistent `seed_base` per video for some coherence across scenes.

## Consistency (honest limits)
- True character consistency across scenes is hard without an edit-from-reference model
  (cloud-key, later). For now: same style prefix + seed + simple recurring subject
  ("the same young person in a blue hoodie") gets you *close*, not perfect.
- Palette cohesion is enforced deterministically downstream by the compiler's `lut3d`
  finish hook — generator-agnostic.

## License / safety
- AI-generated images are NOT copyrightable / Content-ID-registrable — treat as
  disposable. Pollinations output is free to use; the source is logged.
- No real people, no franchises/trademarks, no scary/graphic content (the negative
  prompt blocks much of this; keep subjects gentle).

## Later (when a key arrives)
A keyed provider (Nano Banana / FLUX Kontext for edit-from-reference) slots behind the
same `generate_for_beats` interface for true character consistency — same call site.
