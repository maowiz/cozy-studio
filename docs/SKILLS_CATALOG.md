I have everything I need from the research. Here is the complete skills catalog design.

---

# SKILLS CATALOG â€” "Cozy-2D Mental-Health Shorts Studio"

## Format & progressive-disclosure conventions (apply to EVERY skill)

All skills follow Anthropic's `SKILL.md` spec. Each lives in `E:\vedeo repo\editor-os\skills\<skill-name>\SKILL.md` with bundled refs/scripts.

- **YAML frontmatter:** `name` (gerund/noun-phrase, â‰¤64 chars, kebab-case), `description` (third-person, trigger-rich, â‰¤1024 chars, says *what it does* AND *when to use it*).
- **Body â‰¤500 lines.** Anything longer moves into one-level-deep reference files the agent loads on demand (`reference/*.md`, `templates/*`, `schema/*.json`).
- **Progressive disclosure (3 tiers):** (1) name+description always in context â†’ (2) SKILL.md body loaded when triggered â†’ (3) refs/scripts/templates loaded only when the workflow reaches them.
- **Scripts are executed, not read into context** (`scripts/*.py` run via Bash; the body says *when to run*, not the source).
- **Forward-slash paths only**, no time-sensitive prose ("old patterns" go in collapsed `<details>` blocks), consistent terminology, copy-this-checklist workflows, planâ†’validateâ†’execute loops.
- **Every skill ships â‰¥3 evals** run through `skill-creator` (Eval/Benchmark/description-optimizer) before merge.
- All output is a **typed JSON artifact written into the EDL**, never free prose â€” this is the studio's coherence guarantee.

The catalog has **two tiers**: 13 MODULE skills (one per pipeline stage) + 7 META/CREATOR skills + 1 orchestrator bundle. Below, each entry gives: **name Â· trigger Â· what it teaches (tools + craft) Â· key sections Â· helper scripts**.

---

## A. MODULE SKILLS (pipeline stages)

### 1. `ideation-trend-niche`
- **Trigger / when:** "find a video idea", "what should I make next", start of a batch, or empty idea backlog. Fires when the orchestrator needs a validated brief before scripting.
- **Teaches â€” tools:** drive ViralMint Scout (MCP, ~58 tools) for multi-platform outlier discovery; build/query the DIY YouTube Data API v3 engine (search.list â†’ videos.list/channels.list, outlier = views/channel-median, velocity = views/hrs-since-publish); Apify comment-mining MCP (~$0.50/1k); free autocomplete/PAA harvesting.
- **Teaches â€” craft:** the 3-layer demand engine (demand signals + proven-winner mining + audience-voice mining); the 7-dim idea score (demand, outlier-multiple, velocity, niche-fit, monetization-safety, no-GPU-feasibility, originality); mental-health autocomplete seed phrases ("why do Iâ€¦", "how to stopâ€¦", "is it normal toâ€¦") â†’ curiosity-gap hooks; binge-chain/series clustering so each idea open-loops into the next.
- **Key sections:** demand-engine overview; YouTube-API outlier recipe; 7-dim rubric + threshold gate; budget cap on paid scrapes; the idea-ledger (SQLite/JSON) feedback loop; angle-synthesizer prompt; output = ranked **idea-brief JSON** (topic + hook formula + angle + evidence links + emotional arc + series slot).
- **Helper scripts:** `scripts/yt_outlier_engine.py`, `scripts/autocomplete_harvest.py`, `scripts/idea_ledger.py`, `scripts/score_idea.py`.

### 2. `scriptwright` (script-storytelling)
- **Trigger / when:** an approved idea-brief exists and needs a spoken-word script; "write the script", "draft the narration".
- **Teaches â€” tools:** Claude itself as the scriptwriter (no SaaS); SamurAIGPT virality rubric; rushindrasinha MIT niche-schema.
- **Teaches â€” craft:** Hookâ†’Tensionâ†’Turn/Payoffâ†’Soft-CTA skeleton; 4 cognitive hook triggers + 3 reliable 2026 hook types (contrarian, mistake-warning, list-tease) with mental-health-safe adaptation (lead with self-relevance, never shock); Zeigarnik open-loop rules + open-loop ledger; Jenga disproportionate-tension pacing; retention spike every 15â€“20s; spoken cadence (8â€“12-word sentences, contractions, pause/emphasis markers); gentle voice (validate-before-advise, no diagnosis/cure, one earned reframe); CTA playbook (save/comment, never "like & subscribe").
- **Key sections:** craft brief; `creator-dna.yaml` (versioned voice profile, few-shot); `niche-profiles/*.yaml` (anxiety, habits, stoicism, self-worth); `schema.json` (per-scene **beat array**: `{narration_text, beat_role, emotion_tag, target_seconds, loop_state, hook_variant_id, visual_prompt?}`); PROCESS: research-ground â†’ draft â†’ virality+retention self-score â†’ rewrite weak beats â†’ anti-slop audit â†’ safety audit â†’ open-loop check â†’ emit 2â€“3 hook variants.
- **Helper scripts:** `scripts/virality_score.py`, `scripts/openloop_check.py`; refs `reference/hook-swipe-file.md`, `reference/safety-audit.md`.

### 3. `scene-planner`
- **Trigger / when:** a script beat-array exists; "plan the scenes", "build the EDL skeleton".
- **Teaches â€” tools:** Instructor/Pydantic structured output; faster-whisper reconcile (already owned); optional local Ollama/Gemma draft pass (KupkaProd prompts).
- **Teaches â€” craft:** hierarchical directorâ†’sceneâ†’shot passes (borrowed from MovieAgent/VideoDirectorGPT, heavy back-ends dropped); WPM forward-timing (110â€“150 WPM, 8â€“10s beats, fresh stimulus every 3â€“6s, 0.4â€“1.2s micro-cuts to win the 3-second hook); closed-loop timing (plan forward â†’ TTS â†’ whisper reconcile â†’ snap boundaries â†’ SLOW-FILL absorbs drift); motion DSL `{type, from, to, anchor}` from cheap CPU saliency; identity-anchor library + moodâ†’grade coupling.
- **Key sections:** the 3-pass flow; Pydantic `ScenePlan` schema + exact fieldâ†’EDL mapping; worked 90s/13-scene example; pacing-aware shot splitter; cost discipline (local draft â†’ Claude polish, approval gate before asset spend); anti-patterns (never render a storyboard image to plan; never emit untimed scenes).
- **Helper scripts:** `scripts/wpm_plan.py`, `scripts/whisper_reconcile.py`, `scripts/shot_splitter.py`, `scripts/validate_sceneplan.py`.

### 4. `voice-tts` (the Voice Director)
- **Trigger / when:** scene plan + narration text ready and audio must be rendered; "generate the voiceover".
- **Teaches â€” tools:** Kokoro-82M (Apache, CPU default); escalation to VoxCPM-0.5B / Chatterbox-Turbo for hero lines; cloud burst (Azure/Fish/ElevenLabs v3) under hard budget caps; license guardrails (NEVER XTTS-CPML or F5/Fish-Speech CC-BY-NC for monetized output); faster-whisper loopback QA.
- **Teaches â€” craft:** intimacy over performance, breath/pauses as punctuation, slow the vulnerable beat, lift the hopeful resolution; emotion-compiler (arc-tag â†’ Kokoro voice-blend + speed + prosody rewrite); engine-agnostic tag grammar `{warm}{soft}{hopeful}{whisper}{pause=Nms}`; signature voice-blend recipe (brand voice, no cloning risk); mental-health pronunciation lexicon (cortisol, amygdala, ruminationâ€¦).
- **Key sections:** engine matrix + decision rules; emotion-compiler spec + worked examples; per-backend compile table; pronunciation playbook (Misaki G2P + espeak-ng fallback + raw-phoneme override + pre-render linter); hero-line escalator; whisper-loopback diff-and-re-render gate; audio spec for handoff (per-clip LUFS, lead-in/tail padding); output = **voice manifest** folded into EDL.
- **Helper scripts:** `scripts/emotion_compile.py`, `scripts/kokoro_render.py`, `scripts/whisper_loopback.py`, `scripts/lexicon_lint.py`; asset `lexicon/mental-health.json`.

### 5. `image-gen` (storybook-frame generation)
- **Trigger / when:** scene plan needs still frames / character art; "generate the images", or t2v unavailable so frames feed motion.
- **Teaches â€” tools:** tiered router â€” FastSD CPU (OpenVINO, local $0) / Z-Image Turbo (Apache) first â†’ Nano Banana for character-consistent hero frames â†’ Ideogram for text/quote cards â†’ Recraft for SVG icons; cache-by-hash; CLIP/embedding reroll gate.
- **Teaches â€” craft:** "the character is the brand"; frozen-vs-variable prompt template (immutable style/character block + variable action/background); reference-lock instead of LoRA; cozy-2D style strings ("flat 2D, thick outlines, soft cel shading, warm muted palette, gentle grain, storybook gouache"); palette presets per mood; faceless readability rules.
- **Key sections:** **frame-spec JSON** contract (`scene_id, prompt, negative, style_id, character_refs[], aspect, seed, provider_hint, needs_text, needs_vector, budget_cap`); 7-dim provider scoring + budget cap; consistency playbook + reroll gate; cozy-2D craft library + channel "style bible"; **monetization/licensing linter** (allow Apache schnell/klein/Z-Image + licensed cloud; block FLUX [dev]/Midjourney for owned work; log SynthID); FastSD-on-Windows-i5 setup; handoff (write frame paths into EDL).
- **Helper scripts:** `scripts/route_frame.py`, `scripts/fastsd_render.py`, `scripts/consistency_qa.py`, `scripts/license_lint.py`; asset `style-bible/`.

### 6. `character-consistency` (character-bible)
- **Trigger / when:** a recurring character must appear on-model across scenes; first time a character is introduced, or any per-scene character render.
- **Teaches â€” tools:** edit-from-reference (Nano Banana Pro / FLUX Kontext / FLUX.2 multi-ref) â€” never regenerate from scratch; provider-fallback ladder (Kontext ~$0.04 â†’ Nano Banana 2 â†’ FLUX.2 multi-ref) under budget cap; FastSD CPU for rough storyboard, cloud only for locked finals; future Z-Image LoRA via Ostris AI-Toolkit when GPU arrives.
- **Teaches â€” craft:** consistency is a managed, version-controlled asset not luck; the 3 anti-drift tricks (IP-Adapter scale ~0.65, fixed-order attribute pinning, ControlNet pose vs identity-token separation); style vs palette separation; cozy sketch line-weight + expression range for mental-health tone.
- **Key sections:** **Character Bible JSON** (`character_id, canonical_sheet_refs[], identity_token_block, negative_block, ip_adapter_scale, style_ref, palette_lut_path, provider_ladder, seed_policy, cache_dir`); bootstrap flow (mint turnaround â†’ human-approve â†’ freeze); per-scene render flow; the 3 tricks with copy-paste templates; **palette lock via FFmpeg `lut3d` in editor-os grade stage** (generator-agnostic); caching/reuse rules; SynthID + Altered-Content auto-compliance; QA checklist (~85% acceptance bar); LoRA upgrade path.
- **Helper scripts:** `scripts/mint_character_sheet.py`, `scripts/render_scene_char.py`, `scripts/bake_lut.py`, `scripts/cache_reuse.py`.

### 7. `t2v-prompt-compiler`
- **Trigger / when:** preparing model-ready video prompts from the EDL (now mockable; live when a t2v key arrives); "compile the shot cards".
- **Teaches â€” tools:** deterministic Python compiler EDL â†’ versioned **shot-card JSON**; pure-Python dialect translator â†’ veo.json / kling.txt+kling_negative.txt / sora.json / runway.txt / wan.txt; provider flag flip.
- **Teaches â€” craft:** the 7-slot director schema (Subject/Action/Context/Cinematography/Style-Ambiance/Audio/Negative); real camera grammar vocabulary banks (shot sizes, angles, moves, lens/DoF, lighting); per-model dialect rules (Veo wants JSON; Sora wants causal physics + @cameo; Kling wants separate negative field + beat times; Runway wants force/momentum prose; Hailuo wants one cinematic sentence; WAN 80â€“120 words subject+camera first); negative prompts as highest-ROI lever + auto-negative synthesis; mental-health-tone defaults (static tripod, slow ease, warm low-contrast â€” opt-OUT of calm); map EDL emotional-arc grade â†’ lighting/move.
- **Key sections:** shot-card schema + template; vocabulary banks (verbatim); per-model dialect table; negative-prompt playbook + auto-negative rules; consistency protocol (model-sheet ref, pin seed per entity, reuse phrasing, cherry-pick 3â€“5 seeds, log seed+hash+cost); cost router (hero vs B-roll tier); integration (read EDL â†’ emit shot-cards â†’ translate â†’ mock/local now, provider later).
- **Helper scripts:** `scripts/compile_shotcards.py`, `scripts/translate_dialect.py`, `scripts/auto_negative.py`, `scripts/seed_ledger.py`.

### 8. `motion-direction` (animate-still-to-shot)
- **Trigger / when:** a scene needs movement; default for every scene, escalates for hook/climax/character-moves.
- **Teaches â€” tools:** provider-agnostic motion adapter `motion(scene, tier) â†’ mp4` with backends `[no_gpu_parallax($0), fal_i2v, replicate_i2v]`; fal MCP/queue API + webhooks; Seedance 2.0 Fast ($0.022/s, best stylized-2D consistency), WAN 2.5/2.6 ($0.05/s, Apache fallback), Kling 3.0, Veo 3.1 â€” always via aggregator queue, never a consumer sub.
- **Teaches â€” craft:** two-layer model (default no-GPU parallax/Ken Burns/particles; escalate i2v only for hero beats); i2v > t2v for style/identity lock; cozy tone = slow breathing motion, soft push-ins, no whip pans; canonical character-sheet as the i2v reference; SLOW-FILL when a short clip covers a long line.
- **Key sections:** EDL `motion_tier`/`motion_budget` schema; the **no-GPU parallax recipe** (depth-layer slicing + per-layer FFmpeg drift + kburns easing + particle overlays); when-i2v-vs-flat decision table; provider routing table w/ live cost/sec; **monetization guardrail** (free-tier Kling/Hailuo/Sora = prototype-only, watermark + personal-use ToS; production = paid API or $0 parallax); per-video budget cap (â‰¤3 animated scenes); fal queue/webhook call pattern; decision-log checkpoint.
- **Helper scripts:** `scripts/parallax_render.py`, `scripts/motion_adapter.py`, `scripts/fal_queue.py`; ref `reference/cozy-i2v-prompts.md`.

### 9. `editing-craft` (pacing-and-assembly)
- **Trigger / when:** emitting or revising the EDL's cut rhythm / transitions; "tighten the edit", after scene plan, before render.
- **Teaches â€” tools:** auto-editor (Unlicense) narration pre-pass; scriptituk/xfade-easing (MIT, stock FFmpeg expr) for eased transitions; librosa beat_track (optional); DepthFlow wired behind `motion.type=parallax` as no-op-until-GPU (pin DepthAnythingV2-Small, Apache).
- **Teaches â€” craft:** emotional cut-rhythm (top Shorts ~2.5s/shot; vary ASL by emotion â€” anxious 1.5â€“2.5s, calm/hopeful 4â€“6s holds); J-cuts/L-cuts (0.3â€“2s audio overlap, never >2.5s); transition whitelist (soft dissolve, gentle wipe, subtle push; NEVER spins/glitches/strobe; cubic-in-out over linear); narration tightening (trim TTS pauses to half, 0.08s floor, keep emotional breaths); never beat-sync the calm resolution.
- **Key sections:** pacing rules w/ cited numbers; emotionâ†’pacing map table (mood label â†’ `target_shot_dur` + sub-cut + transition); J/L-cut playbook + EDL `audio_lead`/`audio_tail` fields; transition whitelist + easing; narration-tightening policy; worked before/after EDL diff; decision checklist + guardrails; pointers to compiler functions (`build_video_track`, `build_sfx_bed`).
- **Helper scripts:** `scripts/auto_editor_prepass.py`, `scripts/xfade_easing.py`, `scripts/pacing_planner.py`.

### 10. `music-sound-design`
- **Trigger / when:** scoring/SFX for a video; "add music", "sound design", after the EDL mood arc is set.
- **Teaches â€” tools:** two-tier resolver â€” curated local mood library (Pixabay/Mixkit/YT-Audio-Library cache) â†’ ACE-Step 1.5 local gen (Apache) â†’ Suno Pro cloud only if `hero_track` + under cap; Stable Audio Open Small CPU foley; Freesound CC0 API for SFX; FFmpeg `sidechaincompress`; librosa beat detection.
- **Teaches â€” craft:** **license gate as non-negotiable first step** (block MusicGen CC-BY-NC weights, Jamendo free CC, Freesound NC); arc-aware adaptive scoring (energy tracks the story, swell apex lands on the hopeful turn); beat-anchored final-line lift; sidechain de-mask (2â€“4kHz dip); mix targets (bed âˆ’18..âˆ’22 LUFS under VO, master âˆ’14 LUFS / âˆ’1.0 dBTP); SFX sparingly on emotional beats; signature-sound LoRA as brand moat.
- **Key sections:** license decision tree; two-tier resolver logic + moodâ†’folder/prompt mapping; arc-aware `music_arc` EDL block + worked 5-scene example; mix craft (sidechain settings, de-mask, 2-pass loudnorm); foley playbook (Freesound queries + Stable Audio fallback); Content-ID hygiene + License Certificate logging; references editor-os `editor/music.py`, `build_sfx_bed`.
- **Helper scripts:** `scripts/music_resolver.py`, `scripts/ace_step_gen.py`, `scripts/beat_anchor.py`, `scripts/sidechain_filtergraph.py`, `scripts/license_log.py`.

### 11. `animated-captions` (captions-subtitles)
- **Trigger / when:** burning captions after audio render; "add captions", every video.
- **Teaches â€” tools:** ASS/libass burned by FFmpeg (no Remotion/Chromium); faster-whisper word timestamps; subtitle-studio presets (MIT), captacity highlight logic; optional jassub WYSIWYG preview; OFL fonts only.
- **Teaches â€” craft:** active-word rendering (full phrase visible + spoken word recolored AND `\fscx/\fscy` popped); AI keyword emphasis (15â€“25% of words, one brand color max); safe-zone law (avoid bottom ~484px TikTok / 310â€“450px Reels, right stack ~120â€“140px; default center/upper-middle); front-load hook; 2â€“4-word lines for energy, short phrases for calm; match animation intensity to arc.
- **Key sections:** ASS override-tag cheat sheet (`\k`/`\kf`, `\t`+`\fscx/\fscy`, `\c/\1c`, `\pos`/Alignment); active-word page algorithm (combine-within-ms); `presets.json` schema (Cozy / Hormozi / Calm-Reels) + mood selection; keyword-emphasis rules + heuristic fallback; safe-zone + per-platform flag; OFL font rules; emoji-pop via timed FFmpeg PNG overlay; deterministic CPU burn command + EDL caption-stage hookup.
- **Helper scripts:** `scripts/build_ass.py`, `scripts/keyword_emphasis.py`, `scripts/emoji_overlay.py`; asset `captions/presets.json`, `fonts/`.

### 12. `enhance-upscale` (finishing)
- **Trigger / when:** per-asset finishing between ingest and compile; "polish the look", low-res hero asset present.
- **Teaches â€” tools:** content-aware router â€” line-art â†’ realesr-animevideov3 / Real-CUGAN; photo stock â†’ realesrgan-x4plus; full-video scale â†’ libplacebo (flicker-free, NOT AI); RIFE 24â†’48/60fps on motion scenes; ncnn-Vulkan on Intel Iris Xe (probe `vulkaninfo`, else fall back); face-restore OFF by default (prefer GFPGAN over CodeFormer for license if ever used).
- **Teaches â€” craft:** 95% of the "pro jump" is FFmpeg-side (deband+grain+sharpen+grade+RIFE), AI super-res reserved for sourced low-res hero assets; never AI-upscale 60â€“90s of video on CPU; AI video upscale MUST be followed by deflicker; deband before grade in float; sharpen after scale; subtle grain + deband make re-compression look intentional; over-sharpening reads "AI-cheap".
- **Key sections:** per-asset decision tree; model-picker table; hard rules; copy-paste FFmpeg finishing chain (`gbrpf32le â†’ gradfun/deband â†’ grade â†’ unsharp â†’ temporal noise â†’ vignette â†’ yuv420p`), deflicker, libplacebo scale, RIFE, ncnn-Vulkan CLI; Vulkan/Iris-Xe hardware playbook; **cache contract** `hash(asset+model+scale)`; deferred-cloud escape hatch (same cache slot); licensing map.
- **Helper scripts:** `scripts/enhance_router.py`, `scripts/vulkan_probe.py`, `scripts/finishing_chain.py`, `scripts/rife_interp.py`.

### 13. `publishing-distribution` (publish-os)
- **Trigger / when:** a rendered video is QC-passed and ready to ship; "publish", "schedule", and the post-72h analytics pull-back.
- **Teaches â€” tools:** local deterministic metadata/thumbnail (Claude + Pillow + own rubric, $0); hybrid upload routing â€” YouTube direct via Data API (1600 units/upload, 6/day cap), TikTok/IG/FB via Upload-Post official audited APIs; YouTube Analytics API (audienceRetention, insightTrafficSourceDetail); native Test & Compare (3 variants, watch-time-share).
- **Teaches â€” craft:** title rubric (curiosity-gap, power words, keyword in first 5 words, 40â€“65 chars); keyword > hashtag doctrine; per-platform caption rewrite (avoid dupe penalty); ToS hard rules (bake audio in file â€” IG music API-forbidden; never unaudited TikTok direct-post for public; IG needs Business+Page+review); best-time scheduling from channel analytics, not blog averages.
- **Key sections:** **distribution.json** contract (`title_candidates[{text,score,reasons}], description, tags[], pinned_comment, thumbnail{template,frame_ref,hook_word,variants:3}, per_platform_overrides, schedule_slot`); local CTR rubric calibrated to own past winners; ToS-safe upload playbook + quota/rate-limit cheat-sheet; Pillow thumbnail recipe (reuse best editor-os frame); **the feedback loop** (after ~72h, classify over/under-performers, append structured learnings to the ideation backlog); pre-post checklist gate; copy-paste Upload-Post SDK + `videos.insert` + `reports.query`.
- **Helper scripts:** `scripts/build_distribution.py`, `scripts/thumbnail_variants.py`, `scripts/dispatch_upload.py`, `scripts/pull_analytics.py`.

---

## B. META / CREATOR SKILLS

### 14. `quality-qc-retention` (QC director + retention strategist)
- **Trigger / when:** PRE-RENDER (score the EDL/script before wasting 5 min) and POST-RENDER (verify the output); the orchestrator's gate before and after the render stage.
- **Teaches â€” tools:** FFmpeg QC filters (ebur128, freezedetect, blackdetect, silencedetect), PySceneDetect, OpenCV Farneback optical flow, LAION aesthetic ONNX, CAMBI/NIQE; a tiny gradient-boosted regressor for predicted-ECR/NAWP; LMM-EVQA feature recipe (distilled to CPU).
- **Teaches â€” craft:** the 3-second hook rule, proven hook formulas, why slideshow pacing kills retention, opening-frame aesthetics drive scroll-stop; **audio weighted heavily** (2026 VQualA finding); benchmarks (â‰¥70% 3s retention, â‰¥75% viewed-vs-swiped).
- **Key sections:** the two-gate contract (what PRE inspects: hook-word landing â‰¤3s, proven hook structure, mediaâ‰¥narration sync, predicted CPSâ‰¤17, scene/duration sanity; what POST inspects: âˆ’14 LUFS/TPâ‰¤âˆ’1, freeze/black/silence, optical-flow floor, CAMBI banding, NIQE, caption overlap/CPS, A/V duration match); retention scorecard JSON â†’ ECR/NAWP mapping; **DETERMINISTIC-CRITIC rule** (never pass/fail on vibes â€” judge measured numbers vs thresholds, emit PROMOTE/HOLD/REROLL + exact EDL fix); Hook-Lab pre-gate (3 variants, score, auto-select); self-training loop (log scorecard â†’ ingest analytics â†’ retrain monthly); threshold table + exact CLI invocations.
- **Helper scripts:** `scripts/retention_oracle.py`, `scripts/qc_postrender.py`, `scripts/hook_lab.py`, `scripts/retrain_regressor.py`.

### 15. `creator-taste` (think-like-a-top-creator)
- **Trigger / when:** any creative decision needs a north star; loaded by scriptwright, scene-planner, editing-craft, QC as the shared craft reference.
- **Teaches â€” craft (no tools):** the executive creator mindset â€” hook/tension/payload/CTA template, the 3-hook rule, on-screen-text-during-hook, pattern-interrupt in first 5s, <15-word sentences, fast visual velocity; "the character is the brand"; cozy-mental-health sensitivity + monetization-safety (royalty-free / Content-ID) checklist as a creative constraint, not an afterthought.
- **Key sections:** the universal Short skeleton; reference file of **10+ proven hook templates** + good/bad script examples; the mental-health-sensitivity checklist; the velocity/cadence heuristics; "what makes a cozy-2D channel feel premium vs generic-AI".
- **Helper scripts:** none (pure reference); refs `reference/hook-templates.md`, `reference/good-bad-examples.md`.

### 16. `hook-craft`
- **Trigger / when:** specifically generating or auditing the opening 2â€“3 seconds / hook variants; called by scriptwright (emit variants) and QC Hook-Lab (score them).
- **Teaches â€” craft:** the 4 cognitive triggers; the 3 reliable 2026 hook types (contrarian, mistake-warning, list-tease) with mental-health-safe adaptation (lead with self-relevance, never shock/trigger); curiosity-gap construction; on-screen-text + spoken-onset timing; two-hook A/B emission discipline.
- **Key sections:** hook-type taxonomy w/ safe adaptations; curiosity-gap recipe; the swipe-file library; the "predicted-ECR" factors a hook is scored on (opening aesthetic + spoken-onset + curiosity structure); anti-patterns (shock, clickbait that breaks the promise, diagnosis-implying hooks).
- **Helper scripts:** `scripts/hook_variants.py` (emit 2â€“3 scene-1 variants); ref `reference/hook-swipe-file.md`.

### 17. `retention-editing`
- **Trigger / when:** when the focus is specifically keeping the viewer past the drop-off cliffs (sec 4â€“12) â€” a craft companion that `editing-craft` and `scene-planner` consult.
- **Teaches â€” craft:** the retention curve (drops ~42% sec 4â€“12 if rhythm stays flat); varied ASL tied to emotional arc; stimulus-change cadence; open-loop maintenance across the whole video; SLOW-FILL to avoid dead air; where to place pattern-interrupts.
- **Key sections:** the retention-curve model w/ cited numbers; the emotionâ†’cut-rhythm philosophy (distinct from `editing-craft`'s mechanics â€” this is the *why*); open-loop-across-video discipline; the "every 15â€“20s needs a spike" rule mapped to beat roles.
- **Helper scripts:** none (craft reference); pairs with `editing-craft` scripts.

### 18. `brand-voice`
- **Trigger / when:** ensuring every artifact (script tone, voice blend, palette, caption style, music signature) is on-brand and consistent across the channel; consulted at script, TTS, image, caption, music stages.
- **Teaches â€” craft:** one-narrator consistency; the channel as a coherent identity (vocabulary, cadence, signature reframes, forbidden words/phrases, palette hexes, signature voice-blend, signature sonic LoRA, caption preset).
- **Key sections:** the single source of truth that aggregates per-module brand locks â€” `creator-dna.yaml` (voice), `style-bible/` (visual), signature voice-blend recipe, `music_arc` signature, caption preset choice; rules for updating brand from your own winners over time (compounding moat); cross-module consistency checklist.
- **Helper scripts:** `scripts/brand_lint.py` (cross-artifact consistency check); central asset `brand/CHANNEL.yaml`.

### 19. `self-review` (deterministic-critic / reviewer loop)
- **Trigger / when:** the orchestrator's review gate after any generated artifact (hook, script, scene-plan, render); confidence-gated verification.
- **Teaches â€” craft (anti-pattern fix):** pure LLM self-review provably degrades quality â€” critique must run against DETERMINISTIC measurements; adversarial-verify (skeptic subagents try to refute the hook works); perspective-diverse judges including a dedicated mental-health-sensitivity judge and a monetization-safety (Content-ID/royalty-free) judge; loop-until-dry.
- **Key sections:** the deterministic-critic rule (measured numbers + thresholds â†’ PROMOTE/HOLD/REROLL + exact fix); confidence scoring written to the decision-log; adversarial-verify procedure; the judge panel spec; when to escalate vs ship; integration with `quality-qc-retention` scorecards.
- **Helper scripts:** `scripts/adversarial_verify.py`, `scripts/judge_panel.py`.

### 20. `writing-studio-skills` (meta-skill)
- **Trigger / when:** authoring or improving ANY studio skill; "write a new skill", "improve this skill".
- **Teaches â€” tools:** Anthropic `skill-creator` (Create/Eval/Improve/Benchmark + description-optimizer); the eval harness (WITH/WITHOUT A/B, pass-rate/latency/token metrics).
- **Teaches â€” craft:** the SKILL.md spec â€” gerund/noun name (â‰¤64 chars), third-person trigger-rich description (â‰¤1024 chars), â‰¤500-line body, one-level-deep refs, scripts executed-not-loaded, plan-validate-execute loops, progressive disclosure, forward-slash paths, no time-sensitive text, consistent terminology, copy-this-checklist workflows; **every per-module skill must ship â‰¥3 evals run through skill-creator before merge**.
- **Key sections:** the authoring checklist; the description-optimizer workflow; the eval/benchmark requirement gate; format conventions reference.
- **Helper scripts:** points to skill-creator (executed, not vendored).

---

## C. ORCHESTRATOR BUNDLE (the brain)

### 21. `directing-shorts` (executive-producer / orchestrate-a-video)
- **Trigger / when:** "make a video from this idea", "run the pipeline", "resume after crash" â€” the top-level entry that turns idea â†’ upload-ready Short.
- **Teaches â€” tools:** deterministic orchestrator (code/JSON state machine owns the pipeline graph, checkpoints, resume, gates); fresh subagent per stage (clean context window); routes the render stage to the user's CPU-only editor-os (EDLâ†’FFmpeg), NOT Remotion; 7-dim provider routing defaulting to free/local with paid-gate fallback; CostTracker (estimateâ†’reserveâ†’reconcile, cap mode, single-action approval USD).
- **Teaches â€” craft:** acts as executive producer â€” reads each stage-director skill, enforces `success_criteria`, runs the `self-review` loop, gates on budget + human approval, and resumes from the latest checkpoint after a crash on the no-GPU i5.
- **Key sections:** the **manifest schema** (`pipeline.yaml`: stage â†’ skill/produces/tools_available/checkpoint_required/human_approval_default/review_focus/success_criteria); **checkpoint JSON** schema (stage/status/artifacts/review/cost_snapshot); **decision-log** format (choice/alternatives/confidence/reasoning); CostTracker gate rules; resume logic (get_latest_checkpoint/get_completed_stages/get_next_stage); confidence-gated verification hand-off to `self-review`; **self-improving durable memory** (post-upload reflection subagent curates learnings back into CLAUDE.md so idea N+1 starts from everything learned through idea N).
- **Helper scripts (executed, not loaded):** `scripts/checkpoint_write.py`, `scripts/checkpoint_resume.py`, `scripts/validate_manifest.py`, `scripts/cost_track.py`, `scripts/reflect_learnings.py`.
- **Packaging:** ship the whole catalog as **ONE Claude Code plugin** with `marketplace.json` so the studio installs/updates atomically across machines; persist niche/voice rules + a self-updating learnings section in `CLAUDE.md`.

---

## Catalog map (at a glance)

| # | Skill | Tier | Emits |
|---|-------|------|-------|
| 1 | ideation-trend-niche | module | idea-brief JSON + idea ledger |
| 2 | scriptwright | module | beat-array (EDL-native) |
| 3 | scene-planner | module | ScenePlan â†’ EDL skeleton |
| 4 | voice-tts | module | voice manifest |
| 5 | image-gen | module | frame-spec JSON + frames |
| 6 | character-consistency | module | Character Bible + scene renders |
| 7 | t2v-prompt-compiler | module | shot-cards + dialect prompts |
| 8 | motion-direction | module | motion clips / parallax |
| 9 | editing-craft | module | EDL pacing/transition fields |
| 10 | music-sound-design | module | music_arc + SFX + mix |
| 11 | animated-captions | module | ASS captions |
| 12 | enhance-upscale | module | finished assets (cached) |
| 13 | publishing-distribution | module | distribution.json + posts + analytics loop |
| 14 | quality-qc-retention | meta | PROMOTE/HOLD/REROLL verdict |
| 15 | creator-taste | creator | craft north-star (ref) |
| 16 | hook-craft | creator | hook variants |
| 17 | retention-editing | creator | retention craft (ref) |
| 18 | brand-voice | creator | brand consistency lint |
| 19 | self-review | meta | deterministic critique |
| 20 | writing-studio-skills | meta | new/improved skills + evals |
| 21 | directing-shorts | orchestrator | the whole pipeline (manifest/checkpoints/resume) |

**Design notes the implementer should keep:** (1) every module skill writes a typed JSON artifact into the single EDL contract â€” that one-artifact coherence is what beats OpenMontage's loose handoffs; (2) creator skills (15â€“18) are pure-reference craft layers that module skills *consult*, keeping each module body under 500 lines; (3) the studio runs NOW at $0 on no-GPU (local-first routing) and SCALES by config-edit when cloud/t2v keys arrive â€” no brain rewrite; (4) monetization-safety (license linter + Content-ID logging) is a first-class gate in ideation, image-gen, motion, music, and captions, not a post-hoc check.

Relevant root for authoring: `E:\vedeo repo\editor-os\skills\` (per the editor-os memory), packaged as one plugin via `E:\vedeo repo\editor-os\marketplace.json`.
