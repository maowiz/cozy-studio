---
name: t2v-prompts
description: Generate real text-to-video visuals via the user's manual subscription (Veo/Kling/Sora/Runway/etc web UI, no API key) instead of keyless Pollinations stills. Use when the user wants generated VIDEO motion (not static Ken-Burns images) but has no t2v API key wired in — only a subscription they operate by hand. Writes a copy-paste prompt sheet with exact required filenames, then validates the folder the user hands back before rendering.
---

# t2v Prompts — the manual text-to-video bridge

No t2v API key exists in this studio yet (that's still a real, deliberate gap —
see `image-gen` for the keyless still-image tier that's used by default). What
DOES exist: the user has a t2v **subscription** they can drive by hand through a
browser. This skill turns that into a clean, low-friction loop instead of manual
prompt-writing and manual file-renaming.

## The loop
1. **Build the prompt sheet.**
   ```bash
   python -m studio.t2v_prompts build runs/<slug>/script.json -o runs/<slug>
   ```
   Writes `t2v_prompts.md` (one section per beat: the exact prompt to paste, the
   **exact filename to save the output as** — `beat01.mp4`, `beat02.mp4`, ... —
   and a note on audio) and `t2v_manifest.json` (machine-readable, for step 3).
   Show the user the `.md` file. **The filenames are load-bearing** — that's the
   only thing that lets the studio re-match clips to beats without you doing it
   by hand; don't let the user rename them.

2. **Hand off and wait.** The user generates each prompt with their subscription
   (Veo, Kling, Sora, Runway — whatever they have), saves each output under its
   given filename, puts them all in one folder, and gives you that folder's path.
   Nothing else happens until they do — this is the one manual step in an
   otherwise automated pipeline.

3. **Validate before rendering.**
   ```bash
   python -m studio.t2v_prompts validate runs/<slug>/t2v_manifest.json --clips <their_folder>
   ```
   Reports: which filenames are present/missing/extra, each clip's actual
   duration vs its target, and — the useful part — **which clips already have
   usable built-in audio vs which are silent**. This is a preview of what
   `produce.py` will do automatically at render time (see `voice-tts`): clips
   with real audio become that beat's narration directly; silent clips get
   Kokoro. If anything's missing, tell the user exactly which beat(s) to
   regenerate — don't guess or pad with a placeholder.

4. **Render.** Once validation is clean, hand the folder straight to the normal
   driver — no extra flag needed, audio handling is automatic:
   ```bash
   python produce.py --beats runs/<slug>/script.json --clips <their_folder> -o runs/<slug>/final.mp4 --target-seconds N
   ```

## Prompt content (what `build` actually writes per beat)
Locked house style prefix (same as `image-gen`, for visual consistency if the
studio mixes generated stills and t2v clips across a project) + the beat's
`visual_note`/`character` as the subject + calm cinematography constraints
(static/gentle drift, no whip pans, no fast cuts — kinetic breaks the cozy
niche's calm) + a duration hint + a locked negative-prompt tail. You don't need
to hand-edit these prompts unless the user asks for a different visual style —
if they do, edit `studio/t2v_prompts.py`'s `CINEMATOGRAPHY`/`AUDIO_NOTE`
constants or pass a different `character`, don't hand-write one-off prompts
that drift from the house style.

## When an API key exists: `studio.t2v_api` instead
An API adapter (`studio/t2v_api.py`, gated behind `FAL_KEY`, built against
fal.ai's queue API) already exists for when the user has a key — it reuses
this module's exact same `build_shotcards()` prompts, so switching modes needs
no prompt rewrite. Use `produce.py --t2v-generate` instead of this manual bridge
once a key is set; it loops over every beat automatically, no copy-paste.
**Note:** `t2v_api.py` was built without a live key to test against (untested
against the real fal.ai response), so the first real use should be a single
$1 clip as a dry run, not a full batch — see that module's docstring.
Until a key exists, THIS skill (the manual bridge) is the right one to use —
zero API integration risk, zero recurring cost beyond the subscription the
user already pays for.
