---
name: flow-generate
description: Generate and download real text-to-video clips from Google Flow (Veo) with NO API key, by driving the user's browser through the Kimi WebBridge daemon. Use when the studio needs real generated VIDEO and the user has a Flow subscription but no FAL_KEY. Runs the deterministic studio/flow_operator.py (one command per clip or per whole video) instead of hand-clicking the browser — do NOT hand-drive Flow step by step unless the script fails.
---

# Flow Generate — autonomous t2v with no API key

The user has a Google Flow (Veo) subscription and the **Kimi WebBridge** browser
extension, but no t2v API key. `studio/flow_operator.py` drives Flow through the
Kimi daemon to generate + download clips, so the no-API loop is fully autonomous:

```
scriptwright + t2v-director  ->  t2v_prompts build (manifest of shot prompts)
->  flow_operator batch (generate + download each beat's clip)
->  produce.py --clips (built-in-audio detection uses Flow's OWN audio)
->  render / QC / brutal-review  ->  finished video
```

## Run it — don't hand-drive the browser
Hand-clicking Flow through browser tools takes ~an hour and rediscovers the same
two quirks every time. The script already encodes them. Use it:

```bash
PY="E:/vedeo repo/video-use/.venv/Scripts/python.exe"

# one test clip:
"$PY" -m studio.flow_operator once "a cozy 2d kitten asleep in a blue blanket" \
    -o runs/<slug>/clips/beat01.mp4

# a whole video from a t2v manifest (built by `t2v_prompts build`):
"$PY" -m studio.flow_operator batch runs/<slug>/t2v_manifest.json -o runs/<slug>/clips
# then: "$PY" produce.py --beats runs/<slug>/script.json --clips runs/<slug>/clips -o runs/<slug>/final.mp4
```

Each clip is ffprobe-verified and saved under its exact `beatNN.mp4` name, so
`produce.py --clips` pairs them to beats with zero manual matching. Native Flow
audio is auto-detected and used instead of TTS.

## Preconditions (check, then run)
- **Kimi WebBridge daemon** up at `127.0.0.1:10086`. If a call reports it can't
  reach the daemon, start it (safe, no-ops if already running):
  `& "$env:USERPROFILE\.kimi-webbridge\bin\kimi-webbridge.exe" start`
- The paired browser is **logged into Flow** on the right profile.
- Composer defaults are already `Video · 8s · 9:16 · 1x` (perfect for Shorts).
  For 16:9 or a different duration, set it once in the Flow UI before running
  (the script reads the pill and logs it; it does not fight the settings menu).

## What the script handles for you (the quirks that wasted the hour)
1. Flow's prompt box is a `[contenteditable]`, and a plain fill leaves Flow's
   editor state empty → "Prompt must be provided". The script focuses it and
   inserts via CDP `Input.insertText` so it registers.
2. The card Download menu is hover-gated/flaky. The script trusted-clicks the
   play button (coords computed from the DOM) to open the detail view, then
   clicks its persistent top-bar Download.

## Stop conditions (the script raises `STOP:` and exits non-zero)
Credits/quota/login/CAPTCHA walls, Create staying disabled, "Prompt must be
provided", generation exceeding the poll timeout, or no file appearing after
Download. On a STOP, read the message and fix that one thing — don't blind-retry
(it may spend credits). Cost control: the script generates `x1` per prompt; it
does not touch the output-count setting.

## Batch caveat
`flow_operator batch` assumes Flow lists the newest clip first (true in testing)
and grabs that card to download. It's idempotent — a clip whose `beatNN.mp4`
already exists is skipped — so if a clip is mismatched, delete that file and
re-run; only the missing beats regenerate.

## Fallback
If the script genuinely fails on a UI change, THEN hand-drive using the user's
`google-flow-operator` skill (`C:\Users\maowi\.agents\skills\google-flow-operator\`)
— its `references/flow-ui-map.md` has the current UI map and the same quirk
fixes. Update `flow_operator.py`'s selectors once you find what moved.
