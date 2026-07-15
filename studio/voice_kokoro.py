"""Auto-voice — generate narration locally with Kokoro-82M (ONNX, CPU, Apache-2.0).

Blueprint pick for TTS NOW: Kokoro beats Piper at $0 on CPU, ~2x realtime.
This is the engine-agnostic narration generator the studio calls so the user no
longer has to make the VO by hand. A cloud burst (Azure/Fish) can later sit
behind the same interface for hero lines.

    python -m studio.voice_kokoro "Some nights the silence feels too loud." -o vo.wav
    python -m studio.voice_kokoro --file script.txt -o vo.wav --voice af_heart --speed 0.95

Model files (download once) resolve from $KOKORO_MODEL_DIR or E:/AI_Models/kokoro:
    kokoro-v1.0.onnx, voices-v1.0.bin
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Warm, calm default voice — fits cozy mental-health narration.
DEFAULT_VOICE = "af_heart"


def _model_dir() -> Path:
    return Path(os.environ.get("KOKORO_MODEL_DIR", r"E:/AI_Models/kokoro"))


def _kokoro():
    from kokoro_onnx import Kokoro
    d = _model_dir()
    onnx, voices = d / "kokoro-v1.0.onnx", d / "voices-v1.0.bin"
    if not onnx.exists() or not voices.exists():
        sys.exit(f"Kokoro model files not found in {d}. Need kokoro-v1.0.onnx + voices-v1.0.bin.")
    return Kokoro(str(onnx), str(voices))


def synth(text: str, out: Path, voice: str = DEFAULT_VOICE, speed: float = 1.0, lang: str = "en-us") -> Path:
    """Synthesize `text` to a wav at `out`. Returns the path."""
    import soundfile as sf
    kokoro = _kokoro()
    samples, sr = kokoro.create(text, voice=voice, speed=speed, lang=lang)
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out), samples, sr)
    return out


def synth_batch(items: list[tuple[str, Path]], voice: str = DEFAULT_VOICE,
                speed: float = 1.0, lang: str = "en-us", skip_existing: bool = True) -> None:
    """Synthesize many lines, loading the model ONCE (amortizes the slow load).
    items = [(text, out_path), ...]. Skips lines whose wav already exists."""
    import soundfile as sf
    kokoro = None
    for text, out in items:
        if skip_existing and out.exists():
            continue
        if kokoro is None:
            kokoro = _kokoro()
        samples, sr = kokoro.create(text, voice=voice, speed=speed, lang=lang)
        out.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(out), samples, sr)


def main() -> int:
    ap = argparse.ArgumentParser(description="Kokoro local auto-voice (CPU)")
    ap.add_argument("text", nargs="?", help="Narration text (or use --file)")
    ap.add_argument("--file", help="Read narration text from a file")
    ap.add_argument("-o", "--output", required=True, help="Output .wav")
    ap.add_argument("--voice", default=DEFAULT_VOICE, help=f"Kokoro voice id (default {DEFAULT_VOICE})")
    ap.add_argument("--speed", type=float, default=1.0, help="Speech speed (default 1.0; 0.9-0.95 = calmer)")
    ap.add_argument("--lang", default="en-us")
    args = ap.parse_args()

    text = Path(args.file).read_text(encoding="utf-8") if args.file else args.text
    if not text or not text.strip():
        ap.error("provide narration text or --file")

    import time
    t0 = time.time()
    out = synth(text.strip(), Path(args.output), args.voice, args.speed, args.lang)
    from editor.ffmpeg_runner import duration
    dur = duration(out)
    dt = time.time() - t0
    print(f"voice -> {out}  ({dur:.1f}s audio in {dt:.1f}s = {dur / max(dt, 0.01):.1f}x realtime, voice={args.voice})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
