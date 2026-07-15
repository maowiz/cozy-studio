I have everything I need. The research, designs, judge pick, and three red-team lenses are all here, and the constraints are explicit. This is a planning deliverable â€” I'll write the definitive plan directly, folding in every red-team fix. No tools needed; the load-bearing facts (EDL seam, AGPL boundary, Piper-GPL reality, Node-22 landmine, positional-pairing bug, gold-plated governance) are all established.

---

# Super Video Production Studio â€” The Definitive Plan

## 1. Executive Summary + Core Decision

**Build editor-os as the spine; treat OpenMontage (OM) as a quarry, not a dependency.** Your studio is a single repo â€” `editor-os` â€” whose frozen wall is the EDL JSON schema. Claude Code drives it end-to-end: niche/idea in, upload-ready 9:16 MP4 out. OM contributes *ideas and prose patterns* (the manifestâ†’directorâ†’checkpoint control model, the governance schema shapes, the slideshow-risk concept, provider knowledge) â€” but **zero OM Python executes in your studio, and by default you don't even check OM out.** You reimplement the few simple pieces you want (a slideshow scorer tuned for calm text-cards, a budget gate, ~50-line stock REST clients) clean-room, or vendor a single pure-Python file at arm's-length over CLI if it's genuinely not worth rewriting. This is the cleanest license position for a monetized channel, the fastest path to a working CPU-only studio this week, a render core insulated from OM's churn, and a trivial text-to-video drop-in later.

**Why this and not "OM-backbone":** OM-backbone reuses the most OM code and therefore (a) is slowest to first video â€” you must author a pipeline_def, rewrite two director skills, build a provenance schema, and solve a fragile `scene_planâ†’EDL` field-mapping *before anything renders*; (b) carries the deepest AGPL coupling and the largest distribution-time surface; (c) forces you to swim permanently against OM's Remotion-centric current (its "silent render-runtime swap = CRITICAL" rule). The juice isn't worth the squeeze for a solo channel. **Why not "hybrid-two-stage" as-built:** it keeps a live AGPL OM fork on the hot path â€” and ironically puts OM's *unverified Windows toolchain* (Unix `make setup`, Node, Piper-ONNX, several GB) on your box doing the *lighter* front-of-funnel work, which is pure friction. We keep hybrid-two-stage's two genuinely good ideas (an explicit `runs/<slug>/` directory and a first-class "edit the EDL, re-render without re-running the funnel" mode) and discard its fork.

**The honest reframe the red-team forces, stated up front:** This is "one-and-a-half systems" only if you let OM linger as a runtime. We don't. Day-1 studio = editor-os EDL core + a *three-item* gate (ffprobe sanity, license hard-block, silent-transform report). The heavyweight OM governance (full `final_review` schema, 6-dim scorer, budget tracker) is **deferred to the text-to-video milestone**, because until paid APIs arrive you have nothing to meter and one pipeline to govern. And the thing you actually care about â€” Content-ID / monetization-safety â€” is the one gate *nobody* ships, so it's net-new code you own from day one, and it's hardened to read license strings from source APIs rather than trusting the agent's typing.

---

## 2. Capability Matrix â€” OpenMontage vs editor-os

| Capability | OpenMontage (AGPL) | editor-os (yours) | Decision in this plan |
|---|---|---|---|
| **Orchestrator** | None (Claude Code is it) | None (Claude Code is it) | **Identical** â€” Claude Code drives. Neither calls an LLM at runtime. |
| **Control model** (manifest + director skills + checkpoints) | âœ… Mature pattern: YAML pipeline_def, per-stage Markdown directors, JSON checkpoints, decision_log, resume | âŒ Has `make.py` but no staged/gated/resumable control plane | **Borrow OM's *pattern*, author clean.** Write your own `cozy-2d-short.yaml` + director skills in your words. Prose conventions aren't a linked program. |
| **Research / niche â†’ brief / scripting** | âœ… Director-skill concept | âŒ None | **Borrow pattern**, author new director skills. Pure Claude reasoning, $0, no GPU. |
| **Source-media ingest gate** (ffprobe before planning) | âœ… `source_media_review.schema.json` (anti-hallucination, `reviewed:true`) | âš ï¸ `brain/ingest.py` pairs clipsâ†”VO but no formal "I actually inspected this" gate | **Reimplement the schema shape** in editor-os; wire it to your existing ffprobe shell. High-value, cheap. |
| **Asset pairing (clip â†” narration)** | âœ… Manifest = bag-of-assets-with-roles | âœ… `brain/planner.plan()` takes **positional `(clip, narration)` tuples by index** | **editor-os UNIQUELY owns the editorial pairing** â€” but the seam needs explicit `scene_index`/`narration_ref` (see Â§3, red-team fix). |
| **TTS** | `tools/audio/piper_tts.py` (GPL piper1) + paid `tts_selector` | Your existing TinyTTS/Piper-class ONNX runner | **editor-os's local runner, called by CLI.** Name the exact binary; prefer a self-contained ONNX runner over pulling `piper1-gpl` (see Â§4). |
| **Transcribe (caption timing)** | `analysis/transcriber` (Whisper) | `brain/transcribe` (faster-whisper, local) | **editor-os.** CPU, deterministic, no key. |
| **Emotional-arc color grade** | âŒ None | âœ… `brain/mood.py` + `editor/looks.py` (cool_sad / neutral / neutral_punch / warm_hopeful) | **editor-os UNIQUELY brings this.** Your real differentiator over OM. |
| **EDL contract** (single editable JSON â†’ re-render) | âŒ None â€” render driven by scene_plan internals | âœ… `schema/edl.schema.json`, closed `additionalProperties:false` | **editor-os UNIQUELY brings this. THIS is the genuinely novel asset** (red-team Lens 3). The FFmpeg plumbing under it is *not* novel â€” OM has equivalents. |
| **Render / compositing** | Remotion + HyperFrames (**headless Chromium, CPU-bound, Node 22**) + a pure-FFmpeg skill (no caption-burn/xfade/amix) | `editor/compiler.py` (FFmpeg: trim/fit-9:16/grade/zoompan/xfade/slow-fill/sidechain-duck/karaoke/two-pass âˆ’14 LUFS) | **editor-os renders by default â€” but treat the compiler as a *swappable backend*, not a frozen wall** (red-team fix). The *EDL schema* is the wall. |
| **Captions** | `@remotion/captions` per-word highlight (needs Chromium) | Anton ASS karaoke (FFmpeg, CPU) + per-scene `style:"none"` for baked-text clips | **editor-os by default** (no Node). OM's kinetic typography is the *one* reason to reach for the optional Chromium module later. |
| **Music bed (ducked)** | `audio/music_gen`, `freesound_music`, `pixabay_music` (keys) | `editor/music.py` (library pick) + sidechain duck in compiler | **editor-os today; OM-style providers later.** Default music to CC0/Pixabay/YouTube Audio Library, **not** Freesound (see Â§4). |
| **Stock fetch (Pexels/Pixabay/Freesound)** | âœ… Python clients (AGPL) | âŒ None | **Reimplement as your own ~50-line REST clients** that copy the license string straight from the HTTP response into the manifest. |
| **Pre-compose slideshow gate** | âœ… `lib/slideshow_risk.py` (6-dim, deterministic mean) | âŒ None | **Defer + redesign.** Don't port OM's six labels/bins; author your own niche-tuned dimensions (its `typography_overreliance` actively *misfires* on calm text-cards). Ships at the t2v milestone. |
| **Post-render review** | âœ… `final_review.schema.json` (ffprobe + â‰¥4 frames + audio + subtitle coverage) | âš ï¸ `compile_edl` returns a report dict | **v0 = three-item subset only.** Full schema deferred. |
| **Budget / cost governance** | âœ… `cost_tracker.py` ($0.50/action, $10 cap, first-paid-use gate) | âŒ None | **Defer to t2v milestone.** Until paid APIs arrive, metering a free/local path is "a tollbooth on a free road." |
| **Monetization / Content-ID / licensing** | âŒ **Neither ships this** | âŒ | **Net-new code you own from day one.** The one gate that matters most for you. |
| **Text-to-video** | Cloud (Kling/Runway/Veoâ€¦) + local (WAN/Hunyuan â€” **GPU-gated, never on your box**) | âŒ | **Later, cloud only.** Enters as ordinary EDL `kind:video` sources. |

**One-line summary:** OM uniquely brings a *mature control/governance pattern* and *provider breadth*; editor-os uniquely brings the *editable-EDL contract* and the *emotional-arc grade* â€” and renders without a browser. You keep editor-os's contract, borrow OM's pattern as prose, and execute none of OM's code.

---

## 3. The Architecture

### Layers (top = agent, bottom = bytes)

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ L0  Claude Code (the orchestrator + the only LLM)                â”‚
â”‚     reads cozy-2d-short.yaml + director skills, walks the stages â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                              â”‚ reads/writes files only
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ L1  CONTROL PLANE  (your repo, clean-authored, no OM code)       â”‚
â”‚   pipeline_defs/cozy-2d-short.yaml   (stage order + gates)       â”‚
â”‚   skills/<name>/*.md  researchâ†’scriptâ†’sceneâ†’assetsâ†’renderâ†’publishâ”‚
â”‚   checkpoints/  (JSON, resume + decision_log)                    â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                              â”‚ run directory: runs/<slug>/
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ L2  THE SEAM  (the frozen wall)                                  â”‚
â”‚   runs/<slug>/asset_manifest.json   (agent writes)              â”‚
â”‚   â†’  assemble.py  (NEW entrypoint)  â†’  final.edl.json           â”‚
â”‚   schema/edl.schema.json  â† NEVER changes                       â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                              â”‚ JSON in, MP4 + final_review.json out
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚ L3  RENDER BACKEND  (swappable; default = editor-os FFmpeg)      â”‚
â”‚   editor/compiler.py + ffmpeg_runner.py   render_backend flag    â”‚
â”‚   [optional, later] Node-22 Chromium module for kinetic titles  â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
```

### Where editor-os plugs in
editor-os **is** L2 + L3 (plus the brain that fills the manifest). OM-the-software plugs in **nowhere at runtime**. OM-the-repo is a pinned reference you mine: a `docs/OM_REFERENCE.md` in your repo records *which OM file each of your reimplementations mirrors, at which commit SHA*, so a quarterly 20-minute "diff upstream" check converts invisible drift into a scheduled review (red-team Lens 3 fix).

### The run directory (the IPC medium)
```
runs/<slug>/
  brief.json            # agent: niche / intent / platform / monetized:true|false
  script.json           # agent: ordered scenes + narration text (+ slideshow-input fields, see below)
  assets/
    clips/   0001.mp4 â€¦  # user-dropped OR (later) stock/t2v
    vo/      0001.wav â€¦  # local TTS or (paid) ElevenLabs
    music/   bed.mp3
    sfx/     whoosh.wav
  asset_manifest.json   # agent: the load-bearing handoff (below)
  final.edl.json        # assemble.py PRODUCES this â€” the editable artifact
  final_review.json     # render backend PRODUCES this â€” the evidence
  final.mp4
  checkpoints/*.json
```

### The exact handoff contract â€” `asset_manifest.json`

**Red-team Lens 3 fix baked in:** the manifest carries **explicit ordering and explicit pairing**. The planner today pairs `clip[i]â†”narration[i]` *positionally by ingest order* â€” a silent mis-pairing (wrong clip under wrong line) would pass schema validation. So pairing is made explicit and `assemble.py` **hard-fails on Nâ‰ M**.

```jsonc
{
  "slug": "overthinking-spiral",
  "platform": "youtube_shorts", "aspect": "9:16", "fps": 30,
  "monetized": true,                         // tightens the license gate (Lens 1 fix)
  "scenes": [
    {
      "scene_index": 1,                       // EXPLICIT order (not ingest order)
      "clip":  { "path": "assets/clips/0001.mp4", "source": "user_drop", "license": "owned" },
      "vo":    { "path": "assets/vo/0001.wav",  "engine": "tinytts",
                 "commercial_rights": "owned" },   // TTS = a licensed asset (Lens 1 fix)
      "narration_ref": 1,                     // EXPLICIT pairing -> exactly one vo
      "narration_text": "Ever lie awake replayingâ€¦",
      "grade_hint": "cool_sad",               // -> grades_override
      "motion": "push_in",
      "transition_in": "dissolve",
      "captions": true,                       // false if clip has baked-in text
      "shot_intent": "establish",             // slideshow-input field (authored, not inferred)
      "source_review_ref": "checkpoints/source_media_review.json"
    }
  ],
  "music": { "path": "assets/music/bed.mp3", "source": "pixabay", "license": "CC0",
             "license_url": "https://â€¦", "attribution_text": null, "ducking": true },
  "sfx_whoosh": { "path": "assets/sfx/whoosh.wav" }
}
```

**Mapping (manifest â†’ frozen EDL):**

| manifest field | EDL field |
|---|---|
| `scenes[].clip.path` | `sources.vN.path` |
| `scenes[].vo.path` (via `narration_ref`) | `sources.aN.path` |
| `scenes[].grade_hint` | `video[].grade` (through `grades_override`) |
| `scenes[].motion` / `transition_in` | zoompan / xfade |
| `scenes[].captions:false` | `captions.style:"none"` for that scene |
| `music.*` | `sources.m1` + `music{gain_db:-18,duck:true}` |
| `platform/aspect/fps` | `meta{}` |

**`assemble.py` (new entrypoint, beside `make.py`):** reads the manifest in *manifest mode* (no folder discovery, no transcription-for-pairing â€” pairing is explicit), validates **N(video)==N(narration)** and every `narration_ref` resolves to exactly one VO, feeds `grade_hintâ†’grades_override`, emits `final.edl.json` against the **unchanged** `edl.schema.json`, then validates + compiles.

### Compiler as a swappable backend (red-team Lens 3 fix)
Do **not** market `compiler.py` as a frozen, finished, quality-superior asset â€” it's a ~600-line Phase-A slice that (a) defaults to aggressive Anton karaoke (wrong default for calm text-cards), (b) **silently slow-mo-stretches (â‰¤2.5Ã—) or frozen-frame-holds** any clip shorter than its narration, and (c) re-encodes 3â€“4Ã— (generational loss + CPU). Fixes:
- Add `render_backend: editor_os_ffmpeg` to the EDL `meta` so the backend is explicit and replaceable.
- **`captions.style` defaults to `none`/static for this niche, not `karaoke`.** Karaoke is opt-in per scene.
- The compiler's report **must surface every silent transform** â€” which clips were slow-filled, at what factor, which had a held last frame â€” into `final_review.json` as hard-fail-able fields. Otherwise the "non-editorial compiler" launders editorial defects (a 40%-speed cozy clip) past the gate.

### How Claude Code drives the whole thing
You open the repo in Claude Code and type a brief: *"Make a 60s cozy-2D short on overthinking; clips are in `inbox/overthinking/`; monetized."* Claude reads `cozy-2d-short.yaml`, then walks each stage by reading that stage's director skill (Markdown, your words), executing CPU-only tools, writing a checkpoint, and pausing at creative gates (idea / script / publish) for your approval. Resume reads the latest checkpoint. The whole loop is declarative artifacts the agent reads â€” same control philosophy as OM, none of OM's code.

---

## 4. AGPL + Licensing Playbook

The red-team's sharpest correction: **you spent your worry budget on AGPL â€” the part least likely to hurt a solo local renderer â€” and under-weighted the licenses that bite *today*.** Here is the full picture.

### A) AGPL (OpenMontage) â€” SAFE for you, with three enforced guardrails

**Safe by default:**
- **Producing your own videos is private use.** AGPL Â§2: program output is copyleft only if the output itself is a covered work. A rendered cozy-2D Short is *your* creative content â€” **monetize and upload freely.**
- Running software locally to make files triggers **none** of AGPL's obligations.

**What triggers copyleft (none apply to a solo desktop uploader):** (1) distributing/conveying the software or a modified copy; (2) offering a **modified** version as a **network/SaaS** service (Â§13 "Remote Network Interaction"); (3) combining with other code, then doing (1) or (2). There is **no CLA, no dual-license, no linking exception** in OM â€” so if Â§13 ever fires there is *no buy-out*; you publish Corresponding Source or take the interface down.

**Three guardrails that make "zero AGPL executes" a *checked property*, not a hope:**

1. **Clean-room discipline (Lens 1 fix).** "I retyped it instead of copy-pasting" is **not** a defense â€” AGPL Â§0 defines "modify" as *"to copy from or adapt â€¦ in a fashion requiring copyright permission,"* which is exactly what porting `slideshow_risk.py` function-by-function is. So: reimplement from the **JSON schema fields and your own prose spec**, never with OM's `.py` open in the next pane. **Rename and re-derive deliberately** â€” your slideshow scorer gets *its own* dimensions tuned to calm text-cards (you have an affirmative reason: OM's `typography_overreliance` misfires on your aesthetic). Keep a one-line provenance note per module (`budget.py: independently authored from the estimateâ†’reserveâ†’reconcile concept; no OM source consulted`).

2. **Import-graph CI check (Lens 1 + 2 fix).** A pre-commit/CI rule greps the studio's import graph for any `from tools.` / `from lib.` / OM module path and **fails the build if found.** This converts "no AGPL executes" from an aspiration into an enforced, testable invariant â€” and doubles as your clean-room evidence.

3. **The Â§13 tripwire, written as a one-line invariant (Lens 1 fix).** *"No OM-derived code is ever placed behind a network listener, webhook, cron trigger, or multi-user interface â€” desktop-Claude-Code only."* Your environment exposes n8n / cron / RemoteTrigger tooling, so name this explicitly so future-you doesn't casually wire a trigger onto an OM-derived path. If you ever *do* want a shared studio, pre-commit now to arm's-length: OM (if used at all) runs as a **separate process over CLI/files (mere aggregation)**, never imported.

**The one file worth vendoring instead of reimplementing:** `lib/slideshow_risk.py` is pure deterministic Python with *no OM imports*. Running it **out-of-process (its own file, called by CLI)** is mere aggregation, keeps AGPL clean, **and** eliminates the reimplementation-drift tax. So: reimplement `budget.py` and the stock clients clean-room (you want them tuned anyway); for the scorer, either redesign clean-room *or* vendor-at-arm's-length â€” both are license-safe; pick by effort.

### B) The licenses that bite TODAY (the red-team's bigger miss)

| Component | Real license | Constraint for a *monetized* channel | Required action |
|---|---|---|---|
| **Piper TTS** (`OHF-Voice/piper1-gpl`) | **GPL-3.0, embeds espeak-ng (GPL)** â€” the old rhasspy/piper was archived Oct 2025 | Copyleft **executes on every video**. Fine for local/private use (same as AGPL), but it means your "zero copyleft executes" claim is *false regardless of strategy* (Lens 2). | **Honest claim = "no copyleft is *distributed/networked*."** Keep TTS at arm's length **as a subprocess** (CLI, file in/out), never an in-process import. **Prefer your existing self-contained TinyTTS/ONNX runner** over pulling `piper1-gpl` â€” it may be *more* license-clean. **Name the exact binary** in the plan; don't write "Piper-class." |
| **Piper voice models (.onnx)** | Per-voice; many CC0/MIT, **some non-commercial / attribution** | "Completely free" describes *cost, not commercial license*. A non-commercial voice narrating a monetized Short is a silent violation. | **Pin specific CC0/MIT voices**; record a voiceâ†’license mapping in the lockfile. Voice selection is a *licensing* decision, not just audio quality. |
| **ElevenLabs (free tier)** | ToS: **free users = non-commercial only**; paid = commercial | **A monetized Short narrated with a free-tier ElevenLabs voice is a ToS violation** â€” independent of AGPL. Also: ElevenLabs trains on your content **by default** (opt-out exists). | Model the **narration track as a tier-dependent licensed asset**: manifest `vo.commercial_rights`. **Hard-block `tier:free` when `monetized:true`.** Default to local TTS for monetized output; ElevenLabs opt-in **only on a paid plan**, with **training opt-out** as a setup step. |
| **FFmpeg** | LGPL or GPL **depending on build** | Local rendering = fine. **Redistributing** a GPL-build binary (e.g. shipping a studio template) drags copyleft. | **Decide explicitly: the studio is a personal tool, never a redistributed template.** Pin the FFmpeg build flavor in the lockfile. |
| **Remotion** (only if you add the Chromium caption module) | **Remotion License** â€” free for â‰¤3 people, **paid Company License above**, restricts some commercial uses | You silently accept the Remotion License the moment you pull it in â€” *not* MIT, *not* AGPL. Fine for solo today; changes if you grow or redistribute. | Keep Remotion **out of the default path entirely** (FFmpeg captions instead). If added, log it in the dependency register. |
| **Anton font** (captions) | Open Font License (verify the bundled copy) | OFL is permissive but has conditions (no selling the font by itself; keep license). | Record in register; ship the OFL license file. |

**Action item â€” a one-page "bundled-dependency license register"** in `docs/LICENSES.md`: `component | license | redistribution constraint | commercial-OK-for-monetized-uploads (Y/N)`. ~1 hour; closes the entire blind spot.

### C) The monetization / Content-ID gate (net-new, the one you care most about)

Neither OM nor editor-os ships licensing verification â€” OM's governance verifies *quality, not copyright*. This is **your** code. The red-team's hardening (Lens 1) turns it from "as strong as the agent's tagging discipline" into something enforceable:

1. **Ingest the license from the source API, not from agent assertion.** Your stock clients copy the `license` string **straight from the HTTP response** into the manifest. The agent never types a license; the code does. Highest-leverage hardening, and cheap because you own the client.
2. **Hard-block the two killers:** `final_review` **fails** if any asset license matches `*-NC` (non-commercial) **or** if a `*-BY` (attribution-required) asset lacks a populated `attribution_text` *and* a publish step that actually emits that text into the upload description. **Discharge** the obligation, don't merely record it.
3. **Default music to CC0 / Pixabay / YouTube Audio Library â€” demote Freesound to opt-in.** PROVIDERS.md doesn't even document Freesound, and its sounds span CC0 / CC-BY / **CC-BY-NC**; a self-improvement Short with a CC-BY-NC bed is demonetization-bait. Reserve Freesound for a *specifically verified* CC0 sound.
4. **The `monetized` flag tightens the gate:** unlisted draft â†’ warn; monetized upload â†’ **hard-block** on any NC / unverified / attribution-unfulfilled asset.

---

## 5. Phased Roadmap

A cross-cutting **Phase 0 is mandatory and comes first** (red-team Lens 2): "works-today" must be a *checked* state, not an assumption.

---

### Phase 0 â€” Toolchain `doctor` + lock (THIS WEEK, before any video)
**Wire:** a `studio doctor` preflight that the entrypoint refuses to run without. It asserts and pins: `ffmpeg -version` (+ build flavor LGPL/GPL), your exact TTS binary + a pinned CC0/MIT voice ONNX present, `faster-whisper` import, the Anton OFL font hash. Writes `toolchain.lock` (versions + hashes); the studio reads the lock and refuses on mismatch. Records the one-time multi-GB download cost up front.
**Unlocks:** a reproducible, gated "it actually runs on this box" state â€” turns the optimistic 5/5 into a real one.
**Effort:** half a day.
**No-GPU caveat:** **default studio is 100% FFmpeg â€” zero Node, zero Chromium.** First video ships with no browser toolchain at all. This single decision neutralizes the Node-22-vs-18 landmine and the headless-Chromium CPU cost.

---

### Phase 1 â€” Working studio THIS WEEK, ZERO new paid keys
**Wire:**
- `pipeline_defs/cozy-2d-short.yaml` (model the *pattern* on OM's `hybrid.yaml` â€” "your clips are the anchor"; clean-authored).
- Director skills (Markdown, your words): `research â†’ script â†’ source-review â†’ assets/manifest â†’ render â†’ publish`.
- `assemble.py` (manifest â†’ EDL, with **N==M pairing validation**).
- Reimplemented **source-media-review** gate (ffprobe every dropped clip+VO, `reviewed:true`).
- **v0 three-item gate only:** (a) ffprobe technical sanity (duration / has_audio / 1080Ã—1920 / fps); (b) **license hard-block** (every non-`owned` asset needs `license`+`license_url`; `monetized:true` blocks NC/unverified); (c) **silent-transform report** (slow-fill factor / frozen-hold warnings surfaced from the compiler).
- Compiler change: **`captions.style` defaults to static/none** for this niche; karaoke opt-in.
**Unlocks:** niche/idea â†’ upload-ready 9:16 MP4, fully Claude-Code-driven, on your existing manual clips + local VO. ~**$0**, ~**5 min render** for ~90s (your measured number, FFmpeg path).
**Effort:** 3â€“5 focused days (the YAML + skills are prose; `assemble.py` + the 3-item gate are the only real code; the compiler already exists).
**No-GPU caveat:** the FFmpeg caption/transition/mix filtergraphs (subtitle-burn, xfade, amix/sidechain) are **not free** â€” they're a named work item, because the pure-FFmpeg path is what keeps you browser-free. Static/karaoke captions â†’ FFmpeg `.ass`; that's all Phase 1 needs.

---

### Phase 2 â€” Free stock keys (Pexels / Pixabay)
**Wire:** your own ~50-line REST clients that **copy the license string from the HTTP response** into the manifest. Stock clips become ordinary `sources` for gap-fill B-roll (hybrid principle: generated/stock fills *real gaps*, your clips stay the anchor).
**Unlocks:** B-roll and royalty-free music beyond your own assets; the license gate now does real work.
**Effort:** 1â€“2 days.
**No-GPU caveat:** none â€” REST calls. Path is **$0 but not zero-key** (free signup). **Default music CC0/Pixabay, not Freesound.**

---

### Phase 3 â€” ElevenLabs (hero VO) + music generation
**Wire:** `vo.engine:"elevenlabs"` with **`commercial_rights` + `tier:paid` required when `monetized`**, training opt-out set at setup; music-gen output â†’ `music` field (compiler already ducks it). **This is where the budget gate earns its keep â€” build `budget.py` now** (estimateâ†’reserveâ†’reconcile, $0.50/action, $10 cap, first-paid-use approval), clean-room.
**Unlocks:** premium narration + generated music, with spend metered for the first time.
**Effort:** 2â€“3 days (clients + budget gate).
**No-GPU caveat:** none (APIs). **Keep local TTS as the license-safe default and free fallback.**

---

### Phase 4 â€” Text-to-video API (cloud only)
**Wire:** a t2v provider for scenes you *didn't* supply; output drops into `assets/clips/` as ordinary `kind:video` sources, behind the budget cap + first-paid-use gate. **Promote the gate to the full set now:** the 6-dim slideshow scorer (your niche-tuned dimensions, fed by the `shot_intent`-style fields you authored into `script.json`) and the full `final_review` schema.
**Unlocks:** generate missing footage; the compiler renders AI clips *identically* (grade, motion, slow-fill, captions) â€” this is the payoff of freezing the EDL wall.
**Effort:** 2â€“4 days.
**No-GPU caveat:** **cloud t2v only â€” local WAN/Hunyuan/CogVideo/LTX are GPU-gated and will never run on this box.**

---

### Phase 5 â€” Batch / scale + optional kinetic-caption module
**Wire:** batch driver over `runs/<slug>/` (each render independent); **first-class editable-EDL mode** (tweak `final.edl.json`, re-render via `edit.py render`, re-run *only* `final_review`, skip the funnel) â€” explicitly a "Stage-2-only iteration" whose audit-trail consequence is named. *Optionally* add the **version-pinned Node-22 + bundled-Chromium module** (HyperFrames/Remotion) â€” used **only for sub-5s kinetic-title/caption segments**, exported as an MP4 that becomes scene 0.
**Unlocks:** volume; fast hand-tuning loop; fancy typography when wanted.
**Effort:** 2â€“3 days (batch + EDL-edit mode); +1â€“2 days if you add the Chromium module.
**No-GPU caveat:** **never render a Chromium comp longer than ~5s of output** â€” heavy cozy-2D comps run *severalÃ— real-time*, not the "~1:1" simple-comp benchmark (Lens 2). Keep the editable-EDL re-render loop on the **FFmpeg path** or the "5-minute re-render" promise breaks. Pin Node major + exact Chromium build in `toolchain.lock` and treat upgrades as deliberate, tested events.

---

## 6. First 5 Concrete Steps (start now)

1. **Phase 0 `doctor`.** Write `studio doctor`: assert FFmpeg (+ build flavor), your exact TTS binary + a pinned **CC0/MIT** voice ONNX, faster-whisper, Anton OFL hash. Emit `toolchain.lock`. Add the **import-graph CI check** (`grep` for `from tools.`/`from lib.`/OM paths â†’ fail). *(Half a day. Delivers the "checked, not assumed" foundation + the AGPL invariant in one stroke.)*

2. **Author the control plane (prose).** Write `pipeline_defs/cozy-2d-short.yaml` and the six director skills clean-room in your own words (research â†’ script â†’ source-review â†’ assets/manifest â†’ render â†’ publish). Pin OM to a commit SHA and start `docs/OM_REFERENCE.md` ("which OM file each idea mirrors @ SHA").

3. **Build `assemble.py` with the pairing fix.** Manifest â†’ `final.edl.json` against the **unchanged** `edl.schema.json`; **hard-fail on N(video)â‰ N(narration)** and on any unresolved `narration_ref`; write the resolved pairing into EDL `meta` so you can eyeball it before rendering.

4. **Ship the v0 three-item gate + compiler default flip.** (a) ffprobe sanity, (b) license hard-block driven by `monetized`, (c) silent-transform report (slow-fill/held-frame) surfaced into `final_review.json`. Flip `captions.style` default to static/none. Write `docs/LICENSES.md` (the dependency register).

5. **End-to-end dry run on real assets.** Drop one folder of your animated clips + local VO, type a brief into Claude Code, walk all stages to a finished `final.mp4`. Confirm: ~5 min render, $0, the license gate blocks a deliberately-mistagged asset, and the silent-transform report flags any clip that got slow-mo'd.

---

## 7. Top Risks + Mitigations

| Risk | Severity | Mitigation (from the red-team) |
|---|---|---|
| **"Zero AGPL" silently becomes "derivative"** under deadline (porting `slideshow_risk.py`/`cost_tracker.py` function-by-function = AGPL Â§0 "modify") | High | Clean-room from schemas/prose only; **rename + re-derive** dimensions; per-module provenance note; **import-graph CI fails the build** on any OM import. For the scorer specifically, vendor-at-arm's-length over CLI is also clean. |
| **Â§13 trips irreversibly** (no dual-license buy-out) if OM-derived code ever sits behind a trigger/webhook/multi-user UI | High (low prob, no undo) | One-line invariant: *no OM-derived code behind any network/cron/webhook/multi-user interface â€” desktop only*. Name it because your env has n8n/cron/RemoteTrigger. Arm's-length over CLI if you ever host. |
| **Piper is GPL-3.0 + espeak-ng**; copyleft executes every render; the "zero copyleft" claim was false | Medium | Honest claim = "no copyleft *distributed/networked*." Call TTS as a **subprocess**, never import. **Prefer your self-contained TinyTTS/ONNX runner**, named explicitly. Local use triggers nothing â€” you stay safe to monetize. |
| **Per-asset licensing kills monetization** (ElevenLabs-free = non-commercial; Freesound CC-BY-NC; non-commercial Piper voices) | High | Model **TTS + every asset as licensed**, `commercial_rights` field. **Hard-block** `tier:free` ElevenLabs and any `*-NC` when `monetized:true`. **Default CC0/Pixabay music, demote Freesound.** Pin CC0/MIT voices. Discharge `*-BY` attribution into the description. |
| **Provenance gate = "as good as agent's typing"** (mistagged CC0 still ships) | High | **Clients copy the license string from the HTTP response**, not the agent. Hard-block NC; require + emit attribution for BY. `monetized` flag tightens to hard-block. |
| **No-GPU render cost / Chromium trap** (Node-22-vs-18, "~1:1" is a simple-comp benchmark; heavy comps run severalÃ— RT; multi-GB first-run; Windows npm flakiness) | High | **Default studio = 100% FFmpeg, zero Node/Chromium.** Chromium is an optional pinned module for **sub-5s** segments only. Keep the re-render loop on FFmpeg. Phase-0 `doctor` + `toolchain.lock` make first-run a gated, reproducible event. |
| **Compiler smuggles editorial defects** past the gate (silent â‰¤2.5Ã— slow-mo / frozen-frame hold; 3â€“4Ã— re-encode; karaoke default wrong for calm niche) | Medium-High | Treat compiler as a **swappable backend**, not a frozen wall. **Surface every silent transform into `final_review.json` as hard-fail-able fields.** Default captions to static/none. Bench editor-os FFmpeg vs OM's FFmpeg compose once; pick the better for the niche. |
| **Manifestâ†’planner mis-pairing passes validation** (planner pairs positionally by index; schema only checks refs resolve) | Medium-High | **Explicit `scene_index` + `narration_ref`**; `assemble.py` **hard-fails on Nâ‰ M**; write resolved pairing into EDL `meta` for human eyeball before render. |
| **Upstream drift tax** â€” reimplementing a pre-1.0, 3-month-old OM means manual drift-tracking forever; editor-os has its own supply chain (faster-whisper, FFmpeg LGPL build, Anton) | Medium | Pin OM to a SHA; `docs/OM_REFERENCE.md` maps each reimplementation to its source file; **quarterly 20-min diff-upstream checklist.** Pin editor-os deps + font hash in `toolchain.lock`. |
| **Gold-plating fights "want it now"** (full `final_review`, 6-dim scorer, budget tracker before there's anything to meter/govern) | Medium | **Stage the governance:** v0 = 3 items only. Budget tracker â†’ Phase 3 (first paid API). Full `final_review` + 6-dim scorer â†’ Phase 4 (t2v). Build the tollbooth when the road stops being free. |
| **"One super studio" quietly becomes 1.5 systems** | Low-Medium | OM is **absent by default** â€” a reference repo you mine, not a runtime or submodule. Day-1 needs no OM checkout. This is what actually delivers "one tool" and makes AGPL trivially clean. |
| **slideshow_risk misfires on calm text-cards** (>60% text = 4.0 fail) and scores garbage if fed fields the EDL lacks | Medium | Author **your own niche-tuned dimensions** (affirmative reason to redesign = clean-room evidence). Feed it `shot_intent`-style fields you **authored into `script.json`**, or the gate is theater. Deferred to Phase 4 anyway. |
| **Quality ceiling: "pass with warnings" ships broken videos** (OM's 2-round cap) | Low | Your gate is your own â€” **make NC/license/silent-transform failures a hard block**, not a warning, for a monetized channel. |

---

**Bottom line:** One repo (`editor-os`), one frozen wall (the EDL schema), zero OM code executing, OM mined for ideas at arm's length. A 100%-FFmpeg CPU path gives you a working, Claude-Code-driven, monetization-safe studio **this week** on your no-GPU box; stock â†’ ElevenLabs â†’ cloud-t2v slot in behind a budget gate later **without touching the render core**. The two things that will actually hurt you â€” *per-asset licensing* (ElevenLabs-free/Freesound/Piper-voice/Remotion/FFmpeg-build, all bigger than AGPL) and *no-GPU Chromium cost* â€” are handled by defaulting to local-TTS + FFmpeg-only and by a license gate that reads truth from source APIs instead of trusting the agent. Build the heavyweight governance only when paid APIs give it something to do.
