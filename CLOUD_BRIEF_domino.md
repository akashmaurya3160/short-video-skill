Build one new short with this repo's `/build-short` skill (`.claude/skills/build-short/SKILL.md`, which drives `blocky-3d-shorts/`), entirely in this cloud container, and push the finished video back.

**What to build:** slate row #2 in `blocky-3d-shorts/references/slate-30.md`, "It Only Took One Block". It's a chain reaction: about 60 block dominoes laid in an S across the studio, the last one hits a giant block that falls right next to our hero. It needs feature F8 (domino routine), which doesn't exist yet. Add it to the skill the way the drop routine was added (`projects/drop-blocks-001` and `drop-blocks-005` are the closest worked examples: baked rigid-body physics in Blender, HUD from `tools/overlay.py`, sound from `tools/sfx.py`). The idea is already chosen, so skip the step-1b questions and the research council (treat it as `auto`). Final quality: full 1080x1920, 15-30 s.

**Rules:** keep everything original (no game assets) and monetizable (no blood in the first 7 s, gore false, never made-for-kids). Never run two Blender renders at once. Windows-only bits in `make.py` (tasklist busy check, Windows Blender paths) need a Linux branch; make it work on both OSes without breaking Windows.

**Steps:**
1. Read `blocky-3d-shorts/SKILL.md`, the whole of `blocky-3d-shorts/LESSONS.md`, the build-short SKILL.md and the slate row.
2. Set up Linux tools. `colab_render.py --setup` is a working recipe: apt ffmpeg/xvfb/mesa libs, then Blender 4.2 LTS from download.blender.org into /opt/blender-4.2. If the network proxy blocks download.blender.org, try `pip install bpy==4.2.*` (Python 3.11) or apt `blender` if it's 4.x. If none work, propose adding `download.blender.org` to this environment's allowed hosts. Set `BLENDER` so `tools/make.py` finds it. Run EEVEE under `xvfb-run -a` with Mesa llvmpipe. If EEVEE won't start headless, fall back to Cycles CPU and note it in LESSONS.md.
3. Build: concept, spec.json, scene, stills check (look at the stills and fix problems before the full render), full render (resumable), HUD + -14 LUFS audio. `make.py check` (qc + monetization gate) must pass.
4. Write every lesson back into the skill: LESSONS.md (symptom → cause → fix), SKILL.md tables, mark slate row #2 built, and record the Linux/cloud render recipe that worked.
5. Commit to the branch `claude/domino-short`: the skill changes plus `projects/<name>/out/<name>.mp4`, the stills sheet and the check reports (force-add with `git add -f`, since `.gitignore` excludes out/ and work/). Never commit PNG frame folders or .blend files. Push the branch. Don't open a PR or merge to main.

**Done** = branch pushed with a passing mp4. The final message gives the project name, length, check results and anything that couldn't be done.
