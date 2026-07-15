"""Studio doctor: verify the local creator-studio toolchain.

Run from editor-os with the Python environment that owns the studio deps:

    E:/vedeo repo/video-use/.venv/Scripts/python.exe -m studio.doctor
    E:/vedeo repo/video-use/.venv/Scripts/python.exe -m studio.doctor --register-skills

The goal is to fail early with clear fixes instead of discovering missing
FFmpeg, Kokoro, Whisper, fonts, or Codex skill links during a render.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
VIDEO_USE = ROOT.parent / "video-use"
EDITOR_SKILLS = ROOT / "skills"
DEFAULT_CODEX_SKILLS = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "skills"
KOKORO_DIR = Path(os.environ.get("KOKORO_MODEL_DIR", r"E:/AI_Models/kokoro"))
RECOMMENDED_PYTHON = VIDEO_USE / ".venv" / "Scripts" / "python.exe"


@dataclass
class Check:
    name: str
    status: str
    detail: str
    fix: str = ""


def _run(argv: list[str], timeout: float = 20.0) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        return proc.returncode, (proc.stdout or "") + (proc.stderr or "")
    except FileNotFoundError:
        return 127, f"{argv[0]} not found"
    except subprocess.TimeoutExpired:
        return 124, f"{argv[0]} timed out"


def _first_line(text: str) -> str:
    return next((line.strip() for line in text.splitlines() if line.strip()), "")


def _has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def _sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def _skill_dirs() -> list[Path]:
    if not EDITOR_SKILLS.is_dir():
        return []
    return sorted(p for p in EDITOR_SKILLS.iterdir() if (p / "SKILL.md").is_file())


def _same_target(link: Path, target: Path) -> bool:
    try:
        return link.exists() and link.resolve().samefile(target.resolve())
    except Exception:
        return False


def _junction(link: Path, target: Path) -> tuple[bool, str]:
    if _same_target(link, target):
        return True, "already linked"
    if link.exists():
        return False, f"exists but points elsewhere: {link}"
    link.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(link), str(target)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode == 0:
        return True, "linked"
    return False, (proc.stdout + proc.stderr).strip()


def register_codex_skills(codex_skills: Path) -> list[Check]:
    checks: list[Check] = []

    if VIDEO_USE.is_dir() and (VIDEO_USE / "SKILL.md").is_file():
        ok, msg = _junction(codex_skills / "video-use", VIDEO_USE)
        checks.append(Check("codex skill: video-use", "ok" if ok else "warn", msg))
    else:
        checks.append(Check("codex skill: video-use", "fail", f"missing {VIDEO_USE / 'SKILL.md'}"))

    for skill in _skill_dirs():
        ok, msg = _junction(codex_skills / skill.name, skill)
        checks.append(Check(f"codex skill: {skill.name}", "ok" if ok else "warn", msg))

    return checks


def check_toolchain(codex_skills: Path) -> tuple[list[Check], dict]:
    checks: list[Check] = []
    lock: dict = {
        "root": str(ROOT),
        "video_use": str(VIDEO_USE),
        "python": {
            "executable": sys.executable,
            "version": sys.version.split()[0],
            "recommended": str(RECOMMENDED_PYTHON),
        },
        "platform": platform.platform(),
        "ffmpeg": {},
        "modules": {},
        "kokoro": {},
        "skills": {},
    }

    if Path(sys.executable).resolve() == RECOMMENDED_PYTHON.resolve():
        checks.append(Check("python env", "ok", str(sys.executable)))
    else:
        checks.append(
            Check(
                "python env",
                "warn",
                str(sys.executable),
                f"Use {RECOMMENDED_PYTHON} for full studio support.",
            )
        )

    for exe in ("ffmpeg", "ffprobe"):
        path = shutil.which(exe)
        if not path:
            checks.append(Check(exe, "fail", "not on PATH", "Install FFmpeg and add its bin folder to PATH."))
            continue
        code, out = _run([exe, "-version"])
        line = _first_line(out)
        lock["ffmpeg"][exe] = {"path": path, "version": line}
        checks.append(Check(exe, "ok" if code == 0 else "fail", f"{path} | {line}"))

    code, filters = _run(["ffmpeg", "-hide_banner", "-filters"], timeout=30)
    required_filters = [
        "ass",
        "loudnorm",
        "xfade",
        "sidechaincompress",
        "blackdetect",
        "freezedetect",
        "silencedetect",
    ]
    if code == 0:
        missing = [f for f in required_filters if f not in filters]
        checks.append(
            Check(
                "ffmpeg filters",
                "ok" if not missing else "fail",
                "all required filters present" if not missing else f"missing: {', '.join(missing)}",
            )
        )
        lock["ffmpeg"]["filters_checked"] = required_filters
    else:
        checks.append(Check("ffmpeg filters", "fail", _first_line(filters)))

    core_modules = {
        "jsonschema": "formal EDL schema validation",
        "PIL": "thumbnails and image helpers",
        "numpy": "image/audio helpers",
        "requests": "web/API asset helpers",
        "soundfile": "Kokoro WAV writing",
        "kokoro_onnx": "local voice generation",
        "faster_whisper": "local transcription and captions",
    }
    for mod, purpose in core_modules.items():
        present = _has_module(mod)
        lock["modules"][mod] = present
        checks.append(
            Check(
                f"python module: {mod}",
                "ok" if present else "fail",
                purpose if present else f"missing ({purpose})",
                f"Run uv sync or install deps in {VIDEO_USE}" if not present else "",
            )
        )

    kokoro_files = [KOKORO_DIR / "kokoro-v1.0.onnx", KOKORO_DIR / "voices-v1.0.bin"]
    for path in kokoro_files:
        if path.is_file():
            lock["kokoro"][path.name] = {"path": str(path), "bytes": path.stat().st_size}
            checks.append(Check(f"kokoro model: {path.name}", "ok", f"{path.stat().st_size} bytes"))
        else:
            checks.append(
                Check(
                    f"kokoro model: {path.name}",
                    "fail",
                    f"missing {path}",
                    "Set KOKORO_MODEL_DIR or download Kokoro files.",
                )
            )

    font = ROOT / "assets" / "fonts" / "Anton-Regular.ttf"
    checks.append(
        Check(
            "caption font: Anton",
            "ok" if font.is_file() else "fail",
            str(font),
            "Restore assets/fonts/Anton-Regular.ttf" if not font.is_file() else "",
        )
    )

    video_use_skill = codex_skills / "video-use"
    lock["skills"]["codex_skills_dir"] = str(codex_skills)
    checks.append(
        Check(
            "codex skill link: video-use",
            "ok" if _same_target(video_use_skill, VIDEO_USE) else "warn",
            str(video_use_skill),
            "Run doctor with --register-skills." if not _same_target(video_use_skill, VIDEO_USE) else "",
        )
    )

    linked = 0
    missing: list[str] = []
    for skill in _skill_dirs():
        if _same_target(codex_skills / skill.name, skill):
            linked += 1
        else:
            missing.append(skill.name)
    lock["skills"]["editor_os_total"] = len(_skill_dirs())
    lock["skills"]["editor_os_linked"] = linked
    checks.append(
        Check(
            "codex skill links: editor-os",
            "ok" if not missing else "warn",
            f"{linked}/{len(_skill_dirs())} linked" if missing else f"all {linked} linked",
            f"Run doctor with --register-skills. Missing: {', '.join(missing)}" if missing else "",
        )
    )

    return checks, lock


def write_lock(lock: dict, out_path: Path, deep_hash: bool = False) -> None:
    if deep_hash:
        for item in lock.get("kokoro", {}).values():
            p = Path(item["path"])
            if p.is_file():
                item["sha256"] = _sha256(p)
    out_path.write_text(json.dumps(lock, indent=2), encoding="utf-8")


def print_checks(checks: list[Check]) -> None:
    for check in checks:
        tag = {"ok": "OK", "warn": "WARN", "fail": "FAIL"}.get(check.status, check.status.upper())
        print(f"[{tag:<4}] {check.name}: {check.detail}")
        if check.fix:
            print(f"       fix: {check.fix}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify editor-os + video-use studio readiness")
    ap.add_argument("--register-skills", action="store_true", help="Create Codex skill junctions for video-use and editor-os skills")
    ap.add_argument("--codex-skills", type=Path, default=DEFAULT_CODEX_SKILLS, help="Codex skills directory")
    ap.add_argument("--no-lock", action="store_true", help="Do not write toolchain.lock.json")
    ap.add_argument("--deep-hash", action="store_true", help="Hash large model files in the lock file")
    args = ap.parse_args()

    all_checks: list[Check] = []
    if args.register_skills:
        all_checks.extend(register_codex_skills(args.codex_skills))

    checks, lock = check_toolchain(args.codex_skills)
    all_checks.extend(checks)

    if not args.no_lock:
        lock_path = ROOT / "toolchain.lock.json"
        write_lock(lock, lock_path, deep_hash=args.deep_hash)
        all_checks.append(Check("toolchain lock", "ok", str(lock_path)))

    print_checks(all_checks)

    if any(c.status == "fail" for c in all_checks):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
