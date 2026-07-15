"""t2v_api.py — real, automated text-to-video generation via fal.ai's queue API.

Gated behind an FAL_KEY env var. No key -> `is_configured()` is False and callers
should fall back to the manual `studio.t2v_prompts` bridge (same shot-card
prompts either way, so nothing has to be rewritten when a key arrives).

    export FAL_KEY=...                          # or: $env:FAL_KEY = "..." on Windows
    python -m studio.t2v_api script.json -o runs/<slug>/t2v_clips

Then feed the folder straight to the normal driver, exactly like manually
generated clips:
    python produce.py --beats script.json --t2v-generate -o runs/<slug>/final.mp4
    # (produce.py calls generate_for_beats() directly — see below)

Default model: `bytedance/seedance-2.0/fast/text-to-video` (fal.ai's cheap
stylized-video tier as of 2026-07 — cost/quality note from prior research: this
class of model runs roughly $0.02/s). MODEL SLUGS ON FAL.AI CHANGE — verify at
https://fal.ai/models before a real batch; override with --model or FAL_T2V_MODEL.

Built exactly to fal.ai's documented queue API shape
(https://fal.ai/docs/model-endpoints/queue): POST submit -> GET poll status ->
GET fetch result -> download the output video URL. **UNTESTED against a live
key** (none available when this was written) — run a single $1 clip as a dry
run before trusting a full batch, and if the video field in the response isn't
`payload["video"]["url"]` for your chosen model, check that model's own API
page and adjust `generate_video()`'s result parsing accordingly.

Built-in-audio detection (`editor.ffmpeg_runner.has_usable_audio`) already
handles native-audio t2v output automatically once clips land in `produce.py`
— no extra wiring needed there.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from studio.t2v_prompts import build_shotcards

FAL_BASE = "https://queue.fal.run"
DEFAULT_MODEL = os.environ.get("FAL_T2V_MODEL", "bytedance/seedance-2.0/fast/text-to-video")
POLL_INTERVAL_S = 4.0
POLL_TIMEOUT_S = 600.0


def is_configured() -> bool:
    return bool(os.environ.get("FAL_KEY"))


def _headers() -> dict:
    key = os.environ.get("FAL_KEY")
    if not key:
        raise RuntimeError("FAL_KEY not set — no t2v API key configured. Use the manual "
                            "`studio.t2v_prompts` bridge instead, or set FAL_KEY.")
    return {"Authorization": f"Key {key}", "Content-Type": "application/json"}


def _post(url: str, payload: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=_headers(), method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def _get(url: str) -> dict:
    req = urllib.request.Request(url, headers=_headers(), method="GET")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def submit(prompt: str, model: str = DEFAULT_MODEL, **extra) -> dict:
    """Submit one generation job. Returns fal.ai's queue response: request_id,
    status_url, response_url, cancel_url, queue_position."""
    return _post(f"{FAL_BASE}/{model}", {"prompt": prompt, **extra})


def poll_until_done(status_url: str, timeout: float = POLL_TIMEOUT_S,
                    interval: float = POLL_INTERVAL_S) -> dict:
    """Poll fal.ai's status endpoint until COMPLETED, raising on FAILED/timeout."""
    start = time.time()
    while True:
        status = _get(status_url)
        st = status.get("status")
        if st == "COMPLETED":
            return status
        if st in ("FAILED", "ERROR"):
            raise RuntimeError(f"t2v generation failed: {status}")
        if time.time() - start > timeout:
            raise TimeoutError(f"t2v generation timed out after {timeout:.0f}s: {status_url}")
        time.sleep(interval)


def _download(url: str, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["curl.exe", "-sL", "--retry", "3", "--max-time", "180", "-o", str(out), url],
                       capture_output=True, text=True)
    if r.returncode != 0 or not out.exists() or out.stat().st_size < 1000:
        raise RuntimeError(f"t2v download failed (size="
                           f"{out.stat().st_size if out.exists() else 0}): {r.stderr[:200]}")
    return out


def generate_video(prompt: str, out: Path, model: str = DEFAULT_MODEL, **extra) -> Path:
    """One blocking call: submit -> poll -> fetch result -> download the video.
    `extra` is passed straight into the request body (e.g. aspect_ratio, duration —
    exact accepted fields are model-specific, check the model's fal.ai page)."""
    job = submit(prompt, model=model, **extra)
    poll_until_done(job["status_url"])
    payload = _get(job["response_url"])
    video = payload.get("video") or (payload.get("videos") or [{}])[0]
    video_url = video.get("url") if isinstance(video, dict) else None
    if not video_url:
        raise RuntimeError(f"no video URL in t2v response — check this model's output "
                           f"schema on its fal.ai page and adjust the parsing here: {payload}")
    return _download(video_url, out)


def generate_for_beats(beats: list[dict], out_dir: Path, *, character: str = "",
                       model: str = DEFAULT_MODEL, aspect: str = "9:16", **extra) -> list[Path]:
    """Real t2v for every beat, looped — the fully-automated path once FAL_KEY is
    set. Reuses the exact same shot-card prompts as the manual `t2v_prompts`
    bridge (`build_shotcards`), so nothing needs rewriting when a key arrives.
    Cached by filename — re-running skips beats that already have a clip."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cards = build_shotcards(beats, character)
    paths: list[Path] = []
    for i, card in enumerate(cards):
        out = out_dir / card["filename"]
        if not out.exists():
            print(f"  t2v {i + 1}/{len(cards)}: {card['subject'][:54]}")
            generate_video(card["prompt"], out, model=model, aspect_ratio=aspect, **extra)
        paths.append(out)
    return paths


def main() -> int:
    ap = argparse.ArgumentParser(description="Real text-to-video generation via fal.ai (needs FAL_KEY)")
    ap.add_argument("script", help="script.json (beat array from scriptwright)")
    ap.add_argument("-o", "--out-dir", required=True)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--aspect", default="9:16")
    args = ap.parse_args()

    if not is_configured():
        print("ERROR: FAL_KEY not set. Get a key at https://fal.ai, then:\n"
              '  PowerShell:  $env:FAL_KEY = "..."\n'
              "  bash:        export FAL_KEY=...\n"
              "Until then, use the manual bridge: python -m studio.t2v_prompts build ...")
        return 1

    script = json.loads(Path(args.script).read_text(encoding="utf-8-sig"))
    beats = script.get("beats", [])
    if not beats:
        print("ERROR: no beats in script.json")
        return 1
    paths = generate_for_beats(beats, Path(args.out_dir),
                               character=script.get("character_sheet") or script.get("character", ""),
                               model=args.model, aspect=args.aspect)
    print(f"generated {len(paths)} clip(s) -> {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
