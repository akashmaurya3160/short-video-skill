# Sources: what this skill took from where

Everything in `blocky-3d-shorts/` was written for this skill. Other projects informed the approach. Where an idea came from one, it is listed here. No code was pasted in from any of them, and no game assets are used anywhere.

## Reference video (the look being matched)

- `Downloads/vidssave.com ... minecraft 3d shorts ....mp4`: 1080x1920, 60 fps, 19.74 s. It was studied frame by frame (see `breakdown.md`), and every beat time in `shared/beats.py` was measured from it.
- Contact sheets of it are in `<workspace>/reference-frames/`: `sheet_01..05.jpg` are every 0.25 s, and the `closeup_*.jpg` files are the key beats.
- The same format family sits in `<workspace>/reference videos/`. It holds six more "can X armor survive Y" shorts: shotgun, tank, phone, liquids, an iron-suit test, and cloth simulation. Use them to measure new routines (see SKILL.md, "Adding a routine").

## Projects that informed the build

| Source | What it gave this skill | Where it lives here |
|---|---|---|
| `mg-styles-15-main.zip`, demos/04-3d-render/blender (`scene.py`, `render.py`) | A seamless curved studio backdrop (cyc), a mirror-metal material and a three-area-light rig. Also the render loop that writes each frame to a temp file and renames it, so a stopped render can resume. | `build_cyc`, `mat_metal`, `build_lights` in `blender/build_scene.py`; `blender/render.py` |
| `ricksclips-style/blender` (`build.py`, `RENDER_BLENDER.bat`) | The split between building the scene once into a .blend and rendering frames from it in a separate, restartable run. | `tools/make.py` (`build`, then `render`) |
| `finn-x-blender-mcp.md`, playbook G01 and workflow W04 (Minecraft) | The headless Blender loop: build from Python, check stills, then fix. Also the rule that blocky characters are made from boxes at a fixed pixel size and textured in code, never with downloaded game textures. | `PX` and `pbox`, `mat_pixel`, `FACES` in `build_scene.py` |
| `claude-animated-shorts-main.zip` (MIT licence) | The shape of the sound tool: small DSP helpers, one function per sound, a light room reverb and a limiter on the mix. Also the side-by-side check sheet against a reference. Both were rewritten for this pipeline. | `tools/sfx.py`, `tools/sheet.py` |
| `armor-test-studio` (Downloads, MIT licence; a Blender kit for this exact format) | A last check on the finished mp4 (1 fps and 390 px phone sheets, black and one-frame flash detection), real-clip sound from a cue list, -14 LUFS mastering, a guard against a second Blender, acting every beat (nervous, smug, confused faces), a no-blood cut with dizzy stars, and the debate ending (X or ✓). Rewritten for this pipeline; no code was pasted. Its characters, names and pink studio were not used. | `tools/qc.py`, `tools/sfx.py` (clips, `master`, `sound_plan`), `blender_running` guard in `tools/make.py`, `EXPR`, `dizzy_stars`, `GORE` in `build_scene.py` |
| `minecraft` skill (installed) | The IP rule. It allows no game textures, no game characters and no logos. The characters must be our own. | The SKILL.md "Rules" section; the hero and the zombie are original designs |

The MIT notice for claude-animated-shorts asks that the copyright and permission notice travel with copies of its code. No code was copied, so this credit is a courtesy, not a requirement.

## Looked at, not used

These are web, 2D or vector tools; the format here is 3D rendered in Blender:

- three.js-dev, GSAP-master, lottie-web-master, theatre-main, hyperframes-main
- anidoodle-main, papercraft-main, rossark-motion-skill-main, sakuga-vfx-main, impeccable-main
- make-the-film-main, skills-main, claude-animation-skills-main, mcp-for-blender-main (the MCP bridge is for live, interactive Blender; this skill runs headless)
- `documentary SKill/` folders: zelva-style-story-skill, stick-figure-studio, zack-d-films-style, lemo-opuscar, kit-src, blender-3d-prompts.pdf

zack-d-films-style is the closest cousin. It is a 3D "could X stop Y" explainer made in three.js. Its slow-motion impact language was a useful check on the sniper beat.

## Things learned while building

These now live in `LESSONS.md` at the skill root, which is read before every build and added to after every fix.
