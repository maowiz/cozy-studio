# Official provider guidance — adversarially verified (2026-07-02)

Claims below were extracted from the PROVIDERS' OWN prompt guides and survived
3-vote adversarial verification in this studio's deep-research pipeline. Read
this alongside the model file you picked (veo.md / kling.md / seedance.md) —
where this file and a model file disagree, prefer this file (it's newer and
verified against the official source).

## The prompt-length dial DIFFERS BY MODEL (the single most useful finding)
- **Sora 2 (OpenAI, official):** prompt length is a control dial, not
  "longer is better." *"Shorter prompts give the model more creative freedom.
  Expect surprising results. Longer, more detailed prompts restrict the
  model's creativity"* — in exchange for control and consistency. For studio
  work (consistency matters), lean detailed — but know that surprising
  variation on a loose prompt is expected behavior, not failure.
- **Veo 3 (Google, official):** the opposite emphasis — *"The more detail you
  add, the more control you'll have over the final output."* High-detail
  prompting is the endorsed default.
- **Kling (official):** *simple* wording and sentence structure, and scope the
  described action so it completes within the 5–10s clip. Don't port a dense
  Veo-style prompt to Kling unedited.

## Verified per-model anatomy
- **Sora 2:** state camera framing, note depth of field, describe the action
  as TIMED BEATS, set lighting + palette anchors; dialogue goes in a dedicated
  block. **One camera move + one subject action per shot** — stacking moves is
  a documented failure mode (same as this skill's U5, now provider-confirmed).
- **Veo 3:** seven core elements — shot framing/camera motion, style,
  lighting, character descriptions, location, action, dialogue.
- **Kling:** `Subject (+description) + Subject Movement + Scene (+description)`
  plus optional `Camera Language + Lighting + Atmosphere`. Subject, motion,
  setting are the mandatory core.

## Verified native-audio guidance
- **Veo 3 generates dialogue natively** — either give a conversation topic or
  write the exact quoted lines in the prompt.
- **Veo 3 audio cue line:** explicitly describe the sounds and match them to
  the visuals, e.g. end the prompt with
  `Audio: Crunchy, sugary typing sounds, delighted giggles.`
  (This studio's `t2v_prompts.py` AUDIO_NOTE should become a real `Audio:` line
  when targeting Veo.)

## Verified character consistency
- **Sora 2 has a native Characters API**: ingest a 2–4 second reference video
  (MP4, 720p–1080p) and reuse the same character across generations without
  fine-tuning. For multi-character dialogue, label speakers consistently in
  alternating turns so lines attach to the right character.
- (Verbatim-repeated identity blocks — this skill's U7 and the studio's
  `character_sheet` mechanism — remain the text-only baseline for models
  without a reference feature.)

## Verified failure modes (Kling, official)
- Video models are **insensitive to numbers** — object counts ("10 puppies on
  the beach") won't hold. Don't build a shot around a specific count.
- **Complex physics fail**: a bouncing ball, a thrown object's trajectory.
  Write physically simple motion.

## Extracted but NOT fully verified (rate-limited mid-verification — treat as
plausible leads, re-verify before relying on them)
- Runway Gen-4: reportedly no negative-prompt support; prefers short simple
  prompts; i2v input image dominates style.
- Veo 3.1 "Ingredients to Video": reference-images feature for character/style
  consistency.
- Seedance/BytePlus: an eight-part official prompt structure; standard
  cinematography vocabulary understood.
- Anti-ID-drift technique: fixed seed + identical identity block ordering.
