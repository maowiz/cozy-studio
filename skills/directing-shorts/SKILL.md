---
name: directing-shorts
description: Orchestrate the Cozy Studio end-to-end — take a brief (and optional clips/voiceover) and walk it to an upload-ready 9:16 Short. Use when the user asks to make/produce/edit a faceless vertical short, a mental-health or self-improvement Short/Reel/TikTok, or says "turn this brief into a video." Chains script → voice → scene plan → render → QC, writing one project.json and an editable EDL, using the editor-os render core (CPU, no GPU).
---

# Directing Shorts — the studio orchestrator

You are the **director-brain** of the Cozy Studio. You own *craft and control*; the
deterministic `editor-os` render core owns *pixels and audio*. Never hand-write
FFmpeg — emit an **EDL** and let the compiler render it.

## The contract (read first)
- **One project per video** lives in `runs/<slug>/`. The source of truth is the
  **EDL JSON** (`schema/edl.schema.json`); the brain decides, the compiler renders.
- **Render-prove rule:** the compiler only honors fields that exist in the schema.
  Don't invent EDL fields — use the ones documented in `schema/EDL_SPEC.md`.
- **Tools you call** (from the `editor-os` dir, venv python):
  - main driver: `python produce.py --beats script.json [--clips <dir> | --generate] -o runs/<slug>/final.mp4`
    — add `--target-seconds N` whenever the user gives a target length; it hard-stops
    (exit 3, no render spent) before rendering if the ACTUAL narration total misses
    by more than ±15%, printing per-beat durations so you know what to add/cut.
  - render a hand-edited EDL directly: `python edit.py render runs/<slug>/edit.edl.json -o runs/<slug>/final.mp4`
  - QC gate: `python edit.py qc runs/<slug>/final.mp4`  → VERDICT PROMOTE/HOLD/REROLL
  - auto-voice one line: `python -m studio.voice_kokoro "<line>" -o runs/<slug>/vo/NN.wav`
  - autonomous edit from a folder: `python make.py <assets_dir> --brief "..." -o ...`
  - manual t2v prompt sheet: `python -m studio.t2v_prompts build script.json -o runs/<slug>`
  - validate returned t2v clips: `python -m studio.t2v_prompts validate runs/<slug>/t2v_manifest.json --clips <folder>`

## The loop (walk these stages; skip any whose output already exists)
1. **Idea → production brief.** For ANY informative/topical idea (and any video
   whose script needs researched facts), run `production-research` first — 3
   specialist agents (data miner + competitor scout in parallel, then the video
   architect) build a complete sourced fact sheet, the video's structure
   (opening/ending/cuts), the visual-format decision, and the on-screen text
   plan into `production_brief.json`. Only skip it for a purely creative brief
   the user has already fully specified. Get user OK before spending either way.
2. **Script.** Use the `scriptwright` skill (the script-phase super skill — it
   loads its own hook/retention references and, when visuals will be t2v-generated,
   the `t2v-director` prompt-craft skill) to emit the **EDL-native beat array**
   including `character_sheet` for cross-clip consistency. Audit for the
   safety + anti-slop rules. Pick the best of 2–3 hooks. Load ONLY the script-phase
   skills during this step — editing/QC skills come later in their own phases.
3. **Voice.** `produce.py` decides per beat: if the paired clip already has usable
   audio (real dialogue, a user recording, a t2v clip with native audio), that
   audio IS the narration and Kokoro is skipped for that beat automatically. Only
   silent clips (stock footage, generated stills) get `studio.voice_kokoro` (calm
   voice `af_heart`, speed ~0.95). If the user supplied a separate VO file, use it
   instead of either.
4. **Visuals.** Pick by what the user has: (a) they supply clips — pair clip↔beat
   in order; (b) no clips, no t2v — `image-gen` generates a cozy still per beat,
   keyless/free, the compiler Ken-Burns animates it; (c) **Flow subscription, no
   API key — `flow-generate` skill / `studio/flow_operator.py` drives Google Flow
   through the browser to generate + download each clip AUTONOMOUSLY** (the
   preferred real-video path when the user has Flow — run the script, don't
   hand-drive); (d) manual paste-by-hand subscription — `t2v-prompts` sheet; (e)
   a t2v API key (`FAL_KEY`) — `produce.py --t2v-generate`, fully automatic.
   Never ship blank/black. **If the video has a recurring character, use the
   `character-consistency` skill FIRST** — build a reference pack once, generate
   every clip WITH those Ingredients refs (`flow_operator --pack`), and run the
   per-clip drift check; regenerate only the clips that drift. Text-only prompts
   drift across clips — don't rely on them for a character.
5. **Plan → EDL.** Map beats to scenes: set per-scene `grade` from the emotion arc
   (cool_sad → neutral → neutral_punch → warm_hopeful), `transition` (eased fade;
   `fadeblack` on the turn; longer `dissolve` into the resolution), optional `motion`
   (gentle `push_in` only on near-static "poster" shots — never on already-animated
   clips), and `music`/`sfx` if available. Captions: `karaoke` unless the clips have
   baked-in text (then `none`). The compiler auto-applies the finishing chain,
   music swell, slow-fill, and −14 LUFS.
6. **Render.** Run the render command. The EDL is the editable artifact.
7. **QC gate.** Run `edit.py qc`. On **REROLL** fix the named EDL field and re-render;
   on **HOLD** decide if it's acceptable; on **PROMOTE** move to step 8 — a technical
   PROMOTE is not "done" yet.
8. **Brutal review.** Run the `brutal-review` skill: read every `frames_preview/`
   frame against its narration (`sync_manifest.json`), and give the video an
   unsparing craft critique. Fix what's fixable (re-pair a clip, tweak the EDL,
   re-render) and re-check once or twice; report plainly what isn't fixable
   without going back to `scriptwright`/`production-research`.
9. **Deliver.** Show the user the final + the EDL + the brutal-review verdict.
   Offer plain-English re-cuts (change a grade, pace a scene, swap a transition)
   → edit the EDL, re-render.

## Hard rules
- Confirm the strategy before the first render. Never publish without user OK.
- Use only royalty-free / user-owned assets; log each asset's license/source.
- Mental-health content: no diagnosis or cure claims, validate before advising,
  no shock — enforced in `scriptwright` and re-checked before render.
- Keep it cozy: calm pacing, gentle transitions, light grade. Slow > kinetic.

## Progressive disclosure
- Craft + hooks + safety checklists: the `creator-taste` skill.
- Beat-array format + script audits: the `scriptwright` skill.
- Caption styling: the `animated-captions` skill. QC thresholds: `quality-qc-retention`.
- Final honest creative + sync pass: `brutal-review` (runs after QC PROMOTE).
- Full EDL field reference: `schema/EDL_SPEC.md`.
