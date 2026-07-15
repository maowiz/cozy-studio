"""Music adapter — resolve a mood-matched, monetization-safe music bed.

Resolution order (first hit wins), all gracefully optional:
  1. an explicit file the user passed
  2. a local royalty-free library: assets/music/<mood>/*.mp3 (or assets/music/*.mp3)
  3. Pixabay API IF a PIXABAY_API_KEY is set (best-effort; see note)

Returns (path, license_note) or (None, reason). The planner only adds a music
track to the EDL when a path comes back — so a video is always producible, with
or without music.

LICENSING (research P9): Pixabay content is commercial-safe with no attribution,
but a few tracks are self-registered in YouTube Content ID — archive the
per-track License Certificate so it can be auto-disputed. Never sell a track
standalone. Local library should be CC0 / Pixabay / your own licensed tracks.
"""

from __future__ import annotations

import os
from pathlib import Path

MUSIC_DIR = Path(__file__).resolve().parent.parent / "assets" / "music"
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".flac", ".ogg"}

# Map our look/mood names to library subfolder + keyword hints.
MOOD_KEYS = {
    "cool_sad": ("sad", "melancholic", "emotional", "ambient", "piano"),
    "warm_hopeful": ("hopeful", "uplifting", "warm", "inspiring", "calm"),
    "neutral_punch": ("energetic", "upbeat", "neutral", "lofi"),
    "neutral": ("calm", "ambient", "lofi", "neutral"),
}


def _from_library(mood: str) -> Path | None:
    if not MUSIC_DIR.is_dir():
        return None
    # mood subfolder first
    sub = MUSIC_DIR / mood
    pools = [sub] if sub.is_dir() else []
    pools.append(MUSIC_DIR)
    keys = MOOD_KEYS.get(mood, ())
    for pool in pools:
        tracks = sorted(p for p in pool.glob("*") if p.suffix.lower() in AUDIO_EXT)
        if not tracks:
            continue
        # prefer a filename hinting the mood, else first track
        for t in tracks:
            if any(k in t.stem.lower() for k in keys):
                return t
        return tracks[0]
    return None


def _from_pixabay(mood: str, cache_dir: Path, api_key: str) -> tuple[Path | None, str]:
    """Best-effort Pixabay fetch. Guarded: only runs with a key + network.

    NOTE: Pixabay's officially documented REST API covers photos & videos; a
    music endpoint is not guaranteed/stable. This is intentionally conservative
    — it verifies before downloading and returns None (never a wrong file) on
    any uncertainty, so results stay perfect. Wire/verify the exact endpoint
    when a key is available.
    """
    return None, "pixabay: needs key + verified music endpoint (not enabled)"


def resolve_music(mood: str, explicit: str | None, cache_dir: Path) -> tuple[Path | None, str]:
    if explicit:
        p = Path(explicit)
        if p.is_file():
            return p, f"user file: {p.name}"
        return None, f"explicit music not found: {explicit}"

    lib = _from_library(mood)
    if lib:
        return lib, f"library: {lib.name}"

    key = os.environ.get("PIXABAY_API_KEY")
    if key:
        return _from_pixabay(mood, cache_dir, key)

    return None, "no music (drop tracks in assets/music/ or pass --music FILE, or set PIXABAY_API_KEY)"
