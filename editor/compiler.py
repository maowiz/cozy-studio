"""L3 — the compiler: a normalized EDL -> final.mp4.

This is the JSON->FFmpeg compiler the research (P5) says to build. It renders
faithfully what the EDL specifies; it does NOT make editorial decisions (that is
the brain's job, Phase D). All heavy lifting is FFmpeg; this just sequences it.

Pipeline per render:
  voice spine (concat narration)  -> defines master length T
  per-clip: trim -> fit canvas -> color look -> optional motion (zoompan/pan)
  video track: xfade chain (per-clip transitions)  -> fit to T
  audio: duck music under voice (sidechaincompress) + mix
  captions: transcribe voice -> ASS karaoke
  finalize: mux + burn captions LAST + two-pass loudnorm
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from . import looks
from .captions import FONTS_DIR, build_ass_karaoke, transcribe_words
from .ffmpeg_runner import duration, run

# ---------- video: per-clip scene build -------------------------------------


def _motion_vf(motion: dict | None, w: int, h: int, fps: int, length: float) -> list[str]:
    if not motion or motion.get("type") in (None, "none"):
        return []
    amt = float(motion.get("amount", 0.12))
    n = max(1, int(round(length * fps)))
    if motion["type"] in ("push_in", "pull_out"):
        # Pre-scale 2x to kill zoompan jitter; deterministic on-frame ramp.
        inc = amt / n
        if motion["type"] == "push_in":
            z = f"min(1.0+{inc:.6f}*on,{1.0+amt:.4f})"
        else:
            z = f"max({1.0+amt:.4f}-{inc:.6f}*on,1.0)"
        return [f"scale={w*2}:{h*2}",
                f"zoompan=z='{z}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={w}x{h}:fps={fps}"]
    if motion["type"] in ("pan_up", "pan_down"):
        over = 1.0 + amt
        sh = int(h * over)
        if motion["type"] == "pan_up":
            y = f"(ih-{h})*(1-t/{max(length,0.1):.3f})"
        else:
            y = f"(ih-{h})*(t/{max(length,0.1):.3f})"
        return [f"scale={w}:{sh}", f"crop={w}:{h}:0:'{y}'"]
    return []


def _title_vf(title: str | None, w: int, h: int) -> list[str]:
    """Burn an on-screen headline (the scene's KEY FACT) in Anton, upper third,
    white with a heavy black border — the info layer AI video can't render.
    Text is sanitized for ffmpeg drawtext (quotes/colons/backslashes stripped)."""
    if not title:
        return []
    safe = "".join(c for c in title if c not in "\\'\":;%").strip().upper()
    if not safe:
        return []
    font = (FONTS_DIR / "Anton-Regular.ttf").resolve()
    fontfile = str(font).replace("\\", "/").replace(":", r"\:")
    size = max(40, int(h * 0.055))
    return [f"drawtext=fontfile='{fontfile}':text='{safe}':fontcolor=white"
            f":fontsize={size}:borderw={max(4, size // 12)}:bordercolor=black"
            f":x=(w-text_w)/2:y=h*0.14"]


def build_scene(src: str, in_t: float, length: float, grade: str | None,
                motion: dict | None, w: int, h: int, fps: int, out: Path,
                title: str | None = None) -> None:
    """Render one scene clip of exactly `length` seconds on the output timeline.

    A VIDEO clip shorter than `length` is stretched (slow-mo, capped) then last-frame
    held, so the visual always covers its narration (sync preserved). A STILL IMAGE
    is looped to `length` and animated with the requested motion (Ken-Burns) so a
    generated frame becomes a live, drifting scene. An optional `title` headline is
    burned in the upper third (the scene's key fact, on screen not just spoken).
    """
    is_img = Path(src).suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    vf: list[str] = []
    fill = False
    if not is_img:
        avail = max(0.05, duration(src) - in_t)
        fill = length > avail + 0.05
        if fill:
            vf.append(f"setpts={min(length / avail, 2.5):.5f}*PTS")   # slow the source to fill
    vf += [
        f"scale={w}:{h}:force_original_aspect_ratio=decrease",
        f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black",
        f"fps={fps}",
    ]
    # Stills get a gentle default push-in if no motion specified — so they feel alive.
    mo = motion if motion is not None else ({"type": "push_in", "amount": 0.10} if is_img else None)
    vf += _motion_vf(mo, w, h, fps, length)
    look = looks.wrap_look(looks.resolve_look(grade))
    if look:
        vf.append(look)
    if fill:
        reached = avail * min(length / avail, 2.5)
        if reached < length - 0.05:                   # slow-mo capped: hold last frame
            vf.append(f"tpad=stop_mode=clone:stop_duration={length - reached:.3f}")
    vf += _title_vf(title, w, h)
    vf += ["setsar=1"]
    if is_img:
        in_args = ["-loop", "1", "-framerate", str(fps), "-i", src]
    else:
        in_args = ["-ss", f"{in_t:.3f}", "-t", f"{(avail if fill else length):.3f}", "-i", src]
    run(["-y", *in_args, "-vf", ",".join(vf), "-an", "-t", f"{length:.3f}",
         "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", str(out)], quiet=True)


def build_video_track(scenes: list[tuple[Path, dict | None]], fps: int, out: Path) -> None:
    """xfade-chain the scene clips. scenes[i] = (path, transition_into_this_clip)."""
    if len(scenes) == 1:
        run(["-y", "-i", str(scenes[0][0]), "-c", "copy", str(out)], quiet=True)
        return
    durs = [duration(p) for p, _ in scenes]
    inputs: list[str] = []
    for p, _ in scenes:
        inputs += ["-i", str(p)]
    # Smoothstep-eased crossfade (cubic ease-in-out) via xfade's custom expr —
    # premium, non-linear dissolve on STOCK ffmpeg (no custom build); stateless
    # so it stays multi-threaded. Applied to fade/dissolve unless easing:false.
    SMOOTH = "A+(B-A)*(P*P*(3-2*P))"
    parts: list[str] = []
    prev = "[0:v]"
    running = durs[0]
    for i in range(1, len(scenes)):
        tr = scenes[i][1] or {"type": "fade", "dur": 0.3}
        ttype = tr.get("type", "fade")
        if ttype == "none":
            ttype, d = "fade", 1.0 / fps        # imperceptible = hard cut
        else:
            d = float(tr.get("dur", 0.3))
        d = min(d, durs[i] / 2, durs[i - 1] / 2)
        off = max(0.0, running - d)
        label = f"[vx{i}]"
        eased = tr.get("easing", True) and ttype in ("fade", "dissolve")
        spec = (f"transition=custom:expr='{SMOOTH}'" if eased else f"transition={ttype}")
        parts.append(f"{prev}[{i}:v]xfade={spec}:duration={d:.3f}:offset={off:.3f}{label}")
        prev = label
        running += durs[i] - d
    run(["-y", *inputs, "-filter_complex", ";".join(parts), "-map", prev,
         "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", str(out)], quiet=True)


def fit_video(track: Path, target: float, out: Path) -> None:
    v = duration(track)
    if abs(v - target) < 0.05:
        run(["-y", "-i", str(track), "-c", "copy", str(out)], quiet=True)
    elif v < target:
        run(["-y", "-i", str(track), "-vf", f"tpad=stop_mode=clone:stop_duration={target - v:.3f}",
             "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p", str(out)], quiet=True)
    else:
        run(["-y", "-i", str(track), "-t", f"{target:.3f}", "-c", "copy", str(out)], quiet=True)


# ---------- audio: voice spine + ducked music --------------------------------


def build_voice(segments: list[dict], sources: dict, out: Path) -> None:
    if not segments:
        raise ValueError("EDL has no `audio` segments — the voice spine is required for v1.")
    inputs: list[str] = []
    pre: list[str] = []
    for i, seg in enumerate(segments):
        inputs += ["-i", sources[seg["source"]]["path"]]
        trim = f"atrim=start={seg.get('in', 0)}"
        if seg.get("out"):
            trim += f":end={seg['out']}"
        gain = f",volume={seg['gain_db']}dB" if seg.get("gain_db") else ""
        pre.append(f"[{i}:a]{trim},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo{gain}[a{i}]")
    concat_in = "".join(f"[a{i}]" for i in range(len(segments)))
    fc = ";".join(pre) + f";{concat_in}concat=n={len(segments)}:v=0:a=1[out]"
    run(["-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-ac", "2", "-ar", "48000", str(out)], quiet=True)


def build_sfx_bed(sfx: list[dict], sources: dict, target: float, out: Path) -> None:
    """One full-length bed with each one-shot SFX placed at its `at` time (NOT ducked)."""
    inputs = ["-t", f"{target:.3f}", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    parts = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo[base]"]
    labels = ["[base]"]
    for j, s in enumerate(sfx):
        inputs += ["-i", sources[s["source"]]["path"]]
        at_ms = max(0, int(float(s.get("at", 0)) * 1000))
        g = s.get("gain_db", -8)
        parts.append(f"[{j + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                     f"adelay={at_ms}|{at_ms},volume={g}dB[s{j}]")
        labels.append(f"[s{j}]")
    fc = ";".join(parts) + f";{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0[a]"
    run(["-y", *inputs, "-filter_complex", fc, "-map", "[a]", "-t", f"{target:.3f}",
         "-ac", "2", "-ar", "48000", str(out)], quiet=True)


def _music_vol_frag(g: float, arc: dict | None) -> str:
    """The music volume filter — flat gain, or an arc-aware swell that lifts the bed
    into the hopeful turn (research: 'swell apex on the turn'). Returns a `volume=...`
    fragment. The expr is single-quoted so its commas don't split the filtergraph."""
    if not arc:
        return f"volume={g}dB"
    T0 = float(arc["turn_t"])
    R = float(arc.get("ramp", 1.5))
    q = 10 ** ((g + float(arc.get("quiet_delta", -3))) / 20.0)   # quieter before the turn
    Q = 10 ** ((g + float(arc.get("loud_delta", 2))) / 20.0)     # fuller after the turn
    expr = f"if(lt(t,{T0:.3f}),{q:.5f},if(lt(t,{T0 + R:.3f}),{q:.5f}+({Q:.5f}-{q:.5f})*(t-{T0:.3f})/{R:.3f},{Q:.5f}))"
    return f"volume='{expr}':eval=frame"


def mix_audio(voice: Path, music: dict | None, sources: dict, target: float, out: Path,
              sfx_bed: Path | None = None, arc: dict | None = None) -> None:
    """Mix voice + (ducked, optionally arc-swelled) music + (non-ducked) SFX bed.
    Voice is split so it can be both a mix input and the sidechain key without
    re-using a filter pad."""
    has_music = bool(music)
    need_key = bool(music and music.get("duck", True))
    if not has_music and not sfx_bed:
        run(["-y", "-i", str(voice), "-t", f"{target:.3f}", "-ac", "2", "-ar", "48000", str(out)], quiet=True)
        return

    inputs = ["-i", str(voice)]
    parts: list[str] = []
    if need_key:
        parts.append("[0:a]asplit=2[vmix][vkey]")
        vmix, vkey = "[vmix]", "[vkey]"
    else:
        vmix, vkey = "[0:a]", None
    mixl = [vmix]
    idx = 1

    if has_music:
        inputs += ["-stream_loop", "-1", "-i", sources[music["source"]]["path"]]
        g = music.get("gain_db", -18)
        volf = _music_vol_frag(g, arc)
        if need_key:
            parts.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,{volf}[m]")
            parts.append(f"[m]{vkey}sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[mx]")
        else:
            parts.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,{volf}[mx]")
        mixl.append("[mx]")
        idx += 1

    if sfx_bed:
        inputs += ["-i", str(sfx_bed)]
        parts.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo[sb]")
        mixl.append("[sb]")
        idx += 1

    fc = ";".join(parts) + f";{''.join(mixl)}amix=inputs={len(mixl)}:duration=first:normalize=0[a]"
    run(["-y", *inputs, "-filter_complex", fc, "-map", "[a]", "-t", f"{target:.3f}",
         "-ac", "2", "-ar", "48000", str(out)], quiet=True)


# ---------- loudness + finalize ----------------------------------------------


def _loudnorm(src: Path, dst: Path, I: float, TP: float, LRA: float) -> None:
    """Two-pass EBU R128 loudnorm (research P7: accurate, repeatable)."""
    measure = run(["-i", str(src), "-af",
                   f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json", "-vn", "-f", "null", "-"], quiet=True)
    a, b = measure.rfind("{"), measure.rfind("}")
    data = {}
    if a != -1 and b > a:
        try:
            data = json.loads(measure[a:b + 1])
        except json.JSONDecodeError:
            data = {}
    af = f"loudnorm=I={I}:TP={TP}:LRA={LRA}"
    if {"input_i", "input_tp", "input_lra", "input_thresh", "target_offset"} <= set(data):
        af += (f":measured_I={data['input_i']}:measured_TP={data['input_tp']}"
               f":measured_LRA={data['input_lra']}:measured_thresh={data['input_thresh']}"
               f":offset={data['target_offset']}:linear=true")
    run(["-y", "-i", str(src), "-c:v", "copy", "-af", af,
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(dst)], quiet=True)


def _esc(p: Path) -> str:
    return str(p.resolve()).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")


def _finish_vf(finish: dict | None) -> str:
    """The master finishing chain (research P8/blueprint): work in float, deband flat
    2D gradients, restrained sharpen + palette LUT, then fine temporal grain + a gentle
    vignette. '95% of the pro jump' on already-stylized art, deterministic and CPU-cheap.
    Returns a comma-joined -vf fragment, or '' when disabled. Applied to the picture
    BEFORE captions so text stays crisp on top.
    """
    if not finish or not finish.get("enabled", True):
        return ""
    parts = ["format=gbrpf32le"]
    if finish.get("deband", True):
        parts.append("gradfun=strength=0.7:radius=16")
    if finish.get("lut"):
        parts.append(f"lut3d=file='{_esc(Path(finish['lut']))}'")
    s = float(finish.get("sharpen", 0.4) or 0)
    if s > 0:
        parts.append(f"unsharp=5:5:{s:.2f}:5:5:0.0")
    parts.append("format=yuv420p")
    v = float(finish.get("vignette", 0.5) or 0)
    if v > 0:
        parts.append("vignette=PI/6")
    g = int(finish.get("grain", 6) or 0)
    if g > 0:
        parts.append(f"noise=alls={g}:allf=t+u")
    return ",".join(parts)


def finalize(video: Path, audio: Path, ass: Path | None, out: Path, crf: int, preset: str,
             loud: dict | bool, finish: dict | None = None) -> None:
    stage = out.with_suffix(".mux.mp4") if loud else out
    chain: list[str] = []
    fin = _finish_vf(finish)
    if fin:
        chain.append(fin)
    if ass and ass.exists():
        chain.append(f"ass='{_esc(ass)}':fontsdir='{_esc(FONTS_DIR)}'")

    if chain:
        fc = "[0:v]" + ",".join(chain) + "[v]"
        run(["-y", "-i", str(video), "-i", str(audio), "-filter_complex", fc,
             "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
             "-movflags", "+faststart", "-shortest", str(stage)], quiet=True)
    else:
        run(["-y", "-i", str(video), "-i", str(audio), "-map", "0:v", "-map", "1:a",
             "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(stage)], quiet=True)
    if loud:
        L = loud if isinstance(loud, dict) else {}
        _loudnorm(stage, out, L.get("I", -14), L.get("TP", -1), L.get("LRA", 11))
        stage.unlink(missing_ok=True)


# ---------- top level --------------------------------------------------------


def compile_edl(edl: dict, out_path: Path) -> dict:
    """Render a NORMALIZED edl to out_path. Returns a small render report."""
    w, h = edl["_canvas"]
    fps = edl["meta"]["fps"]
    sources = edl["sources"]
    report: dict = {"canvas": [w, h], "fps": fps, "scenes": len(edl["video"])}

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)

        # 1. Voice spine = master timeline
        voice = work / "voice.wav"
        build_voice(edl["audio"], sources, voice)
        T = duration(voice)
        report["voice_s"] = round(T, 2)

        # 2. Per-clip scenes (trim + canvas + look + motion)
        scenes: list[tuple[Path, dict | None]] = []
        for i, clip in enumerate(edl["video"]):
            src = sources[clip["source"]]["path"]
            in_t = float(clip.get("in", 0.0))
            length = float(clip["out"] - in_t) if clip.get("out") is not None else (duration(src) - in_t)
            sp = work / f"scene_{i:02d}.mp4"
            build_scene(src, in_t, length, clip.get("grade"), clip.get("motion"), w, h, fps, sp,
                        title=clip.get("title"))
            scenes.append((sp, clip.get("transition")))

        # 3. Video track (transitions) -> fit to voice
        track = work / "track.mp4"
        build_video_track(scenes, fps, track)
        vfit = work / "vfit.mp4"
        fit_video(track, T, vfit)

        # 4. Audio mix: voice + ducked (arc-swelled) music + (non-ducked) SFX bed
        sfx_bed = None
        if edl.get("sfx"):
            sfx_bed = work / "sfx_bed.wav"
            build_sfx_bed(edl["sfx"], sources, T, sfx_bed)
            report["sfx"] = len(edl["sfx"])
        # music arc: swell the bed into the first warm/hopeful beat (default on with music)
        arc = None
        music = edl.get("music")
        if music and music.get("arc", True):
            starts, acc = [], 0.0
            for seg in edl["audio"]:
                starts.append(acc)
                acc += duration(sources[seg["source"]]["path"])
            turn_t = next((starts[i] for i, c in enumerate(edl["video"])
                           if c.get("grade") == "warm_hopeful" and i < len(starts)), None)
            if turn_t is None:
                turn_t = 0.6 * T
            arc = {"turn_t": round(min(turn_t, max(T - 1.5, 0)), 3), "ramp": 1.5}
            report["music_arc"] = f"swell@{arc['turn_t']}s"
        amix = work / "amix.wav"
        mix_audio(voice, music, sources, T, amix, sfx_bed=sfx_bed, arc=arc)

        # 5. Captions from voice
        ass = None
        caps = edl.get("captions", {})
        if caps.get("style", "karaoke") != "none":
            words = transcribe_words(voice, caps.get("model", "base"))
            if caps.get("style") == "karaoke":
                ass = work / "caps.ass"
                report["caption_cues"] = build_ass_karaoke(words, ass, w, h)

        # 6. Finalize (master finishing chain -> captions -> loudnorm)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        finalize(vfit, amix, ass, out_path, edl["output"]["crf"], edl["output"]["preset"],
                 edl.get("loudnorm", False), finish=edl.get("finish"))
        if edl.get("finish", {}).get("enabled", True) if isinstance(edl.get("finish"), dict) else False:
            report["finish"] = "on"

    report["output"] = str(out_path)
    report["duration_s"] = round(duration(out_path), 2)
    return report
