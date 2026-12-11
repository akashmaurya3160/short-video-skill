# Google Colab Render Guide — All 4 Built Concepts

All 4 shorts are pre-built, audio-mastered (`-14 LUFS`), motion-verified, and monetization-checked. Only the pixel frame rendering (`render.py` / `template.html` + `overlay.py` + `qc.py`) runs in Google Colab.

## 1. Upload to Google Drive

Zip or upload this folder (keeping `blocky-3d-shorts/`, `projects/`, `colab_render.py`, and `colab_render.ipynb` together) into Google Drive, e.g. `MyDrive/short_video_skill/`.

Pre-built files included for Colab:
- `projects/drop-blocks-005/work/scene.blend` + `audio/sfx.wav` + `spec.json` (`18.4 s`, `552` frames)
- `projects/ladder-vs-sniper-005/work/scene.blend` + `audio/sfx.wav` + `spec.json` (`22.4 s`, `672` frames)
- `projects/anvil-ladder-005/work/scene.blend` + `audio/sfx.wav` + `spec.json` (`18.8 s`, `564` frames)
- `projects/voxel-fortress-005/template.html` + `fonts/PixelifySans-700-normal.woff2` + `audio/sfx.wav` + `spec.json` (`16.0 s`, `480` frames)

## 2. Run in Google Colab (T4 GPU or CPU runtime)

Open `colab_render.ipynb` in Google Colab and run the 4 cells, or run directly in a Colab terminal/cell:

```bash
python3 colab_render.py --setup
python3 colab_render.py --all --pct 100 --samples 24
```

What `colab_render.py` runs for each concept:
1. **Blender concepts (`drop-blocks-005`, `ladder-vs-sniper-005`, `anvil-ladder-005`):**
   - Runs under `xvfb-run` so Blender 4.2 EEVEE has a headless OpenGL context in Colab.
   - Renders a 1-frame smoke test first, then runs resumable full `1080x1920` rendering (`--resume`).
   - Composites the pixel-art HUD (`overlay.py`: title, chest icon, 10-heart bar, climbing counter, stamps, end poll) + `-14 LUFS` `audio/sfx.wav` into `projects/<name>/out/<name>.mp4`.
   - Runs `qc.py` and `monetize_check.py`.
2. **Voxel fortress (`voxel-fortress-005`):**
   - Links `three@0.169.0` + Playwright Chromium (with SwiftShader WebGL fallback).
   - Steps `window.renderAt(t)` frame-by-frame at `1080x1920 @ 30 fps`, muxes `audio/sfx.wav`, and runs `qc.py` + `monetize_check.py`.

## 3. Upload Checklist (`monetization.md`)

- Set Audience: **"No, it's not made for kids"** on every upload.
- Do **not** toggle the altered/synthetic content label (these are procedural 3D animations).
- Recommended upload spacing: stagger `drop-blocks-005` at least **48 h** after `drop-blocks-001`.
