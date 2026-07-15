"""Ingest — discover, naturally order, and pair clips with narrations.

Handles the user's real layout (a `Video Clips/` folder + a `Voiceover/`
folder) and the generic case (mixed files split by extension). Natural sort so
"Scene 2" < "Scene 10" and "1.mp4" < "2.mp4".
"""

from __future__ import annotations

import re
from pathlib import Path

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}


def natural_key(p: Path):
    """Sort key that orders embedded numbers numerically.

    Uses uniform 3-tuples so mixed names (e.g. '1.mp4' and 'Scene 6.mp4') never
    compare int vs str. Bare-number names sort before 'Scene N' names, which is
    the intended scene order for the user's layout.
    """
    out = []
    for t in re.split(r"(\d+)", p.stem.lower()):
        out.append((1, int(t), "") if t.isdigit() else (0, 0, t))
    return out


def _find(root: Path, exts: set[str]) -> list[Path]:
    return sorted((p for p in root.rglob("*") if p.suffix.lower() in exts), key=natural_key)


def discover(root: str | Path) -> tuple[list[Path], list[Path]]:
    """Return (video_clips, narration_audios) discovered under root, naturally ordered.

    Prefers obvious subfolders (names containing 'video'/'clip' vs
    'voice'/'narr'/'audio'); falls back to splitting everything by extension.
    """
    root = Path(root)
    if not root.is_dir():
        raise NotADirectoryError(f"not a folder: {root}")

    vids: list[Path] = []
    auds: list[Path] = []
    for sub in root.iterdir():
        if not sub.is_dir():
            continue
        name = sub.name.lower()
        if any(k in name for k in ("video", "clip", "visual")):
            vids += _find(sub, VIDEO_EXT)
        elif any(k in name for k in ("voice", "narr", "audio", "vo")):
            auds += _find(sub, AUDIO_EXT)

    if not vids:
        vids = _find(root, VIDEO_EXT)
    if not auds:
        auds = _find(root, AUDIO_EXT)
    # de-dupe while preserving order (rglob may have re-collected subfolder files)
    vids = list(dict.fromkeys(vids))
    auds = list(dict.fromkeys(auds))
    return vids, auds


def pair(vids: list[Path], auds: list[Path]) -> list[tuple[Path, Path]]:
    """Pair clip[i] with narration[i] in order. Warns (returns shorter) on mismatch."""
    n = min(len(vids), len(auds))
    if len(vids) != len(auds):
        print(f"  ! count mismatch: {len(vids)} clips vs {len(auds)} narrations — pairing first {n}")
    return list(zip(vids[:n], auds[:n]))
