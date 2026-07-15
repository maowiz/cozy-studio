---
name: voice-tts
description: Generate calm, warm narration locally with Kokoro (CPU, no GPU) and direct its emotion/pacing. Use when the script needs a voiceover, when the user has not supplied their own VO, or when choosing/adjusting a narration voice for a cozy mental-health Short. Wraps studio/voice_kokoro.py.
---

# Voice / TTS — local auto-voice (Kokoro)

The studio makes its own narration so the user doesn't have to. Engine: Kokoro-82M
(ONNX, Apache-2.0), runs on the CPU at ~0.4–2x realtime.

## Built-in-audio first (never TTS over real audio)
Before voicing a beat, `produce.py` checks whether its paired clip already carries
usable audio (`editor.ffmpeg_runner.has_usable_audio` — has an audio stream AND
isn't near-silent, e.g. a user recording or a t2v clip with native dialogue/SFX).
If so, that clip's own audio becomes the beat's narration and Kokoro is skipped for
it — this is automatic, per-beat, and mixed freely with TTS'd beats in the same
video. Only silent/near-silent clips (stock footage, generated stills) fall
through to Kokoro. Don't hand-write around this — `produce.py` logs
`[built-in]` vs `[Kokoro ]` per scene so you can see which path each beat took.

## Generate
```bash
python -m studio.voice_kokoro "<line>" -o runs/<slug>/vo/NN.wav --voice af_heart --speed 0.95
```
- `produce.py` voices the whole script automatically (model loaded once).
- **Voice:** `af_heart` (warm) is the cozy default. Other calm options: `af_nicole`,
  `af_sarah`, `am_michael`. Keep ONE signature voice per channel = brand voice.
- **Speed:** ~0.95 for calm mental-health delivery; 1.0 neutral. Slower feels heavier.

## Direction (emotion compiler)
- Punctuation carries prosody: short sentences, commas for soft pauses, a period
  before the turn for a beat of weight. Write the line the way it should be *said*.
- Match delivery to the beat's `emotion_tag` — gentler on cool/sad beats, a touch
  more lift on the hopeful payoff.

## QA
- After generating, the caption stage re-transcribes the VO (faster-whisper) to time
  karaoke captions — this doubles as a check that the words came out right.
- Listen for mispronounced clinical terms; rephrase the line if Kokoro mangles a word
  (e.g., spell it phonetically) rather than fighting the engine.

## Later
A cloud burst (Azure Neural / Fish Audio) can sit behind the same call for the 1–2
highest-emotion lines, gated by budget — the script/prosody stays identical.
