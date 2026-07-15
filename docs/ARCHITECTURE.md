This is a design task, not an implementation task. I'll produce the SUPER STUDIO ARCHITECTURE directly from the research. No file reads needed â€” the research and my knowledge of the user's editor-os (from memory) are the inputs. Let me give a concrete, opinionated architecture.

---

# SUPER STUDIO ARCHITECTURE
*One Claude-Code-brained, CPU-now / cloud-later, monetization-safe cozy-2D mental-health Shorts studio*

## 0. The one-line thesis
**A deterministic code/JSON state machine owns the pipeline; Claude owns the craft inside each stage; editor-os owns the render. One evolving manifest (`project.json`) carries the project from idea to upload; the EDL is a *view* of that manifest used only for the cut. Every stage defaults to $0/CPU and has a pre-wired paid-tier flip that the day a cloud key arrives changes config, not code.**

---

## 1. THE DATA CONTRACT (the spine)

Two artifacts, one is derived from the other. This is the single most important design decision.

### 1.1 `project.json` â€” the evolving manifest (source of truth)
One file per video, append-only-ish, journaled. Every stage **reads** the whole thing and **writes its own block**. Nothing is thrown away; later stages enrich earlier blocks.

```
project.json
â”œâ”€â”€ meta            { project_id, niche, series_id, created, status, schema_version }
â”œâ”€â”€ budget          { cap_usd, spent_usd, reserved_usd, mode:"default_free" }
â”œâ”€â”€ idea            { brief, hook_formula, angle, evidence[], arc_intent, series_chain[], scores{7-dim} }
â”œâ”€â”€ script          { beats[] }          # EDL-NATIVE beat array (see below)
â”œâ”€â”€ voice_profile   { creator_dna_ref, niche_profile_ref, signature_blend }
â”œâ”€â”€ scene_plan      { scenes[] }         # directorâ†’sceneâ†’shot, timed forward from WPM
â”œâ”€â”€ character_bible { character_id, canonical_refs[], identity_token_block, lut_path, provider_ladder }
â”œâ”€â”€ style_bible     { palette_hex[], style_token, negative_bank, art_type }
â”œâ”€â”€ assets          { per scene_id: {image_path|shot_card_ref, motion_tier, motion_budget, art_type} }
â”œâ”€â”€ voice_manifest  { per scene_id: {engine, blend, speed, prosody_text, lufs, padding} }
â”œâ”€â”€ music_arc       { energy_curve[], stems[], downbeats[], hero_track:bool }
â”œâ”€â”€ captions        { preset_id, pages[], emphasis_words[], safe_zone } }
â”œâ”€â”€ edl             { â† DERIVED. the cut. see 1.2 }
â”œâ”€â”€ qc              { prerender_scorecard, postrender_scorecard, verdict }
â”œâ”€â”€ distribution    { title_candidates[], thumbnail{variants:3}, schedule_slot, per_platform_overrides }
â”œâ”€â”€ decision_log    [ {stage, choice, alternatives[], confidence, cost, reasoning, license} ]
â””â”€â”€ checkpoints     [ {stage, status, artifacts[], cost_snapshot, ts} ]
```

### 1.2 The EDL â€” a *projection*, not a parallel file
The scene plan **IS the EDL minus asset paths** (per the scene-planning research). So I do **not** keep two competing schemas. The compiler consumes a flattened view assembled from `scene_plan` + `assets` + `voice_manifest` + `music_arc` + `captions`. The EDL adds exactly the fields editor-os already understands plus the new craft fields the research demands:

```
edl.scenes[] = {
  id, narration_text, est_duration, beat_role, mood,
  asset_ref, art_type,
  motion: {type:"zoompan|parallax", from,to,anchor[x,y]},   # parallax = no-op until GPU
  pacing: {target_shot_dur, sub_cuts[]},                     # NEW: emotionâ†’cadence
  transition_in: {type, easing:"cubic-in-out", gl_name},     # NEW: xfade-easing
  audio_lead, audio_tail,                                    # NEW: J/L split-edit
  caption_page_refs[]
}
edl.audio = { voice_spine, music_arc, sfx_bed, ducking, lufs:-14 }
```

**Why this beats OpenMontage's contract:** OpenMontage's `scene_plan` is an untimed one-shot artifact validated by JSON schema with a loose handoff to a separate render path (Remotion). Ours is (a) **timed forward from WPM then reconciled with whisper word-timestamps** (closed loop), (b) **the same object the script emitted** (beat array maps 1:1 to scenes), and (c) **compiled deterministically to FFmpeg argv** â€” no translation loss, no Chromium.

### 1.3 The EDL-native script beat (the keystone coupling)
The script skill emits **not prose** but the beat array that everything downstream keys off:
```
beat = { narration_text, beat_role:hook|tension|turn|payoff|cta,
         emotion_tag, target_seconds, loop_state:open|hold|close,
         hook_variant_id, visual_prompt(optional, gains fields later) }
```
This single object simultaneously drives: clip pairing, the per-scene **grade arc**, **caption** timing, **music_arc** energy, **voice** prosody, and (later) **t2v shot cards**. One artifact, total coherence. *This is the thing that makes it a "super studio" and not 13 bolted-on tools.*

---

## 2. WHERE CLAUDE-THE-BRAIN SITS

**Two layers â€” this is the core architectural opinion.**

### Layer A â€” Deterministic Orchestrator (plain Python, no LLM)
Owns the pipeline graph, checkpoints, resume, budget gates, and stage dispatch. It is a journaled state machine. It does **not** make creative decisions. Bundled scripts (executed, not loaded into context): `checkpoint_write.py`, `checkpoint_resume.py`, `validate_manifest.py`, `cost_track.py`, `dispatch_stage.py`.

- Survives a crash on the i5 and resumes from the last checkpoint.
- Each stage runs as a **fresh sub-agent with a clean context window** â€” low token burn, no context exhaustion over 13 stages.
- Gates: `estimate â†’ reserve â†’ reconcile`, `cap mode`, `single_action_approval_usd`, **default-to-free**.

### Layer B â€” The Skills (Claude's craft brain)
A Claude Code **plugin bundle** (`marketplace.json`) of SKILL.md skills, one per module, plus a meta executive-producer skill `directing-shorts` and a craft skill `thinking-like-a-top-creator`. Each skill follows Anthropic spec (gerund name, <500-line body, progressive disclosure, scripts executed-not-loaded, trigger-rich third-person description), and is eval-tuned via skill-creator before merge.

**Division of labor, concretely:**
| Decision type | Owner |
|---|---|
| "Which stage runs next? Did it pass success_criteria? Resume point? Budget left?" | Orchestrator (code) |
| "Is this hook strong? Rewrite the weak beat. Which moodâ†’pacing? Which provider under cap?" | Claude (skill) |
| "Trim/fit/grade/zoompan/xfade/duck/caption-burn/loudnorm" | editor-os (FFmpeg argv) |

**Confidence-gated verification** (beats OpenMontage's single generic reviewer): every generated hook/script/scene-plan carries a confidence score in `decision_log`. Below threshold â†’ adversarial-verify pass (skeptic sub-agents try to refute the hook) + **perspective-diverse judges including a dedicated mental-health-sensitivity judge and a monetization-safety (Content-ID/license) judge** *before* render.

**Durable memory loop:** after each upload a reflection sub-agent curates what worked (hook pattern, grade arc, fixes) back into `CLAUDE.md` + the idea ledger, so video N+1 starts from everything learned through N.

---

## 3. WHERE editor-os PLUGS IN

editor-os is **the render/edit core stage** â€” the one tool the orchestrator's "assemble/edit/grade/caption/mix/loudnorm" stages delegate to. It is the proven CPU spine. We keep it and **add craft as tunable JSON numbers**, not a new engine:

1. **PACING** field per scene (`target_shot_dur`, `sub_cuts`) â€” emotionâ†’cadence (anxious 1.5â€“2.5s, hopeful 4â€“6s). Pure-JSON, no new render code.
2. **J/L split-edits** (`audio_lead`/`audio_tail`) â€” bias the existing separate voice-spine + SFX-bed to fire 0.3â€“1.0s pre-cut.
3. **xfade-easing** (scriptituk, MIT) â€” swap linear xfade for eased `expr=` strings; curated cozy whitelist (soft dissolve, gentle wipe). No custom FFmpeg build, no Chromium.
4. **auto-editor pre-pass** (Unlicense) on the voice spine before it sets master length â€” trim TTS dead air to half, 0.08s floor.
5. **enhance/ stage** between ingest and compile, operating on **assets not final video**: content-aware router (line-artâ†’`realesr-animevideov3`/Real-CUGAN; photoâ†’`realesrgan-x4plus`), Vulkan-on-Iris-Xe via ncnn binaries, mandatory deflicker wrapper, content-addressed cache `hash(asset+model+scale)`. RIFE 4.6 as the "feel premium" 24â†’48/60fps toggle on parallax/loop scenes.
6. **LUT palette lock** via `lut3d` in the existing grade stage â€” palette cohesion becomes CPU-free and generator-agnostic.
7. **music_arc** automation â€” `volume`/crossfade envelopes the CPU FFmpeg compiler already handles; swell apex snapped to a librosa-detected downbeat.

**The render path is editor-os's deterministic FFmpeg JSONâ†’argv compiler â€” full stop.** Remotion/Chromium never enters this machine.

---

## 4. OpenMontage: REUSE vs REPLACE

| OpenMontage piece | Verdict |
|---|---|
| Manifest YAML + checkpoint JSON + decision-log | **REUSE the pattern** (our `project.json` + journaled checkpoints) |
| 7-dim scored provider selection + CostTracker (estimateâ†’reserveâ†’reconcile, budget caps) | **REUSE the pattern**, applied per-module (ideas, image, voice, motion, music) |
| Stage decomposition (intentâ†’researchâ†’â€¦â†’renderâ†’validate) | **REUSE the shape**, but as a *deterministic* graph not turn-by-turn agent judgment |
| Free-path ethos (free stock, Archive.org/NASA/Wikimedia, Piper) | **REUSE** the philosophy; upgrade the picks (Kokoro > Piper, etc.) |
| Single generic reviewer skill | **REPLACE** with confidence-gated + perspective-diverse judges + deterministic-critic QC |
| Markdown director-skills read at runtime for prompts | **REPLACE** with typed, diffable, seed-pinned JSON (shot-cards, frame-specs) |
| Remotion + headless-Chromium render core | **REPLACE entirely** with editor-os FFmpeg compiler (no-GPU, AGPL-exposure-free) |
| HyperFrames "video at image cost" | **REIMPLEMENT** as no-GPU FFmpeg parallax-2.5D (not Remotion) |
| Its research/proposal step | **REPLACE/BEAT** with the DIY YouTube-API outlier+demand engine (+ optional ViralMint Scout backend) |

Net: **borrow OpenMontage's contracts and discipline; replace its renderer, its reviewer, its prompt-as-Markdown approach, and its research step.** It is a reference component, not the ceiling.

---

## 5. END-TO-END PIPELINE â€” best-of-breed pick + NOW/LATER split per stage

| # | Stage | Best-of-breed pick (opinionated) | NOW ($0 / CPU / no-key) | LATER (cloud / GPU / t2v key) |
|---|---|---|---|---|
| 1 | **Ideation / niche** | DIY YouTube Data API v3 outlier+demand engine (own outlier score = views/channel-median, view-velocity), fused with Apify comment-mining + autocomplete/Trends; LLM angle-synthesizer â†’ ranked 7-dim idea briefs; SQLite **idea ledger** | YouTube API (10k free units/day) + free autocomplete/PAA; Claude as synthesizer | Wire **ViralMint Scout** (MCP) as heavy discovery backend; paid Apify scrapes under cap |
| 2 | **Niche/series** | Generate **series/binge chains**, each video open-loops into the next | Same (pure LLM) | Same |
| 3 | **Script / storytelling** | `scriptwright` skill â€” Claude IS the scriptwriter; emits EDL-native beat array; Hookâ†’Tensionâ†’Turnâ†’Soft-CTA; open-loop ledger; anti-slop + mental-health safety double audit; 2â€“3 hook variants | Claude (already in the agent â€” zero new cost) | Beat array gains `visual_prompt` fields; unchanged otherwise |
| 4 | **Scene plan / storyboard** | `scene-planner` skill â€” directorâ†’sceneâ†’shot; **forward WPM timing â†’ faster-whisper reconcile â†’ SLOW-FILL absorbs drift**; motion DSL + saliency anchor; structured/Pydantic output | faster-whisper (already owned) + Claude; optional local Ollama/Gemma draft â†’ Claude polish | Same plan; only asset backend swaps |
| 5 | **Voice / TTS** | **Kokoro-82M** (Apache, CPU, TTS-Arena #1) default + Claude **Voice-Director** emotion-compiler (prosody/blend/speed); engine-agnostic tag layer; whisper-loopback QA; **hero-line escalator** to VoxCPM/Chatterbox | Kokoro on CPU (replaces Piper); signature voice = locked Kokoro blend | Cloud burst: **Fish Audio S1** or **Azure Neural** (not ElevenLabs by default); same tag script lights up |
| 6 | **Image gen** | JSON **frame-spec** contract; tiered router: **FastSD CPU (OpenVINO)** local â†’ **Nano Banana Pro** (hero/character) â†’ Ideogram (text cards) â†’ Recraft (SVG); cache-by-hash; license linter | FastSD CPU on the i5 ($0) for storyboard/B-roll frames | Nano Banana Pro (~$0.13/img) / Z-Image / FLUX.2 for hero frames |
| 7 | **Character consistency** | `character-bible` â€” **edit-from-locked-reference, never retrain**; Character Bible JSON; provider ladder Kontextâ†’Nano Bananaâ†’FLUX.2; LUT palette lock in editor-os | Mint canonical sheet once (cloud, one-time, cheap); reuse cached poses; FastSD rough storyboard | Z-Image Turbo char+style **LoRA** via Ostris AI-Toolkit when GPU lands (one command â€” bible holds refs) |
| 8 | **Scripting-for-t2v** | `t2v-prompt-compiler` â€” 7-slot **shot-card JSON**; one neutral card â†’ many model dialects (Veo/Kling/Sora/Runway/Hailuo/WAN); auto-negative synthesis; seed+cost ledger; style-bible lock | Compile shot-cards NOW against placeholders/mock; proven before any key exists | Flip provider flag â†’ same cards compile to Veo/Kling/WAN, zero re-prompt |
| 9 | **Motion (t2v/i2v)** | `motion-direction` â€” provider-agnostic `motion(scene,tier)` adapter; **no-GPU parallax-2.5D default**; i2v only for hero beats; **fal.ai MCP** queue backend | **No-GPU parallax-2.5D** (depth-slice + per-layer FFmpeg drift + particle overlays) = "video at image cost", $0 | **Seedance 2.0 Fast** (~$0.022/s) default i2v, **WAN 2.6** (~$0.05/s, Apache) fallback; Kling/Veo hero-only; cap â‰¤3 scenes/video (~$0.50) |
| 10 | **Assemble / edit / pace** | editor-os + `editing-craft` â€” emotionâ†’cadence pacing numbers, J/L split-edits, eased transitions, auto-editor narration tighten | All CPU/FFmpeg now | DepthFlow parallax swap (DepthAnythingV2-**Small**, Apache) when GPU lands |
| 11 | **Captions** | `animated-captions` â€” **active-word** ASS (full phrase + spoken word recolored *and* `\fscx/\fscy` popped) from whisper word-timestamps; presets.json (Cozy/Hormozi/Calm); AI keyword emphasis; safe-zone-aware; OFL fonts | All CPU/libass now; jassub WYSIWYG preview optional | (cloud GPU could swap @remotion/captions later â€” Caption type kept as data contract) |
| 12 | **Music / SFX** | `music-sound-design` â€” **license gate first**; two-tier resolver: curated local library â†’ **ACE-Step 1.5** (Apache) local gen â†’ Suno-Pro only if `hero_track`+budget; **arc-driven music automation**; sidechain duck + 2â€“4kHz de-mask; **Stable Audio Open Small** CPU foley | Curated Pixabay/Mixkit/YT-Audio-Library cache + Freesound CC0 + ACE-Step/Stable-Audio on CPU | Suno Pro for hero tracks; ElevenLabs SFX for bespoke; ACE-Step **signature LoRA** |
| 13 | **Grade / enhance / upscale** | `enhance-upscale` â€” FFmpeg finishing chain (debandâ†’gradeâ†’unsharpâ†’grainâ†’vignette) + content-aware AI upscale on **Vulkan/Iris-Xe** (anime model for line-art) + deflicker wrapper + RIFE; LUT lock | FFmpeg native + ncnn-Vulkan on Iris Xe for the few hero stills; libplacebo fallback | Deferred-cloud Real-ESRGAN into same cache slot, config-only |
| 14 | **QC / retention** | `quality-qc-retention` â€” **two-gate sandwich**: pre-render scores EDL/script (hookâ‰¤3s, CPSâ‰¤17, sync), post-render runs deterministic FFmpeg checks (ebur128 âˆ’14 LUFS, freeze/black/silence, CAMBI banding) + **deterministic-critic** (PROMOTE/HOLD/REROLL vs measured numbers, never vibes); **retention scorecard** â†’ tiny GBM regressor | All CPU heuristics + FFmpeg filters | Swap feature backend to LMM-EVQA on rented GPU; gate logic unchanged |
| 15 | **Publish / SEO / distribute** | `publish-os` â€” `distribution.json` contract; local CTR rubric scored on **own past winners**; hybrid routing: **YouTube direct (Data API)** + everything else via **Upload-Post**; Pillow 3-thumbnail variants from rendered frames; best-time from own analytics; **feedback loop â†’ ideation backlog** | Local metadata/thumbnail/SEO ($0); Upload-Post free tier (10/mo) | Upload-Post paid (~$16/mo) when outgrown; YouTube Test & Compare |

---

## 6. THE NOW / LATER FLIP (cost discipline, one principle)

Every asset-generating stage carries a **tier** (`hero` vs `b-roll`) and a **provider ladder** whose first rung is free/local and whose paid rungs are pre-wired but gated by budget + approval. The orchestrator defaults to free; Claude opts *out* of free only for flagged hero beats under cap. **The day a cloud/t2v/GPU key arrives, you edit config (a provider flag + a budget cap), not the brain.** Hard per-video caps: AI-video â‰¤3 scenes (~$0.50), image hero frames capped, cloud TTS only on 1â€“2 hero lines, AI-upscale only on N hero stills. Every spend logged to `decision_log` with license recorded â†’ Content-ID paper trail.

---

## 7. MONETIZATION-SAFETY (baked into the contract, not bolted on)
A **license gate is the first filter** in every asset stage's provider ladder. Allowlist for owned/commercial output: Apache/MIT/BSD weights (Kokoro, ACE-Step, Z-Image, schnell/klein, Real-ESRGAN/CUGAN/RIFE), CC0/Pixabay-License/Mixkit/YT-Audio-Library audio, licensed-paid-tier cloud. **Hard blocks:** MusicGen (CC-BY-NC weights), XTTS (CPML), F5/Fish-Speech weights (CC-BY-NC), FLUX.1/2 [dev] for owned work, Jamendo free CC tier, free-tier Kling/Hailuo/Sora video (watermark + personal-use). Auto SynthID/Altered-Content disclosure on AI images. DepthAnythingV2 pinned to **Small** (Apache). editor-os stays relicense-able by **calling** AGPL CLIs (Video2X/Upscayl), never vendoring their code.

---

## 8. PACKAGING
Ship as **one Claude Code plugin** (`marketplace.json`) = the orchestrator scripts + all stage skills + `directing-shorts` (executive producer) + `thinking-like-a-top-creator` + `writing-studio-skills` (meta, enforces Anthropic spec + â‰¥3 evals per skill). Installs/updates atomically, reusable across machines. `CLAUDE.md` persists niche/voice rules + a self-updating learnings section.

---

### The five opinions that define this design
1. **Split the brain:** deterministic orchestrator (code) + craft skills (Claude) â€” not OpenMontage's turn-by-turn single agent.
2. **One manifest, EDL is a projection** â€” the script beat array is the keystone that every stage keys off.
3. **editor-os is the render core, period** â€” Remotion/Chromium never touches the i5.
4. **Free/local default with a config-only flip to cloud** â€” t2v is a drop-in upgrade, never a rewrite.
5. **License gate + deterministic-critic are first-class** â€” monetization-safety and QC are measured numbers, not vibes.

Relevant existing code to wire into: `E:\vedeo repo\editor-os` (EDL contract + FFmpeg compiler â€” stages 10â€“13's render core; extend with `enhance/` stage, pacing/audio_lead/transition.easing/music_arc EDL fields, lut3d grade hook).
