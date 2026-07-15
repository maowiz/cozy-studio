---
name: character-consistency
description: Keep the SAME character, outfit, background, and art style across many generated video clips (Google Flow / Veo). Use before and during any multi-clip video that has a recurring character. Enforces the reference-pack → locked-template → generate → review → accept/reject → next production workflow, drives Veo's Ingredients-to-Video / First-Last-Frame / Scene-Extension features, and runs a per-clip drift check so 10 clips actually look like one video. Load this in the VISUALS phase of a character video.
---

# Character Consistency — one character across many clips

Every Flow/Veo clip is a NEW generation with no memory of the last one. Generate
from TEXT ALONE and the character, outfit, room, camera, and mood drift. The fix
is a production workflow, not a cleverer prompt. **Never generate a clip from
text alone if the project has a recurring character.**

Verified (Google Veo 3.1 docs): Ingredients to Video takes **up to 3 reference
images** of a character/object/scene; First-and-Last-Frame bridges two images;
Scene Extension continues from the final second of the previous clip; **Gemini
Omni Flash** is Google's current default for character consistency + multi-turn
editing, with Veo 3.1 for scene-extension/last-frame control.

## The workflow (do these in order)
```
reference pack (ONCE)  →  locked prompt template  →  generate one clip
   →  consistency review  →  accept / reject  →  next clip
```

### 1. Build the reference pack — ONCE per character (not per video)
```bash
python -m studio.character_pack "<very specific locked description>" --name mila -o characters/mila
```
Produces six reference images (front, closeup, full-body, expression sheet,
room/background, style) + `character_bible.md`. This is IMAGES (cheap, seconds
each), generated once and **reused across every video of that character** — so
its cost/time amortizes to ~zero. Eyeball the pack; regenerate any off image
(delete it, re-run) before using it. The three Ingredients refs are
`character_front.jpg` + `room_or_background.jpg` + `character_expression_sheet.jpg`.

### 2. Lock the prompt template — reuse the bible, change ONLY the action
Do NOT freely rewrite the prompt per clip (that is what causes drift). Paste the
bible's locked identity block VERBATIM into every clip; change only the scene
action, camera, and lighting. Template:
```
Using the provided reference images, a vertical 9:16 clip.
Character (keep EXACTLY consistent — do not change age/face/hair/outfit/species/style):
<PASTE the bible's locked identity block verbatim>
Scene action: <ONE main action>
Camera: <slow push-in | static medium | gentle side pan>
Mood: <quiet / emotional / soft / reflective>
Lighting: <consistent soft blue-gray night | warm golden hopeful>
Audio: natural room ambience + soft realistic SFX only. No music, no dialogue, no subtitles, no text.
Continuity: same YouTube Short as the previous clips — same character, style, lighting, tone.
```

### 3. Generate WITH the references, not text alone
- Preferred: attach the 3 Ingredients refs and generate via
  `flow_operator` (see `flow-generate`). Ingredients-to-Video is what actually
  holds the character — text repetition alone is the weak fallback.
- For a shot that must CONTINUE the previous one → use **Scene Extension** from
  the last accepted clip, not a fresh generation.
- To connect two planned shots → **First & Last Frame**.
- Try **Gemini Omni Flash** first for consistency/editing; **Veo 3.1** when you
  need scene-extension or last-frame control.

### 4. Consistency review — the part that makes 10 clips actually match
After generating, VERIFY every clip against the pack (prevention isn't proof):
```bash
python -m studio.consistency_check build runs/<slug>/clips --pack characters/mila -o runs/<slug>/consistency
```
This extracts 2 frames per clip (early + late — catches mid-clip drift) and
writes `consistency_review.json`. Then, for EACH clip: open its two frames AND
`character_front.jpg`, compare against `character_bible.md`, and fill the verdict:
- Set each checklist key true (OK) / false (drift): hair, outfit, face_shape,
  age, art_style, background, no_stray_text.
- **REJECT** if any of hair/outfit/face/age/art-style drift, background changed
  without the script asking, or stray text/logo/subtitle appears — give the
  specific `drift_reason`. Else **ACCEPT**.
Then tally the gate:
```bash
python -m studio.consistency_check summary runs/<slug>/consistency/consistency_review.json
```
It exits non-zero and lists exactly which clips to regenerate.

### 5. Accept / reject → regenerate only the failures
Delete each REJECTED clip file and re-run `flow_operator batch` — it's
idempotent, so only the missing (rejected) beats regenerate; accepted clips are
untouched. Re-review the regenerated ones. **Only ACCEPTED clips go to the
render.** Cap at ~2 regeneration rounds per clip; if a clip keeps drifting,
tighten its bible wording or switch that beat to a Scene-Extension of an
accepted neighbour.

## Voice rule (consistency across clips)
Do NOT rely on Veo's native voice for the narrator — it varies clip to clip.
Use Veo/Flow audio for **ambience + SFX only** (room tone, rain, footsteps,
pencil scribbles). Generate ONE continuous narrator voice for the whole video
(Kokoro via `voice-tts`, or an ElevenLabs clone if the user has one) and lay it
over the clips. `produce.py`'s built-in-audio detection keeps the clip's ambience
where present; the single narration spine stays emotionally consistent.

## The speed question — "10 clips takes forever, what do I do?"
It IS inherently longer — you can't make Veo render faster. Make it cost you no
attention instead of no time:
- **The reference pack is per-character, not per-video.** Generate it once; every
  future video of that character skips step 1 entirely.
- **References are images (fast/cheap); only the clips are slow video.** Don't
  confuse the two — the expensive part is unavoidable, the setup is amortized.
- **Run the clips as an UNATTENDED batch** (`flow_operator batch`) with the
  auto-consistency gate. Wall-clock stays ~15-25 min for 10 clips, but your
  hands-on time is ~0 — start it and walk away.
- **Only regenerate the drifted clips**, never the whole video — the review gate
  names exactly which ones.
- **Validate the pack on a SHORT video first** (4-6 clips) before committing to a
  10+ clip piece — cheaper to discover a bad character lock early.
- **Reuse accepted clips across videos** where the action is generic (establishing
  room shots, hands-on-mug b-roll) — a small accepted-clip library cuts future
  generation counts.

## Hand-off
Accepted, consistency-checked clips (named `beatNN.mp4`) → `produce.py --clips`
→ render → `brutal-review` (which also re-checks sync). The character bible +
pack persist in `characters/<name>/` for the next video.
