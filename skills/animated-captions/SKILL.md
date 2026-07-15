---
name: animated-captions
description: Burn word-by-word "karaoke" captions (CapCut/Hormozi style) onto a vertical Short — active-word highlight, Anton font, safe-zone placement. Use when adding or styling captions, or when deciding captions on vs off. The compiler builds these automatically from the voiceover; this skill explains the choices.
---

# Animated Captions — active-word karaoke

The compiler generates captions from the voiceover automatically (faster-whisper word
timestamps → ASS/libass burn, no Chromium). Set the style in the EDL `captions` block.

## When to use which style
- **`karaoke`** (default): word-by-word, the spoken word highlighted yellow, rest white,
  Anton (heavy condensed) ALL-CAPS, lower-third safe zone. The proven retention style.
- **`none`**: when the clips have **baked-in text** (titles already on the art) — adding
  karaoke would double-caption (amateur). Always check the clips first.

## Why it's good
- Mute-proof (60–85% watch muted), word-pop keeps the eye, deterministic + CPU-cheap.
- Safe-zone aware: sits ~27% up from the bottom, clear of the TikTok/Reels UI.

## Tuning (in the EDL / future `caption_style`)
- Keep ONE highlight color (the brand accent). Don't rainbow it.
- 2–4 words on screen; the active word pops. Larger font for readability.
- If a line has a clinical term, confirm the transcript spelled it right (the VO
  re-transcribe can mis-hear) before burning.

## Hard rules
- Captions are applied **after** the finishing chain and any overlays (so text stays
  crisp on top) — the compiler enforces this.
- Never cover an important visual element; raise the margin if a clip is busy at the
  bottom.
