"""Captions — word-level transcription + animated ASS "karaoke" generator.

Research pipeline (P2 + P4): faster-whisper / WhisperX word timings -> a styled
.ass file -> burned by libass in one FFmpeg pass. CPU-only, leaves an editable
.ass artifact. Uses the bundled Anton font (the proven CapCut/Hormozi face).

This module produces the .ass; the compiler burns it last (after overlays).
"""

from __future__ import annotations

from pathlib import Path

FONTS_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
PUNCT_BREAK = set(".,!?;:")

_MODEL_CACHE: dict[str, object] = {}


def transcribe_words(audio_path: str | Path, model_size: str = "base", language: str | None = None) -> list[dict]:
    """Local CPU transcription -> list of {type:'word', text, start, end}.

    faster-whisper today; swap to WhisperX for ±50ms alignment without changing
    callers (same return shape). Model is cached across calls.
    """
    if model_size not in _MODEL_CACHE:
        try:
            from faster_whisper import WhisperModel
        except ImportError as e:
            raise RuntimeError(
                "faster-whisper not installed. `uv pip install faster-whisper` "
                "(or wire WhisperX). Captions need a local STT model."
            ) from e
        _MODEL_CACHE[model_size] = WhisperModel(model_size, device="cpu", compute_type="int8")
    model = _MODEL_CACHE[model_size]

    segments, _info = model.transcribe(str(audio_path), language=language, word_timestamps=True, vad_filter=False)
    words: list[dict] = []
    for seg in segments:
        for w in (seg.words or []):
            text = (w.word or "").strip()
            if text:
                words.append({"type": "word", "text": text, "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
    return words


def _ts(seconds: float) -> str:
    cs = int(round(seconds * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def build_ass_karaoke(words: list[dict], out: Path, w: int, h: int, max_words: int = 3) -> int:
    """Word-by-word active-highlight ASS captions. Returns event count."""
    margin_v = int(h * 0.27)
    fontsize = max(48, int(h * 0.05))
    header = (
        "[Script Info]\nScriptType: v4.00+\n"
        f"PlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Base,Anton,{fontsize},&H00FFFFFF,&H000000FF,&H00000000,&H78000000,"
        f"0,0,0,0,100,100,0,0,1,5,3,2,60,60,{margin_v},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    spoken = [x for x in words if x.get("type") == "word" and (x.get("text") or "").strip()
              and x.get("start") is not None and x.get("end") is not None]
    phrases: list[list[dict]] = []
    cur: list[dict] = []
    for x in spoken:
        cur.append(x)
        if len(cur) >= max_words or (x["text"].strip()[-1] in PUNCT_BREAK):
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)

    # Active word: brand-yellow highlight + a quick scale "pop" (0->116%->100% over
    # ~180ms) — this is the specific thing that separates CapCut/Submagic-grade
    # karaoke from flat color-only highlighting. \t timing is relative to this
    # word's own event start, so the pop lands exactly as the word becomes active.
    HI = r"{\c&H0000FFFF&\t(0,90,\fscx116\fscy116)\t(90,180,\fscx100\fscy100)}"
    RS = r"{\r}"
    events: list[str] = []
    for pi, phrase in enumerate(phrases):
        nxt = phrases[pi + 1][0]["start"] if pi + 1 < len(phrases) else None
        for j, wd in enumerate(phrase):
            a = float(wd["start"])
            if j + 1 < len(phrase):
                b = float(phrase[j + 1]["start"])
            else:
                b = float(wd["end"]) + 0.15
                if nxt is not None:
                    b = min(b, float(nxt) - 0.01)
            if b <= a:
                b = a + 0.12
            parts = []
            for k, ww in enumerate(phrase):
                t = (ww["text"]).strip().rstrip(",.;:!?").upper()
                parts.append(f"{HI}{t}{RS}" if k == j else t)
            events.append(f"Dialogue: 0,{_ts(a)},{_ts(b)},Base,,0,0,0,,{' '.join(parts)}")
    out.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return len(events)
