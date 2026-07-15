"""Editor-OS CLI — validate or render an EDL.

    python edit.py validate path/to/edl.json
    python edit.py render   path/to/edl.json -o out/final.mp4

The brain (later) emits the EDL; this renders it. Run from the editor-os dir.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from editor import edl as edl_mod
from editor.compiler import compile_edl
from editor.ffmpeg_runner import TOOLS


def _load_norm(path: Path, check_files: bool = True) -> dict:
    raw = edl_mod.load(path)
    edl_mod.validate(raw, base_dir=path.resolve().parent, check_files=check_files)
    return edl_mod.normalize(raw, base_dir=path.resolve().parent)


def cmd_validate(args) -> int:
    path = Path(args.edl)
    try:
        _load_norm(path, check_files=not args.no_files)
    except edl_mod.EDLError as e:
        print("INVALID EDL:")
        for p in e.problems:
            print(f"  - {p}")
        return 1
    print(f"OK — {path.name} is a valid EDL.")
    return 0


def cmd_render(args) -> int:
    TOOLS.check()
    path = Path(args.edl)
    norm = _load_norm(path)
    out = Path(args.output).resolve()
    print(f"rendering {path.name} -> {out.name}  ({norm['meta'].get('aspect')} @ {norm['meta']['fps']}fps)")
    report = compile_edl(norm, out)
    print("\ndone:")
    for k, v in report.items():
        print(f"  {k}: {v}")
    return 0


def cmd_qc(args) -> int:
    from editor.qc import qc_video
    import json
    r = qc_video(args.video)
    print(f"VERDICT: {r['verdict']}")
    print("scorecard:", json.dumps(r["scorecard"]))
    for i in r["issues"]:
        print(f"  [{i['severity']}] {i['check']}: {i['detail']}  -> {i['fix']}")
    if not r["issues"]:
        print("  (no issues)")
    return 0 if r["verdict"] != "REROLL" else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Editor-OS — render an EDL to video")
    sub = ap.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("validate", help="Validate an EDL")
    v.add_argument("edl")
    v.add_argument("--no-files", action="store_true", help="Skip source-file existence checks")
    v.set_defaults(func=cmd_validate)

    r = sub.add_parser("render", help="Render an EDL to MP4")
    r.add_argument("edl")
    r.add_argument("-o", "--output", required=True)
    r.set_defaults(func=cmd_render)

    q = sub.add_parser("qc", help="Run the QC battery on a rendered video")
    q.add_argument("video")
    q.set_defaults(func=cmd_qc)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
