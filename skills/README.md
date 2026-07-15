# Cozy Studio — Skills

The "teach Claude to be a creator" layer. Each skill is a directory with a
`SKILL.md` (frontmatter `name` + `description`, then the body). Claude loads a
skill when its description matches the task.

## Registering (so Claude Code discovers them)
Symlink this folder into your Claude skills dir (same pattern as video-use):

```bash
# Windows (admin / dev mode):
cmd /c mklink /J "%USERPROFILE%\.claude\skills\cozy-studio" "E:\vedeo repo\editor-os\skills"
```

## Skills (build-first marked ★)

| Skill | Purpose |
|---|---|
| ★★ `super-editor` | **General master entry point** — professional editing craft (any YouTube/TikTok/Reels content, any niche) + the full tool map. Use this first unless it's specifically the cozy mental-health niche. |
| ★ `directing-shorts` | Orchestrator — brief → upload-ready Short; walks ideation→script→voice→plan→render→QC. The cozy-mental-health-niche specialization of `super-editor`'s loop. |
| `production-research` | **User's idea → complete production brief** — 3 specialist agents (data miner: chunked sourced fact sheet · competitor scout: what works + the gap · video architect: structure/opening/ending/visual-format/on-screen-text plan) so the script is written from substance, never thin air |
| ★ `creator-taste` | Craft north-star — hooks, retention, brand voice, mental-health safety |
| ★ `scriptwright` | Keystone — idea → beat array. Script-phase super skill: hook families, retention-driven structure, character sheet, prompt-grade visual notes (refs in `scriptwright/references/`) |
| `t2v-director` | The t2v prompt-writing brain (adapted from smixs/visual-skills, MIT) — dramaturgy, universal rules, Veo/Kling/Seedance dialects, continuity fixes |
| ★ `scene-planner` | Beats → timed scenes; VO-length durations, grade/transition/motion choices |
| ★ `editing-craft` | Premium feel as EDL numbers — pacing, eased transitions, finishing, music arc |
| ★ `voice-tts` | Kokoro auto-voice (CPU) + built-in-clip-audio detection + emotion direction |
| ★ `animated-captions` | Active-word ASS karaoke, karaoke-vs-none, safe-zones |
| ★ `quality-qc-retention` | Deterministic PROMOTE/HOLD/REROLL gate (battery in `editor/qc.py`) |
| `brutal-review` | The final honest pass — reads frames vs narration, unsparing craft critique, fixes what's fixable |
| `image-gen` | Keyless cozy 2D stills (Pollinations/Flux) + Ken-Burns — the default visual tier |
| `character-consistency` | **Keep ONE character across many clips** — reference pack → locked template → generate-with-Ingredients → per-clip drift check → accept/reject/regenerate. `studio/character_pack.py` + `studio/consistency_check.py` |
| `flow-generate` | **Autonomous t2v with NO API key** — drives Google Flow via the Kimi WebBridge browser daemon (`studio/flow_operator.py`); generate+download each clip in one command; `--pack` attaches Ingredients refs |
| `t2v-prompts` | Manual text-to-video bridge — prompt sheet + exact filenames for a user's t2v subscription (no API key) |
| `publishing-distribution` | Thumbnails + `distribution.json` upload package |

All 8 build-first skills are written, plus `production-research`, `t2v-prompts`,
`brutal-review`, and `super-editor` (the general master skill — see
`super-editor/reference/` for the deep editing-craft/retention-science/
sound-and-color reference material it loads on demand). The driver `produce.py`
runs the back half (audio-decision→assemble→render→QC→sync-manifest)
mechanically and enforces the length gate; the skills are how Claude does the craft.

## The tools the skills drive (already built, in `editor-os`)
- `python produce.py --beats script.json [--clips <dir>|--generate] -o <out> [--target-seconds N]`
  — the main driver: built-in-audio detection, Kokoro fallback, length gate, EDL
  assembly, render (finishing chain, eased transitions, music arc, slow-fill,
  karaoke, −14 LUFS — all automatic), QC gate, publish package.
- `python -m brain.rubric panel.json` — the ideation panel's deterministic tally.
- `python -m studio.t2v_prompts build script.json -o <dir>` — write a t2v prompt
  sheet + exact filenames for the user's manual subscription.
- `python -m studio.t2v_prompts validate <manifest> --clips <folder>` — preflight
  a returned clips folder (presence, duration, built-in-audio preview).
- `python -m studio.t2v_api script.json -o <dir>` (needs `FAL_KEY`) — real t2v,
  fully automatic, looped over every beat; same prompts as `t2v_prompts`.
- `python -m studio.flow_operator once "<prompt>" -o <clip.mp4>` /
  `python -m studio.flow_operator batch <t2v_manifest.json> -o <dir> [--pack <char>]`
  — real t2v via Google Flow through the browser, NO API key (needs the Kimi
  WebBridge daemon); `--pack` attaches the character's Ingredients refs per clip.
- `python -m studio.character_pack "<desc>" --name <id> -o characters/<id>` —
  build the reusable reference pack + bible ONCE per character.
- `python -m studio.consistency_check build <clips> --pack <char> -o <dir>` then
  `... summary <review.json>` — extract frames + gate cross-clip character drift.
- `python edit.py render <edl> -o <out>` — render a hand-edited EDL directly.
- `python edit.py qc <video>` — the QC battery → PROMOTE/HOLD/REROLL scorecard.
- `python -m studio.voice_kokoro "<text>" -o <wav>` — local auto-voice (Kokoro, CPU).
- `python make.py <assets_dir> --brief "..." -o <out>` — autonomous folder→video.
