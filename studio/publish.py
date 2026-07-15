"""Publish package — turn a finished Short into an upload-ready bundle.

Builds (no platform keys needed):
  - 3 candidate cover frames (strong moments, extracted from the render)
  - distribution.json: title candidates, description, tags/hashtags, thumbnail
    text suggestion, schedule slot, per-platform notes + ToS reminders.

Claude (via the `publishing-distribution` skill) refines the titles/description and,
LATER, an uploader behind a platform key actually posts it. Until then this produces
everything for a clean manual upload.

    python -m studio.publish runs/<slug>/final.mp4 --beats runs/<slug>/script.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from editor.ffmpeg_runner import duration, run

# Monetization-safe niche defaults; refine per video.
BASE_TAGS = ["mentalhealth", "selfimprovement", "selfcare", "motivation",
             "mindfulness", "shorts", "reels", "anxiety", "overthinking", "healing"]

STOP = set("the a an and or but if then you your my our it is are was were be to of in on for with at this that".split())


def cover_frames(video: Path, out_dir: Path, n: int = 3) -> list[str]:
    """Extract n candidate cover frames spread across the video (avoid the very edges)."""
    dur = duration(video)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = [dur * f for f in (0.12, 0.45, 0.8)][:n]
    paths = []
    for i, t in enumerate(ts):
        p = out_dir / f"thumb_{i + 1}.jpg"
        run(["-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", "-q:v", "2", str(p)], quiet=True)
        paths.append(str(p))
    return paths


def _keywords(text: str, k: int = 6) -> list[str]:
    words = [w for w in re.findall(r"[a-z']+", text.lower()) if len(w) > 3 and w not in STOP]
    seen, out = set(), []
    for w in words:
        if w not in seen:
            seen.add(w)
            out.append(w)
        if len(out) >= k:
            break
    return out


def build_distribution(video: Path, beats: list[dict], out_dir: Path) -> dict:
    narration = " ".join(b.get("narration_text", "") for b in beats)
    hook = next((b["narration_text"] for b in beats if b.get("beat_role") == "hook"), beats[0]["narration_text"])
    turn = next((b["narration_text"] for b in beats if b.get("beat_role") == "turn"), "")
    payoff = next((b["narration_text"] for b in beats if b.get("beat_role") in ("payoff", "cta")), "")

    thumbs = cover_frames(video, out_dir)
    tags = list(dict.fromkeys(BASE_TAGS + _keywords(narration)))[:15]

    dist = {
        "title_candidates": [
            turn or hook,                                  # the core message reads as a strong title
            hook,
            f"Read this if {(_keywords(narration, 1) or ['you overthink'])[0]} keeps you up at night",
        ],
        "description": f"{hook}\n\n{narration}\n\n#" + " #".join(tags[:6]),
        "tags": tags,
        "hashtags": ["#" + t for t in tags[:8]],
        "thumbnail": {"frames": thumbs, "suggested_text": " ".join(payoff.split()[:4]).upper() or "YOU ARE ENOUGH"},
        "schedule_slot": "best-time (refine from your analytics; default 6-9pm local)",
        "platforms": {
            "youtube_shorts": {"vertical": True, "max_s": 180},
            "tiktok": {"vertical": True, "note": "no public auto-post via unaudited API; upload via app/Upload-Post"},
            "reels": {"vertical": True, "note": "audio must be baked into the file (no IG music API) — editor-os already bakes it"},
        },
        "_todo": "Claude (publishing-distribution skill) refines titles/description; an uploader posts when a platform key is added.",
    }
    (out_dir / "distribution.json").write_text(json.dumps(dist, indent=2), encoding="utf-8")
    return dist


def main() -> int:
    ap = argparse.ArgumentParser(description="Build an upload-ready publish package")
    ap.add_argument("video")
    ap.add_argument("--beats", required=True)
    args = ap.parse_args()
    video = Path(args.video)
    beats = json.loads(Path(args.beats).read_text(encoding="utf-8-sig")).get("beats", [])
    dist = build_distribution(video, beats, video.parent)
    print("publish package -> distribution.json")
    print("  titles:", " | ".join(dist["title_candidates"]))
    print("  tags:", ", ".join(dist["tags"][:8]))
    print("  thumbnails:", len(dist["thumbnail"]["frames"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
