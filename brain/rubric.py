"""Deterministic tally for the ideation stage's proposer/critic panel.

Research finding this implements (SIGDIAL 2025, "Exploring Design of Multi-Agent
LLM Dialogues for Research Ideation"): naive "agents discuss until they agree"
deliberation is unreliable — it loses facts across rounds and produces artificial
consensus that masks real disagreement. The safeguard is structural: critics score
INDEPENDENTLY against a fixed rubric (never see each other's scores, never
negotiate), and a plain deterministic function tallies the numbers. Same
philosophy as `editor/qc.py`'s PROMOTE/HOLD/REROLL gate — judge measured values,
not vibes.

The winner is picked purely by PREDICTED PERFORMANCE — no separate safety veto,
no disqualification gate. `view_potential` is defined as a REALISTIC forecast
that already prices in takedown/demonetization/shadowban risk (a removed video's
real long-run view count is ~0, so an accurate max-views prediction already
discounts for that on its own) — so the ranking optimizes for actual views, full
stop, without a bolted-on separate criterion overriding it.

Data contract:
  proposal  = {"id": str, "angle": str, "hook_variant": str, "one_liner": str, "rationale": str}
  critique  = {"proposal_id": str, "critic": str,
               "scores": {"hook": 0-5, "novelty": 0-5, "view_potential": 0-5, "feasibility": 0-5},
               "notes": str}
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCORE_DIMENSIONS = ("hook", "novelty", "view_potential", "feasibility")
DEFAULT_WEIGHTS = {"hook": 1.25, "view_potential": 1.5, "novelty": 1.0, "feasibility": 0.5}


def tally(proposals: list[dict], critiques: list[dict], weights: dict | None = None) -> dict:
    """Average each proposal's per-dimension scores across critics and rank by
    predicted performance. No gate, no disqualification — every proposal that
    got critiqued is ranked."""
    w = weights or DEFAULT_WEIGHTS
    by_proposal: dict[str, list[dict]] = {}
    for c in critiques:
        by_proposal.setdefault(c["proposal_id"], []).append(c)

    ranked: list[dict] = []
    for p in proposals:
        cs = by_proposal.get(p["id"], [])
        if not cs:
            continue
        avg = {d: sum(c["scores"].get(d, 0) for c in cs) / len(cs) for d in SCORE_DIMENSIONS}
        weighted_total = round(sum(avg[d] * w.get(d, 1.0) for d in SCORE_DIMENSIONS), 3)
        ranked.append({
            "id": p["id"], "angle": p.get("angle", ""), "one_liner": p.get("one_liner", ""),
            "avg_scores": {d: round(avg[d], 2) for d in SCORE_DIMENSIONS},
            "weighted_total": weighted_total,
            "n_critics": len(cs),
            "notes": [c["notes"] for c in cs if c.get("notes")],
        })

    ranked.sort(key=lambda r: r["weighted_total"], reverse=True)
    return {"ranked": ranked, "winner": ranked[0] if ranked else None}


def main() -> int:
    ap = argparse.ArgumentParser(description="Tally an ideation proposer/critic panel")
    ap.add_argument("panel_json", help='JSON file: {"proposals": [...], "critiques": [...]}')
    args = ap.parse_args()

    data = json.loads(Path(args.panel_json).read_text(encoding="utf-8-sig"))
    result = tally(data["proposals"], data["critiques"])
    print(json.dumps(result, indent=2))
    if not result["winner"]:
        print("\nNo proposals to rank.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
