"""flow_operator.py — drive Google Flow through the Kimi WebBridge browser daemon
to generate + download t2v clips, with NO API key. This is the deterministic
"code owns control" layer for the autonomous no-API loop:

    scriptwright/t2v_prompts  ->  flow_operator (generate+download each beat)
    ->  produce.py --clips (built-in-audio detection uses Flow's native audio)

It encodes the two quirks that otherwise waste an hour every run (verified 2026-07-03):
  1. Flow's prompt box is a [contenteditable], NOT a <textarea> (querySelector
     'textarea' hits a HIDDEN recaptcha field). A plain value-set leaves Flow's
     editor state empty -> "Prompt must be provided". FIX: focus it, then insert
     via CDP Input.insertText so a real input event fires.
  2. The card Download menu is hover-gated and flaky. RELIABLE path: trusted
     CDP-click the always-visible play button (coords computed from the DOM at
     runtime, not hardcoded) -> detail view -> click the persistent top-bar
     Download button (found by text, not coords).

Usage:
    # one clip:
    python -m studio.flow_operator once "a cozy 2d kitten asleep in a blue blanket" \
        -o runs/x/clips/beat01.mp4

    # a whole video from a t2v manifest (built by `t2v_prompts build`):
    python -m studio.flow_operator batch runs/x/t2v_manifest.json -o runs/x/clips

Requires the Kimi WebBridge daemon running (127.0.0.1:10086) and the user logged
into Flow in the paired browser. All actions are logged; stops on the documented
stop conditions rather than guessing.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
import urllib.request
from pathlib import Path

DAEMON = "http://127.0.0.1:10086/command"
FLOW_URL = "https://labs.google/fx/tools/flow"
SESSION = "flow-auto"
DOWNLOADS = Path.home() / "Downloads"
POLL_EVERY = 8.0
POLL_MAX_S = 360.0


class FlowError(RuntimeError):
    pass


# ---------- daemon transport (urllib — handles UTF-8, no curl temp files) ------

def cmd(action: str, args: dict, session: str = SESSION, timeout: float = 90.0) -> dict:
    body = json.dumps({"action": action, "args": args, "session": session}).encode("utf-8")
    req = urllib.request.Request(DAEMON, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            out = json.loads(r.read())
    except urllib.error.URLError as e:
        raise FlowError(f"can't reach Kimi WebBridge daemon at {DAEMON} — is it running? ({e})")
    if not out.get("ok"):
        raise FlowError(f"{action} failed: {out.get('error')}")
    return out.get("data", {})


def js(code: str, session: str = SESSION):
    """Run JS in the page, return the (JSON-parsed if possible) value."""
    d = cmd("evaluate", {"code": code}, session)
    v = d.get("value")
    if isinstance(v, str):
        try:
            return json.loads(v)
        except (json.JSONDecodeError, ValueError):
            return v
    return v


def cdp(method: str, params: dict, session: str = SESSION) -> dict:
    return cmd("cdp", {"method": method, "params": params}, session)


def cdp_click(x: float, y: float, session: str = SESSION) -> None:
    """A trusted mouse click at viewport (x,y) — needed for controls that React
    gates behind real (isTrusted) events."""
    for t in ("mouseMoved", "mousePressed", "mouseReleased"):
        p = {"type": t, "x": round(x), "y": round(y)}
        if t != "mouseMoved":
            p |= {"button": "left", "clickCount": 1}
        cdp("Input.dispatchMouseEvent", p, session)
        time.sleep(0.05)


# ---------- Flow steps --------------------------------------------------------

def ensure_project(session: str = SESSION) -> str:
    """Navigate to Flow and open a fresh project. Returns the project URL."""
    d = cmd("navigate", {"url": FLOW_URL, "newTab": True, "group_title": "Flow auto"}, session)
    time.sleep(4)
    # If we're on the home screen, click "+ New project".
    on_home = js("(() => !!([...document.querySelectorAll('button')].find(b => /new project/i.test(b.textContent))))()", session)
    if on_home:
        js("(() => { const b=[...document.querySelectorAll('button')].find(e=>/new project/i.test(e.textContent)); b && b.click(); return 1; })()", session)
        time.sleep(5)
    url = js("(() => location.href)()", session)
    if "/project/" not in str(url):
        raise FlowError(f"expected a Flow project URL, got {url!r} — is the user logged in?")
    return str(url)


def read_settings_pill(session: str = SESSION) -> str:
    return js("(() => { const b=[...document.querySelectorAll('button')].find(e=>e.textContent.includes('Video')&&/[0-9]s/.test(e.textContent)); return b?b.textContent.trim():''; })()", session) or ""


def set_model(match: str, session: str = SESSION) -> bool:
    """Best-effort: open the settings pill and pick the model whose label matches
    `match` (e.g. 'Veo 3.1 - Fast' / 'fast'). Returns True if it clicked one.
    Falls back silently to the current default if the option isn't found."""
    js("(() => { const b=[...document.querySelectorAll('button')].find(e=>e.textContent.includes('Video')&&/[0-9]s/.test(e.textContent)); b && b.click(); return 1; })()", session)
    time.sleep(1.2)
    # Some Flow builds need the model sub-menu opened first.
    js("(() => { const b=[...document.querySelectorAll('button,[role=button]')].find(e=>/model/i.test(e.textContent+(e.getAttribute('aria-label')||''))); b && b.click(); return 1; })()", session)
    time.sleep(0.8)
    hit = js("(() => { const want=%s; const el=[...document.querySelectorAll('*')].find(e=>e.children.length===0 && e.textContent.trim().toLowerCase().includes(want)); if(!el) return false; (el.closest('[role=menuitem],[role=option],button,li')||el).click(); return true; })()" % json.dumps(match.lower()), session)
    time.sleep(0.8)
    # close the popover
    js("(() => { document.body.click(); return 1; })()", session)
    time.sleep(0.6)
    return bool(hit)


def enter_prompt(prompt: str, session: str = SESSION) -> None:
    """Clear the composer and insert the prompt so Flow's editor registers it."""
    ok = js("(() => { const ce=document.querySelector('[contenteditable=true]'); if(!ce) return false; ce.focus(); const s=window.getSelection(),r=document.createRange(); r.selectNodeContents(ce); s.removeAllRanges(); s.addRange(r); document.execCommand('delete'); return true; })()", session)
    if not ok:
        raise FlowError("prompt composer ([contenteditable]) not found")
    js("(() => { document.querySelector('[contenteditable=true]').focus(); return 1; })()", session)
    cdp("Input.insertText", {"text": prompt}, session)      # THE fix for quirk #1
    time.sleep(0.6)
    st = js("(() => { const ce=document.querySelector('[contenteditable=true]'); const b=[...document.querySelectorAll('button')].find(e=>e.textContent.includes('arrow_forward')); return JSON.stringify({len: ce.innerText.length, createOff: b? (b.disabled||b.getAttribute('aria-disabled')==='true'):true}); })()", session)
    st = json.loads(st) if isinstance(st, str) else st
    if st.get("createOff"):
        raise FlowError("Create button still disabled after entering the prompt")


def click_create(session: str = SESSION) -> None:
    js("(() => { const b=[...document.querySelectorAll('button')].find(e=>e.textContent.includes('arrow_forward')); b.click(); return 1; })()", session)
    time.sleep(5)
    if js("(() => document.body.innerText.includes('Prompt must'))()", session):
        raise FlowError("Flow says 'Prompt must be provided' — the prompt didn't register")


def wait_until_done(session: str = SESSION, max_s: float = POLL_MAX_S) -> None:
    """Poll until no generation card shows a NN% value. First WAIT FOR IT TO START
    (a % to appear) so we don't mistake the brief pre-render gap for 'done'."""
    start = time.time()
    started = False
    while True:
        pct = js("(() => { const m=document.body.innerText.match(/[0-9]+%/g); return m?m.join(','):''; })()", session)
        if pct:
            started = True
            print(f"    …generating ({pct})")
        elif started:
            return                                  # was generating, now finished
        elif time.time() - start > 25:
            return                                  # no % ever appeared (instant/queued) — proceed
        if time.time() - start > max_s:
            raise FlowError(f"generation still at {pct} after {max_s:.0f}s")
        time.sleep(POLL_EVERY if started else 3)


def open_newest_detail(session: str = SESSION) -> None:
    """Open the newest clip's detail view by NAVIGATING to its `/edit/<id>` link
    (deterministic — no flaky clicking, robust to how many clips exist)."""
    href = js("(() => { const a=[...document.querySelectorAll('a')].map(a=>a.getAttribute('href')).find(h=>h && h.includes('/edit/')); return h if false else (a||''); })()".replace("h if false else (a||'')", "a||''"), session)
    # (the ternary above is defensive; the real value is the first /edit/ href)
    href = js("(() => { const a=[...document.querySelectorAll('a')].map(x=>x.getAttribute('href')).find(h=>h && h.includes('/edit/')); return a||''; })()", session)
    if not href:
        raise FlowError("no clip /edit/ link found — did the clip finish?")
    if href.startswith("/"):
        href = "https://labs.google" + href
    cmd("navigate", {"url": href}, session)
    time.sleep(3)
    if "/edit/" not in str(js("(() => location.href)()", session)):
        raise FlowError("detail view didn't open after navigating to the clip")


def click_download(session: str = SESSION) -> None:
    ok = js("(() => { const b=[...document.querySelectorAll('button,a,[role=button]')].find(e=>((e.textContent||'')+' '+(e.getAttribute('aria-label')||'')).toLowerCase().includes('download')); if(!b) return false; b.click(); return true; })()", session)
    if not ok:
        raise FlowError("top-bar Download button not found in the detail view")


def _newest_download(before: set[str], timeout: float = 45.0) -> Path:
    """Wait for a new, fully-written video file to appear in Downloads."""
    start = time.time()
    while time.time() - start < timeout:
        now = {p.name for p in DOWNLOADS.glob("*.mp4")}
        fresh = [DOWNLOADS / n for n in (now - before)]
        done = [p for p in fresh if not p.with_suffix(p.suffix + ".crdownload").exists() and p.stat().st_size > 1000]
        if done:
            time.sleep(1)
            return max(done, key=lambda p: p.stat().st_mtime)
        time.sleep(1.5)
    raise FlowError("no new .mp4 appeared in Downloads after clicking Download")


def go_back(session: str = SESSION) -> None:
    """Return from the /edit/ detail view to the project composer. We navigated
    IN via URL, so navigate back to the project root (strip the /edit/<id> tail)."""
    url = str(js("(() => location.href)()", session))
    if "/edit/" in url:
        proj = url.split("/edit/")[0]
        cmd("navigate", {"url": proj}, session)
        time.sleep(3)
    else:
        js("(() => { const b=[...document.querySelectorAll('button')].find(e=>/arrow_back|Back to/.test(e.textContent+(e.getAttribute('aria-label')||''))); b && b.click(); return 1; })()", session)
        time.sleep(2)


def attach_ingredients(ref_images: list[Path], session: str = SESSION) -> bool:
    """Attach up to 3 reference images (Veo 'Ingredients to Video') before
    generating, so the character/scene stays consistent — far stronger than
    text repetition alone (verified: Veo 3.1 takes up to 3 refs).

    NEEDS-LIVE-TEST: the exact Flow UI path to Ingredients (the composer '+'/
    add-media control, then the file <input>) has NOT been exercised against a
    live session yet — wired from the flow-ui-map, not proven. Uploads the files
    via Kimi's `upload` tool to the first file input the composer exposes.
    Returns True if it attached something, False if it couldn't find the control
    (caller then falls back to text-only + verbatim identity block).
    """
    refs = [str(p.resolve()) for p in ref_images[:3] if Path(p).exists()]
    if not refs:
        return False
    # Reveal the add-media control (composer '+' / add_2), which exposes Ingredients.
    js("(() => { const b=[...document.querySelectorAll('button')].find(e=>/add_2|Add Media|add\\b/i.test(e.textContent+(e.getAttribute('aria-label')||''))); b && b.click(); return 1; })()", session)
    time.sleep(1.2)
    sel = js("(() => { const i=document.querySelector('input[type=file]'); return i? true : false; })()", session)
    if not sel:
        return False
    try:
        cmd("upload", {"selector": "input[type=file]", "files": refs}, session)
    except FlowError:
        return False
    time.sleep(2)
    return True


def verify(path: Path) -> dict:
    """ffprobe the download (duration/dims/streams). Returns a small report."""
    from editor.ffmpeg_runner import probe, has_usable_audio
    info = probe(path)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    return {
        "path": str(path), "size": path.stat().st_size,
        "duration_s": round(float(info.get("format", {}).get("duration", 0)), 2),
        "dims": f"{v.get('width')}x{v.get('height')}",
        "vcodec": v.get("codec_name"),
        "has_usable_audio": has_usable_audio(path),
    }


# ---------- orchestration -----------------------------------------------------

def generate_one(prompt: str, out: Path, *, fresh_project: bool = True,
                 refs: list[Path] | None = None, session: str = SESSION) -> dict:
    out.parent.mkdir(parents=True, exist_ok=True)
    if fresh_project:
        proj = ensure_project(session)
        print(f"  project: {proj}")
        print(f"  settings: {read_settings_pill(session) or '(unknown)'}")
    before = {p.name for p in DOWNLOADS.glob("*.mp4")}
    if refs:
        if attach_ingredients(refs, session):
            print(f"  attached {min(len(refs),3)} reference image(s) (Ingredients)")
        else:
            print("  ! couldn't attach Ingredients — falling back to text + verbatim identity block")
    print(f"  prompt: {prompt[:70]}…")
    enter_prompt(prompt, session)
    click_create(session)
    wait_until_done(session)
    print("  done — opening + downloading")
    open_newest_detail(session)
    click_download(session)
    dl = _newest_download(before)
    shutil.move(str(dl), str(out))
    rep = verify(out)
    print(f"  saved {out.name}: {rep['dims']} {rep['duration_s']}s "
          f"audio={'yes' if rep['has_usable_audio'] else 'no'}")
    go_back(session)
    return rep


def generate_batch(manifest_path: Path, out_dir: Path, refs: list[Path] | None = None,
                   session: str = SESSION) -> list[dict]:
    """Generate every shot in a t2v manifest, saving each under its exact
    beatNN.mp4 filename so `produce.py --clips <out_dir>` pairs them directly.
    `refs` = the character pack's Ingredients images, re-attached per clip for
    cross-clip consistency."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    shots = manifest["shots"]
    out_dir.mkdir(parents=True, exist_ok=True)
    reports = []
    ensure_project(session)                       # one project for the whole video
    print(f"  settings: {read_settings_pill(session) or '(unknown)'}")
    for i, shot in enumerate(shots):
        out = out_dir / shot["filename"]
        if out.exists():
            print(f"  [{i+1}/{len(shots)}] {shot['filename']} exists — skipping")
            reports.append(verify(out))
            continue
        print(f"  [{i+1}/{len(shots)}] {shot['filename']}")
        reports.append(generate_one(shot["prompt"], out, fresh_project=False,
                                    refs=refs, session=session))
    return reports


def _load_refs(pack_dir: str | None) -> list[Path]:
    """Resolve a character pack's 3 Ingredients images from its pack.json."""
    if not pack_dir:
        return []
    pj = Path(pack_dir) / "pack.json"
    if pj.exists():
        names = json.loads(pj.read_text(encoding="utf-8-sig")).get("ingredients", [])
        return [Path(pack_dir) / n for n in names]
    return []


def main() -> int:
    ap = argparse.ArgumentParser(description="Drive Google Flow via Kimi WebBridge (no API key)")
    sub = ap.add_subparsers(dest="mode", required=True)
    o = sub.add_parser("once", help="generate + download one clip")
    o.add_argument("prompt")
    o.add_argument("-o", "--output", required=True)
    o.add_argument("--pack", default=None, help="character pack dir (attaches its 3 Ingredients refs)")
    b = sub.add_parser("batch", help="generate every shot in a t2v_manifest.json")
    b.add_argument("manifest")
    b.add_argument("-o", "--out-dir", required=True)
    b.add_argument("--pack", default=None, help="character pack dir (attaches its 3 Ingredients refs per clip)")
    args = ap.parse_args()

    try:
        if args.mode == "once":
            rep = generate_one(args.prompt, Path(args.output).resolve(), refs=_load_refs(args.pack))
            print("\n" + json.dumps(rep, indent=2))
        else:
            reps = generate_batch(Path(args.manifest), Path(args.out_dir).resolve(),
                                  refs=_load_refs(args.pack))
            print(f"\n{len(reps)} clip(s) ready in {args.out_dir}")
            print("Next: python produce.py --beats <script.json> --clips "
                  f"{args.out_dir} -o runs/<slug>/final.mp4")
    except FlowError as e:
        print(f"\nSTOP: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
