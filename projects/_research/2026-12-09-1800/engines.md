# Engine Scout Report (`2026-12-09-1800`)

- **User request:** Analyze YouTube and other platforms to pick a 100M+ view Minecraft/blocky short concept and build it here using `/build-short`.
- **Look preference:** Any (all `READY` and `LINK` engines evaluated; IP-safe original designs only).
- **Readiness scan:** `python -I "c:\Users\akash\Documents\short video skill\blocky-3d-shorts\tools\skills_scan.py"` exited `0` — `Engines and kits: 31; missing from the library: 0` (`SKILLS OK`).

---

## 1. Laptop Environment & Engine Readiness Audit (Read-Only)

Measured on this Windows 11 laptop (i3-1115G4 / Intel UHD Graphics):

| Component | Verified Status on This Laptop | Impact |
|---|---|---|
| **Blender 4.2.23** | Installed at `C:\Program Files\Blender Foundation\Blender 4.2\blender.exe` | `blocky-3d-shorts` & `kit-src` Blender stages run today (`EEVEE` GPU; one Blender job at a time per `make.py`). |
| **Python 3.10.0** | Installed with `numpy 2.2.6`, `scipy 1.15.3`, `Pillow 12.2.0` | All `blocky-3d-shorts/tools/*.py` (`concept.py`, `overlay.py`, `sfx.py`, `qc.py`, `monetize_check.py`) run today. |
| **Node `v22.13.1`** | Installed on `PATH` | Ready for JS engines once packages are linked. |
| **ffmpeg / ffprobe** | `ffmpeg` (`N-92722-gf22fcd4483`) at `C:\Users\akash\.local\bin\ffmpeg.exe`; **`ffprobe` is NOT on `PATH`** | `blocky-3d-shorts` parses `ffmpeg -i` (works). `claude-animation-skills/kit/anim.py` (`sheet`/`duration`) and `stick-figure-studio` `render.md` call `ffprobe`, which will fail unless `ffprobe` is added or patched to `ffmpeg -i`. |
| **Playwright Chromium** | `chromium-1255` & `chromium_headless_shell-1255` cached in `%LOCALAPPDATA%\ms-playwright` | No browser download needed for Playwright once JS `node_modules` are linked. |
| **`claude-animation-skills/kit`** | `kit/node_modules` **missing**, `kit/vendor/gsap.min.js` **missing**, `kit/.venv` **missing**, `~/.claude/kit` **missing**, `hyperframes@0.8.34` **not in `_npx` cache** | All `claude-animation-skills` engines (`minecraft`, `zach-d-films`, `kurzgesagt`, `low-poly`, `stick-figure`, `graph`) are **`LINK`**. Local reuse options: `three` in `~/.claude/skills/toy-pop-3d/node_modules`, `playwright` in `make-born-as-video-v14/studio/node_modules`, `gsap.min.js` in `3d animation/repo for refrence/GSAP-master.zip`. |
| **`kit-src/ricksclips-style`** | `blender/parts` + `build.py` **present** (`READY` demo); `tools/node_modules` & root `node_modules` **missing**; no `SKILL.md` (instructions are in `README.md`, `CLAUDE.md`, `RULEBOOK.md`, `blender/README.md`) | Mixed: Blender sets **`READY`**, browser `export.mjs` / `render_pc.mjs` **`LINK`**, ElevenLabs TTS **`PAID`** (or Kokoro **`LINK`**). |
| **`stick-figure-studio`** | Scripts & templates (`split-compare`, `metaphor-short`, etc.) present; `studio/setup-done` **missing**, `hyperframes` **not cached**, `split-compare/index.html` links CDN GSAP `3.14.2` | **`LINK`** (HyperFrames download + font/brand setup; optional Kokoro `.venv`). |

### Explicitly Ruled-Out Engines
- **`rover-*` (`rover-explains`, `rover-lab*`, `rover-shorts*`, `rover-studio*`):** Excluded — separate Marvel channel identity (`skills-scan.md`, `styles.py`).
- **`toy-pop`, `toy-pop-3d`:** Excluded — made-for-kids preschool content (COPPA / `monetization.md`: must never sit next to cartoon violence).
- **`noir-doc`:** Excluded — 10–25 min 16:9 long-form documentary only (only `kit/blender/post.py` grain/transitions are borrowable).
- **Also sidelined:** `zelva-style-story-skill` (**`PAID`** ~$0.10/s ≈ $3/short on Kie.ai, highest "inauthentic content" risk); `zack-d-films-style` (**`LINK`**, anatomical/medical body cutaways rather than blocky/armor physics).

### Recent Channel History & Variety Constraints (`concepts/history.jsonl`)
Already recorded (must not repeat story, title, or `(format, style, hazard, look)` signature):
1. `phone-vs-minigun-001` — `armour_test`, `blocky3d`, `lime` studio, `gobbo`, `teal` (`fail_shred:glass|pass_minigun:copper|pass_smg:phone`)
2. `dragon-vs-sniper-002` — `armour_test`, `blocky3d`, `mint -> midnight` studios, `imp`, `white` (`fail_shred:leather|pass_minigun:gold|twist_sniper:dragon`)
3. `xstyle-arrows-cartoon3d` — `counter`, `cartoon3d`, `arrows`, `blue-sky` (`status: planned`)
4. `drop-blocks-001` — `counter`, `blocky3d`, `blocks`, `midnight` studio, `bolt`, `red` (`drop:1|drop:10|drop:100|drop:1000`)

Per `slate-30.md` & `monetize_check.py`: keep armour-and-gun shorts at most **1 in 5** (2 of 4 logged items are already armour-and-gun!), and keep `"gore": false` for ad safety.

---

## 2. Angle-to-Engine Mapping Matrix

| Angle | 100M+ / 10M+ Evidence (`market-10m.csv` & `skill-library.md`) | Best Engine(s) | Status | Est. Build + Render (i3 UHD) | Missing vs Already Built |
|---|---|---|---|---|---|
| **A. Upgrade Ladder** (*Upgrading Armor Until He Survives*) | TDC **102.9M** (`Ts7OrYaqcCE`, tower + 10 hearts), TDC **30.4M** (`QbT3xibVxQo`), TDC **7.4M** | **1.** `blocky-3d-shorts` (`rung_fail`/`rung_pass`)<br>**2.** `blocky-3d-shorts` + **F2** (tower/anvil drop) + **F1** (hearts)<br>**3.** `zach-d-films` | **1. `READY`**<br>**2. `READY` base + dev**<br>**3. `LINK`** | **1.** ~1m build + 15–22m draft / 1–2h final<br>**2.** +1–1.5d dev + same render<br>**3.** ~1h edit + 4–12m WebGL (or 25m+ SwiftShader) | **Built:** `rung_fail`, `rung_pass`, `TRY n`, red/green bar, `concept.py --ladder`, 11 sculpted armors.<br>**Missing (for TDC 102M match):** F2 falling tower/anvil hazard, F1 10-heart draining bar. |
| **B. Physics Drop / Swarm Counter** (*1 vs 10,000 / 100,000 Drops*) | M2fine **88.3M** (`eBcweCFybdQ`), TDC **85.5M** (`mJYtRcyLihU`), Oyen **48.0M** (`n94P9nqugmI`), Spears **26.2M** (`y2jUqHVfjAQ`) | **1.** `blocky-3d-shorts` (`drop` rigid bodies, 1→2,000)<br>**2.** `blocky-3d-shorts` + **F3/F7** (particles/instanced swarm 1→100K)<br>**3.** `zach-d-films` | **1. `READY`**<br>**2. `READY` base + dev**<br>**3. `LINK`** | **1.** ~1m build (6s bake) + 18–25m draft / 1.5–2.5h final<br>**2.** +0.5–1.5d dev + 2.4s particle bake / 1.5–2.5h final<br>**3.** ~1h edit + 4–12m WebGL | **Built:** `routine_drop`, `bake_drops`, big yellow `counter` + `tease`, `remote` prop (used once in `drop-blocks-001` at 1→1,000).<br>**Missing:** Particle/instanced projectile swarm past ~2,000 (`F3`/`F7`) or non-block mesh (balls/anvils/arrows). |
| **C. Satisfying Voxel Build / Domino Chain** (*Oddly Satisfying*) | PigPong **69.2M** (`Sbx98IsG_vM`), Prompt 42 Dominoes, `minecraft` skill | **1.** `minecraft` (`claude-animation-skills`)<br>**2.** `blocky-3d-shorts` **F8** (dominoes) / **F9** (voxel build)<br>**3.** `lemo-opuscar` (*20K Dominoes*) | **1. `LINK`**<br>**2. `READY` base + dev**<br>**3. `LINK`** | **1.** ~2m edit + 1.5m (4s) to 5–10m (15–20s) Chrome WebGL<br>**2.** +1d dev + 15–20m draft / 1–2h final<br>**3. `LINK`** (16:9→9:16 reframe) | **Built:** `minecraft/template.html` 165-block cottage + lighting/smoke + Pixelify font; Blender rigid-body world + sprite dust/smoke.<br>**Missing:** `F8` domino curve routine & `F9` voxel-build routine in `build_scene.py`; `three`/`gsap`/`hyperframes` links for `minecraft`. |
| **D. "Levels of X" / "What If" / Split Choice** (*3D/2.5D/2D*) | What-if skits **35M–37M**; Ricks **32M+** ("Levels of X" / "Unstoppable vs Unbreakable"); Choice **12M–18M** | **1.** `zach-d-films` (`what_if`)<br>**2.** `kit-src / ricksclips-style` (2.5D story/Levels)<br>**3.** `stick-figure-studio` (`split-compare`) | **1. `LINK`**<br>**2. `Blender READY` / `JS LINK` / `Voice PAID\|LINK`**<br>**3. `LINK`** | **1.** ~1h JS edit + 4–12m WebGL<br>**2.** Hours–1d set/story build + 2–5h Blender EEVEE<br>**3. `~20m` config + 1–3m HyperFrames | **Built:** `zach-d-films` 5 armor human rigs + bullet morph + red ripple; `kit-src` locked `rick.js` + `parts/*.py` + `qa_motion.py`; `stick-figure-studio` `split-compare` HTML.<br>**Missing:** `kit/node_modules`, Kokoro/ElevenLabs voice, `kit-src` custom 3D set + `story.js`. |

---

## 3. Detailed Engine Options by Angle

### Angle A: Upgrade Ladder (*"Upgrading Armor Until He Survives"*)

#### Option A1 — `blocky-3d-shorts` (Existing Ladder Routines: `rung_fail` / `rung_pass`)
- **Status:** **`READY`** (renders today via `concept.py --plan` + `make.py`).
- **What is already built vs missing:**
  - **Built:** `routine_rung_fail` (`launch` → `knockdown` → `shatter`, 3.6 s each) and `routine_rung_pass` (4.4 s, fist pump + sparkles) in `blender/build_scene.py`; `gun`: `shotgun` or `sniper`; 11 sculpted armor kinds (`ARMOR_LOOK`); `TRY n` overlay + red/green verdict segments on the top progress bar (`overlay.py` + `pixelart.py`); `life_layer()` + `motion_probe.py`.
  - **Missing:** If targeting TDC's exact **102.9M** *"Armor vs Tower + 10-Heart Bar"* hook rather than another gun ladder, **F2** (falling hazard/tower/anvil drop inside `rung_*`) and **F1 heart bar** (10 pixel hearts draining per hit in `overlay.py` / `pixelart.py`) are **not built yet**. Also note `slate-30.md` caps gun-and-armor shorts at 1 in 5 (we already have 2 in `history.jsonl`).
- **Exact IP-Safe Cast (NEVER `classic` outfit or `grub` enemy):**
  - Hero outfit: **`red`** (`#D8402F` shirt, `#2B2F45` pants, `#2A1A10` hair, `#C68A62` skin) — *original red-tee hero, unused on any gun short; `classic` and `sunny` excluded*.
  - Enemy: **`frost`** (`#E4ECF2` snow-white skin, `#3E7BC0` cobalt robe, `tophat`, `button` nose) — *unused across all prior projects*.
  - Armor progression (5 rungs = 18.8 s): `leather` → `copper` → `iron` → `diamond` → `netherite` (with `sniper` or `shotgun`).
- **Studio & `palette.py` Verification:**
  - Studio: **`ocean`** (`floor #4383D4`, `wall #467BC4`, `wall_top #2D5392`, `rim #FFB04A`, `accent #FFD34A`) — *not the reference pink room (`bubblegum`), and unused in prior projects*.
  - `PAL.check()` result: **`PALETTE OK`** (`hero/wall 151°`, `enemy/wall 180° / contrast 3.59`, `pair 180° / contrast 3.74`, `head skin/shirt contrast 1.54`).
- **Build & Render Time (i3 Intel UHD):** ~1 min build (`scene.blend`), ~30 s stills (`50%`, 8 samples), **~15–20 min draft** (`preview`), **~1–2.5 h final** (`render` at 100%, 24 samples, ~565 frames).

#### Option A2 — `blocky-3d-shorts` Extended Ladder (F2 Falling Tower/Anvil + F1 10-Heart Bar)
- **Status:** **`READY` engine, needs ~1–1.5 days code extension** (`build_scene.py` + `beats.py` + `overlay.py` + `pixelart.py`).
- **Advantage:** Solves the gun-saturation cap (`monetize_check.py` / `slate-30.md` 1-in-5 rule) while matching TDC's 102.9M falling-hazard + hearts grammar directly (`hazard: tower/anvil`).
- **Cast & Studio:** Same verified `ocean` + `red` + `frost` (or `cherry` + `white` + `bolt`, `PALETTE OK`: `hero/wall contrast 4.19`, `enemy/wall 1.94`, `pair 2.16`, `head 2.49`).

#### Option A3 — `zach-d-films` (`claude-animation-skills`)
- **Status:** **`LINK`** (requires `kit/node_modules`, Kokoro voice, Windows path fix in `render.mjs`).
- **Cast & Palette:** Procedural smooth 3D cartoon humans via `makeHuman()` (`'vest'`, `'chainmail'`, `'plate'`, `'knight'`) + `standArmor()` — **not** blocky/voxel. Blue sky gradient (`#2b78d6 → #92c3f2`), steel/copper armor, red `rippleOverlay`.
- **Render Time:** ~1 h JS choreography + **~4–12 min** WebGL render (or 25–45 min if SwiftShader). **Mismatch:** Not blocky-style unless rewritten; lacks Minecraft/voxel visual signature.

---

### Angle B: Physics Drop / Swarm Counter (*"1 vs 10,000 / 100,000 Drops"*)

#### Option B1 — `blocky-3d-shorts` + Blender Rigid-Body `drop` (Scale Variant, 1 → 2,000 Blocks/Props)
- **Status:** **`READY`** (`routine_drop` + `bake_drops` + `overlay.py` `counter` & `tease` already built; `concept.py --drop --counts 1,20,200,2000`).
- **What is already built vs missing:**
  - **Built:** Full jittered-grid rigid-body drop pipeline (`bake_drops` bakes 1,111 blocks in ~6.2 s), per-round collision layers, `remote` prop + animations, yellow climbing `counter`, final `karma` gold block on the enemy, and `tease` text.
  - **Missing / Caveat:** `drop-blocks-001` (`1 → 1,000` blocks on `midnight` + `bolt` + `red`) was **already built today**. Reusing identical `drop` blocks risks looking templated unless we either vary the rigid-body mesh/count/studio (`deepsea` + `pumpo` + `white` at `1,20,200,2000`) or upgrade to Option B2.
- **Exact IP-Safe Cast & Studio (`PAL.check()` verified):**
  - Studio: **`deepsea`** (`floor #1F4E5F`, `wall #22566A`, `wall_top #123441`, `rim #FF8A5A`, `accent #FFE15A`) — dark saturated teal-blue so all 6 candy prop colors pop (`palette.py` rule 4); never pink room.
  - Hero: **`white`** (`#EDEDED` shirt, `#3A3F55` pants, `#4A2E18` hair, `#C68A62` skin).
  - Enemy: **`pumpo`** (`#F08A2A` orange pumpkin skin, `#2E5A2A` dark green robe, `stem` accessory, no nose).
  - `PAL.check()` + `PAL.pick_props()` result: **`PALETTE OK`** — `hero/wall contrast 6.88`, `enemy/wall 168° / contrast 3.21`, `pair 180° / contrast 2.14`, `head contrast 2.49`, **all 6 candy prop colors pass** (`#F2334B`, `#FF8A1F`, `#FFD21F`, `#35C24A`, `#2D7BF4`, `#9B4DEB`).
- **Build & Render Time (i3 Intel UHD):** ~1 min build (~10–14 s bake for 2,221 blocks), **~18–25 min draft**, **~1.5–2.5 h final**.

#### Option B2 — `blocky-3d-shorts` + Blender Particle / Instanced Swarm (`F3` / `F7` Extension: `1 → 100,000`)
- **Status:** **`READY` base engine + ~0.5–1.5 days routine development** (per `LESSONS.md`, 50,000 Blender particles bake in **2.4 s** on this laptop!).
- **What is missing:** `routine_swarm` / particle emitter drop or volley (`F3` / `F7` past ~2,000 rigid bodies) + stepped counter curve up to `100,000` or `1,000,000` (matching TDC 85M / Oyen 48M / Spears 26M scale). Note: Blender particles + instanced arrows/cubes avoid rigid-body overhead at 10K–100K scale.
- **Cast & Studio:** **`deepsea`** + **`white`** hero (or armoured hero in `diamond`/`iron`) + **`pumpo`** (or **`frost`** with **`red`** hero: `PALETTE OK`, `hero/wall 169° / 1.80`, `enemy/wall 180° / 6.74`, 6 candy props `#FFD21F, #35C24A, #2D7BF4, #9B4DEB, #FF5FB0, #1EC8D8`).

#### Option B3 — `zach-d-films` (`claude-animation-skills`)
- **Status:** **`LINK`** (brief already queued at `projects/xstyle-arrows-cartoon3d` for `"1 vs 10,000 Arrows vs Plate Armour"`).
- **What is needed:** Install `kit/node_modules` (`three`, `playwright`, `@fontsource/montserrat`), patch `render.mjs` `ROOT` for Windows (`fileURLToPath`), write custom instanced arrow-volley shots in `src/shots.js` (default engine only has single-arrow `shot5` & `shot6`), and either run silent/SFX or install `kit/.venv` Kokoro/Parakeet (~1 GB).
- **Cast & Studio:** `makeHuman('plate')` + `makeHuman('archer')` on the built-in `#2b78d6 → #92c3f2` blue studio sky (`PAL` contrast-aligned: silver `#c4c6ca` plate against blue sky).
- **Build & Render Time:** ~1–2 h JS authoring + **~5–15 min** WebGL render (720x1280 upscaled to 1080x1920).

---

### Angle C: Oddly Satisfying Block-by-Block Voxel Build / Domino Chain Reaction

#### Option C1 — `minecraft` Voxel Skill (`claude-animation-skills\skills\minecraft`)
- **Status:** **`LINK`** — exact setup needed:
  1. `npm install` in `C:\Users\akash\Documents\documentary SKill\claude-animation-skills\kit` (~30 MB: `three@0.169.0`, `playwright@1.49.1`, `@fontsource/montserrat`).
  2. Supply `kit/vendor/gsap.min.js` (can copy offline from `3d animation/repo for refrence/GSAP-master.zip` — `anim.py` hard-checks this file even when `template.html` drives animations via `renderAt(t)`).
  3. First run of `npx --yes hyperframes@0.8.34` downloads HyperFrames into `_npx` cache (Chromium 1255 is already cached).
  4. **Windows `ffprobe` gap:** `kit/anim.py` line 29 calls `ffprobe` for `sheet()`, which is missing on `PATH` (must install `ffprobe` or patch `anim.py` to parse `ffmpeg -i`).
- **What is built vs missing:**
  - **Built:** `build.py` + `template.html` renders a complete 4 s 1080x1920 @ 30 fps WebGL voxel cottage (~165 blocks dropping with bounce, chimney slam + dust puff, warm lit windows, drifting clouds, Pixelify pixel captions).
  - **Missing for a full 15–25 s Short:** Only 4 s default duration; extending to a 15–20 s satisfying castle/tower/mansion build requires duplicating `template.html` with a larger block list (foundation → walls → roof → finale slam), custom camera orbit, and adding ASMR click/thud SFX (`overlay.py` / `ffmpeg`, since `minecraft` outputs silent MP4).
- **Cast & IP-Safe Palette:** **No game characters, logos, or Mojang textures** (faceless pure architectural build; procedural 16×16 canvas textures). Palette: bright sky `#5b93f0 → #b9d3f8`, terraced greens `#5c9b3b–#79b655`, warm oak/cobble, golden window glow `#ffa63c`/`#ffd36a`, white Pixelify text with `#2f2a25` outline (zero reference pink; strong sky/terrain separation).
- **Build & Render Time (i3 Intel UHD):** ~1–2 min for default 4 s spec; **~30–60 min** to design a custom 15–20 s voxel structure + **~4–10 min** HyperFrames WebGL render.

#### Option C2 — `blocky-3d-shorts` Blender Domino Chain (`F8`) or Voxel Build (`F9`)
- **Status:** **`READY` base Blender + physics engine, needs ~1 day routine build** (`F8` dominoes or `F9` voxel build in `build_scene.py`, matching `slate-30.md` #2 & #5).
- **What is built vs missing:**
  - **Built:** Rigid-body bake framework (`bake_drops`, `bpy.ops.ptcache.bake`), `HERO` + `ENEMY` rigs, `c_fx`-style sprite dust/smoke/sparks, `sfx.py` audio mastering (`-14 LUFS`), `overlay.py` titles/counters.
  - **Missing:** `routine_domino` (`F8`: ~60–150 tiles along an S-curve, low tracking camera, 3× giant gold finale tile hitting near the hero) or `routine_voxel_build` (`F9`: foundation → walls → roof → slam + lights + dust).
- **Cast & Studio (`PAL.check()` verified):**
  - Studio: **`charcoal`** (`#3A3E48` / `#40444F` / `#24262C`, `rim #FFB347`, `accent #FFE15A`) or **`deepsea`** (`#1F4E5F` / `#22566A`) so rainbow candy dominoes/blocks stand cleanly off the floor.
  - Hero: **`white`** (`#EDEDED` shirt) or **`teal`** (`#2AA79A`); Enemy: **`pumpo`** (`#F08A2A`) or **`imp`** (`#D2483A`).
  - `PAL.check()` verified: `charcoal + white + pumpo` → **`PALETTE OK`** (`hero/wall 8.31`, `enemy/wall 165° / 3.88`, `pair 180° / 2.14`, `head 2.49`, **6/6 candy colors pass**).
- **Build & Render Time (i3 Intel UHD):** ~1 min build (~0.3–2.1 s physics bake for 100–400 tiles), **~15–20 min draft**, **~1–2 h final**.

*(Note: `lemo-opuscar` also includes a `"Twenty Thousand Dominoes"` style, but it is **`LINK`** and defaults to **16:9**, requiring aspect re-framing.)*

---

### Angle D: *"Levels of X / Unstoppable vs Unbreakable"* or *"What If"* (3D / 2.5D / Split Compare)

#### Option D1 — `zach-d-films` (`claude-animation-skills`)
- **Status:** **`LINK`** (same `kit/node_modules` setup as B3, plus optional `kit/.venv` Kokoro/Parakeet ~1 GB for voiceover + word-timed captions; **Windows gotcha:** `engine/render.mjs` line 10 uses `new URL(import.meta.url).pathname` which breaks `path.join` on Windows unless changed to `fileURLToPath`, and `ln -s` requires Windows junction `mklink /J`).
- **Cast & Studio:** `makeHuman()` (`'vest'`, `'chainmail'`, `'plate'`, `'knight'`, `'archer'`) — original smooth 3D cartoon people (no blocky IP). Built-in `#2b78d6 → #92c3f2` blue studio sky, `EffectComposer` + `BokehPass` + `UnrealBloomPass`, slow-motion flatten-morph bullet + red `rippleOverlay`.
- **Missing:** Custom `src/shots.js` script/choreography for a new "What If" question (e.g., *"What If Armor Weighed 1,000 kg?"* or *"Levels of Impact vs Plate Armor"*).
- **Build & Render Time:** ~1–2 h coding + **~4–12 min** hardware WebGL render (720×1280 → 1080×1920), or **25–45+ min** if `BokehPass`/float render target triggers `GL=swiftshader` on Intel UHD.

#### Option D2 — `kit-src / ricksclips-style` (2.5D Inked 3D Sets + 2D Bean-Head Cards)
- **Status:** **Blender half `READY` (`blender/parts/`), Browser export `LINK` (`tools/node_modules` missing `playwright`), Voice `PAID` (ElevenLabs `.env` key, ~$0.30–$1/take) or `LINK` (Kokoro)**.
- **Mandatory Rules (`RULEBOOK.md`):** Cannot be a pure physics test or dry explainer — **must** be a 40–65 s story with a specific person, clever trick/twist, triple hook, pure unlit white `#f8f6f2` bean-head characters (`rick.js`), 3+ characters in ≥25% of frames, composition change every ≤2.2 s, ≥4 motion layers/shot, and dense inked 3D sets (`RULEBOOK #49`).
- **Cast & Studio:** New original `rick.js` character sheet (bean head `#f8f6f2`, `#2e211d` thick brush ink, pear outfit) inside Blender `a_lib.py` + `d_sets_example.py` inked toon sets (`#bcd3e6` sky / ≥4 hue families per frame, brightness ~0.64; zero reference pink).
- **Build & Render Time:** Highest effort — **~0.5–1.5 days** writing story + detailed 3D sets + passing `qa_motion.py`, plus **~2–5+ hours** Blender EEVEE render (raytracing + GTAO + `SOLIDIFY` outlines on ~1,350 frames) on this i3 UHD laptop.

#### Option D3 — `stick-figure-studio` (`split-compare` Template)
- **Status:** **`LINK`** (`npx hyperframes@0.8.34` download + `studio/brand.json` intake + local GSAP if offline + optional `studio/.venv` Kokoro ~340 MB; `ffprobe` missing on `PATH` for final check).
- **Cast & Studio:** Faceless line-art SVG figures (`face: "none"`, customizable cap/crown/briefcase/phone) on Noir (`#040504` bg, `#ececec` lines, `#22c55e` accent) or Midnight Blue theme — **not** a blocky/Minecraft look, suited only if pivoting the angle to a clean `"1,000 Small vs 1 Giant"` impossible-choice poll.
- **Build & Render Time:** ~20–30 min `CONFIG` edit + **~1–3 min** HyperFrames render (12–15 s 2D SVG).

---

## 4. Verified `palette.py` Cast & Studio Matrix (Zero Lookalikes, Zero Reference Pink)

All combinations below were checked directly with `python -I` against `shared/palette.py` (`never classic`, `never grub`, `never sunny`, `never bubblegum`):

| Use Case | Studio (`style.py`) | Hero Outfit | Enemy | `PAL.check()` Result | Verified Key Metrics |
|---|---|---|---|---|---|
| **Ladder / Armor (Angle A)** | `ocean` (`#4383D4` / `#467BC4`) | `red` (`#D8402F`) | `frost` (`#E4ECF2`, `tophat`) | **`PALETTE OK`** | Hero/Wall `151°`, Enemy/Wall `180° (3.59)`, Pair `180° (3.74)`, Head `1.54` |
| **Ladder / Alt (Angle A)** | `cherry` (`#D14450` / `#C4444E`) | `white` (`#EDEDED`) | `bolt` (`#9AA4B0`, `antenna`) | **`PALETTE OK`** | Hero/Wall `180° (4.19)`, Enemy/Wall `180° (1.94)`, Pair `180° (2.16)`, Head `2.49` |
| **Drop / Swarm (Angle B)** | `deepsea` (`#1F4E5F` / `#22566A`) | `white` (`#EDEDED`) | `pumpo` (`#F08A2A`, `stem`) | **`PALETTE OK`** | Hero/Wall `180° (6.88)`, Enemy/Wall `168° (3.21)`, Pair `180° (2.14)`, **6/6 candy props** |
| **Drop / Swarm Alt (Angle B)** | `deepsea` (`#1F4E5F` / `#22566A`) | `red` (`#D8402F`) | `frost` (`#E4ECF2`, `tophat`) | **`PALETTE OK`** | Hero/Wall `169° (1.80)`, Enemy/Wall `180° (6.74)`, Pair `180° (3.74)`, **6/6 candy props** |
| **Domino / Voxel (Angle C2)** | `charcoal` (`#3A3E48` / `#40444F`) | `white` (`#EDEDED`) | `pumpo` (`#F08A2A`, `stem`) | **`PALETTE OK`** | Hero/Wall `180° (8.31)`, Enemy/Wall `165° (3.88)`, Pair `180° (2.14)`, **6/6 candy props** |

*Non-Blender carryover:* When routing to `minecraft`, `zach-d-films`, `kit-src`, or `stick-figure-studio` via `tools/route.py`, embed `palette.py` rules directly in `brief.md` (no `#E06F96`-family pink room, ≥40° hue or ≥1.6 contrast between hero/prop/sky, distinct head-to-shirt luminance, zero Mojang/game character palettes).

---

## 5. Bottom-Line Engine Recommendation for the Judge

1. **Fastest `READY` high-ceiling build today (zero package installs):** **`blocky-3d-shorts`** — either **Angle B1/B2** (`deepsea` + `white` + `pumpo` swarm/drop escalation, keeping armour-and-gun ratio down per `slate-30.md`) or **Angle A1/A2** (`ocean` + `red` + `frost` upgrade ladder, ideally adding `F2` falling hazard + `F1` 10-heart bar to replicate TDC's **102.9M** formula without repeating a gun video).
2. **Best pure blocky/satisfying viral pivot (`LINK`, minimal setup):** **`minecraft` skill** (`claude-animation-skills`) for a 15–20 s custom block-by-block build (69M+ oddly satisfying niche) — fastest Three.js render (**4–10 min**) once `kit/node_modules`, local `GSAP` zip copy, `hyperframes`, and `ffprobe` fallback are linked.
3. **Best non-blocky "What If" / Swarm alternative (`LINK`):** **`zach-d-films`** (especially `1 vs 10,000 Arrows` / `What If` impact explainers); avoid `kit-src` for pure physics/escalation unless committing to a full narrated trick-and-twist story.
