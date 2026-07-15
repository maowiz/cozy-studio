"""consistency_check.py — catch character/style DRIFT across many generated clips.

Prevention (reference pack + Ingredients + a locked prompt template) is not
enough on its own — you still have to VERIFY. This builds the evidence a vision
review needs: it pulls representative frames from every clip and pairs each with
the character reference + the bible checklist, so Claude can look at clip-frame
vs reference and mark each clip ACCEPT or REJECT.

    python -m studio.consistency_check runs/<slug>/clips \
        --pack characters/mila -o runs/<slug>/consistency

This writes:
    frames/<clip>__f0.jpg, __f1.jpg   (2 frames per clip: early + late)
    consistency_review.json           (the manifest Claude fills in)

The SCRIPT is deterministic (frame extraction + manifest). The JUDGEMENT is a
vision task the `character-consistency` skill drives: for each clip, compare its
frames against `character_front.jpg` + the bible; set verdict ACCEPT/REJECT with
the specific drift reason. REJECTED clips are regenerated (delete the file and
re-run `flow_operator batch` — it only remakes the missing ones). Only ACCEPTED
clips go to the final render folder.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from editor.ffmpeg_runner import duration, extract_frame

VIDEO_EXT = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}
CHECKLIST = ["hair", "outfit", "face_shape", "age", "art_style", "background", "no_stray_text"]


def build_review(clips_dir: Path, pack_dir: Path | None, out_dir: Path) -> dict:
    """Extract 2 frames/clip and assemble the review manifest."""
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    clips = sorted(p for p in clips_dir.glob("*") if p.suffix.lower() in VIDEO_EXT)
    if not clips:
        raise SystemExit(f"no clips found in {clips_dir}")

    ref_front = pack_dir / "character_front.jpg" if pack_dir else None
    bible = pack_dir / "character_bible.md" if pack_dir else None

    items = []
    for clip in clips:
        d = duration(clip)
        f0 = frames_dir / f"{clip.stem}__f0.jpg"
        f1 = frames_dir / f"{clip.stem}__f1.jpg"
        extract_frame(clip, f0, at=min(0.6, d * 0.15))     # early frame
        extract_frame(clip, f1, at=max(0.6, d * 0.85))     # late frame (catches mid-clip drift)
        items.append({
            "clip": clip.name,
            "duration_s": round(d, 2),
            "frames": [str(f0), str(f1)],
            "reference": str(ref_front) if ref_front and ref_front.exists() else None,
            # Claude fills these in during the vision review:
            "checklist": {k: None for k in CHECKLIST},   # true = OK, false = drift
            "verdict": None,                              # "ACCEPT" | "REJECT"
            "drift_reason": "",                           # required if REJECT
        })

    review = {
        "clips_dir": str(clips_dir),
        "pack_dir": str(pack_dir) if pack_dir else None,
        "reference": str(ref_front) if ref_front else None,
        "bible": str(bible) if bible and bible.exists() else None,
        "checklist_keys": CHECKLIST,
        "items": items,
        "instructions": (
            "For each item: open its 2 frames AND the reference image, compare against "
            "the bible. Set each checklist key true (OK) or false (drift). verdict=REJECT "
            "if ANY of hair/outfit/face_shape/age/art_style drift, or stray text/logo "
            "appears, or background changed without the script calling for it; give the "
            "specific drift_reason. Else ACCEPT. Regenerate every REJECT (delete the clip "
            "file, re-run flow_operator batch). Only ACCEPTED clips render."
        ),
    }
    (out_dir / "consistency_review.json").write_text(json.dumps(review, indent=2), encoding="utf-8")
    return review


def summarize(review_path: Path) -> dict:
    """After Claude fills verdicts, tally accept/reject (deterministic gate)."""
    review = json.loads(review_path.read_text(encoding="utf-8-sig"))
    items = review["items"]
    rejected = [i for i in items if i.get("verdict") == "REJECT"]
    accepted = [i for i in items if i.get("verdict") == "ACCEPT"]
    ungraded = [i for i in items if i.get("verdict") not in ("ACCEPT", "REJECT")]
    return {
        "total": len(items), "accepted": len(accepted),
        "rejected": [{"clip": i["clip"], "reason": i.get("drift_reason", "")} for i in rejected],
        "ungraded": [i["clip"] for i in ungraded],
        "all_consistent": not rejected and not ungraded,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build/summarize a cross-clip consistency review")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="extract frames + write the review manifest")
    b.add_argument("clips_dir")
    b.add_argument("--pack", default=None, help="character pack dir (has character_front.jpg + bible)")
    b.add_argument("-o", "--out-dir", required=True)
    s = sub.add_parser("summary", help="tally verdicts after the vision review is filled in")
    s.add_argument("review_json")
    args = ap.parse_args()

    if args.cmd == "build":
        pack = Path(args.pack).resolve() if args.pack else None
        r = build_review(Path(args.clips_dir).resolve(), pack, Path(args.out_dir).resolve())
        print(f"review manifest: {Path(args.out_dir) / 'consistency_review.json'}")
        print(f"{len(r['items'])} clip(s), 2 frames each -> {Path(args.out_dir) / 'frames'}")
        print("Next: the character-consistency skill fills each verdict by comparing "
              "frames vs the reference, then regenerates every REJECT.")
        return 0

    rep = summarize(Path(args.review_json))
    print(json.dumps(rep, indent=2))
    if not rep["all_consistent"]:
        print(f"\n{len(rep['rejected'])} clip(s) to regenerate, {len(rep['ungraded'])} not yet graded",
              file=sys.stderr)
        return 1
    print("\nAll clips consistent — safe to render.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
