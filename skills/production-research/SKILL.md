---
name: production-research
description: Turn a USER-GIVEN video idea into a complete production brief before any script is written — 3 specialist research agents (data miner, video architect, competitor scout) gather every fact, decide the video's structure/opening/ending, and study what already works, so the script is written from real substance instead of thin air. Use for ANY informative/topical/news video idea, and for any video where the script needs researched facts. Replaces the old proposer/critic ideation panel.
---

# Production Research — 3 agents build the brief, THEN the script gets written

The user gives the idea. This stage's job is to make sure that by the time a
single script line is written, the writer has: **all the facts (sourced), a
decided structure, and knowledge of what competitors already made.** Thin
research = thin script = a video of random pretty nothing. That failure mode is
what this stage exists to prevent.

## The 3 agents (spawn via the Agent tool)

**Launch Agent 1 and Agent 3 together in ONE message (parallel). Agent 2 runs
AFTER Agent 1, because it needs the fact sheet.**

### Agent 1 — the Data Miner (chunked, complete, sourced)
Researches the idea in CHUNKS so nothing is missed. Prompt it with the user's
idea plus explicit chunks, e.g. for a "summarize X till today" idea:
(a) key events/results so far, with exact numbers/dates,
(b) the biggest surprises/shocks/upsets,
(c) the standout performers / who's doing well,
(d) the current state right now + what's next.
Rules for the agent: every fact web-searched and SOURCED (URL per claim), exact
numbers over vague words, nothing from memory, nothing invented; return a
structured markdown FACT SHEET. If the topic is current events, facts beyond the
model's cutoff MUST come from search results, never assumption.

### Agent 3 — the Competitor Scout (parallel with Agent 1)
Searches for existing videos on this exact topic (YouTube/Shorts/TikTok):
what formats are used (talking head / motion graphics / footage compilations),
what their hooks are, typical length, what the top ones do well, what's
oversaturated, and the GAP — what angle/format is underserved. Also: collect
2-5 reference image/screenshot URLs (thumbnails, frames) that show the visual
style that works; optionally curl them into `runs/<slug>/refs/` as STYLE
REFERENCE ONLY (never to republish — they're copyrighted; they inform look
decisions and can serve as i2v style precursors where licensing permits).

### Agent 2 — the Video Architect (runs after Agent 1, gets its fact sheet)
Input: the user's idea + Agent 1's full fact sheet + (if done) Agent 3's scout
report. Output: the BIG PICTURE of the video, decided:
- **The ONE story** the video tells (not a list of everything — the arc).
- **Opening**: the exact hook moment (which fact opens, why it stops the scroll).
- **Ending**: what it closes on (payoff/loop-close/what-happens-next).
- **What to include vs CUT**: max ~7-9 facts make a Short; name the cuts.
- **Visual format decision** (critical, this is where the last attempt failed):
  - real-events/news topic → **info-forward**: on-screen headline text (`title`
    field) carries every key fact + varied backdrop; NEVER pretend-photoreal
    "footage" of real events — it reads fake and IS fake.
  - stylized/story/emotional topic → illustrated/animated style (the studio's
    strength).
  - Mixed is fine (cards for facts, stylized shots for mood).
- Per-section: pacing, energy, music direction, on-screen text plan.

## Synthesize → `production_brief.json`
You (the orchestrator) merge the three outputs into `runs/<slug>/production_brief.json`:
```json
{
  "idea": "<the user's idea verbatim>",
  "fact_sheet": [ {"fact": "...", "numbers": "...", "source": "url"} ],
  "story": {"one_line": "...", "opening": "...", "ending": "...", "includes": [], "cuts": []},
  "visual_format": "info-forward | stylized | mixed",
  "onscreen_text_plan": ["GERMANY ARE OUT", "..."],
  "competitor_notes": {"formats_that_work": [], "gap": "", "refs": []},
  "target_seconds": 60, "platform": "youtube_shorts"
}
```

## Hand-off to script (the quality contract)
`scriptwright` MUST write from the brief — every beat needs ALL of:
- `narration_text` — a specific, sourced fact from the fact sheet (no filler),
- `onscreen_text` — the headline version of that fact (≤5 words, becomes the
  EDL `title` burned on screen — the info layer AI video can't render),
- `visual_note` — a DETAILED shot brief per `t2v-director`'s Details Law
  (environmental pressure + micro-action + motif; one camera move; final image),
- `emotion_tag` + `target_seconds`.
A beat missing any of these is not done. The prompts then get built per
`t2v-director` (+ its verified per-model guidance) for Veo 3.1 Fast or the
chosen generator.

## Hard rules (learned from real failures)
- **The deliverable is NEVER raw generated clips.** A video is only "done" after
  render with narration + captions + on-screen titles + music, QC PROMOTE, and
  `brutal-review`. Showing the user bare b-roll reads as garbage — because it is.
- **No fake-photoreal footage of real events.** Info-forward format instead.
- **Every fact narrated must also appear on screen** (title or caption) — most
  viewers watch muted first.
- If the brief's fact sheet is thin (a chunk came back empty), re-run that ONE
  chunk with a sharper query before writing any script.
