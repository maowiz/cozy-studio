"""Planner — pairs + brief -> a complete EDL dict.

Decisions v1 makes (all written explicitly into the EDL, all editable):
  - pairing: clip[i] <-> narration[i] (ingest order)
  - trims:  each clip plays for its narration's length (+ transition overlap),
            capped at the clip's own duration (never beyond source)
  - grade:  per-scene mood -> light-touch look (mood.classify)
  - transition: gentle crossfade between scenes
  - motion: none by default (don't fight already-animated footage)
  - captions: word-by-word karaoke from the narration
  - audio:  narration spine + optional ducked music + -14 LUFS
"""

from __future__ import annotations

from pathlib import Path

from editor.captions import transcribe_words
from editor.ffmpeg_runner import duration
from . import mood as mood_mod

ASPECT_DEFAULT = "9:16"


def plan(pairs: list[tuple[Path, Path]], brief: str = "", *, aspect: str = ASPECT_DEFAULT,
         fps: int = 30, transition: str = "fade", xdur: float = 0.3,
         music: tuple[Path | None, str] = (None, ""), caption_model: str = "base",
         grades_override: list[str] | None = None, captions: str = "karaoke",
         sfx_whoosh: Path | None = None) -> dict:
    """Build and return an EDL dict from paired clips/narrations + a brief.

    `grades_override` (per-scene look names) lets the agent-brain (Claude) inject
    a deliberate emotional arc, overriding the lexicon default — the production
    path to perfect grading.
    """
    sources: dict[str, dict] = {}
    video: list[dict] = []
    audio: list[dict] = []
    sfx: list[dict] = []
    cum = 0.0  # running narration start time, for placing transition SFX

    print(f"  planning {len(pairs)} scene(s)…")
    for i, (clip, narr) in enumerate(pairs, start=1):
        vid_id, aud_id = f"v{i}", f"a{i}"
        sources[vid_id] = {"path": str(clip), "kind": "video"}
        sources[aud_id] = {"path": str(narr), "kind": "audio"}

        # A whoosh leads into every cut (scene 2..N), placed just before the boundary.
        if i > 1 and sfx_whoosh:
            sfx.append({"source": "sfx_whoosh", "at": round(max(0.0, cum - 0.2), 3), "gain_db": -9})

        narr_dur = duration(narr)
        clip_dur = duration(clip)
        text = " ".join(w["text"] for w in transcribe_words(narr, caption_model))
        grade = mood_mod.classify(text, brief)
        # Storytelling prior: a reflective short usually reframes/resolves on its
        # final beat — lift a flat ending to a hopeful look.
        if i == len(pairs) and grade in ("neutral", "neutral_punch") and mood_mod.is_reframe(text):
            grade = "warm_hopeful"
        if grades_override and i - 1 < len(grades_override) and grades_override[i - 1]:
            grade = grades_override[i - 1]

        pad = xdur if transition != "none" else 0.0
        # Scene lasts its narration (+overlap). If the clip is shorter, the
        # compiler stretches/holds it to fill — so we DON'T cap at clip_dur.
        out_t = round(narr_dur + pad, 3)
        if narr_dur + pad > clip_dur + 0.05:
            print(f"      (clip {clip_dur:.1f}s < narration {narr_dur:.1f}s — will slow-fill)")

        clip_entry: dict = {"source": vid_id, "in": 0, "out": out_t, "grade": grade}
        if i > 1 and transition != "none":
            clip_entry["transition"] = {"type": transition, "dur": xdur}
        video.append(clip_entry)
        audio.append({"source": aud_id})

        snippet = (text[:54] + "…") if len(text) > 55 else text
        print(f"    scene {i}: {narr_dur:5.2f}s  grade={grade:<13} \"{snippet}\"")
        cum += narr_dur

    edl: dict = {
        "version": 1,
        "meta": {"title": brief[:80] or "Untitled", "platform": "youtube_shorts", "aspect": aspect, "fps": fps},
        "sources": sources,
        "video": video,
        "audio": audio,
        "music": None,
        "captions": {"style": captions, "from": "audio", "model": caption_model},
        "loudnorm": {"I": -14, "TP": -1, "LRA": 11},
        "output": {"crf": 19, "preset": "fast"},
    }

    if sfx_whoosh and sfx:
        sources["sfx_whoosh"] = {"path": str(sfx_whoosh), "kind": "audio"}
        edl["sfx"] = sfx
        print(f"  sfx: {len(sfx)} transition whooshes")

    music_path, music_note = music
    if music_path:
        sources["m1"] = {"path": str(music_path), "kind": "audio"}
        edl["music"] = {"source": "m1", "gain_db": -18, "duck": True}
    if music_note:
        print(f"  music: {music_note}")

    return edl
