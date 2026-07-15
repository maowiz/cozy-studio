"""character_pack.py — build a REUSABLE character reference pack, ONCE per character.

The #1 cause of drift across many generated clips is generating each clip from
TEXT ALONE. The fix (verified against Google's Veo 3.1 docs: Ingredients to Video
takes up to 3 reference images of a character/object/scene) is to lock a
character FIRST, then feed the same reference images into every clip.

This pack is generated ONCE and reused across every video of that character — so
its cost/time amortizes to ~zero. It is IMAGES (fast + cheap: keyless Pollinations,
~2-6s each), not video. Only the final clips are slow video generations.

    python -m studio.character_pack "a young doodle-style character, light brown \
        messy hair, oversized bottle-green hoodie, black pants, simple expressive \
        eyes, soft emotional face, hand-drawn style" \
        --name mila -o characters/mila

Produces characters/<name>/:
    character_front.jpg          reference 1 (main character — the primary ref)
    character_closeup.jpg        face/expression lock
    character_full_body.jpg      outfit + proportions lock
    character_expression_sheet.jpg   multiple expressions on one sheet
    room_or_background.jpg        reference 2 (scene/background/style)
    style_reference.jpg          the house art style
    character_bible.md           the locked verbatim description every clip reuses

For Flow/Veo Ingredients (max 3 refs), use:
    ref 1 = character_front.jpg   ref 2 = room_or_background.jpg   ref 3 = expression/pose
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from studio.image_gen import generate_image, COZY_STYLE, NEGATIVE

# Each pack image = (filename, what-to-add-to-the-locked-character-description).
# The character description is prepended VERBATIM so all six share one identity.
SHOTS = [
    ("character_front.jpg", "front-facing full character portrait, neutral calm expression, plain soft background, character sheet reference"),
    ("character_closeup.jpg", "close-up of the face only, calm neutral expression, clear facial features, plain background"),
    ("character_full_body.jpg", "full body head-to-toe, standing straight, showing the complete outfit and proportions, plain background"),
    ("character_expression_sheet.jpg", "expression sheet, the SAME character face repeated with four expressions: calm, sad, hopeful, tired, plain background, grid layout"),
    ("room_or_background.jpg", "the character's cozy bedroom at night, bed, window with soft light, warm lamp — the recurring background, NO character in frame"),
    ("style_reference.jpg", "a small still-life in the exact house art style (a warm mug on a windowsill), style reference only, NO character"),
]


def build_bible(name: str, description: str) -> str:
    return f"""# Character Bible — {name}

## Locked identity (paste this VERBATIM into every clip prompt — never paraphrase)
{description}

## Do NOT change across clips
age · face shape · hairstyle & hair color · outfit (every item) · body type ·
species · art/animation style · line weight · palette.

## Consistency checklist (reject a clip if any drift)
- [ ] hair color/length/style matches the reference
- [ ] outfit is the exact same items (colour + cut)
- [ ] face shape + age unchanged
- [ ] art/animation style unchanged (line weight, shading)
- [ ] background only changes when the script says so
- [ ] no extra text, logos, subtitles, or watermarks
- [ ] camera mood consistent with the scene's emotion_tag

## Reference images (this folder)
- `character_front.jpg`  — primary reference (Ingredients ref #1)
- `character_closeup.jpg` — face lock
- `character_full_body.jpg` — outfit/proportion lock
- `character_expression_sheet.jpg` — expression/pose options (Ingredients ref #3)
- `room_or_background.jpg` — recurring scene (Ingredients ref #2)
- `style_reference.jpg` — house art style

## Flow/Veo usage
Ingredients to Video takes up to 3 refs: use **front + room + expression**.
For a shot that must continue the previous one, use **Scene Extension** (from the
last accepted clip) instead of a fresh generation. To bridge two planned shots,
use **First & Last Frame**.
"""


def build_pack(description: str, name: str, out_dir: Path, *, seed: int = 7,
               w: int = 1080, h: int = 1920) -> dict:
    """Generate the six reference images (fixed seed for cross-image coherence)
    + the bible. Cached: existing files are kept."""
    out_dir.mkdir(parents=True, exist_ok=True)
    desc = description.strip().rstrip(".")
    made = []
    for i, (fname, add) in enumerate(SHOTS):
        out = out_dir / fname
        if out.exists():
            made.append({"file": fname, "cached": True})
            continue
        # Character shots lead with the locked identity; scene/style shots don't.
        if fname.startswith(("room", "style")):
            prompt = f"{COZY_STYLE}, {add}. Negative: {NEGATIVE}, people, characters."
        else:
            prompt = f"{desc}. {COZY_STYLE}, {add}. Negative: {NEGATIVE}."
        print(f"  ref {i+1}/{len(SHOTS)}: {fname}")
        generate_image(prompt, out, w, h, seed=seed)   # same seed = same look
        made.append({"file": fname, "cached": False})
    bible = out_dir / "character_bible.md"
    bible.write_text(build_bible(name, desc), encoding="utf-8")
    manifest = {"name": name, "description": desc, "dir": str(out_dir),
                "images": [m["file"] for m in made], "bible": str(bible),
                "ingredients": ["character_front.jpg", "room_or_background.jpg",
                                "character_expression_sheet.jpg"]}
    (out_dir / "pack.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser(description="Build a reusable character reference pack (once per character)")
    ap.add_argument("description", help="the locked character description (be very specific)")
    ap.add_argument("--name", required=True, help="short character id, e.g. mila")
    ap.add_argument("-o", "--out-dir", required=True)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    m = build_pack(args.description, args.name, Path(args.out_dir).resolve(), seed=args.seed)
    print(f"\npack ready: {m['dir']}")
    print(f"  bible: character_bible.md   ·   Ingredients refs: {', '.join(m['ingredients'])}")
    print("Reuse this pack for EVERY video of this character — generate it once.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
