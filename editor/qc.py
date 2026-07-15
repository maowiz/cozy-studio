"""L? — automated QC battery: a deterministic FFmpeg gate over a rendered video.

The blueprint's DETERMINISTIC-CRITIC rule: judge MEASURED numbers against
thresholds and emit PROMOTE / HOLD / REROLL with a concrete fix — never a
vibes-based pass. No ML, no LLM self-review (which provably degrades quality).

    python -m editor.qc out/final.mp4
    # or from edit.py:  python edit.py qc out/final.mp4
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from .ffmpeg_runner import probe, run

# Severity ranking for the final verdict.
_RANK = {"PROMOTE": 0, "HOLD": 1, "REROLL": 2}


def _measure_loudness(path: str) -> dict | None:
    err = run(["-i", path, "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
               "-vn", "-f", "null", "-"], quiet=True)
    a, b = err.rfind("{"), err.rfind("}")
    if a == -1 or b <= a:
        return None
    try:
        d = json.loads(err[a:b + 1])
        return {"I": float(d["input_i"]), "TP": float(d["input_tp"]), "LRA": float(d["input_lra"])}
    except Exception:
        return None


def _vf(path: str, vf: str) -> str:
    return run(["-i", path, "-vf", vf, "-an", "-f", "null", "-"], quiet=True)


def _af(path: str, af: str) -> str:
    return run(["-i", path, "-af", af, "-vn", "-f", "null", "-"], quiet=True)


def qc_video(path: str | Path, *, expect_w: int = 1080, expect_h: int = 1920) -> dict:
    """Run the battery. Returns {verdict, scorecard, issues:[{check,detail,severity,fix}]}."""
    path = str(path)
    issues: list[dict] = []
    sc: dict = {}

    def flag(check: str, severity: str, detail: str, fix: str) -> None:
        issues.append({"check": check, "severity": severity, "detail": detail, "fix": fix})

    info = probe(path)
    vs = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a_streams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    fmt_dur = float(info.get("format", {}).get("duration", 0) or 0)

    # --- format / dimensions ---
    if vs:
        w, h = int(vs["width"]), int(vs["height"])
        sc["dims"] = [w, h]
        if (w, h) != (expect_w, expect_h):
            flag("dimensions", "HOLD", f"{w}x{h} != {expect_w}x{expect_h}", "re-render at target aspect")
        v_dur = float(vs.get("duration") or fmt_dur)
    else:
        flag("video", "REROLL", "no video stream", "render failed")
        v_dur = fmt_dur
    sc["fps"] = vs.get("r_frame_rate") if vs else None
    a_dur = float(a_streams[0].get("duration") or fmt_dur) if a_streams else 0.0
    sc["v_dur"], sc["a_dur"] = round(v_dur, 2), round(a_dur, 2)
    if not a_streams:
        flag("audio", "REROLL", "no audio stream", "render failed")
    elif abs(v_dur - a_dur) > 0.3:
        flag("sync", "REROLL", f"A/V duration diff {abs(v_dur - a_dur):.2f}s", "fix slow-fill / fit-to-voice")

    # --- loudness (audio weighted heavily per 2026 VQualA) ---
    L = _measure_loudness(path)
    sc["loudness"] = {k: round(v, 1) for k, v in L.items()} if L else None
    if L:
        if abs(L["I"] + 14) > 2.0:
            flag("loudness", "REROLL", f"I={L['I']:.1f} LUFS far from -14", "check loudnorm two-pass")
        elif abs(L["I"] + 14) > 1.0:
            flag("loudness", "HOLD", f"I={L['I']:.1f} LUFS off target", "minor loudness drift")
        if L["TP"] > -0.5:
            flag("truepeak", "HOLD", f"TP={L['TP']:.1f} dBTP > -1", "raise limiter; clipping risk on re-encode")

    # --- black frames (brief fadeblack transitions are fine; long black is not) ---
    blacks = re.findall(r"black_start:(\d+\.?\d*) black_end:(\d+\.?\d*)", _vf(path, "blackdetect=d=0.5:pic_th=0.98"))
    tot_black = sum(float(e) - float(s) for s, e in blacks)
    sc["black_segs"], sc["black_s"] = len(blacks), round(tot_black, 2)
    if tot_black > 1.2:
        flag("black", "HOLD", f"{tot_black:.1f}s total black", "unexpected black beyond transitions")

    # --- freezes (slow-fill holds are intentional; very long static is not) ---
    freezes = re.findall(r"freeze_start: ?(\d+\.?\d*)", _vf(path, "freezedetect=n=-60dB:d=3"))
    sc["freezes_gt3s"] = len(freezes)
    if freezes:
        flag("freeze", "HOLD", f"{len(freezes)} freeze(s) >3s", "add gentle motion or trim the hold")

    # --- dead air ---
    sils = [float(x) for x in re.findall(r"silence_duration: (\d+\.?\d*)", _af(path, "silencedetect=n=-40dB:d=1.5"))]
    sc["silences_gt1_5s"], sc["silence_s"] = len(sils), round(sum(sils), 2)
    if any(x > 2.5 for x in sils):
        flag("silence", "HOLD", f"dead air up to {max(sils):.1f}s", "tighten narration gap / trim")

    verdict = max((i["severity"] for i in issues), key=lambda s: _RANK[s], default="PROMOTE")
    return {"verdict": verdict, "scorecard": sc, "issues": issues}


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: python -m editor.qc <video.mp4>")
        return 2
    r = qc_video(sys.argv[1])
    print(f"VERDICT: {r['verdict']}")
    print("scorecard:", json.dumps(r["scorecard"], indent=2))
    if r["issues"]:
        print("issues:")
        for i in r["issues"]:
            print(f"  [{i['severity']}] {i['check']}: {i['detail']}  -> {i['fix']}")
    else:
        print("issues: none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
