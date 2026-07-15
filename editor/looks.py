"""Color "look" presets — light-touch, hue-preserving, safe for stylized 2D art.

Values come straight from research P8 (FFmpeg native filters, the winner) and
respect its guardrails: saturation 0.90-1.10, colorbalance |<=0.08|,
colortemperature mix <=0.25. Every look is wrapped in a float intermediate to
avoid banding on illustrated gradients, then back to yuv420p.

The brain references a look by name in the EDL `grade` field; the compiler
turns it into a -vf fragment. Unknown names are treated as a raw ffmpeg filter
string (escape hatch), and "" / None disables grading.
"""

from __future__ import annotations

LOOKS: dict[str, str] = {
    # Safe default — barely-there cleanup, no color cast.
    "neutral": "eq=contrast=1.03:saturation=1.02:gamma=1.00",

    # Cool / sad — blue shift, pulled warmth, slight desat + flatter contrast.
    "cool_sad": (
        "colortemperature=temperature=5200:mix=0.20,"
        "colorbalance=rs=-0.04:bs=0.06:rm=-0.03:bm=0.05:bh=0.04,"
        "eq=saturation=0.94:contrast=0.98:gamma=1.01"
    ),

    # Warm / hopeful — gentle temperature lift, warmth in mids/highs, slight pop.
    "warm_hopeful": (
        "colortemperature=temperature=7000:mix=0.20,"
        "colorbalance=rs=0.03:bs=-0.04:rm=0.04:bm=-0.04:rh=0.05:bh=-0.05,"
        "eq=saturation=1.06:contrast=1.03:gamma=1.02"
    ),

    # Punchy — a touch more contrast/sat for energetic/motivational beats.
    "neutral_punch": "eq=contrast=1.05:saturation=1.06",

    # Flat passthrough.
    "none": "",
}


def resolve_look(name: str | None) -> str:
    """Return the -vf fragment for a look name, a raw filter, or '' for none."""
    if not name:
        return ""
    if name in LOOKS:
        return LOOKS[name]
    # Treat anything containing '=' or ',' as a raw ffmpeg filter (escape hatch).
    if "=" in name or "," in name:
        return name
    # Unknown bare word -> safest default, don't fail the render.
    return LOOKS["neutral"]


def wrap_look(look_vf: str) -> str:
    """Wrap a look in a float intermediate to protect gradients (P8)."""
    if not look_vf:
        return ""
    return f"format=gbrpf32le,{look_vf},format=yuv420p"
