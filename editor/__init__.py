"""Editor-OS — an agent-driven video editing engine.

Layers (see the locked architecture):
  L0  edl.py        — the EDL contract (load / validate / normalize)
  L1  ffmpeg_runner — the FFmpeg engine (JSON/argv runner, probe)
  L2  (analysis adapters — transcribe/scene/silence: added next)
  L3  compiler.py   — EDL -> final.mp4 (cut, transition, motion, color, captions, audio)
       looks.py, captions.py — render helpers
The editorial brain (L6) sits above this and emits EDLs; this package renders them.
"""

__version__ = "0.1.0"
