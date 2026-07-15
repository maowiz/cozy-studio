---
name: publishing-distribution
description: Build the upload-ready package for a finished Short — title candidates, description, hashtags, cover thumbnails, and a distribution.json — and refine them for retention/SEO. Use when a video passes QC and is ready to post, or when writing titles/thumbnail text. Wraps studio/publish.py; the actual API upload is added when a platform key exists.
---

# Publishing & Distribution

After QC PROMOTE, package the video for upload. `produce.py` auto-builds a
`distribution.json` + 3 cover frames; this skill is how you make them *good*.

## The package (auto-generated)
`distribution.json`: title_candidates, description, tags/hashtags, thumbnail
{frames, suggested_text}, schedule_slot, per-platform notes.

## Your job — refine the creative
- **Titles (3):** lead with the core reframe or the relatable feeling. Curiosity or
  permission beats clickbait for this niche. < 60 chars. The `turn` line is often the
  best title.
- **Thumbnail text:** 2–4 huge words = the emotional payoff or the hook tension. Pick
  the cover frame with the clearest subject + space for text. (Overlay it with the
  Anton font; keep it in the safe zone.)
- **Description:** hook line first (it shows above the fold), then the full narration,
  then 5–8 hashtags. Add a soft CTA ("save this for a hard night").
- **Tags/hashtags:** mix broad (#mentalhealth #shorts) + specific (#overthinking).
  No medical-claim phrasing.

## Platform ToS (hard rules)
- **Audio baked into the file** — editor-os already does this (IG forbids the music API).
- **No public auto-post via unaudited TikTok direct API** (sticks SELF_ONLY) — upload via
  the app or an audited service (Upload-Post) when keys exist.
- Respect YouTube quotas (≈1600 units/upload, ~6/day).

## The feedback loop (when analytics keys exist)
After ~72h, pull `audienceRetention` (find the swipe-away point) + traffic sources,
classify over/under-performers, and append the learning to the ideation backlog +
`CLAUDE.md` so the next batch's hooks are shaped by real data. This loop is what
compounds — it's the thing template tools never close.

## Now vs later
- **Now (no keys):** generate the package; user uploads manually with the titles/
  thumbnail you refined.
- **Later (keys):** an uploader posts to YouTube/TikTok/IG and pulls analytics.
