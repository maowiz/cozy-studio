---
name: scene-planner
description: Turn a script beat array into a timed scene plan — pair each beat to a visual, set its duration from the voiceover, and decide grade/transition/motion. Use after scriptwright and before rendering, when mapping beats to scenes for a vertical Short. Produces the per-scene fields the EDL needs, timed so audio and visuals stay in sync.
---

# Scene Planner — beats become a timed cut

Map the `scriptwright` beat array to EDL scenes. The `produce.py` driver does the
mechanical version of this; use this skill when you want finer control or are
planning by hand.

## Per beat, decide:
- **Visual:** pair to the clip whose `visual_note` best fits (or the next clip in
  order). Never leave a scene without a visual — no black gaps.
- **Duration (sync contract, not a guess):** the scene lasts its **voiceover
  length** (+ the transition overlap). Generate the VO first, probe its duration,
  set `out = vo_dur + 0.3`. If the clip is shorter than the VO, the compiler
  **slow-fills** it — sync is preserved automatically.
- **Grade:** `emotion_tag` → look (`cool_sad` / `neutral` / `neutral_punch` /
  `warm_hopeful`). Let the arc descend into the low and warm into the resolution.
- **Transition (into this scene):** eased `fade` by default; **`fadeblack`** on the
  `turn` beat to punctuate it; a longer **`dissolve`** into the final/`cta` beat.
- **Motion:** leave `null` for already-animated clips. Add a gentle `push_in`
  ONLY on near-static "poster"/text-card shots.

## Pacing notes
- Anxious beats read better short (~1.5–2.5s feel); calm/hopeful beats can hold
  (~4–6s). For this niche, bias calm — don't over-cut.
- Total 20–60s. If the VO overruns, trim a beat in `scriptwright`, don't rush.

## Output
A `video[]` array of `{ source, in:0, out, grade, transition?, motion? }` and the
matching `audio[]` spine — exactly the EDL fields. Hand to the compiler via the EDL.
