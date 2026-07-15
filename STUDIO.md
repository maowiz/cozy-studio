# Super Creator Studio Operating Model

This repo is the autonomous studio core. Use it together with the sibling
`E:/vedeo repo/video-use` repo:

- `editor-os`: idea, script, visual prompts, voice, render, QC, publish package.
- `video-use`: raw-footage editor for real takes, interviews, talking heads,
  tutorials, and launch videos.

## First Command

Run this from `E:/vedeo repo/editor-os`:

```powershell
& 'E:/vedeo repo/video-use/.venv/Scripts/python.exe' -m studio.doctor --register-skills
```

That checks FFmpeg, Kokoro, faster-whisper, Python modules, caption fonts, and
Codex skill links. It writes `toolchain.lock.json` so tool readiness is checked
instead of guessed.

## Which Path To Use

Use `video-use` when the source is real footage:

```powershell
& 'E:/vedeo repo/video-use/.venv/Scripts/python.exe' 'E:/vedeo repo/video-use/helpers/transcribe_batch.py' <footage_dir>
& 'E:/vedeo repo/video-use/.venv/Scripts/python.exe' 'E:/vedeo repo/video-use/helpers/pack_transcripts.py' --edit-dir <footage_dir>/edit
```

Then I read `<footage_dir>/edit/takes_packed.md`, propose a cut strategy, wait
for approval, build `edl.json`, render with `helpers/render.py`, self-check, and
deliver `<footage_dir>/edit/final.mp4`.

Use `editor-os` when the source is an idea, script, or generated assets:

```powershell
& 'E:/vedeo repo/video-use/.venv/Scripts/python.exe' produce.py --beats script.json --generate -o runs/<slug>/final.mp4
& 'E:/vedeo repo/video-use/.venv/Scripts/python.exe' produce.py --beats script.json --clips <clips_dir> -o runs/<slug>/final.mp4
& 'E:/vedeo repo/video-use/.venv/Scripts/python.exe' -m studio.t2v_prompts build script.json -o runs/<slug>
```

Run visual layout QC before final render whenever visuals are generated,
screenshotted, manually supplied, or likely to carry text/faces/UI:

```powershell
& 'E:/vedeo repo/video-use/.venv/Scripts/python.exe' -m studio.layout_qc runs/<slug>/frames/*.jpg --run-dir runs/<slug> --aspect 9:16
```

Open `runs/<slug>/layout_qc/contact_sheet.jpg` and mark each asset `pass`,
`crop-edit`, `layout-edit`, `re-render`, or `replace` before rendering.

## Brain Rules

1. Start from a creator strategy, not a render command.
2. Confirm the plan before spending render or generation time.
3. Keep the EDL or transcript pack as the editable artifact.
4. Use royalty-free, user-owned, or commercially licensed assets only.
5. Run QC before calling anything final.
6. Create an upload package: title options, description, tags, thumbnails, and
   the final video path.
7. Every visual must have one editorial job: proof, mechanism, consequence,
   action, or transition. If it has no job, cut or replace it.

## Immediate Improvement Targets

- Keep skills registered in Codex with `studio.doctor --register-skills`.
- Add license provenance to every generated or imported asset before scaling.
- Add a project manifest layer when moving beyond single-video runs.
- Use `t2v-prompts` for manual model generation until a real API key is tested.
