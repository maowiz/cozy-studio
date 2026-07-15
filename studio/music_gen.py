"""Auto-music — a license-free ambient pad, synthesized with FFmpeg ($0, keyless).

For cozy mental-health content a soft bed matters; this generates a warm, slow,
non-distracting pad of the needed length so the studio always has music without a
library or a key. The compiler ducks it under the voice and swells it on the turn.

Honest note: a synthesized pad is a *bed*, not a composed track. For a hero track
that needs real musicality, drop a royalty-free file via `--music`. AI/synth audio
isn't ownable anyway — this is a disposable, safe default.

    python -m studio.music_gen -o bed.wav --duration 30 --mood calm
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from editor.ffmpeg_runner import run

# Warm, consonant chord stacks per mood (Hz). Default = a soft C-major bed.
CHORDS = {
    "calm": [65.41, 130.81, 164.81, 196.00, 261.63],     # C2 C3 E3 G3 C4
    "warm": [73.42, 146.83, 185.00, 220.00, 293.66],     # D-ish, slightly brighter
    "somber": [55.00, 110.00, 130.81, 164.81, 220.00],   # A-minor-ish, cooler
}


def synth_pad(out: Path, duration: float, mood: str = "calm", volume: float = 0.7) -> Path:
    """Render a soft ambient pad of >= `duration` seconds."""
    d = max(5.0, duration + 1.5)
    freqs = CHORDS.get(mood, CHORDS["calm"])
    inputs: list[str] = []
    for f in freqs:
        inputs += ["-f", "lavfi", "-i", f"sine=frequency={f}:duration={d:.2f}"]
    mixin = "".join(f"[{i}]" for i in range(len(freqs)))
    fade_out = max(0.0, d - 3.5)
    fc = (
        f"{mixin}amix=inputs={len(freqs)}:normalize=0,"
        "tremolo=f=0.11:d=0.35,chorus=0.5:0.9:55:0.4:0.25:2,"
        "lowpass=f=1150,aecho=0.8:0.85:140:0.35,aecho=0.7:0.8:380:0.22,"
        f"afade=t=in:st=0:d=3,afade=t=out:st={fade_out:.2f}:d=3.5,volume={volume}"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    run(["-y", *inputs, "-filter_complex", fc, "-ac", "2", "-ar", "48000", str(out)], quiet=True)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Synthesize a license-free ambient music bed")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--mood", default="calm", choices=list(CHORDS))
    args = ap.parse_args()
    p = synth_pad(Path(args.output), args.duration, args.mood)
    from editor.ffmpeg_runner import duration as _d
    print(f"music bed -> {p} ({_d(p):.1f}s, {args.mood})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
