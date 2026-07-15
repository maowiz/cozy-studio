"""Mood -> color look, from narration text.

v1 is a transparent lexicon classifier (deterministic, offline). The grades it
picks are light-touch (research P8) so even a rough mood read gives safe,
good-looking results — and the EDL is editable if a call is off.

Returns one of the look names defined in editor/looks.py.
"""

from __future__ import annotations

import re

SAD = {
    "sad", "lonely", "alone", "silence", "silent", "empty", "tired", "exhausted",
    "dark", "night", "cry", "crying", "tears", "lost", "behind", "anxious",
    "anxiety", "fear", "afraid", "worthless", "numb", "struggle", "struggling",
    "pain", "hurt", "hurts", "broken", "fail", "failing", "nothing", "nobody",
    "stuck", "drowning", "heavy", "isolated", "hopeless", "miss", "regret",
}
HOPE = {
    "hope", "hopeful", "better", "morning", "light", "smile", "smiling",
    "breathe", "heal", "healing", "grow", "growth", "free", "freedom", "enough",
    "okay", "rise", "rising", "comes", "brave", "courage", "strong", "stronger",
    "love", "loved", "peace", "calm", "worthy", "matter", "matters", "begin",
    "start", "new", "forward", "bloom", "shine", "warmth", "home", "safe",
}
ENERGY = {
    "everyone", "they", "scroll", "scrolling", "phone", "online", "perfect",
    "compare", "comparison", "feed", "likes", "viral", "instagram", "tiktok",
    "fast", "now", "today", "world", "people", "post", "posting",
    # aspirational / "perfect feed" vocabulary -> bright, punchy look
    "traveling", "travel", "promoted", "promotion", "vacation", "success",
    "successful", "highlight", "reel", "dream", "winning", "achievement",
    "goals", "rich", "married", "engaged", "luxury", "amazing", "best",
}

# Cues that a closing beat is a reframe / resolution (-> hopeful look).
REFRAME = {
    "comparing", "compare", "highlight", "reel", "ordinary", "remember",
    "enough", "okay", "pace", "journey", "real", "truth", "own", "behind-the",
}


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z']+", text.lower())


def classify(text: str, brief: str = "") -> str:
    """Return a look name (cool_sad / warm_hopeful / neutral_punch / neutral)."""
    toks = _tokens(text)
    if not toks:
        return "neutral"
    sad = sum(t in SAD for t in toks)
    hope = sum(t in HOPE for t in toks)
    energy = sum(t in ENERGY for t in toks)

    # Brief can nudge the overall palette.
    b = brief.lower()
    if any(k in b for k in ("motivational", "uplifting", "hopeful")):
        hope += 1
    if any(k in b for k in ("sad", "melancholic", "lonely", "grief")):
        sad += 1

    best = max((("cool_sad", sad), ("warm_hopeful", hope), ("neutral_punch", energy)), key=lambda x: x[1])
    return best[0] if best[1] > 0 else "neutral"


def is_reframe(text: str) -> bool:
    """True if the line reads like a closing reframe/resolution."""
    return sum(t in REFRAME for t in _tokens(text)) >= 1
