"""Image generation — cozy 2D still frames from prompts.

Provider ladder (first that works):
  1. Pollinations (FREE, keyless, Flux) — works TODAY, no GPU, ~2-6s/img at 1080x1920.
  2. (later) keyed cloud providers behind the same interface when a key is set.

Stills are paired to beats, then the compiler animates them with a gentle Ken-Burns
push-in so they feel alive (cozy mental-health *prefers* calm static-with-drift over
kinetic video). Cached by content hash so re-runs are free.

    python -m studio.image_gen "a person sitting alone at night" -o frame.jpg --seed 42

LICENSE: AI-generated images are not copyrightable/Content-ID-registrable; treat as
disposable assets. Pollinations output is free to use; source is logged per asset.
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import urllib.parse
from pathlib import Path

# Locks the house aesthetic; the per-beat subject is appended.
COZY_STYLE = ("cozy 2d flat illustration, soft muted colors, gentle lighting, "
              "lo-fi storybook hand-drawn style, calm mental-health aesthetic, "
              "clean simple shapes, vertical composition")

NEGATIVE = "text, watermark, logo, busy, cluttered, photorealistic, harsh, scary, gore"


def build_prompt(subject: str, style: str = COZY_STYLE) -> str:
    subject = (subject or "a calm cozy scene").strip()
    return f"{style}, {subject}"


def _cache_path(out_dir: Path, prompt: str, seed: int, w: int, h: int) -> Path:
    key = hashlib.sha1(f"{prompt}|{seed}|{w}x{h}".encode()).hexdigest()[:16]
    return out_dir / f"{key}.jpg"


def generate_image(prompt: str, out: Path, w: int = 1080, h: int = 1920,
                   seed: int = 42, model: str = "flux") -> Path:
    """Generate one still via Pollinations (keyless). Returns the path."""
    out.parent.mkdir(parents=True, exist_ok=True)
    enc = urllib.parse.quote(prompt, safe="")
    neg = urllib.parse.quote(NEGATIVE, safe="")
    url = (f"https://image.pollinations.ai/prompt/{enc}"
           f"?width={w}&height={h}&model={model}&seed={seed}&nologo=true&negative={neg}")
    # curl follows redirects, handles the long URL, retries on flaky links.
    r = subprocess.run(["curl.exe", "-sL", "--retry", "3", "--max-time", "120", "-o", str(out), url],
                       capture_output=True, text=True)
    if r.returncode != 0 or not out.exists() or out.stat().st_size < 5000:
        raise RuntimeError(f"image gen failed (size={out.stat().st_size if out.exists() else 0}): {r.stderr[:200]}")
    return out


def generate_for_beats(beats: list[dict], out_dir: Path, *, seed_base: int = 42,
                       w: int = 1080, h: int = 1920, style: str = COZY_STYLE,
                       character: str = "") -> list[Path]:
    """One still per beat (subject = beat.visual_note). Cached by hash. Returns paths in order.

    Coherence: a FIXED seed across beats locks the art style/palette/line-work so the
    scenes feel like one piece; an optional `character` descriptor is prepended to
    person beats so a recurring protagonist stays roughly consistent. A beat can opt
    out with `"include_character": false` (e.g. a pure environment shot).
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for i, beat in enumerate(beats):
        subject = (beat.get("visual_note") or beat.get("narration_text", "")).strip()
        if character and beat.get("include_character", True):
            subject = f"{character}, {subject}"
        prompt = build_prompt(subject, style)
        seed = seed_base                 # fixed across beats -> stylistic coherence
        cached = _cache_path(out_dir, prompt, seed, w, h)
        if not cached.exists():
            print(f"  img {i + 1}/{len(beats)}: {subject[:54]}")
            generate_image(prompt, cached, w, h, seed)
        paths.append(cached)
    return paths


def main() -> int:
    ap = argparse.ArgumentParser(description="Cozy 2D image generation (keyless, Pollinations)")
    ap.add_argument("subject")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    args = ap.parse_args()
    p = generate_image(build_prompt(args.subject), Path(args.output), args.width, args.height, args.seed)
    print(f"image -> {p} ({p.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
