"""produce.py — the Cozy Studio one-command driver.

Takes a SCRIPT (the EDL-native beat array that Claude writes via the `scriptwright`
skill) + a folder of clips, and runs the whole back half end-to-end:

    auto-voice (Kokoro)  ->  pair clips to beats  ->  assemble the EDL
    ->  render (editor-os: finishing chain, eased transitions, music swell,
        slow-fill, karaoke, -14 LUFS)  ->  QC gate  ->  report.

    python produce.py --beats script.json --clips <dir> -o runs/<slug>/final.mp4
    python produce.py --beats script.json --clips <dir> -o ... --music bed.mp3 --captions karaoke

Claude owns the creative step (writing `script.json`); this owns the mechanical
pipeline. The emitted EDL is the editable artifact — tweak it and `edit.py render`.

script.json (from scriptwright):
    { "beats": [ { "narration_text": "...", "beat_role": "hook|tension|turn|payoff|cta",
                   "emotion_tag": "cool_sad|neutral|neutral_punch|warm_hopeful",
                   "visual_note": "..." }, ... ] }
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from brain import ingest
from editor import edl as edl_mod
from editor.edl import ASPECTS
from editor.compiler import compile_edl
from editor.ffmpeg_runner import TOOLS, duration, has_usable_audio, extract_frame
from editor.qc import qc_video
from studio import image_gen, voice_kokoro

LOOKS = {"cool_sad", "neutral", "neutral_punch", "warm_hopeful", "none"}
XDUR = 0.3


def _grade(beat: dict) -> str:
    g = (beat.get("emotion_tag") or "neutral").strip()
    return g if g in LOOKS else "neutral"


def _transition(i: int, beat: dict, last: int) -> dict | None:
    """Scene 1 = no transition; the turn dips to black; the resolution gets a longer
    dissolve; everything else is an eased fade."""
    if i == 0:
        return None
    if beat.get("beat_role") == "turn":
        return {"type": "fadeblack", "dur": 0.4}
    if i == last:
        return {"type": "dissolve", "dur": 0.5}
    return {"type": "fade", "dur": XDUR}


def main() -> int:
    ap = argparse.ArgumentParser(description="Cozy Studio — script + clips -> finished Short")
    ap.add_argument("--beats", required=True, help="script.json (beat array from scriptwright)")
    ap.add_argument("--clips", default=None, help="Folder of visual clips (paired in order)")
    ap.add_argument("--generate", action="store_true", help="Generate visuals (one cozy still per beat, keyless)")
    ap.add_argument("--t2v-generate", action="store_true",
                     help="Generate REAL video per beat via a t2v API (needs FAL_KEY set). "
                          "Fully automatic, loops over every beat. No key -> use "
                          "`studio.t2v_prompts` for the manual copy-paste bridge instead.")
    ap.add_argument("--t2v-model", default=None, help="Override the t2v model slug (see studio/t2v_api.py)")
    ap.add_argument("--seed", type=int, default=42, help="Image-gen seed base (per-video coherence)")
    ap.add_argument("-o", "--output", required=True, help="Output .mp4 (a runs/<slug>/ dir is used around it)")
    ap.add_argument("--music", default=None, help="Music bed file (else a cozy bed is auto-generated)")
    ap.add_argument("--no-music", action="store_true", help="No background music")
    ap.add_argument("--captions", default="karaoke", choices=["karaoke", "none"])
    ap.add_argument("--force-tts", action="store_true",
                     help="Always narrate with Kokoro even if clips carry audio "
                          "(e.g. Veo clips with crowd ambience) — use one narration "
                          "spine over the visuals instead of the clip's own sound.")
    ap.add_argument("--voice", default=voice_kokoro.DEFAULT_VOICE)
    ap.add_argument("--speed", type=float, default=0.95, help="Calm narration ~0.95")
    ap.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1", "4:5"])
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--target-seconds", type=float, default=None,
                     help="Hard length target (the user-specified video length). "
                          "Checked against the ACTUAL synthesized narration total "
                          "before rendering — not the scriptwright WPM estimate.")
    ap.add_argument("--tolerance", type=float, default=0.15,
                     help="Fractional slack around --target-seconds (default ±15%%)")
    args = ap.parse_args()

    TOOLS.check()
    out = Path(args.output).resolve()
    run_dir = out.parent
    vo_dir = run_dir / "vo"
    run_dir.mkdir(parents=True, exist_ok=True)

    script = json.loads(Path(args.beats).read_text(encoding="utf-8-sig"))
    beats = script.get("beats", [])
    # Full identity block preferred (character_sheet) — repeated verbatim per shot
    # for cross-clip consistency; short `character` string is the fallback.
    character = script.get("character_sheet") or script.get("character", "")
    if not beats:
        print("ERROR: no beats in script.json")
        return 1

    W, H = ASPECTS[args.aspect]
    if args.t2v_generate:
        from studio import t2v_api
        if not t2v_api.is_configured():
            print("ERROR: --t2v-generate needs FAL_KEY set (no key configured).\n"
                  "  Either set FAL_KEY, or drop --t2v-generate and use the manual bridge:\n"
                  "    python -m studio.t2v_prompts build <script> -o <dir>\n"
                  "  ...then --clips <the folder they hand back>.")
            return 1
        model = args.t2v_model or t2v_api.DEFAULT_MODEL
        print(f"generating {len(beats)} real video clip(s) via t2v API ({model})…")
        visuals = t2v_api.generate_for_beats(beats, run_dir / "t2v_clips", character=character,
                                             model=model, aspect=args.aspect)
        vkind = "video"
    elif args.generate:
        print(f"generating {len(beats)} cozy visual(s) (Pollinations, keyless)…")
        visuals = image_gen.generate_for_beats(beats, run_dir / "frames", seed_base=args.seed,
                                               w=W, h=H, character=character)
        vkind = "image"
    elif args.clips:
        visuals = ingest._find(Path(args.clips), ingest.VIDEO_EXT)
        vkind = "video"
    else:
        print("ERROR: pass --clips <dir>, --generate (free stills), or --t2v-generate (needs FAL_KEY)")
        return 1
    if not visuals:
        print("ERROR: no visuals (clips empty or generation failed)")
        return 1
    n = min(len(beats), len(visuals))
    if len(beats) != len(visuals):
        print(f"  ! {len(beats)} beats vs {len(visuals)} visuals — using first {n}")
    beats, visuals = beats[:n], visuals[:n]

    # 1. Decide narration per beat: reuse the clip's OWN audio if it already carries
    #    usable dialogue/narration (e.g. a t2v clip with native audio, or a user-supplied
    #    recording) — never TTS over real audio. Everything else gets Kokoro.
    builtin = [(not args.force_tts) and vkind == "video" and has_usable_audio(v) for v in visuals]
    tts_idx = [i for i in range(n) if not builtin[i]]
    if any(builtin):
        print(f"  {sum(builtin)}/{n} beat(s) have built-in clip audio — using it as narration")
    if tts_idx:
        print(f"voicing {len(tts_idx)} beat(s) with Kokoro ({args.voice}, speed {args.speed})…")
        tts_paths = {i: vo_dir / f"{i:02d}.wav" for i in tts_idx}
        voice_kokoro.synth_batch([(beats[i]["narration_text"], tts_paths[i]) for i in tts_idx],
                                 voice=args.voice, speed=args.speed)
    else:
        tts_paths = {}

    # 2. Assemble the EDL
    sources: dict = {}
    video: list[dict] = []
    audio: list[dict] = []
    beat_durs: list[float] = []
    last = n - 1
    for i, (beat, vis) in enumerate(zip(beats, visuals)):
        vid_id, aud_id = f"v{i+1}", f"a{i+1}"
        sources[vid_id] = {"path": str(vis), "kind": vkind}
        if builtin[i]:
            vo_dur = duration(vis)
            aud_source = vid_id            # pull audio straight off the video source
            narration = "built-in"
        else:
            vo_dur = duration(tts_paths[i])
            sources[aud_id] = {"path": str(tts_paths[i]), "kind": "audio"}
            aud_source = aud_id
            narration = "Kokoro"
        beat_durs.append(vo_dur)
        pad = XDUR if i > 0 else 0.0
        clip_entry: dict = {"source": vid_id, "in": 0, "out": round(vo_dur + pad, 3), "grade": _grade(beat)}
        if beat.get("onscreen_text"):
            clip_entry["title"] = beat["onscreen_text"]   # the key fact, burned on screen
        tr = _transition(i, beat, last)
        if tr:
            clip_entry["transition"] = tr
        video.append(clip_entry)
        audio.append({"source": aud_source})
        role = beat.get("beat_role", "")
        print(f"  scene {i+1}: {vo_dur:4.1f}s  {_grade(beat):<13} {role:<8} [{narration:<7}] \"{beat['narration_text'][:38]}\"")

    # length gate: check the ACTUAL synthesized/measured narration total against the
    # user's target BEFORE spending render time. scriptwright's target_seconds/WPM
    # estimate is a plan, not a guarantee — Kokoro pacing and built-in-audio clip
    # lengths are the ground truth, so this is where length is really enforced.
    total_vo = sum(beat_durs)
    if args.target_seconds:
        lo, hi = args.target_seconds * (1 - args.tolerance), args.target_seconds * (1 + args.tolerance)
        if not (lo <= total_vo <= hi):
            direction = "short — add/extend a beat" if total_vo < lo else "long — trim/cut a beat"
            print(f"\nLENGTH GATE FAILED: {total_vo:.1f}s vs target {args.target_seconds:.0f}s "
                  f"(allowed {lo:.1f}-{hi:.1f}s) — {direction}")
            for i, (beat, d) in enumerate(zip(beats, beat_durs)):
                print(f"    beat {i+1} ({d:4.1f}s): \"{beat['narration_text'][:60]}\"")
            print("Revise script.json and re-run — no render was spent.")
            return 3
        print(f"  length gate: {total_vo:.1f}s within target {args.target_seconds:.0f}s ±{args.tolerance*100:.0f}%")
    elif total_vo < 6:
        print(f"  ! pre-render: very short ({total_vo:.1f}s) — add beats?")
    elif total_vo > 100:
        print(f"  ! pre-render: long for a Short ({total_vo:.1f}s) — trim beats?")

    # Sync manifest + one frame per scene — makes the clip<->narration pairing
    # something Claude (or the user) can actually LOOK AT and verify before/after
    # rendering, not just trust because the positional order lined up. This is
    # what a human editor does by scrubbing the timeline; Claude does it by
    # reading these frames against the narration text (see the `brutal-review` skill).
    frames_dir = run_dir / "frames_preview"
    IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    manifest = []
    for i, (beat, vis) in enumerate(zip(beats, visuals)):
        frame_path = frames_dir / f"scene{i + 1:02d}.jpg"
        if Path(vis).suffix.lower() in IMG_EXT:
            frame_path.parent.mkdir(parents=True, exist_ok=True)
            frame_path.write_bytes(Path(vis).read_bytes())
        else:
            extract_frame(vis, frame_path, at=min(1.0, beat_durs[i] / 2))
        manifest.append({
            "scene": i + 1, "beat_role": beat.get("beat_role", ""),
            "emotion_tag": beat.get("emotion_tag", ""),
            "narration_text": beat["narration_text"],
            "visual_source": str(vis), "visual_kind": vkind,
            "narration_source": "built-in" if builtin[i] else "Kokoro",
            "duration_s": round(beat_durs[i], 2),
            "preview_frame": str(frame_path),
        })
    (run_dir / "sync_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"  sync manifest + {len(manifest)} preview frame(s) -> {run_dir / 'sync_manifest.json'}")

    edl: dict = {
        "version": 1,
        "meta": {"title": (beats[0].get("narration_text", "Untitled"))[:80], "aspect": args.aspect, "fps": args.fps},
        "sources": sources,
        "video": video,
        "audio": audio,
        "captions": {"style": args.captions},
        "output": {"crf": 19, "preset": "fast"},
    }
    music_path = None
    if args.music and Path(args.music).is_file():
        music_path = Path(args.music).resolve()
    elif not args.no_music:
        from studio.music_gen import synth_pad
        mood = "warm" if any(b.get("emotion_tag") == "warm_hopeful" for b in beats) else "calm"
        print(f"  auto-music: synthesizing a {mood} bed (~{total_vo:.0f}s)…")
        music_path = synth_pad(run_dir / "music_bed.wav", total_vo, mood=mood)
    if music_path:
        sources["m1"] = {"path": str(music_path), "kind": "audio"}
        edl["music"] = {"source": "m1", "gain_db": -18, "duck": True, "arc": True}

    edl_path = out.with_suffix(".edl.json")
    edl_path.write_text(json.dumps(edl, indent=2), encoding="utf-8")
    print(f"  EDL -> {edl_path}")

    # 3. Validate + render
    edl_mod.validate(edl, base_dir=run_dir, check_files=True)
    norm = edl_mod.normalize(edl, base_dir=run_dir)
    print("rendering…")
    report = compile_edl(norm, out)
    print(f"  rendered {report['duration_s']}s -> {out}")

    # 4. QC gate
    qc = qc_video(out)
    print(f"\nQC VERDICT: {qc['verdict']}")
    for issue in qc["issues"]:
        print(f"  [{issue['severity']}] {issue['check']}: {issue['detail']}  -> {issue['fix']}")
    (run_dir / "qc.json").write_text(json.dumps(qc, indent=2), encoding="utf-8")

    # 5. Publish package (titles, description, tags, cover frames) — upload-ready bundle
    from studio.publish import build_distribution
    dist = build_distribution(out, beats, run_dir)
    print(f"publish package: {len(dist['thumbnail']['frames'])} thumbnails, "
          f"{len(dist['tags'])} tags -> distribution.json")

    print(f"\ndone: {out}\n  EDL: {edl_path.name}  ·  QC: {qc['verdict']}  ·  publish: distribution.json")
    return 0 if qc["verdict"] != "REROLL" else 2


if __name__ == "__main__":
    sys.exit(main())
