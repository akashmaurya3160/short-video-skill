# Short Options (`2026-12-09-1800`)

Four distinct options ordered **best practical choice first**, differing across angle, engine, cast, and readiness status.

| # | Title | Angle & Engine | Cast & Studio (`PALETTE`) | Score Today (Potential) | Status | Est. Time (i3 UHD) |
|---|---|---|---|---:|---|---|
| **1** | **How Many Blocks Can He Take?** (`drop-blocks-005`) | `counter` (`blocky3d --drop`, 1→2,000 blocks) | `lime` + `pumpo` in `deepsea` (**`PALETTE OK`**) | **87 / 100** | **`READY`** | ~1m build + **18–25m draft** (1.5–2.5h final) |
| **2** | **Upgrading 6 Armors vs 1 Sniper?** (`ladder-vs-sniper-005`) | `ladder` (`blocky3d --plan`, 6 tiers + `TRY n`) | `lime` + `frost` in `grape → cherry` (**`PALETTE OK`**) | **81 / 100** | **`READY`** (+1-line `beats.py` fix) | ~1m build + **15–22m draft** (1–2.5h final) |
| **3** | **Upgrading Armor vs Falling Anvils** (`anvil-ladder-005`) | `ladder` (`blocky3d` + **`F2` Anvil + `F1` 10-Hearts**) | `red` + `frost` in `ocean` (**`PALETTE OK`**) | **0** (**95\* / 100\***) | **`READY` base + ~1.5d dev** | ~1.5d dev + **15–20m draft** (1–2h final) |
| **4** | **Building a Cozy Fortress Block by Block** (`voxel-fortress-005`) | `satisfying_build` (`voxel` `minecraft` skill) | Faceless procedural fortress; bright sky `#5b93f0` | **0** (**83\* / 88\***) | **`LINK`** (needs pkg setup) | ~30–60m setup + **4–10m render** |

---

## Option 1 (Recommended — Best `READY` Today, Zero Guns): `"How Many Blocks Can He Take?"` (`drop-blocks-005`, `18.38 s`)

- **Title:** `How Many Blocks Can He Take?` *(hook: `"Count them: every block is real physics."`)*
- **Format:** `counter` (`blocky3d` `routine_drop`: `1 → 20 → 200 → 2,000` baked rigid bodies + climbing yellow counter + giant gold karma block + `"20,000 NEXT?"` tease)
- **Engine:** `blocky-3d-shorts` + Blender 4.2 Physics (`python blocky-3d-shorts/tools/concept.py --drop --counts 1,20,200,2000 --seed 12`)
- **Cast:** `lime` hero + `pumpo` (orange pumpkin-headed villain in dark green robe with stem + big red remote)
- **Studio / Palette:** `deepsea` (`#1F4E5F` / `#22566A`), **`PALETTE OK`** with 6/6 candy props (`#F2334B, #FF8A1F, #FFD21F, #35C24A, #2D7BF4, #9B4DEB`), `gore: false`
- **Rubric Score:** **87 / 100 Today** (`12` Stakes + `15` Proven + `15` Escalation + `12` Payoffs + `10` Joke + `8` Comment + `10` Distance + `1` Novelty + `4` Fit)
- **100M+ Cross-Platform Evidence:** TDC `mJYtRcyLihU` (**85.47M** crowd drop counter), M2fine `eBcweCFybdQ` (**88.28M** climbing counter), Oyen 3D `n94P9nqugmI` (**48.0M**), plus viral TikTok/Reels ASMR drop loops (*single Reel counts unverified*)
- **Status:** **`READY`** — zero new code, zero installs, `monetize_check` signature `('counter', 'blocky3d', 'blocks', 'deepsea')` passes cleanly *(note: `drop-blocks-001` at `1..1,000` was built today, so stagger upload 48 h after `drop-blocks-001` per `slate-30.md` #8)*
- **Estimated Build + Render Time:** ~1 min build (~10–14 s rigid-body bake), **~18–25 min draft**, ~1.5–2.5 h final

---

## Option 2 (Best `--plan` `READY` Today, Zero Overlap with `drop-blocks-001`): `"Upgrading 6 Armors vs 1 Sniper?"` (`ladder-vs-sniper-005`, `22.40 s`)

- **Title:** `Upgrading 6 Armors vs 1 Sniper?` *(hook: `"Wait... Diamond didn't even survive TRY 5?!"`)*
- **Format:** `ladder` (`blocky3d` 6-tier `rung_fail` × 5 → `rung_pass`: `chainmail → copper → iron → emerald → diamond → netherite`, alternating `launch` / `knockdown` / `launch` / `knockdown` / `shatter` + `TRY n` HUD)
- **Engine:** `blocky-3d-shorts` (`concept.py --plan projects/_research/2026-12-09-1800/plan.json` — verified zero errors)
- **Cast:** `lime` hero (6 sculpted armor tiers, 5 never seen in `history.jsonl`) + `frost` (snow-white villain in cobalt robe & top hat + `sniper`)
- **Studio / Palette:** `grape` (`#9062D0` / `#875EC4`) hard-cutting to `cherry` (`#D14450` / `#C4444E`) on `TRY 6`, **`PALETTE OK`** on both studios, `gore: false`
- **Rubric Score:** **81 / 100 Today** (`12` Stakes + `15` Proven + `12` Escalation + `12` Payoffs + `8` Joke + `8` Comment + `4` Distance + `5` Novelty + `5` Fit; `D=4` because gun ladders push `history.jsonl` to 3/5 gun shorts temporarily)
- **100M+ Cross-Platform Evidence:** TDC `Ts7OrYaqcCE` (**102.99M**), TDC `QbT3xibVxQo` (**30.36M**), `22.4 s` hits the exact 22 s 10M+ median
- **Status:** **`READY`** *(recommended: 1-line fix in `beats.py` line 262 before building so `knockdown` and `shatter` are not forced to `launch` when `gore: false`)*
- **Estimated Build + Render Time:** ~1 min build, **~15–22 min draft**, ~1–2.5 h final

---

## Option 3 (Exact 102.99M TDC Formula — Zero Guns, Highest Ceiling): `"Upgrading Armor vs Falling Anvils"` (`anvil-ladder-005`, `~20.0 s`)

- **Title:** `Upgrading Armor vs Falling Anvils` *(hook: `"TRY 4 survived with HALF A HEART?!"`)*
- **Format:** `ladder` (`F2` Falling Anvil `1x → 2x → 5x → 10x → 20x` + `F1` 10-pixel draining heart bar, zero guns)
- **Engine:** `blocky-3d-shorts` (`READY` Blender rig + **`~1.5 days` feature dev** in `build_scene.py`, `beats.py`, `overlay.py`, `pixelart.py`)
- **Cast:** `red` hero (5 tiers: `leather → copper → iron → diamond → netherite`) + `frost` lever-puller
- **Studio / Palette:** `ocean` (`#4383D4` / `#467BC4`), **`PALETTE OK`** (`hero/wall 151°`, `enemy/wall 180° / 3.59`, `pair 3.74`), `gore: false`
- **Rubric Score:** **0 Today** (**95\* ex-Fit / 100\* once `F2+F1` built** — `15+15+15+15+10+10+10+5+0`)
- **100M+ Cross-Platform Evidence:** Exact structural match to TDC `Ts7OrYaqcCE` (**102.99M views**, #1 buildable Short in `market-10m.csv`, 3.4× above non-hazard armor ladders)
- **Status:** **`READY` base + ~1.5 days feature dev (`F2 + F1`)**
- **Estimated Build + Render Time:** ~1.5 days code sprint, then ~1 min build + **~15–20 min draft** / ~1–2 h final

---

## Option 4 (Cross-Platform Oddly Satisfying `LINK` — Fastest Render): `"Building a Cozy Fortress Block by Block"` (`voxel-fortress-005`, `~16.0 s`)

- **Title:** `Building a Cozy Fortress Block by Block` *(seamless loop, zero voiceover)*
- **Format:** `satisfying_build` (foundation waves → stone walls & battlements → timber roof → keystone slam + warm window ignition → loop reset)
- **Engine:** `voxel` (`claude-animation-skills/skills/minecraft` — Three.js + GSAP + Playwright/HyperFrames)
- **Cast:** Faceless original voxel fortress (~220+ procedural 16×16 blocks; zero game characters, logos, or Mojang textures)
- **Studio / Palette:** Daylight sky gradient (`#5b93f0 → #b9d3f8`), terraced greens (`#5c9b3b–#79b655`), warm amber glow (`#ffa63c/#ffd36a`), white Pixelify text (`#2f2a25` stroke), zero pink room
- **Rubric Score:** **0 Today** (**83\* ex-Fit / 88\* once linked** — `12+15+12+15+6+8+10+5+0`)
- **100M+ Cross-Platform Evidence:** `@blockical` TikTok **~100M** (*exact count unverified*) + PigPong `Sbx98IsG_vM` (**69.21M** Shorts)
- **Status:** **`LINK`** (requires user approval for 1-time `kit/` `npm install` [~30 MB], local `gsap.min.js` copy, `~/.claude/kit` link, `ffprobe` → `ffmpeg -i` patch in `kit/anim.py`, custom fortress `template.html`, and ASMR block SFX)
- **Estimated Build + Render Time:** ~30–60 min setup & fortress layout + **~4–10 min** HyperFrames WebGL render

---

## Recommendation

Pick **Option 1 (`drop-blocks-005`, 87/100)** to build today with zero new code, zero guns, and `PALETTE OK` (staggering upload 48 h after `drop-blocks-001`), or pick **Option 2 (`ladder-vs-sniper-005`, 81/100)** if you want our first completely non-overlapping `ladder` right now. If you are willing to wait ~1.5 days for a code unlock, **Option 3 (`F2+F1` Falling Anvils, 100\*)** directly unlocks the #1 102.99M gun-free format.
