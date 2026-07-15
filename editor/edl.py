"""L0 — the EDL contract: load, validate, normalize.

Keeps the working model a thin JSON (research P5). Validation is intentionally
hand-rolled so the package has zero hard deps beyond ffmpeg + (later) whisper;
if `jsonschema` is installed we ALSO run the formal schema for completeness.

normalize() resolves source paths to absolute, fills defaults, and computes the
output canvas — so the compiler receives a fully-resolved, render-ready spec.
"""

from __future__ import annotations

import json
from pathlib import Path

ASPECTS: dict[str, tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}

_SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema" / "edl.schema.json"


class EDLError(ValueError):
    """One or more EDL problems. `.problems` is the full list."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("Invalid EDL:\n  - " + "\n  - ".join(problems))


def load(path: str | Path) -> dict:
    """Read an EDL JSON file (tolerates a UTF-8 BOM)."""
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def _schema_check(edl: dict) -> list[str]:
    """Optional formal validation if jsonschema is installed; else skip."""
    try:
        import jsonschema  # type: ignore
    except Exception:
        return []
    try:
        schema = json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema)
        return [f"schema: {e.json_path}: {e.message}" for e in validator.iter_errors(edl)]
    except Exception:
        return []


def validate(edl: dict, *, base_dir: Path | None = None, check_files: bool = True) -> None:
    """Structural + reference validation. Raises EDLError listing every problem."""
    problems: list[str] = []

    if edl.get("version") != 1:
        problems.append(f"version must be 1 (got {edl.get('version')!r})")

    sources = edl.get("sources")
    if not isinstance(sources, dict) or not sources:
        problems.append("`sources` must be a non-empty object")
        raise EDLError(problems)

    # Source files + kinds
    kinds: dict[str, str] = {}
    for sid, sdef in sources.items():
        if not isinstance(sdef, dict) or "path" not in sdef:
            problems.append(f"source '{sid}' must have a 'path'")
            continue
        kinds[sid] = sdef.get("kind", "video")
        if check_files:
            p = Path(sdef["path"])
            if base_dir and not p.is_absolute():
                p = base_dir / p
            if not p.exists():
                problems.append(f"source '{sid}' file not found: {p}")

    video = edl.get("video")
    if not isinstance(video, list) or not video:
        problems.append("`video` must be a non-empty array")
    else:
        for i, clip in enumerate(video):
            src = clip.get("source")
            if src not in sources:
                problems.append(f"video[{i}].source '{src}' is not in sources")
            elif kinds.get(src) == "audio":
                problems.append(f"video[{i}].source '{src}' is an audio source")
            if "out" in clip and "in" in clip and clip["out"] <= clip["in"]:
                problems.append(f"video[{i}] out ({clip['out']}) must be > in ({clip['in']})")

    for i, seg in enumerate(edl.get("audio", []) or []):
        src = seg.get("source")
        if src not in sources:
            problems.append(f"audio[{i}].source '{src}' is not in sources")
        elif kinds.get(src) == "video":
            # allow pulling audio from a video source, but warn-as-error if it has no audio later
            pass

    music = edl.get("music")
    if isinstance(music, dict) and music.get("source") not in sources:
        problems.append(f"music.source '{music.get('source')}' is not in sources")

    meta = edl.get("meta", {}) or {}
    if meta.get("aspect", "9:16") not in ASPECTS:
        problems.append(f"meta.aspect must be one of {list(ASPECTS)}")

    problems.extend(_schema_check(edl))

    if problems:
        raise EDLError(problems)


def normalize(edl: dict, *, base_dir: Path) -> dict:
    """Return a fully-resolved copy: absolute paths, defaults filled, canvas computed."""
    e = json.loads(json.dumps(edl))  # deep copy
    meta = e.setdefault("meta", {})
    aspect = meta.setdefault("aspect", "9:16")
    meta.setdefault("fps", 30)
    e["_canvas"] = ASPECTS[aspect]

    for sdef in e["sources"].values():
        sdef.setdefault("kind", "video")
        p = Path(sdef["path"])
        sdef["path"] = str(p if p.is_absolute() else (base_dir / p).resolve())

    for clip in e["video"]:
        clip.setdefault("in", 0.0)
        clip.setdefault("grade", None)
        clip.setdefault("motion", None)
        clip.setdefault("transition", None)
        clip.setdefault("title", None)

    e.setdefault("audio", [])
    e.setdefault("music", None)
    caps = e.setdefault("captions", {})
    caps.setdefault("style", "karaoke")
    caps.setdefault("from", "audio")
    caps.setdefault("model", "base")
    if "loudnorm" not in e:
        e["loudnorm"] = {"I": -14, "TP": -1, "LRA": 11}
    # Master finishing chain — default ON (light) so every render gets the
    # deband/grain/grade polish. Set "finish": false (or enabled:false) to skip.
    e.setdefault("finish", {"enabled": True, "deband": True, "grain": 6, "vignette": 0.5, "sharpen": 0.4, "lut": None})
    out = e.setdefault("output", {})
    out.setdefault("crf", 19)
    out.setdefault("preset", "fast")
    return e
