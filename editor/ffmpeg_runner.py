"""L1 — FFmpeg engine: a thin, auditable JSON/argv runner.

The research (P1) is unambiguous: drive FFmpeg directly via argv (no wrapper),
because the CLI is the most reliable surface for both an agent and a human to
audit. This module is the only place the rest of the system shells out.

Responsibilities:
  - run an argv list with a timeout, capture stderr, raise a typed error
  - probe media to clean JSON (ffprobe -print_format json)
  - small helpers (duration, dimensions) the compiler needs

No GPU anywhere. Build argv as a list (never a shell string) so Windows
filter_complex quoting is never an issue.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

# Force UTF-8 so status glyphs never crash a legacy Windows code page.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")


class FFmpegError(RuntimeError):
    """Raised when ffmpeg/ffprobe exits non-zero. Carries the stderr tail."""

    def __init__(self, cmd: list[str], returncode: int, stderr: str):
        self.cmd = cmd
        self.returncode = returncode
        self.stderr = stderr
        tail = "\n".join(stderr.strip().splitlines()[-12:])
        super().__init__(
            f"ffmpeg exited {returncode}\n  cmd: {' '.join(str(c) for c in cmd[:8])} …\n{tail}"
        )


@dataclass
class Tools:
    ffmpeg: str = "ffmpeg"
    ffprobe: str = "ffprobe"

    def check(self) -> None:
        for exe in (self.ffmpeg, self.ffprobe):
            if shutil.which(exe) is None and not Path(exe).exists():
                raise FileNotFoundError(
                    f"'{exe}' not found on PATH. Install an LGPL FFmpeg build and add it to PATH."
                )


TOOLS = Tools()


def run(argv: list[str], *, timeout: float = 1800.0, quiet: bool = False) -> str:
    """Run an ffmpeg argv list. Returns stderr text. Raises FFmpegError on failure."""
    cmd = [TOOLS.ffmpeg, "-hide_banner", "-nostdin", *argv]
    if not quiet:
        preview = " ".join(str(c) for c in cmd[:10])
        print(f"  $ {preview}{' …' if len(cmd) > 10 else ''}")
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise FFmpegError(cmd, proc.returncode, proc.stderr or "")
    return proc.stderr or ""


def probe(path: str | Path) -> dict:
    """Return ffprobe's full JSON for a media file."""
    cmd = [TOOLS.ffprobe, "-v", "error", "-print_format", "json",
           "-show_format", "-show_streams", str(path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise FFmpegError(cmd, proc.returncode, proc.stderr or "")
    return json.loads(proc.stdout or "{}")


def duration(path: str | Path) -> float:
    """Container duration in seconds."""
    info = probe(path)
    d = info.get("format", {}).get("duration")
    if d is not None:
        return float(d)
    for s in info.get("streams", []):
        if s.get("duration"):
            return float(s["duration"])
    raise FFmpegError(["ffprobe", str(path)], 1, "no duration found")


def dimensions(path: str | Path) -> tuple[int, int]:
    """(width, height) of the first video stream."""
    for s in probe(path).get("streams", []):
        if s.get("codec_type") == "video":
            return int(s["width"]), int(s["height"])
    raise FFmpegError(["ffprobe", str(path)], 1, "no video stream found")


def has_audio(path: str | Path) -> bool:
    return any(s.get("codec_type") == "audio" for s in probe(path).get("streams", []))


def mean_volume_db(path: str | Path) -> float:
    """Mean audio loudness in dBFS via ffmpeg's volumedetect. -91.0 (near-silence
    floor) if the stream has no measurable signal (e.g. true digital silence)."""
    cmd = [TOOLS.ffmpeg, "-hide_banner", "-nostdin", "-i", str(path),
           "-af", "volumedetect", "-vn", "-f", "null", "-"]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in proc.stderr.splitlines():
        if "mean_volume:" in line:
            return float(line.strip().split("mean_volume:")[1].split("dB")[0].strip())
    return -91.0


def has_usable_audio(path: str | Path, silence_floor_db: float = -50.0) -> bool:
    """True if the file has an audio stream that's not effectively silent — the
    signal for 'this clip already has usable narration/dialogue, don't TTS over
    it.' Stock/generated clips often carry a silent or near-silent audio track,
    which is NOT usable and should still fall back to TTS."""
    if not has_audio(path):
        return False
    return mean_volume_db(path) > silence_floor_db


def extract_frame(src: str | Path, out: Path, at: float = 0.0) -> Path:
    """Grab one representative frame from `src` at `at` seconds — for a human (or
    Claude, which can read images) to actually LOOK at a scene's visual next to
    its narration text before/after a render, instead of trusting positional
    pairing blind."""
    out.parent.mkdir(parents=True, exist_ok=True)
    run(["-y", "-ss", f"{max(0.0, at):.3f}", "-i", str(src), "-frames:v", "1",
         "-q:v", "3", str(out)], quiet=True)
    return out
