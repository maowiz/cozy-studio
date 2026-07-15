"""Pre-compose layout QC for visual assets.

Creates guided review frames and a contact sheet before final render, so the
editor can catch caption collisions, platform UI collisions, bad crops, and
unclear visual jobs while fixes are still cheap.

Examples:
    python -m studio.layout_qc runs/myvideo/frames/*.jpg --run-dir runs/myvideo
    python -m studio.layout_qc clips/*.mp4 --aspect 16:9 --pip 1378,50,492,276
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ASPECTS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi"}


def emit(payload: dict) -> None:
    print("RESULT: " + json.dumps(payload, ensure_ascii=False), flush=True)


def run(argv: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        argv,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def duration(path: Path) -> float:
    proc = run([
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
    ])
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"ffprobe failed for {path}")
    try:
        return max(0.0, float(proc.stdout.strip()))
    except ValueError:
        return 0.0


def sample_times(total: float, count: int) -> list[float]:
    if total <= 0.2 or count <= 1:
        return [max(0.0, total * 0.5)]
    return [total * (i + 1) / (count + 1) for i in range(count)]


def extract_frame(video: Path, at: float, out: Path) -> None:
    proc = run([
        "ffmpeg",
        "-y",
        "-ss",
        f"{at:.3f}",
        "-i",
        str(video),
        "-frames:v",
        "1",
        "-q:v",
        "2",
        str(out),
    ])
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"ffmpeg failed extracting frame from {video}")


def load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path(__file__).resolve().parent.parent / "assets" / "fonts" / "Anton-Regular.ttf",
    ]
    for path in candidates:
        if path.is_file():
            try:
                return ImageFont.truetype(str(path), size)
            except Exception:
                pass
    return ImageFont.load_default()


def fit_to_canvas(img: Image.Image, w: int, h: int) -> Image.Image:
    src = img.convert("RGB")
    scale = max(w / src.width, h / src.height)
    nw, nh = max(w, int(src.width * scale)), max(h, int(src.height * scale))
    resized = src.resize((nw, nh), Image.Resampling.LANCZOS)
    x = (nw - w) // 2
    y = (nh - h) // 2
    return resized.crop((x, y, x + w, y + h))


def lane_for_captions(h: int) -> tuple[int, int]:
    center = h - int(h * 0.27)
    band = max(110, int(h * 0.13))
    y0 = max(0, center - band // 2)
    return y0, min(h, y0 + band)


def draw_guides(
    frame: Image.Image,
    label: str,
    aspect: str,
    pip: tuple[int, int, int, int] | None,
) -> Image.Image:
    w, h = frame.size
    safe = max(44, int(min(w, h) * 0.06))
    caption_y0, caption_y1 = lane_for_captions(h)
    bottom_ui = max(120, int(h * (0.18 if aspect != "9:16" else 0.22)))
    right_ui = int(w * 0.15) if aspect == "9:16" else 0

    img = frame.convert("RGBA")
    overlay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    small = load_font(max(18, int(h * 0.018)))
    label_font = load_font(max(20, int(h * 0.022)), bold=True)

    # Safe frame.
    d.rectangle((safe, safe, w - safe, h - safe), outline=(70, 220, 210, 230), width=max(3, w // 360))
    d.text((safe + 10, safe + 10), "safe frame", font=small, fill=(70, 220, 210, 255))

    # Caption lane from editor/captions.py (roughly h - 27%).
    d.rectangle((0, caption_y0, w, caption_y1), fill=(255, 224, 64, 45), outline=(255, 224, 64, 230), width=max(3, w // 360))
    d.text((safe, caption_y0 + 10), "caption lane: keep faces/key text clear", font=small, fill=(255, 235, 120, 255))

    # Platform UI reserve.
    d.rectangle((0, h - bottom_ui, w, h), fill=(255, 80, 80, 35), outline=(255, 100, 100, 180), width=max(2, w // 540))
    d.text((safe, h - bottom_ui + 12), "platform UI / low-value zone", font=small, fill=(255, 150, 150, 255))
    if right_ui:
        d.rectangle((w - right_ui, 0, w, h), fill=(255, 80, 80, 30), outline=(255, 100, 100, 160), width=max(2, w // 540))
        d.text((w - right_ui + 8, safe), "right rail", font=small, fill=(255, 150, 150, 255))

    # Optional picture-in-picture reserved zone.
    if pip:
        px, py, pw, ph = pip
        d.rounded_rectangle((px, py, px + pw, py + ph), radius=max(10, min(w, h) // 60), fill=(255, 130, 50, 45), outline=(255, 130, 50, 230), width=max(3, w // 360))
        d.text((px + 12, py + 12), "PiP reserved", font=small, fill=(255, 170, 100, 255))

    # Composition crosshair.
    d.line((w // 2, safe, w // 2, h - safe), fill=(255, 255, 255, 100), width=max(1, w // 900))
    d.line((safe, h // 2, w - safe, h // 2), fill=(255, 255, 255, 100), width=max(1, w // 900))

    # Label.
    label_box_h = max(56, int(h * 0.055))
    label_box_w = min(w - safe * 2, max(380, int(w * 0.72)))
    d.rounded_rectangle((safe, safe, safe + label_box_w, safe + label_box_h), radius=max(12, label_box_h // 4), fill=(8, 15, 30, 225))
    d.text((safe + 18, safe + 14), label[:95], font=label_font, fill=(255, 255, 255, 255))

    return Image.alpha_composite(img, overlay).convert("RGB")


def contact_sheet(images: list[Path], out: Path) -> None:
    if not images:
        raise ValueError("no guided frames to place in contact sheet")
    opened = [Image.open(p).convert("RGB") for p in images]
    thumb_w = 360
    thumbs: list[Image.Image] = []
    for img in opened:
        thumb_h = max(1, int(img.height * thumb_w / img.width))
        thumbs.append(img.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS))

    cols = min(3, len(thumbs))
    rows = math.ceil(len(thumbs) / cols)
    gap = 16
    cell_h = max(t.height for t in thumbs)
    sheet = Image.new("RGB", (cols * thumb_w + gap * (cols + 1), rows * cell_h + gap * (rows + 1)), (18, 22, 30))
    for i, thumb in enumerate(thumbs):
        x = gap + (i % cols) * (thumb_w + gap)
        y = gap + (i // cols) * (cell_h + gap)
        sheet.paste(thumb, (x, y))
    sheet.save(out, quality=92)


def review_asset(
    asset: Path,
    out_dir: Path,
    aspect: str,
    frames_per_video: int,
    pip: tuple[int, int, int, int] | None,
) -> dict:
    w, h = ASPECTS[aspect]
    raw_dir = out_dir / "raw"
    guided_dir = out_dir / "guided"
    raw_dir.mkdir(parents=True, exist_ok=True)
    guided_dir.mkdir(parents=True, exist_ok=True)

    guided: list[Path] = []
    total: float | None = None
    suffix = asset.suffix.lower()

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        if suffix in IMAGE_EXTS:
            raw_img = Image.open(asset)
            fitted = fit_to_canvas(raw_img, w, h)
            guided_img = draw_guides(fitted, asset.name, aspect, pip)
            guided_path = guided_dir / f"{asset.stem}_guided.jpg"
            guided_img.save(guided_path, quality=92)
            guided.append(guided_path)
        elif suffix in VIDEO_EXTS:
            total = duration(asset)
            for idx, at in enumerate(sample_times(total, frames_per_video), start=1):
                raw_path = tmp_dir / f"{asset.stem}_{idx}.jpg"
                extract_frame(asset, at, raw_path)
                fitted = fit_to_canvas(Image.open(raw_path), w, h)
                guided_img = draw_guides(fitted, f"{asset.name} @ {at:.2f}s", aspect, pip)
                guided_path = guided_dir / f"{asset.stem}_{idx}_guided.jpg"
                guided_img.save(guided_path, quality=92)
                guided.append(guided_path)
        else:
            raise ValueError(f"unsupported asset type: {asset}")

    return {
        "asset": str(asset),
        "duration_s": round(total, 3) if total is not None else None,
        "guided_frames": [str(p) for p in guided],
    }


def parse_pip(value: str | None) -> tuple[int, int, int, int] | None:
    if not value:
        return None
    parts = [int(x.strip()) for x in value.split(",")]
    if len(parts) != 4:
        raise ValueError("--pip must be x,y,w,h")
    return parts[0], parts[1], parts[2], parts[3]


def expand_assets(paths: list[Path]) -> tuple[list[Path], list[str]]:
    assets: list[Path] = []
    missing: list[str] = []
    for path in paths:
        text = str(path)
        has_glob = any(ch in text for ch in "*?[")
        if has_glob:
            parent = path.parent if str(path.parent) not in ("", ".") else Path(".")
            matches = sorted(parent.glob(path.name))
            if matches:
                assets.extend(p.resolve() for p in matches if p.is_file())
            else:
                missing.append(text)
        elif path.exists():
            assets.append(path.resolve())
        else:
            missing.append(text)
    # De-dupe while preserving order.
    unique: list[Path] = []
    seen: set[str] = set()
    for asset in assets:
        key = str(asset).lower()
        if key not in seen:
            seen.add(key)
            unique.append(asset)
    return unique, missing


def main() -> int:
    ap = argparse.ArgumentParser(description="Create guided layout QC frames/contact sheet")
    ap.add_argument("assets", nargs="+", type=Path, help="Image/video assets to review")
    ap.add_argument("--aspect", choices=sorted(ASPECTS), default="9:16")
    ap.add_argument("--run-dir", type=Path, default=None, help="Run directory; output defaults to <run-dir>/layout_qc")
    ap.add_argument("--output-dir", type=Path, default=None, help="Explicit output directory")
    ap.add_argument("--frames-per-video", type=int, default=3)
    ap.add_argument("--pip", default=None, help="Optional reserved PiP zone: x,y,w,h in output pixels")
    args = ap.parse_args()

    try:
        assets, missing = expand_assets(args.assets)
        if missing:
            emit({"status": "failed", "stage": "layout_qc", "error": "missing assets", "missing": missing})
            return 2
        if not assets:
            emit({"status": "failed", "stage": "layout_qc", "error": "no assets matched"})
            return 2

        out_dir = args.output_dir
        if out_dir is None:
            base = args.run_dir.resolve() if args.run_dir else assets[0].parent
            out_dir = base / "layout_qc"
        out_dir.mkdir(parents=True, exist_ok=True)

        pip = parse_pip(args.pip)
        reviews = [
            review_asset(p, out_dir, args.aspect, max(1, args.frames_per_video), pip)
            for p in assets
        ]
        guided = [Path(frame) for review in reviews for frame in review["guided_frames"]]
        sheet = out_dir / "contact_sheet.jpg"
        contact_sheet(guided, sheet)

        checklist = [
            "The hook frame has immediate visual meaning, not a blank or vague atmospheric shot.",
            "Every visual has one job: proof, mechanism, consequence, action, or transition.",
            "Faces, key text, and important UI are outside the caption lane.",
            "Key content is outside the platform bottom UI and right-rail zones.",
            "The subject has breathing room inside the safe frame.",
            "If the same source appears twice, each crop proves a different detail.",
            "Fix order: crop/reframe, then layout edit, then re-render, then replace.",
        ]
        report = {
            "status": "succeeded",
            "stage": "layout_qc",
            "aspect": args.aspect,
            "output_dir": str(out_dir),
            "contact_sheet": str(sheet),
            "reviews": reviews,
            "checklist": checklist,
            "next_action": "Open the contact sheet and mark each asset pass, crop-edit, layout-edit, re-render, or replace before final render.",
        }
        (out_dir / "layout_qc_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        emit(report)
        return 0
    except Exception as exc:
        emit({"status": "failed", "stage": "layout_qc", "error": str(exc)})
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
