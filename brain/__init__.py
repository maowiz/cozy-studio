"""L6 — the editorial brain (v1).

Turns raw assets + a one-line brief into an EDL the compiler renders:
  ingest (order + pair) -> transcribe narration -> mood per scene -> grade/
  transition/motion choices -> emit EDL.

v1 is deterministic (lexicon mood, ordered 1:1 pairing) so it runs offline and
repeatably; the EDL it emits is fully editable. A stronger version swaps the
lexicon for an LLM mood/intent pass and adds vision clip<->line matching (L5).
"""

__all__ = ["ingest", "mood", "planner"]
