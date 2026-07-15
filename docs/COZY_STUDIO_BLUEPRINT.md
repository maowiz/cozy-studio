I'll write this blueprint directly from the research and red-team inputs. The three adversarial lenses are decisive and I'm applying their fixes throughout, not appending them. Let me produce the definitive master blueprint.

---

# THE COZY STUDIO â€” Master Blueprint
*A Claude-Code-brained super video production studio for faceless animated vertical mental-health & self-improvement Shorts. Built for a no-GPU Windows i5 / 16GB box, local TTS now, text-to-video later, monetization-safe by construction.*

> **What the red-team changed (read this first).** The original design was A-grade taste, 12-month scope, sized for a team. This blueprint is the corrected version: **~9 skills not 21, ~12 scripts not 70, zero new frameworks.** The single biggest fix is **sequencing** â€” you extend and *render-prove* the editor-os EDL fields BEFORE writing any skill that emits them, or skills just produce JSON that renders identically to today. Four "local $0" generators (ACE-Step, Stable Audio, ncnn-Vulkan upscale, RIFE) are **GPU tools in disguise** and have been demoted to LATER. FastSD and parallax are **draft-only, not shippable**. The true no-GPU product is **CPU-spine + one small cloud-image budget**, and for *this* niche that needs no t2v to be A-grade. AI music/character are **not ownable moats** (2026: AI output isn't copyrightable, isn't Content-ID-registrable) â€” so they're disposable assets gated defensively, never sold as brand equity.

---

## 1. THE VISION + CORE PRINCIPLES

**The vision (one paragraph).** One Claude-Code-brained studio that takes a cozy-2D mental-health idea and walks it to an upload-ready 9:16 Short â€” script, scene plan, voice, visuals, motion, music, captions, grade, QC, publish â€” where Claude supplies the *craft* (it writes, directs, paces, and critiques like a top faceless creator), a small deterministic Python layer supplies the *spine* (one evolving `project.json` manifest, a linear driver, journaled stage outputs), and the user's existing **editor-os FFmpeg compiler** supplies the *render core* (no Remotion, no Chromium, ~5 min/video on the i5). It runs **today at near-zero cost** on the CPU for everything that is genuinely CPU-viable (writing, voice, captions, mix, grade, QC), spends a **few cents per video on cloud hero images** for the one thing the CPU can't do well (shippable cozy-2D frames), and **scales by editing config â€” not rewriting the brain** â€” the day a cloud/t2v/GPU key arrives.

**The core design principles.**

1. **One manifest, the EDL is a projection.** A single `project.json` per video is the source of truth; the EDL fed to editor-os is a *flattened view* of it, not a parallel schema. The script's **per-scene beat array is the keystone** â€” it simultaneously drives clip pairing, grade arc, caption timing, music energy, and voice prosody. One artifact, total coherence. *This is the thing that makes it a studio and not 13 bolted-on tools.*
2. **Claude owns craft, code owns control, editor-os owns render.** Three clean layers. Claude never touches FFmpeg argv; the orchestrator never makes a creative call; editor-os never decides *what* to make.
3. **Render-prove the contract before writing skills.** Every new EDL field must visibly change a re-render of the canonical 13-scene Short *before* a skill is allowed to emit it. Schema-and-compiler first, skills second. (This is the inverted critical path the red-team demanded.)
4. **Free/local default, config-only flip to paid.** Every asset stage has a provider ladder whose first rung is free/local and whose paid rungs are pre-wired but budget-gated. The first paid flip is **cloud images** (highest quality-per-dollar), not t2v.
5. **License gate is the first filter â€” and it gates two different things.** `claim_defense` (am I allowed to use this? â†’ avoid takedowns) is separate from `ownership_registrable` (can I own/protect this output at all?). For a faceless AI channel, most assets are `ownership_registrable: false` and the studio is designed around that truth, not in denial of it.
6. **Critique against numbers, never vibes.** QC is a deterministic FFmpeg battery + a Claude checklist that judges *measured* values against thresholds and emits PROMOTE/HOLD/REROLL. Pure LLM self-review provably degrades quality, so it's banned.
7. **Time is scarcer than money here.** On a no-GPU i5, render wall-clock and model-load RAM are the binding constraints. The orchestrator tracks **CPU minutes** alongside dollars; the pre-render gate is ruthless so the post gate rarely runs twice.
8. **One end-to-end smoke test beats sixty per-skill evals.** A single test that renders the canonical Short green/red is the real protection against upstream churn. Pin every dependency; quarantine each cloud adapter behind one thin interface so a broken SDK disables one tier, never the pipeline.

---

## 2. THE MODULE MAP

For each stage: **best-of-breed pick** (no-GPU-now option Â· cloud/later option), the **"on steroids" upgrade**, and the **one-line why**. Tier labels reflect the red-team reclassification â€” what's honestly CPU-viable vs GPU-in-disguise.

### Ideation / niche  Â·  *Phase: LATER (you bring the idea now)*
- **Pick:** NOW â€” `creator-taste` cheat-sheet (mental-health autocomplete seeds: "why do Iâ€¦/how to stopâ€¦/is it normal toâ€¦", the 3 hook types) + you supply `--brief`. Â· LATER â€” DIY **YouTube Data API v3** outlier engine (own score = views Ã· channel-median; velocity = views Ã· hrs-since-publish) fused with **Apify** comment-mining + optional **ViralMint** Scout (MCP).
- **On steroids:** a SQLite **idea ledger** that learns which hook formulas win on *your* channel and biases future ideation â€” a feedback loop a stateless agent lacks.
- **Why:** ideation is the heaviest new build and the *furthest* from "finished video"; the cheat-sheet gives 80% of the value at 2% of the cost until "what to make" is genuinely the bottleneck.

### Scripting / storytelling  Â·  *Phase: 0 (keystone)*
- **Pick:** NOW & LATER â€” **Claude itself** (Opus/Sonnet), already in the agent, zero new cost. No SaaS.
- **On steroids:** emit an **EDL-native beat array** (`{narration_text, beat_role:hook|tension|turn|payoff|cta, emotion_tag, target_seconds, loop_state, hook_variant_id, visual_prompt?}`); an **open-loop ledger** that refuses to ship a loop it never closes; **anti-slop + mental-health-safety double audit**; 2â€“3 hook variants for A/B.
- **Why:** the beat array is the keystone every downstream stage keys off â€” one object, total coherence, and it scales unchanged when t2v arrives (the beat just gains `visual_prompt` fields).

### Script â†’ t2v prompts  Â·  *Phase: LATER (the week you buy a key)*
- **Pick:** a deterministic **`t2v-prompt-compiler`**: EDL scene â†’ versioned 7-slot **shot-card JSON** (Subject/Action/Context/Cinematography/Style-Ambiance/Audio/Negative) â†’ pure-Python dialect translator (Veo/Kling/Sora/WAN).
- **On steroids:** **auto-negative synthesis** (highest-ROI credit-saver) + seed/cost ledger + style-bible lock.
- **Why â€” red-team override:** do **not** build 6-provider dialect translators against mocks now; the dialects will have changed by the time you get a key. Write this against *real API docs* the week the key lands. **Cut from Phase 0 entirely.**

### Character / style consistency  Â·  *Phase: when images turn on (folded into image-gen)*
- **Pick:** **edit-from-locked-reference, never retrain** â€” mint ONE canonical character sheet in the cloud (Nano Banana Pro / FLUX Kontext), human-approve, freeze; reuse forever. Â· LATER â€” Z-Image Turbo LoRA via Ostris AI-Toolkit when a GPU exists.
- **On steroids:** a **Character Bible JSON** (canonical refs, identity-token block, palette LUT path, provider ladder, seed policy, cache dir) â€” consistency as a version-controlled asset, not luck. Palette cohesion enforced deterministically via **FFmpeg `lut3d`** in editor-os, generator-agnostic.
- **Why + new mandatory gate:** the character is the one asset whose license/IP error is *unrecoverable* (every future video inherits it). So add a **one-time IP-similarity check at mint** (reverse-image search + "does this resemble a known franchise?" judge) before freezing. Collapse this into `image-gen` for v1 â€” it's a paragraph + a cache folder, not a 4-script skill.

### Voice / TTS  Â·  *Phase: 0 (after a boot benchmark)*
- **Pick:** NOW â€” **Kokoro-82M** (Apache-2.0, CPU, TTS-Arena #1; ~2Ã— faster than realtime, so 60s VO â‰ˆ 30s render). Replaces Piper. Â· LATER â€” cloud burst to **Azure Neural** or **Fish Audio S1** (not ElevenLabs by default).
- **On steroids:** a Claude **Voice-Director** "emotion compiler" (arc-tag â†’ voice-blend + speed + prosody rewrite); engine-agnostic `{warm}{soft}{pause=Nms}` tag layer; **whisper-loopback QA** (re-transcribe, diff, auto-fix mispronounced clinical terms); a **signature voice-blend** as brand voice (no cloning-likeness risk).
- **Why:** clear naturalness jump over Piper at $0 on CPU; the tag layer means the *same* annotated script lights up cloud engines later with zero rewrite. *Caveat: pin the voice id + whisper model (`small int8`); budget ~1.5â€“3 min TTS compute/video because of the loopback loop; don't oversell Kokoro's emotional range.*

### Image generation  Â·  *Phase: 2 â€” and this is the FIRST paid flip*
- **Pick:** NOW (draft only) â€” **FastSD CPU** (OpenVINO) for storyboards/layout at 512px. Â· SHIPPABLE â€” **cloud hero frames**: Nano Banana Pro (~$0.13/img, character-consistent) / Z-Image Turbo (Apache) / Ideogram (text cards) / Recraft (SVG icons).
- **On steroids:** a JSON **frame-spec** contract (`scene_id, prompt, negative, style_id, character_refs[], aspect, seed, provider_hint, needs_text, needs_vector, budget_cap`); cache-by-hash so re-renders are free; a CLIP-similarity reroll gate; a **license linter** (allow Apache schnell/klein/Z-Image + licensed cloud; block FLUX[dev]/Midjourney for owned work; log SynthID).
- **Why â€” the honest core of the whole studio:** CPU-local cannot produce *shippable* 9:16 cozy-2D frames â€” FastSD 512px 1-step is storyboard-grade. **Visual quality is gated on the cloud-image flip, full stop.** This single ~$0.50â€“1.50/video spend is what moves the channel from "looks generic-AI" to "A-grade." It lands *before* music-gen and t2v.

### Text-to-video / image-to-video  Â·  *Phase: 5 (LATER, last flip)*
- **Pick:** NOW â€” **no-GPU parallax-2.5D** (depth-slice + per-layer FFmpeg drift + particle overlays) as an editor-os feature, $0. Â· LATER â€” **image-to-video** (not t2v) via fal.ai/Replicate queue: **Seedance 2.0 Fast** (~$0.022/s, best stylized-2D identity hold), **WAN 2.6** (~$0.05/s, Apache fallback); Kling/Veo hero-only; hard cap â‰¤3 scenes (~$0.50/video).
- **On steroids:** provider-agnostic `motion(scene, tier) â†’ mp4` adapter with `[no_gpu_parallax($0), fal_i2v, replicate_i2v]` backends; **fal MCP queue + webhooks** so Claude keeps planning instead of blocking on a 60â€“120s render; the canonical character sheet as the i2v reference for cross-scene identity.
- **Why + two reality checks:** (1) for cozy mental-health, **static-illustration-with-gentle-parallax is a *preferred* aesthetic** â€” calm > kinetic â€” so the t2v gap barely matters; i2v is polish, not a step-change. (2) Parallax's hidden cost is the **depth map** (CPU DepthAnythingV2-Small is secondsâ€“tens-of-seconds/frame): use **precomputed-and-cached** depth or hand-authored 2â€“3-layer cutouts NOW; DepthFlow real-time is LATER/GPU. **Free-tier Kling/Hailuo/Sora are prototype-only** (watermark + personal-use ToS) â€” never in a monetized upload.

### Scene planning / storyboard  Â·  *Phase: 0*
- **Pick:** **`scene-planner`** â€” directorâ†’sceneâ†’shot passes (pattern borrowed from MovieAgent/VideoDirectorGPT, heavy back-ends dropped); structured Pydantic/Instructor output. Â· faster-whisper (already owned) for reconcile.
- **On steroids:** **closed-loop timing** â€” plan durations forward from WPM (110â€“150, 8â€“10s beats, fresh stimulus every 3â€“6s, micro-cuts to win the 3-second hook) â†’ run TTS â†’ **faster-whisper word-timestamp reconcile** â†’ snap boundaries â†’ let editor-os **SLOW-FILL** absorb residual drift. Motion DSL `{type, from, to, anchor}` from cheap CPU saliency.
- **Why:** the plan becomes a *sync contract*, not a guess â€” and you already own whisper + slow-fill, so this is mostly prompt + one reconcile script. *Cut the local Ollama/Gemma "draft pass" â€” Claude is already the brain; a quantized LLM on a 16GB no-GPU box adds RAM pressure to save $0.*

### Editing / assembly / pacing  Â·  *Phase: 1 (the critical-path build)*
- **Pick:** **editor-os** + `editing-craft`. Â· **auto-editor** (Unlicense) narration pre-pass; **scriptituk/xfade-easing** (MIT, stock-FFmpeg `expr=`, no custom build).
- **On steroids â€” as tunable JSON numbers, not prose:** per-scene **`pacing`** (`target_shot_dur`, `sub_cuts`) mapped from the mood arc (anxious 1.5â€“2.5s, calm/hopeful 4â€“6s); **J/L split-edits** (`audio_lead`/`audio_tail`, 0.3â€“1.0s pre-cut audio leads); **eased transitions** (cozy whitelist: soft dissolve, gentle wipe â€” never spins/glitches); narration dead-air trimmed to half (0.08s floor).
- **Why:** this is where you beat OpenMontage's prose "director skills" with deterministic, re-cuttable numbers â€” and **these EDL fields are the gating dependency**, so they get built and render-proven *before* any skill emits them.

### Captions  Â·  *Phase: 0 (already works; upgrade in place)*
- **Pick:** **`animated-captions`** â€” ASS/libass burned by FFmpeg (no Chromium); faster-whisper word timestamps; subtitle-studio preset patterns (MIT); OFL fonts only.
- **On steroids:** **active-word rendering** (full phrase visible + spoken word recolored AND `\fscx/\fscy` popped â€” the single biggest jump from one-word karaoke toward the CapCut/Submagic ceiling); AI keyword emphasis (15â€“25%, one brand color max); **safe-zone-aware** placement (avoid bottom ~484px TikTok / 310â€“450px Reels, right stack ~120â€“140px); presets (Cozy / Calm-Reels).
- **Why:** matches the visual ceiling of paid tools on CPU, deterministically, and the active-word page model stays the data contract if a cloud caption renderer is ever swapped in.

### Music / SFX  Â·  *Phase: 3 (keys), but resolver ships Phase 0 with library tier only*
- **Pick:** NOW â€” **curated local CC0/PD library** (Pixabay/Mixkit/YT-Audio-Library cache) + **Freesound CC0** SFX. Â· HERO â€” **paid human-composed royalty-free** (Uppbeat/Epidemic-class, ~$10â€“15/mo) for tracks you need to actually clear.
- **On steroids:** **arc-driven music automation** â€” extend the EDL with a `music_arc` block reusing the per-scene emotional arc; the compiler emits FFmpeg `volume`/crossfade envelopes so energy tracks the story and the **swell apex lands on the hopeful turn** (snapped to a librosa-detected downbeat); **sidechain duck + 2â€“4kHz de-mask** so VO stays crisp at a higher music level.
- **Why â€” red-team override:** **ACE-Step 1.5 and Stable Audio Open Small are GPU tools** (VRAM-spec'd, multi-minute on CPU, multi-GB resident in your 16GB) â†’ demoted to LATER. Worse, **AI music isn't US-copyrightable and isn't Content-ID-registrable in 2026** â€” so "AI signature LoRA as brand moat" is a *non-asset* and is **cut**. AI audio, if ever used, is disposable B-roll bed only. The lovable 90% NOW is a curated CC0 folder + the arc automation + a good duck.

### Grade / enhance / upscale  Â·  *Phase: 1 (finishing chain) â€” AI half is LATER/near-dead*
- **Pick:** NOW â€” **FFmpeg finishing chain** (`gbrpf32le` float â†’ gradfun/deband â†’ mood grade â†’ unsharp â†’ subtle temporal grain â†’ vignette â†’ yuv420p) + **`lut3d`** palette lock. Â· LATER/optional â€” content-aware AI upscale.
- **On steroids:** the finishing chain *is* the steroid â€” deband+grain+restrained grade (sat 0.9â€“1.1) is "95% of the pro jump" and makes platform re-compression look intentional.
- **Why â€” red-team override:** **ncnn-Vulkan upscale on Iris Xe and RIFE are GPU-in-disguise** (many i5-12xxx desktop parts are UHD 730/770, not Iris Xe; CPU fallback is 30sâ€“2min+/frame). And since hero frames are *generated natively at 1080Ã—1920 in the cloud*, you rarely need super-res at all â€” a cozy-2D faceless channel sources almost no low-res stock. **Cut AI-upscale/RIFE from the NOW path; keep only the FFmpeg finishing chain.** If SynthID-watermarked hero frames *are* ever upscaled, that strips provenance â†’ do FFmpeg-only finishing on them or re-attach a synthetic-media label at publish.

### QC / retention  Â·  *Phase: 0 (FFmpeg battery + checklist) â€” no ML*
- **Pick:** **`quality-qc-retention`** â€” a **two-gate sandwich**: PRE-render scores the EDL/script (hook-word â‰¤3s, proven hook structure, media â‰¥ narration for sync, predicted caption CPS â‰¤17, scene/duration sanity); POST-render runs a deterministic FFmpeg battery (ebur128 âˆ’14 LUFS / TP â‰¤ âˆ’1, freezedetect, blackdetect, silencedetect, CAMBI banding on flat 2D gradients, optical-flow motion floor, caption overlap, A/V duration match).
- **On steroids:** the **DETERMINISTIC-CRITIC rule** â€” Claude judges *measured numbers vs thresholds* and emits **PROMOTE / HOLD / REROLL with the exact EDL fix** ("scene 4 flow 0.3 < 0.8 â†’ raise zoompan rate"; "CPS 22 > 17 â†’ split caption block"), never a vibes-based pass/fail. **Hook-Lab** pre-gate: 3 hook variants scored, winner auto-selected, zero extra renders.
- **Why â€” red-team override:** the **GBM retention regressor that "retrains monthly" is fantasy** at 10â€“30 videos of data (it'll lose to a rubric). **Cut the regressor and the training pipeline.** The deterministic FFmpeg battery is the genuinely valuable, measurable part; keep it. Audio is weighted heavily (2026 VQualA finding). Revisit ML only after ~100 published videos, if ever.

### Publishing / SEO  Â·  *Phase: 4 (loop), metadata+thumbnail ship Phase 0*
- **Pick:** NOW â€” **local deterministic metadata + Pillow thumbnails + manual upload** (YouTube direct only). Â· LATER â€” **YouTube Data API** direct (1600 units/upload, 6/day cap) + everything else via **Upload-Post** (official audited APIs, free tier 10/mo â†’ ~$16/mo).
- **On steroids:** a **`distribution.json`** contract (title candidates + scores, description, tags, pinned comment, thumbnail{frame_ref, hook_word, variants:3}, per-platform overrides, schedule slot); a **local CTR rubric calibrated to your own past winners** (the thing paid tools charge for, from first-party data); **the feedback loop** â€” after ~72h, pull `audienceRetention` swipe-away point + traffic sources, classify over/under-performers, append structured learnings to the ideation backlog so the next batch's prompts are constrained by real retention data. *(This loop is what beats OpenMontage, which stops at distribution export.)*
- **Why:** ToS hard rules are non-negotiable and baked in â€” **bake audio into the file** (IG music API is forbidden; editor-os already does this), respect quotas, never use unaudited TikTok direct-post for public (stuck SELF_ONLY). Skip the multi-platform API routing until you're shipping volume.

---

## 3. THE ARCHITECTURE

### 3.1 The data contract â€” `project.json` (the spine)
One file per video, journaled, append-mostly. Every stage **reads the whole thing and writes its own block**; later stages enrich earlier ones. The EDL is a **derived flattened view**, never a parallel file.

```
project.json
â”œâ”€â”€ meta            { project_id, niche, series_id, status, schema_version }
â”œâ”€â”€ budget          { cap_usd, research_cap_usd, spent_usd, reserved_usd,
â”‚                     per_batch_cap_usd, monthly_kill_usd, max_paid_rerolls:1 }
â”œâ”€â”€ time            { render_minutes_spent, est_render_minutes }   # NEW: CPU-time is the scarce resource
â”œâ”€â”€ idea            { brief, hook_formula, angle, evidence[], arc_intent, series_slot, scores{} }
â”œâ”€â”€ script          { beats[] }                 # â† EDL-NATIVE KEYSTONE (see 3.3)
â”œâ”€â”€ scene_plan      { scenes[] }                 # directorâ†’sceneâ†’shot, WPM-timed then whisper-reconciled
â”œâ”€â”€ style_bible     { palette_hex[], style_token, negative_bank, art_type }
â”œâ”€â”€ character_bible { character_id, canonical_refs[], identity_token_block,
â”‚                     lut_path, provider_ladder, seed_policy, ip_check:{passed,method,date} }
â”œâ”€â”€ assets          { per scene_id: {image_path|shot_card_ref, motion_tier, motion_budget, art_type,
â”‚                     synthid_present:bool, postproc_applied:bool} }
â”œâ”€â”€ voice_manifest  { per scene_id: {engine, blend, speed, prosody_text, lufs, padding} }
â”œâ”€â”€ music_arc       { energy_curve[], stems[], downbeats[], hero_track:bool,
â”‚                     claim_defense:{license,source,date}, ownership_registrable:bool }
â”œâ”€â”€ captions        { preset_id, pages[], emphasis_words[], safe_zone }
â”œâ”€â”€ edl             { â† DERIVED projection; the cut (see 3.2) }
â”œâ”€â”€ qc              { prerender_scorecard, postrender_scorecard, verdict }
â”œâ”€â”€ distribution    { title_candidates[], thumbnail{variants:3}, schedule_slot, per_platform_overrides }
â”œâ”€â”€ decision_log    [ {stage, choice, alternatives[], confidence, cost_usd, render_min, license, reasoning} ]
â””â”€â”€ stage_status    [ {stage, status, artifacts[], cost_snapshot, ts} ]   # = resume (skip stages with output)
```

### 3.2 The EDL â€” a projection, with the new craft fields
The scene plan **is the EDL minus asset paths**. The compiler consumes a flattened view assembled from `scene_plan + assets + voice_manifest + music_arc + captions`. New fields (each render-proven before any skill emits it):

```
edl.scenes[] = {
  id, narration_text, est_duration, beat_role, mood,
  asset_ref, art_type,
  motion: {type:"zoompan|parallax", from, to, anchor[x,y]},   # parallax depth precomputed+cached on CPU
  pacing: {target_shot_dur, sub_cuts[]},                       # NEW: emotionâ†’cadence
  transition_in: {type, easing:"cubic-in-out", gl_name},       # NEW: xfade-easing expr
  audio_lead, audio_tail,                                      # NEW: J/L split-edit
  caption_page_refs[]
}
edl.audio = { voice_spine, music_arc, sfx_bed, ducking, lufs:-14, tp:-1 }
```

### 3.3 The keystone â€” the EDL-native script beat
```
beat = { narration_text, beat_role:hook|tension|turn|payoff|cta,
         emotion_tag, target_seconds, loop_state:open|hold|close,
         hook_variant_id, visual_prompt?(gains fields when t2v lands) }
```
This one object drives clip pairing **+** grade arc **+** caption timing **+** music energy **+** voice prosody. It is why the studio is coherent rather than 13 loose handoffs (OpenMontage's weakness).

### 3.4 Where editor-os is the render core
editor-os is **the** render/edit/grade/caption/mix stage â€” the proven CPU spine. We **keep it and add craft as JSON numbers**, never a new engine. Build order on it (the critical path): (1) extend `schema/edl.schema.json` + compiler for `pacing`, then `transition.easing` (xfade-easing wiring), then `audio_lead/tail` (offset audio vs video boundaries in the existing separate voice-spine + SFX-bed), then `music_arc` (envelope code in `editor/music.py`), then `lut3d` in the grade stage, then the `enhance/` finishing chain. **Each one validated by re-rendering the canonical 13-scene Short and eyeballing the diff before moving on.** Remotion/Chromium never enters this machine.

### 3.5 OpenMontage â€” reuse vs replace
| OpenMontage piece | Verdict |
|---|---|
| Manifest + checkpoint + decision-log *pattern* | **REUSE** (as `project.json` + journaled `stage_status`) |
| 7-dim provider scoring + CostTracker discipline | **REUSE the pattern**, per-module, but caps become per-video/batch/month (see 3.7) |
| Free-path ethos (free stock, Piper) | **REUSE philosophy, upgrade picks** (Kokoro > Piper, CC0 library > AI-gen) |
| Stage decomposition shape | **REUSE the shape** as a *linear* driver, not turn-by-turn agent judgment |
| Single generic reviewer | **REPLACE** with deterministic-critic + IP/safety judges |
| Markdown prompts read at runtime | **REPLACE** with typed JSON (frame-specs, shot-cards) |
| **Remotion + headless-Chromium renderer** | **REPLACE entirely** with editor-os FFmpeg compiler |
| HyperFrames "video at image cost" | **REIMPLEMENT** as no-GPU FFmpeg parallax (not Remotion) |
| Its research step | **DEFER**, then beat with the DIY YouTube outlier engine |
| The journaled state machine / crash-resume framework | **DROP for now** â€” at 5 min/render, re-running beats building resume; "resume" = skip stages whose output block exists |

### 3.6 How Claude orchestrates
- **Layer A â€” linear driver (plain Python, no LLM, no framework).** Extend the existing `make.py`. Walks stages in order, writes each stage's block into `project.json`, and on restart **skips any stage whose output block already exists** (that's resume â€” ~20 lines). Tracks dollars **and** render minutes. *No state-machine, no `dispatch_stage.py`, no CostTracker framework â€” that's deferred until batch volume or real per-stage cloud cost justifies it.*
- **Layer B â€” the Skills (Claude's craft brain).** A Claude Code plugin bundle of SKILL.md skills. **Most skills carry ZERO helper scripts** â€” the body teaches Claude to call editor-os/ffmpeg directly. Scripts exist only for genuinely deterministic, repeatedly-invoked logic (whisper reconcile, the FFmpeg QC battery, ASS builder, checkpoint/resume I/O). **~12 scripts total, not 70.**
- **Checkpoints / sub-agents / budget gates:**
  - *Checkpoints* = the `stage_status` blocks; human-approval gate before the first dollar is spent (idea approval) and before publish.
  - *Sub-agents* = used sparingly for the **deterministic-critic** review pass and the **IP-similarity** judge â€” not a fresh sub-agent per stage (that's deferred infra).
  - *Budget gates* = the per-video / per-batch / monthly ceilings in 3.7, enforced **pre-flight** by summing reservations, plus a per-asset reroll budget. A **paid dry-run release gate** ($1 ceiling) calibrates real cost the first time any cloud tier flips on.

### 3.7 Cost & monetization architecture (red-team-hardened)
- **True ceilings, enforced pre-flight, not per-action.** `budget.cap_usd` is a per-video hard ceiling (sum of all reservations must fit *before* the video starts); plus `per_batch_cap_usd` and a `monthly_kill_usd` account-level kill switch. Per-action approval is necessary but not sufficient â€” the running total gates.
- **Reroll budget.** `max_paid_rerolls: 1` per asset; all reroll/Hook-Lab/"loop-until-dry" loops run on the **free tier**, only the final promoted candidate escalates to paid. Cumulative reroll spend logged per `scene_id`.
- **Ideation cost line.** `research_cap_usd` is separate; default ideation to free autocomplete/PAA; paid Apify/YouTube scrapes are opt-in per batch with a unit estimate; cache aggressively in the idea ledger (dedupe by query+date).
- **License gate, two fields.** Every asset records `claim_defense` (license/source/date â€” proves you may use it) AND `ownership_registrable` (boolean â€” can this output be owned/Content-ID-protected at all). **AI-generated audio/images force `ownership_registrable:false`.** The denylist lives in a versioned **`licenses.json`** (model â†’ `{spdx, commercial_ok, content_id_safe, source_url, verified_date, sha}`) read by `license_lint.py`, with a **`verified_date` staleness gate that fails closed** â€” not as prose in a skill body that rots.
- **Cache carries license.** Every cached audio/image entry must store license + source + retrieved-date; missing-license = blocked. (YouTube Audio Library license is *for use in YouTube videos* â€” re-verify before reusing the same track on TikTok/IG.)
- **SynthID handling.** Per hero image, log `synthid_present` + `postproc_applied`; don't AI-upscale watermarked frames (strips provenance) â€” FFmpeg-only finishing, or mandatory synthetic-media label at publish (`distribution.json` slot is required, not "auto").
- **IP gate at character-mint.** Reverse-image + franchise-resemblance judge before freezing the canonical sheet â€” the one unrecoverable error, gated before it becomes systematic.

---

## 4. THE SKILLS CATALOG

**~9 skills, ~12 scripts, packaged as one Claude Code plugin** (`marketplace.json`). Every skill: gerund/noun name â‰¤64 chars, third-person trigger-rich description â‰¤1024 chars, body â‰¤500 lines, progressive disclosure, forward-slash paths, scripts executed-not-loaded, output is a typed JSON artifact into `project.json`. **Build-first marked â˜….**

### Module skills
1. **â˜… `scriptwright`** (script-storytelling) â€” turn an idea into the EDL-native beat array; Hookâ†’Tensionâ†’Turnâ†’Soft-CTA; open-loop ledger; anti-slop + mental-health-safety double audit; 2â€“3 hook variants. *Scripts: none (Claude is the engine; `openloop_check.py` optional).* **Keystone â€” build first.**
2. **â˜… `scene-planner`** â€” directorâ†’sceneâ†’shot; WPM forward-timing â†’ whisper reconcile â†’ SLOW-FILL; motion DSL with saliency anchor; Pydantic ScenePlan â†’ EDL. *Scripts: `whisper_reconcile.py`, `validate_sceneplan.py`.*
3. **â˜… `editing-craft`** (pacing-and-assembly) â€” emotionâ†’cadence `pacing`, J/L `audio_lead/tail`, eased transitions, auto-editor narration tighten. *Scripts: `auto_editor_prepass.py` (the rest is JSON the extended compiler honors).* **Build right after the EDL fields render-prove.**
4. **â˜… `voice-tts`** (Voice Director) â€” Kokoro default + emotion compiler + engine-agnostic tags + whisper-loopback QA + signature blend + pronunciation lexicon. *Scripts: `kokoro_render.py`, `whisper_loopback.py`.* **Build after the 16GB boot benchmark.**
5. **â˜… `animated-captions`** â€” active-word ASS from whisper word timestamps; presets (Cozy/Calm-Reels); keyword emphasis; safe-zone law; OFL fonts. *Scripts: `build_ass.py`.* (Captions already work â€” upgrade in place.)
6. **â˜… `quality-qc-retention`** â€” two-gate sandwich; deterministic-critic PROMOTE/HOLD/REROLL; Hook-Lab. **No regressor.** *Scripts: `qc_postrender.py` (FFmpeg battery), `hook_lab.py`.*
7. **â˜… `music-sound-design`** â€” license-gate-first two-tier resolver (**curated CC0 library NOW**; paid human-composed for hero); arc-driven `music_arc` automation; sidechain duck + de-mask. **No ACE-Step/Suno/Stable-Audio NOW.** *Scripts: `music_resolver.py`, `license_log.py`.*
8. **`image-gen`** (folds in character-consistency) â€” frame-spec contract; FastSD draft â†’ cloud hero; cache-by-hash; CLIP reroll gate; license linter; **IP-similarity gate at character-mint**; LUT palette lock. *Scripts: `route_frame.py`, `license_lint.py`.* **Phase 2 â€” the first paid flip.**
9. **`publishing-distribution`** (publish-os) â€” `distribution.json`; local CTR rubric on own winners; YouTube-direct now, Upload-Post later; Pillow thumbnails; the 72h feedback loop. *Scripts: `thumbnail_variants.py`, `build_distribution.py`.* **Metadata+thumbnail Phase 0; uploader Phase 4.**

### Meta / creator skills (collapsed from the original 7 â†’ 2)
10. **â˜… `creator-taste`** (think-like-a-top-creator) â€” **the merged north-star craft doc**: hook/tension/payload/CTA skeleton, 3-hook rule, pattern-interrupt, <15-word sentences, "character is the brand," the mental-health-sensitivity + monetization checklists, AND the ideation cheat-sheet (autocomplete seeds, hook types) so ideation needs no separate skill yet. *Refs: `hook-templates.md`, `good-bad-examples.md`, `hook-and-demand.md`. No scripts.* (Absorbs the original `hook-craft`, `retention-editing`, `brand-voice`.)
11. **`directing-shorts`** (orchestrator entry) â€” the **linear driver** brain: read `pipeline.yaml`, walk stages, write/skip-by-output-block, enforce success_criteria, run the deterministic-critic review, budget gates, post-upload reflection into `CLAUDE.md`. *Scripts (executed): `checkpoint_resume.py`, `validate_manifest.py`, `cost_track.py`, `reflect_learnings.py`.* **No state-machine framework.**

### Deferred to "Dream tier" (build the day the trigger arrives â€” NOT before)
- `ideation-trend-niche` (YouTube outlier engine + Apify + ViralMint) â†’ when "what to make" is the bottleneck.
- `t2v-prompt-compiler` + `motion-direction` i2v ladders â†’ the week you buy a t2v key, against real docs.
- `character-consistency` as its own skill, Z-Image LoRA, AI upscale/RIFE â†’ when GPU/cloud lands.
- The journaled state machine + CostTracker framework â†’ when batch volume justifies it.
- The retention regressor â†’ after ~100 videos, if ever.
- `writing-studio-skills` + the "â‰¥3 evals per skill" mandate + `self-review`/`hook-craft`/`retention-editing`/`brand-voice` as separate skills â†’ **never as specced**; folded in. `skill-creator` stays available as a tool; write evals only for the 2â€“3 skills where triggering matters (orchestrator entry, QC gate).

---

## 5. PHASED ROADMAP

Each phase: **wire-up Â· unlock Â· effort Â· no-GPU caveat.** Phases are ordered by the red-team's risk/quality sequencing â€” **render-prove the contract first; cloud *images* before music-gen before t2v.**

### Phase 0 â€” Works THIS week ($0, no-GPU, local TTS, existing/free assets, editor-os render)
- **Wire-up:** Extend `make.py` into the linear driver writing `project.json`. Author the 6 Phase-0 skills (`scriptwright`, `scene-planner`, `editing-craft`, `voice-tts`, `animated-captions`, `quality-qc-retention`) + `creator-taste` + `directing-shorts`. Build `licenses.json` + `license_lint.py`. **Run two 1-day spikes first: (a) Kokoro boots and renders in 16GB; (b) FastSD-CPU and the parallax look â€” to know if visuals are draft-only.** Music = curated CC0 library tier only.
- **Unlock:** idea (you bring it) â†’ upload-ready Short, fully on CPU, with Kokoro VO, active-word captions, arc-aware pacing, deterministic QC, manual upload. The **canonical 13-scene smoke test** goes green.
- **Effort:** ~1â€“2 weeks.
- **No-GPU caveat:** **visuals are the weak link** â€” FastSD 512px is storyboard-grade; this Phase is a **B-/C+ "competent-but-visibly-AI" Short**, excellent for testing hooks and proving the pipeline, not a flagship. Audio/captions/pacing/writing are already genuinely strong.

### Phase 1 â€” Render-prove the EDL craft fields (the real critical path)
- **Wire-up:** In editor-os, one at a time, build + render-verify: `pacing` â†’ `transition.easing` (xfade-easing) â†’ `audio_lead/tail` (J/L) â†’ `music_arc` envelopes (`editor/music.py`) â†’ `lut3d` grade hook â†’ the `enhance/` **FFmpeg finishing chain** (deband/grade/unsharp/grain/vignette). Each validated by re-rendering the canonical Short and eyeballing the diff.
- **Unlock:** the editor now *honors* what the skills emit â€” pacing varies by emotion, transitions ease, audio leads cuts, music swells on the turn, palette locks, the picture reads "pro/cozy." This is what turns Phase-0 JSON into visible quality.
- **Effort:** ~1 week (interleaves with Phase 0; this is the dependency the original design had backwards).
- **No-GPU caveat:** all CPU/FFmpeg, fine. **No AI upscale/RIFE** â€” finishing chain only. Keep the whole finishing chain in **one** filter pass; budget 3â€“8 min/render and re-renders on HOLD.

### Phase 2 â€” Add cloud IMAGE gen (the FIRST paid flip, the quality step-change)
- **Wire-up:** `image-gen` skill + `route_frame.py`; mint the canonical character sheet **through the IP-similarity gate**; frame-spec contract; cache-by-hash; CLIP reroll gate (free-tier rerolls, 1 paid). Set `budget.cap_usd` per video; run the **$1 paid dry-run release gate** to calibrate real per-image cost.
- **Unlock:** **shippable hero cozy-2D frames** â€” the channel jumps from "generic-AI" to **A-/A.** For this niche, static hero frames + Phase-1 parallax is the real product; **t2v is not required to be competitive.**
- **Effort:** ~3â€“5 days.
- **No-GPU caveat:** none for the cloud path (~$0.50â€“1.50/video). FastSD stays as the free *draft/storyboard* tier only; never shipped. Don't AI-upscale SynthID frames.

### Phase 3 â€” Add voice/music keys (cloud audio polish)
- **Wire-up:** TTS cloud burst (**Azure Neural / Fish S1**) wired behind the engine-agnostic tag layer for hero lines under cap; **one paid human-composed royalty-free music sub** (Uppbeat/Epidemic-class) for tracks that need clearance, gated by `hero_track` + budget.
- **Unlock:** boutique emotional peaks on the 1â€“2 highest-emotion lines; genuinely clearable hero music with a paper trail.
- **Effort:** ~2â€“3 days.
- **No-GPU caveat:** all cloud/CPU. **Do NOT add local ACE-Step/Stable-Audio** (GPU-in-disguise, and AI music isn't ownable/registrable anyway). Caps stay per-video; rerolls free-first.

### Phase 4 â€” Publishing / analytics loop (close the flywheel)
- **Wire-up:** `publishing-distribution` uploader â€” YouTube Data API direct (1600 units, 6/day) + **Upload-Post** for TikTok/IG/FB; `pull_analytics.py` for the 72h `audienceRetention`/traffic-source pull â†’ append learnings to the ideation backlog + `CLAUDE.md`.
- **Unlock:** render â†’ metadata â†’ 3 thumbnails â†’ schedule@best-time â†’ multi-post â†’ pull-analytics â†’ **winners feed next batch.** The self-improving loop OpenMontage lacks.
- **Effort:** ~3â€“5 days.
- **No-GPU caveat:** ToS hard rules enforced â€” audio baked in (IG), quotas respected, no unaudited TikTok public direct-post. Bake-in is already done by editor-os.

### Phase 5 â€” Add TEXT-TO-VIDEO / i2v (LATER, last flip)
- **Wire-up:** the week a key arrives â€” write `t2v-prompt-compiler` against **real** API docs (not mocks), the `motion(scene,tier)` adapter, **fal MCP queue + webhooks**. Default i2v = Seedance 2.0 Fast; WAN 2.6 fallback; hard cap â‰¤3 scenes (~$0.50). Paid dry-run release gate first.
- **Unlock:** subtle character motion / breathing on hero beats.
- **Effort:** ~1 week (mostly the real-doc dialect translator).
- **No-GPU caveat:** all cloud; **free-tier Kling/Hailuo/Sora are prototype-only** (watermark + personal-use). For cozy mental-health this is **polish, not a step-change** â€” diminishing returns vs the Phase-2 image flip.

### Phase 6 â€” Batch / scale (only when volume justifies it)
- **Wire-up:** *now* build the deferred infra if needed â€” journaled state machine + CostTracker framework + fresh-sub-agent-per-stage; optionally the `ideation-trend-niche` demand engine; revisit the retention regressor only past ~100 videos.
- **Unlock:** many-videos-per-batch with crash-resume and per-stage cost discipline that's worth not repeating.
- **Effort:** ongoing.
- **No-GPU caveat:** the free/local path must always still run even if every cloud SDK breaks â€” protected by the one end-to-end smoke test + pinned `requirements.lock`.

---

## 6. THE FIRST 5 CONCRETE STEPS

1. **Run the two make-or-break spikes (1 day total).** (a) Install Kokoro-82M ONNX; render a 60s narration on the i5; confirm it boots and stays inside 16GB alongside FFmpeg, and time it. (b) Generate 3 cozy-2D test frames with FastSD-CPU at 512px and prototype one parallax shot from a precomputed depth map â€” **eyeball: cozy or cheap?** These two results decide whether the NOW visual path is "draft-only + occasional cloud hero" (almost certainly yes). *Path to confirm/extend: `E:\vedeo repo\editor-os`.*
2. **Lock the contract.** Write the `project.json` schema and extend `schema/edl.schema.json` with the new fields (`pacing`, `transition_in.easing`, `audio_lead/tail`, `music_arc`, `motion.parallax`) â€” as schema only, with the beat-array as the keystone. Pin `requirements.lock` (Kokoro, faster-whisper `small int8`, FastSD model+512 cap) and stand up the canonical 13-scene **end-to-end smoke test**.
3. **Render-prove field #1 (`pacing`) on editor-os.** Add `target_shot_dur`/`sub_cuts` to the compiler; re-render the canonical Short; confirm anxious beats cut faster and the hopeful resolution holds longer. This single step proves the inverted critical path works before any skill writes the field.
4. **Author the keystone skill `scriptwright`** (+ `creator-taste` as its craft reference): emit the EDL-native beat array with the double audit and 2â€“3 hook variants. Feed one real `--brief` through it and inspect the JSON.
5. **Stand up `directing-shorts` as the linear driver** that chains `scriptwright â†’ scene-planner â†’ voice-tts (Kokoro) â†’ editor-os render â†’ animated-captions â†’ quality-qc-retention`, writing `project.json` after each stage and skipping stages whose output block exists. Render the first end-to-end Short with the new brain; it ships at $0 on CPU.

---

## 7. TOP RISKS + MITIGATIONS

| # | Risk | Mitigation |
|---|---|---|
| 1 | **Skills emit EDL fields the compiler silently ignores â†’ videos don't change** (the single most likely failure). | **Invert the order:** render-prove every field on editor-os (Phase 1) *before* a skill emits it. Each field validated by an eyeballed re-render of the canonical Short. |
| 2 | **Scope creep back toward 21 skills / 70 scripts / a state machine.** | Hard caps: ~9 skills, ~12 scripts, **zero new frameworks**; most skills carry no scripts. Anything bigger waits for an explicit Phase-6 trigger (batch volume / real per-stage cost). |
| 3 | **"$0 local" generators that are GPU-in-disguise** (ACE-Step, Stable Audio, ncnn-Vulkan upscale, RIFE) eat days and RAM for unusable output. | Reclassified to LATER/GPU. NOW = curated CC0 music, Freesound CC0 SFX, FFmpeg finishing chain. Pin model sizes so a "CPU stage" can't silently become a 5-min stage. |
| 4 | **Visuals read as generic-AI** (the real quality ceiling on no-GPU). | Accept FastSD as draft-only; make the **cloud-image flip the first paid step (Phase 2)** at ~$0.50â€“1.50/video. Lean on the niche truth: calm static-illustration-with-parallax is *preferred*, so the bar is on-brand warmth, not motion. |
| 5 | **Monetization landmine: AI music/character treated as ownable.** | Two-field license gate (`claim_defense` vs `ownership_registrable`); AI output forces `ownership_registrable:false`; **drop the AI signature-LoRA moat**; hero music = paid human-composed; **IP-similarity gate at character-mint** (the one unrecoverable error). |
| 6 | **Budget caps don't bind** (per-action, summed silently across video/batch). | True **per-video + per-batch + monthly kill-switch** ceilings enforced pre-flight by summing reservations; **reroll budget** `max_paid_rerolls:1` with all loops on free tier; `research_cap_usd` for ideation; **$1 paid dry-run release gate** the first time any cloud tier flips on. |
| 7 | **Upstream churn breaks adapters** (8+ live integrations, monthly version churn). | Pin everything (`requirements.lock` + pinned model revisions); **one end-to-end smoke test** as the canary; each cloud adapter quarantined behind one thin interface so a break disables one tier, never the pipeline; `licenses.json` with fail-closed staleness gate. |
| 8 | **Render wall-clock / 16GB RAM is the unmodeled bottleneck** (re-renders on QC HOLD). | Track **CPU minutes** in `project.json`; keep the finishing chain in one filter pass; make the **pre-render gate ruthless** so the post gate rarely runs twice; cut RAM-hungry local models (Gemma draft, local music/foley gen) from the box. |
| 9 | **SynthID stripped by post-processing â†’ "stripped provenance" penalty.** | Per hero image log `synthid_present`+`postproc_applied`; never AI-upscale watermarked frames; mandatory synthetic-media label at publish. |
| 10 | **Mental-health safety / harmful content slips through.** | Double audit in `scriptwright` (no diagnosis/cure, validate-before-advise, no shock) + a dedicated mental-health-sensitivity judge in the deterministic-critic review before render. |

---

## 8. HONEST REALITY CHECK

**What will be genuinely great (and why).** The **writing, voice, captions, pacing, mix, grade, and QC** will be legitimately strong â€” these are all CPU-viable and Claude-driven, and the architecture's coherence (one manifest, the beat-array keystone, arc-aware pacing/music, active-word captions, deterministic QC) is real, not aspirational. Kokoro is a clear step up from Piper at $0. The **license discipline and cost ceilings** are cheap to implement and genuinely protective. And the **niche is the studio's secret weapon**: cozy mental-health content *wants* calm, slow, static-illustration aesthetics â€” so the thing the no-GPU box is worst at (kinetic generative video) is the thing this niche least needs. With one small cloud-image budget, this is an honestly **A-/A monetizable channel** without a GPU and without t2v.

**What stays genuinely hard (and why).** **Shippable visuals are gated on cloud spend, period** â€” there is no free local path to hero-grade 9:16 cozy-2D frames on a no-GPU i5; FastSD is storyboard-grade. **True zero-spend output is B-/C+** and visibly AI-budget; it's for testing hooks and building the pipeline, not for a flagship. **Render wall-clock (3â€“8 min, multiplied by re-renders) and 16GB RAM are real constraints** â€” time, not money, is the scarce resource here. **AI-generated assets are never ownable or Content-ID-protectable** in 2026, so the channel must be designed around *not* being protectable rather than pretending otherwise. And **t2v, when it lands, is polish not transformation** for this niche â€” the cloud-image flip matters far more and lands far cheaper.

**The minimum-lovable version to aim at first.** Phase 0 + Phase 1 + Phase 2: **~9 skills, ~12 scripts, zero new frameworks, the EDL craft fields render-proven, and one small cloud-image budget.** That is: *you bring a brief â†’ Claude writes the beat array, plans scenes timed to a Kokoro voiceover, mints one on-brand cozy-2D character and hero frames in the cloud, the editor-os FFmpeg compiler cuts it with emotion-aware pacing, eased transitions, arc-driven CC0 music, and active-word captions, the deterministic QC gate says PROMOTE/HOLD/REROLL against measured numbers, and you upload it.* It ships this week on the CPU, it's monetization-safe by construction, one person can keep it alive, and it scales by editing config â€” not rewriting the brain â€” the day a cloud/t2v/GPU key arrives.

---

*Relevant existing code to build on (all absolute): `E:\vedeo repo\editor-os` (render core â€” extend `schema/edl.schema.json`, the compiler, `editor/music.py`, add the `enhance/` finishing stage and `lut3d` grade hook), `E:\vedeo repo\editor-os\make.py` (becomes the linear driver), and the new skills under `E:\vedeo repo\editor-os\skills\` packaged via `E:\vedeo repo\editor-os\marketplace.json`.*
