"""t2v_prompts — the manual text-to-video bridge (no API key required).

The user has a text-to-video SUBSCRIPTION (Veo/Kling/Sora/Runway/etc, used through
a browser UI) but no API key wired into the studio. This module compiles the
script's beat array into copy-paste-ready generation prompts plus an EXACT
filename spec, so the user can generate clips by hand and drop the folder straight
into `produce.py --clips` — no manual re-matching required.

    python -m studio.t2v_prompts build script.json -o runs/<slug>
    # ... user generates each prompt with their subscription, saves with the given filename ...
    python -m studio.t2v_prompts validate runs/<slug>/t2v_manifest.json --clips <folder>
    # then: python produce.py --beats script.json --clips <folder> -o runs/<slug>/final.mp4

Built-in-audio detection (`editor.ffmpeg_runner.has_usable_audio`) already handles
the "model has native audio vs silent" fork automatically in `produce.py` — this
module's `validate` command just previews which clips will take which path before
the render, so nothing is a surprise.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from editor.ffmpeg_runner import duration, has_usable_audio
from studio.image_gen import COZY_STYLE, NEGATIVE

VIDEO_EXT = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}

CINEMATOGRAPHY = ("vertical 9:16 frame, static or very gentle camera drift, calm "
                  "unhurried pacing, no fast cuts, no whip pans, no camera shake")
AUDIO_NOTE = ("If your model generates native audio: a soft ambient room-tone or "
              "gentle background sound is welcome — no spoken dialogue needed, "
              "narration is added separately afterward. If your model is silent-only, "
              "that's fine too; leave it silent.")
# Video models have no memory between generations — the ONLY way to hold a
# character across clips (without a keyed reference-image feature) is to repeat
# the full identity block VERBATIM in every prompt, plus an explicit preserve
# instruction. (Technique per the t2v-director skill's universal rule U7.)
CONSISTENCY = ("Preserve the exact same character in every shot: same face shape, "
               "same hair, same clothing, same proportions.")


def _identity_block(script_or_char) -> str:
    """The character identity block to repeat verbatim in every shot prompt.

    Prefer `character_sheet` from script.json (a full identity block: face shape,
    hair color/length/style, skin tone, exact clothing items, distinctive
    accessories — the more specific, the more consistent). Fall back to the short
    `character` string. scriptwright is taught to emit character_sheet."""
    if isinstance(script_or_char, dict):
        return (script_or_char.get("character_sheet") or script_or_char.get("character") or "").strip()
    return (script_or_char or "").strip()


def build_shotcards(beats: list[dict], character: str = "") -> list[dict]:
    """One shot-card per beat: {id, filename, prompt, audio_note, ...}.

    `character` may be a short descriptor OR a full identity block (see
    `_identity_block`); either way it is repeated VERBATIM in every card's
    prompt so the character holds across independently-generated clips."""
    ident = _identity_block(character)
    cards = []
    for i, beat in enumerate(beats):
        subject = (beat.get("visual_note") or beat.get("narration_text", "")).strip()
        target = beat.get("target_seconds")
        dur_note = f" Duration ~{target:.0f}s." if target else ""
        with_char = ident and beat.get("include_character", True)
        char_part = f"{ident}. {CONSISTENCY} " if with_char else ""
        prompt = (f"{char_part}{COZY_STYLE}, {subject}. {CINEMATOGRAPHY}.{dur_note} "
                  f"Negative: {NEGATIVE}.")
        cards.append({
            "id": f"beat{i + 1:02d}",
            "filename": f"beat{i + 1:02d}.mp4",
            "beat_role": beat.get("beat_role", ""),
            "emotion_tag": beat.get("emotion_tag", ""),
            "target_seconds": target,
            "subject": subject,
            "prompt": prompt,
            "audio_note": AUDIO_NOTE,
        })
    return cards


def write_prompts(beats: list[dict], out_dir: Path, character: str = "") -> dict:
    """Write t2v_manifest.json (machine-readable) + t2v_prompts.md (paste-ready) to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cards = build_shotcards(beats, character)
    manifest = {"character": character, "shots": cards}
    (out_dir / "t2v_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    lines = [
        "# Text-to-video prompt sheet",
        "",
        f"{len(cards)} clip(s). Generate each with your subscription (Veo, Kling, Sora, "
        "Runway, or whatever you have), vertical **9:16**. **Save each output using the "
        "EXACT filename shown below** — that's how the studio matches clips back to beats "
        "without any manual re-ordering. Put every clip in ONE folder, then hand back that "
        "folder's path.",
        "",
    ]
    for c in cards:
        meta = f"role: {c['beat_role']} · mood: {c['emotion_tag']}"
        if c["target_seconds"]:
            meta += f" · target ~{c['target_seconds']:.0f}s"
        lines += [
            f"## {c['id']}  ->  save as `{c['filename']}`",
            f"- {meta}",
            f"- **Prompt:** {c['prompt']}",
            f"- **Audio:** {c['audio_note']}",
            "",
        ]
    (out_dir / "t2v_prompts.md").write_text("\n".join(lines), encoding="utf-8")
    return manifest


def validate_clips(manifest_path: Path, clips_dir: Path) -> dict:
    """Preflight-check a returned folder against the manifest: presence, duration vs
    target, and which clips have usable built-in audio (skip TTS) vs are silent
    (Kokoro will voice them) — the same check `produce.py` runs at render time."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    cards = manifest["shots"]
    found = {p.name: p for p in clips_dir.glob("*") if p.suffix.lower() in VIDEO_EXT}

    ok: list[dict] = []
    missing: list[str] = []
    for c in cards:
        p = found.pop(c["filename"], None)
        if not p:
            missing.append(c["filename"])
            continue
        d = duration(p)
        row = {"filename": c["filename"], "duration_s": round(d, 1),
               "built_in_audio": has_usable_audio(p)}
        if c.get("target_seconds"):
            row["target_s"] = c["target_seconds"]
            row["delta_s"] = round(d - c["target_seconds"], 1)
        ok.append(row)

    n_audio = sum(1 for r in ok if r["built_in_audio"])
    summary = (f"{len(ok)}/{len(cards)} clips found "
               f"({n_audio} with built-in audio -> used as narration directly, "
               f"{len(ok) - n_audio} silent -> Kokoro will voice them)")
    return {"clips_dir": str(clips_dir), "ok": ok, "missing": missing,
            "extra": sorted(found.keys()), "summary": summary}


def main() -> int:
    ap = argparse.ArgumentParser(description="Manual text-to-video bridge (no API key needed)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build", help="script.json -> prompt sheet + filename spec")
    b.add_argument("script", help="script.json (beat array from scriptwright)")
    b.add_argument("-o", "--out-dir", required=True)

    v = sub.add_parser("validate", help="check a returned clips folder against the manifest")
    v.add_argument("manifest", help="t2v_manifest.json written by `build`")
    v.add_argument("--clips", required=True, help="folder the user generated clips into")

    args = ap.parse_args()
    if args.cmd == "build":
        script = json.loads(Path(args.script).read_text(encoding="utf-8-sig"))
        beats = script.get("beats", [])
        if not beats:
            print("ERROR: no beats in script.json")
            return 1
        out_dir = Path(args.out_dir)
        write_prompts(beats, out_dir,
                      character=script.get("character_sheet") or script.get("character", ""))
        print(f"wrote {out_dir / 't2v_prompts.md'}")
        print(f"wrote {out_dir / 't2v_manifest.json'}")
        print(f"{len(beats)} shot(s) — generate each manually, save with the given filename, "
              f"then hand back the folder path.")
        return 0

    report = validate_clips(Path(args.manifest), Path(args.clips))
    print(json.dumps(report, indent=2))
    print(f"\n{report['summary']}")
    if report["missing"]:
        print(f"MISSING: {report['missing']}")
        return 1
    if report["extra"]:
        print(f"(unused extra files in folder, ignored: {report['extra']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
