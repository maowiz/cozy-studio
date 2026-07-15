# Code map — editor-os

Hand-generated dependency tree (traced from actual imports, 2026-07-01). ~2,000
LOC across a clean layered DAG — no cycles, no god-modules. Regenerate by
grepping `^from (\.|brain|editor|studio) ` / `^import` across all files if this
drifts; a heavier tool (tree-sitter graph, Repomix digest) isn't worth it at
this size — revisit past ~20-50k LOC or multiple repos.

```
editor/ffmpeg_runner.py   [L1 — argv runner, ffprobe: duration/dimensions/has_audio]
  ^
  ├── editor/captions.py      (faster-whisper -> ASS karaoke)
  ├── editor/looks.py         (grade presets, no ffmpeg calls itself)
  ├── editor/edl.py           (load/validate/normalize the EDL contract)
  ├── editor/qc.py            (deterministic FFmpeg QC battery)
  ├── editor/music.py         (mood -> music resolution)
  ├── studio/music_gen.py     (synth CC0-license ambient pad)
  ├── studio/publish.py       (thumbnails + distribution.json)
  ├── studio/voice_kokoro.py  (local Kokoro-82M TTS, standalone)
  │
  └── editor/compiler.py [L3 — the EDL->mp4 render core]
        imports: looks, captions, ffmpeg_runner
        ^
        ├── edit.py     CLI: validate / render / qc
        ├── make.py     folder+brief -> video (autonomous, uses brain/*)
        └── produce.py  script.json+clips -> video (the main driver)
              imports: brain.ingest, editor.edl, editor.compiler,
                       editor.ffmpeg_runner, editor.qc,
                       studio.image_gen, studio.voice_kokoro

brain/ingest.py   [discover/pair clips<->narrations, no internal deps]
brain/mood.py     [lexicon mood->look, no internal deps]
  ^
  └── brain/planner.py  (transcribe -> grade arc -> EDL) — used by make.py only
```

## One-line purpose per module
| File | Layer | Purpose |
|---|---|---|
| `editor/ffmpeg_runner.py` | L1 | The only place that shells out to ffmpeg/ffprobe |
| `editor/edl.py` | L1 | EDL schema load/validate/normalize |
| `editor/looks.py` | L1 | Color-grade filter presets |
| `editor/captions.py` | L2 | Whisper transcription -> karaoke ASS |
| `editor/qc.py` | L2 | Post-render QC battery -> PROMOTE/HOLD/REROLL |
| `editor/music.py` | L2 | Resolve a music bed for a mood |
| `editor/compiler.py` | L3 | **The render core** — EDL JSON in, MP4 out |
| `brain/ingest.py` | brain | Discover + naturally sort + pair clips/narrations |
| `brain/mood.py` | brain | Narration text -> mood -> grade lexicon |
| `brain/planner.py` | brain | Folder -> EDL (used by `make.py`'s autonomous path) |
| `studio/image_gen.py` | studio | Cozy 2D stills, keyless (Pollinations/Flux) |
| `studio/voice_kokoro.py` | studio | Local Kokoro-82M narration |
| `studio/music_gen.py` | studio | License-free synthesized ambient bed |
| `studio/publish.py` | studio | Thumbnails + `distribution.json` |
| `edit.py` | CLI | `validate` / `render` / `qc` on a hand-written EDL |
| `make.py` | CLI | Autonomous folder+brief -> video (brain-driven) |
| `produce.py` | CLI | **Main driver**: script.json (+clips or `--generate`) -> video |

`skills/*/SKILL.md` sit outside this code graph — they're the prose layer that
teaches Claude *when* and *how* to call the above, not code themselves.
