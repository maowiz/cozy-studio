# EDL v1 — the Edit Decision List contract

The EDL is the boundary between the **editorial brain** (which decides *what* to
do) and the **compiler** (which renders it). The brain emits an EDL; the
compiler renders it faithfully and makes **no** editorial choices. This keeps
the system controllable, repeatable, and revisable: to change the edit you
change the JSON and re-render — never start from scratch.

Formal schema: [`edl.schema.json`](./edl.schema.json) (JSON Schema 2020-12).

## Mental model

- **The voice is the spine.** `audio[]` segments concatenate in order and define
  the master timeline length `T`. Everything else fits to `T`.
- **`video[]` is an ordered track.** Each clip plays after the previous one,
  overlapping it by its `transition.dur`. The compiler trims each clip
  (`in`/`out` = source seconds), fits it to the output canvas, applies an
  optional color `grade` and `motion`, then xfade-chains them and fits the whole
  track to `T` (holds the last frame or trims — never a black gap).
- **All times are absolute output seconds**, except `in`/`out` which are
  source-relative trims.

## Fields

| Field | Meaning |
|---|---|
| `version` | always `1` |
| `meta.aspect` | `9:16` (default) · `16:9` · `1:1` · `4:5` → canvas size |
| `meta.fps` | output frame rate (default 30) |
| `sources` | id → `{ path, kind: video\|audio\|image }` |
| `video[]` | `{ source, in, out, grade, motion, transition }` |
| `audio[]` | narration spine: `{ source, in?, out?, gain_db? }` |
| `music` | `{ source, gain_db, duck, arc }` or `null` |
| `sfx[]` | one-shot SFX (e.g. transition whooshes): `{ source, at, gain_db }` (not ducked) |
| `captions` | `{ style: karaoke\|simple\|none, from, model }` |
| `finish` | master finishing chain `{ enabled, deband, grain, vignette, sharpen, lut }` or `false` (default ON light) |
| `loudnorm` | `{ I, TP, LRA }` (default −14/−1/11) or `false` |
| `output` | `{ crf, preset }` |

**`grade`** — a look preset (`neutral`, `cool_sad`, `warm_hopeful`,
`neutral_punch`, `none`) or a raw ffmpeg filter string. Looks are light-touch
and hue-preserving (safe on stylized 2D art).

**`motion`** — `{ type: push_in\|pull_out\|pan_up\|pan_down\|none, amount }`.
Leave `null` for already-animated footage.

**`transition`** — the transition *into* this clip from the previous one:
`{ type: fade\|fadeblack\|dissolve\|slideup\|wipeleft\|circleopen\|none, dur }`.

## Example

See [`../examples/mental_health_short.edl.json`](../examples/mental_health_short.edl.json)
— a 5-scene narration-anchored vertical Short with per-scene mood grades, a
push-in on one beat, crossfades, and word-by-word karaoke captions.

```bash
python edit.py validate examples/mental_health_short.edl.json
python edit.py render   examples/mental_health_short.edl.json -o out/final.mp4
```

## Deliberate boundaries (research-backed)

- The EDL is a **thin internal JSON** (research P5). A `JSON↔OTIO` serializer
  (for DaVinci Resolve / Premiere hand-off) is a **separate export bridge**, not
  the working model. NLE round-trip is **one-way** — human edits in an NLE do
  not flow back into the EDL.
- The compiler renders; it does not plan. Clip↔line matching, emotion arc,
  pacing, and re-cuts live in the brain (Phase D), which writes them into the
  EDL as explicit values.
