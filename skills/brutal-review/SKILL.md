---
name: brutal-review
description: The final, honest human-editor pass on a rendered Short — after the deterministic QC gate passes, actually LOOK at each scene's frame against its narration and give an unsparing creative critique (hook strength, pacing, whether it'll actually perform), then fix what's fixable and re-render, or tell the user plainly what isn't fixable without a re-script. Use as the last step before declaring a video done, after `quality-qc-retention`'s PROMOTE.
---

# Brutal Review — the last honest pass

`editor/qc.py` (the `quality-qc-retention` skill) measures numbers — loudness,
sync, black frames — and deliberately does NOT "watch" the video, because vague
LLM self-review ("is this good? yes/no") is known to degrade quality. **This
skill is not that.** It's a structured, evidence-grounded pass that checks two
things a number can't: (1) does each scene's visual actually match what's being
said, and (2) does this hold up against a real creator's craft bar. Every
finding must point at a specific frame, timestamp, or line — never a vague vibe.

Run this AFTER `quality-qc-retention` returns PROMOTE, as the true last gate
before telling the user the video is done. A technical PROMOTE alone is not
"finished."

## 1. Sync check — look at the evidence, don't trust the pairing
`produce.py` writes `runs/<slug>/sync_manifest.json` + one real frame per scene
in `runs/<slug>/frames_preview/sceneNN.jpg`. For EVERY scene:
- **Read the frame** (you can view images directly). Read its `narration_text`.
- Ask plainly: does what's on screen match what's being said? A clip of someone
  scrolling a phone paired with narration about "curled up under a blanket" is a
  real mismatch, not a nitpick — flag it by scene number, quoting the narration
  and describing what the frame actually shows.
- Check captions are legible in the frame where captions would be burned (rough
  check — not exhaustive, but obvious overlap/illegibility is catchable).
- If `runs/<slug>/layout_qc/contact_sheet.jpg` exists, inspect it too. Do not
  accept visuals with faces/key text in the caption lane, platform UI zones, or
  PiP zone. If it flags an asset as crop-edit/re-render/replace, resolve that
  before calling the video done.

## 2. Craft check — hold it to the real bar, not "fine for AI content"
Score against `creator-taste`'s actual checklist, not a soft self-grade:
- Does the hook (first ~3s / first beat) land immediately, no throat-clearing?
- Is any sentence >15 words, vague, or an AI-tell platitude (anti-slop check)?
- Does the emotional arc actually move (cool → turn → warm), or is it flat?
- Do transitions/grade/pacing feel calm and intentional, or just "acceptable"?
- Would YOU, scrolling past this for the first time, actually stop? Say so
  plainly if the honest answer is no — that's the point of this pass.

## 3. Verdict and action
- **Sync mismatch, fixable by re-pairing** (a different available clip in the
  same batch fits the beat better) → edit the EDL's `video[i].source`, re-render
  (`edit.py render <edl> -o <out>`), re-run this check once on just that scene.
- **Sync mismatch, no better clip exists** → don't silently ship it or fake a
  fix. Tell the user exactly which beat needs a new clip (via `image-gen` or
  `t2v-prompts`) and why.
- **Craft issue that's a render-layer fix** (pacing drags, grade is flat, a
  transition is wrong) → edit the EDL field directly, re-render.
- **Craft issue that's a WRITING problem** (weak hook, flat arc, generic angle)
  → say so directly. Don't patch a bad script at the render layer — recommend
  revisiting `scriptwright` (or `production-research` if the angle itself is the
  problem), because no amount of grading/transitions fixes weak writing.
- **Cap fix-and-recheck at 2 cycles.** If it's still not right after that,
  report the specific remaining issues to the user instead of looping — same
  discipline as the ideation revision cap.

## Report format
Be direct, not diplomatic. Lead with the verdict (`SHIP IT` / `FIX THEN SHIP` /
`NEEDS A RE-SCRIPT`), then the specific evidence for each issue found — scene
number, what the frame shows, what the narration says, what's wrong. If nothing
is wrong, say that plainly too; this isn't a pass that must find something.
