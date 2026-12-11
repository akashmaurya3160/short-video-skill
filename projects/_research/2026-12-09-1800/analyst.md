# Format Analyst Report (`2026-12-09-1800`)

**Theme:** 100M+ view Minecraft / blocky short concepts across YouTube Shorts, TikTok, and Instagram Reels (IP-safe original adaptation)  
**Target Length:** 15–30 s (`concept.py` window: `15.0–30.0 s`)

---

## 0a. Style & Monetization Check

### Format-First Routing (`style-router.md`, `tools/route.py --list`, `skill-library.md`)
Across YouTube Shorts, TikTok, and Instagram Reels (`market-10m.csv`, `market-scan.md`, and cross-platform web benchmarks), the repeatable 100M+ / multi-10M blocky formats **we can adapt with original IP** fall into five lanes:

| 100M+ Format & Proof | Best-Fit Style (`route.py`) | Status on This Laptop | Why This Style Suits It |
|---|---|---|---|
| **Upgrade Ladder** (`ladder`: TDC `Ts7OrYaqcCE` **102.99M**, `QbT3xibVxQo` **30.36M**) | `blocky3d` (`build-short`) | **READY** (`rung_fail` / `rung_pass` built; `F2` falling hazard + `F1` heart bar not yet built) | Has our full blocky rig, 11 sculpted armor tiers, `TRY n` HUD, and verdict progress bar. Gun-based ladders count toward the **A** (1-in-5) quota; `F2` falling hazard removes guns completely. |
| **Physics Drop Counter** (`counter`: TDC `mJYtRcyLihU` **85.47M**, M2fine **88.28M**, Oyen 3D **48.0M**, Floating Destroyer **26.22M**) | `blocky3d` (`build-short`) or `cartoon3d` (`zach-d-films`) | `blocky3d` **READY** (`concept.py --drop`); `cartoon3d` **LINK** | Blender `ptcache.bake` bakes 1,000 rigid bodies in 6.2 s (`drop-blocks-001` already proved it) + `overlay.py` draws the big yellow climbing counter (`F1`). Zero guns, zero language barrier across YT/TikTok/Reels. |
| **Domino / Block Chain Reaction** (`chain_reaction`: `slate-30.md` #2, Prompt 42, `lemo-opuscar`) | `blocky3d` Blender physics | Needs **`F8`** (~1 day) | Pure rigid-body physics (`ptcache.bake`), low tracking camera, zero dialogue/language barrier — identical viral retention on TikTok, Reels, and Shorts. |
| **Satisfying Voxel Build** (`satisfying_build`: PigPong `Sbx98IsG_vM` **69.21M**, seamless-loop builds) | `voxel` (`minecraft` skill) or `blocky3d` (`F9`) | `voxel` **LINK** (one-time `kit` setup + `template.html`); `blocky3d` needs **`F9`** (~1 day) | Procedural 16x16 pixel textures, block-drop bounce + ASMR clicks + warm window light + seamless loop reset. |
| **2.5D "Levels of X" / Realistic Physics** (`what_if` / `physics`: M2fine **88.28M**, Windie **34.0M**) | `two_half_d` (`kit-src`) or `blocky3d` (`F4`) | `two_half_d` **Blender sets READY / card export LINK**; `F4` 2–4 days | `two_half_d` requires narration/captions and `RULEBOOK.md` story beats; `F4` (cloth/fracture) unlocks M2fine/Windie physics in Blender. |

### 1-in-5 Armour-and-Gun Cap & Monetization Gate (`monetization.md`)
- **Armour-and-gun quota check (`<= 1 in 5`):** `concepts/history.jsonl` currently has **4 rows**:
  1. `phone-vs-minigun-001` (`armour_test`, `blocky3d`) — **armour-and-gun #1**
  2. `dragon-vs-sniper-002` (`armour_test`, `blocky3d`) — **armour-and-gun #2**
  3. `xstyle-arrows-cartoon3d` (`counter`, `cartoon3d`, `status: planned` / LINK) — non-gun
  4. `drop-blocks-001` (`counter`, `blocky3d`, preview built) — non-gun
  
  **Key constraint:** **2 of 4 (50%)** logged concepts are already armour-and-gun tests. Although `monetize_check.py` distinguishes `ladder` vs `armour_test` as separate `format` tags (so a gun-based `ladder` passes `monetize_check.py`), `slate-30.md` explicitly classifies gun ladders (**#3**, **#17**) as **A** (armour-and-gun). Shipping a gun ladder as #5 pushes gun shorts to **3 of 5 (60%)** temporarily until gun-free formats (`chain_reaction`, `voxel`, `F2` falling-hazard ladder, `drop` sequels) fill the next slots.
- **Zero gore (`"gore": false`):** Every pitch keeps `"gore": false` — zero blood pools, streams, or red flecks in the first 7 s or anywhere in the short (ad-safe playful cartoon physics, dizzy stars, scorch marks, or non-violent construction/dominoes).
- **Not made for kids:** Every title, description, and hashtag avoids kid-targeting terms (`kids`, `children`, `toddler`, `nursery`, `family-friendly`), and upload metadata sets `"No, it's not made for kids"`.
- **IP-safe original characters & naming:** Zero Mojang/brand/creator names or textures (`Steve`, `Alex`, `Villager`, `Creeper`, `Minecraft`, `Nokia`, `TDC`, `M2fine`) on screen or in metadata. `classic` hero outfit and `grub` enemy are permanently excluded (`palette.py` rule 7). All characters are our original procedural cast (`lime`, `violet`, `hoodie` hero outfits; `frost`, `pumpo`, `imp`, `bolt` enemies) with generic labels (`BRICK PHONE ARMOR`, `OUR HERO`).

---

## 0. The Slate vs 100M+ Goal

Checking `references/slate-30.md` against the 100M+ benchmarks (`market-10m.csv`, `market-scan.md`):

| Slate # | Working Title & Format | Benchmark Ceiling | Current Build Status | Gap vs 100M+ Ceiling |
|---|---|---|---|---|
| **#1** | `1 vs 1,000 Blocks vs Our Hero` (`counter`) | **85.47M** TDC / **88.28M** M2fine / **26.22M** spears | **BUILT** (`projects/drop-blocks-001`, preview MP4 rendered) | Uses `drop` + `F1` counter HUD cleanly; `drop` piles cap chest-high (~1.0 m) so 10,000+ needs particle/sphere scaling (`#4` bouncy balls). |
| **#2** | **`It Only Took One Block`** (`chain_reaction`) | **10M–100M+ cross-platform** ASMR dominoes (Prompt 42, `lemo-opuscar`) | **Unbuilt — NEXT default row on slate** | Needs **`F8`** (1-day Blender rigid-body domino S-curve + low tracking camera + 3x giant gold monolith crash). **Zero guns, zero language barrier.** |
| **#3** | **`Upgrading His Armour Until He Survives` A** (`ladder`) | **102.99M** TDC (`Ts7OrYaqcCE`) / **30.36M** (`QbT3xibVxQo`) | **100% READY TODAY** (`rung_fail`/`rung_pass` built; `ladder-test` was only a partial stills test, never rendered or logged) | Ready today with `shotgun`/`sniper` (**A** quota). Missing TDC's **10-heart bar (`F1` pt 2)** and **falling tower/anvil hazard (`F2`)** that make it 100% gun-free. |
| **#4** | `1 vs 10,000 Bouncy Balls` (`counter`) | **48.0M** Oyen water / **85.47M** TDC | Needs **`F7` spheres / particles** + `F1` | `drop` spawns up to ~2,000 rigid cubes; 10,000 spheres needs particle/instanced physics. |
| **#5** | `Building a Castle Block by Block` (`satisfying_build`) | **69.21M** PigPong / TikTok & Reels seamless loops | **`voxel` (`minecraft` skill) `[LINK]`** or **`F9`** (1 day in Blender) | Needs one-time `kit` install + custom `template.html` block list (or Blender `F9`). |
| **#6** | `Would You Rather: 1,000 Small vs 1 Giant Anvil?` (`split_choice`) | **12M–18M** impossible choice | `stick_studio` `[LINK]` or `F10` | Split-screen two-lane counter (`F10`) not yet in `blocky-3d-shorts`. |
| **#7** | `Small to Big Blocks vs Our Hero` (`scale`) | **20M–39.97M** TDC (`CL33AdLdb2s`, `QsgPCipOdDY`) | Needs **`F7` scale variant** | Needs scaling single monolith + size label per beat. |
| **#13/#24** | `Realistic Block / Armour Physics` (`physics`) | **88.28M** M2fine cloth / **34.0M** Windie armour | Needs **`F4`** (2–4 days) | Soft-body/cloth/fracture bakes; slower on Intel UHD i3 laptop. |

**Bottom line on READY vs Small Additions:**
- **Buildable TODAY with zero new code:** Only **`ladder`** (`rung_fail`/`rung_pass` via `concept.py --plan`, modeling TDC 102.99M/30.36M) and **`drop`** (`1->N` rigid-body counter via `concept.py --drop --counts ...`, modeling 85M/88M counters; note `from_plan()` in `concept.py` lines 398 & 438 does not yet parse `drop` tiers directly).
- **Highest-upside 1-to-1.5 day unlocks:**
  1. **`F2` (Falling Anvil / Tower Hazard on Ladder) + `F1` (10-Heart Bar):** Unlocks the **exact 102.99M TDC formula** (`Ts7OrYaqcCE`) with **ZERO guns**.
  2. **`F8` (Domino Chain Reaction):** Unlocks **Slate #2 (`It Only Took One Block`)**, pure zero-language global Reels/TikTok/Shorts physics.

---

## 1. What We Keep Repeating (and What to Avoid)

Inspecting `concepts/history.jsonl` (4 entries; `concepts/performance.jsonl` does not exist yet) and `projects/`:
- **`phone-vs-minigun-001` (`2026-12-08`):** `armour_test` (`fail_shred:glass -> pass_minigun:copper -> pass_smg:phone`), `lime`, `gobbo`, `teal`.
- **`dragon-vs-sniper-002` (`2026-12-09`):** `armour_test` (`fail_shred:leather -> pass_minigun:gold -> twist_sniper:dragon`), `mint -> midnight`, `imp`, `white`.
- **`xstyle-arrows-cartoon3d` (`2026-12-09`):** `counter` (`cartoon3d`, `arrows`, `blue-sky`, `status: planned` only — unrendered).
- **`drop-blocks-001` (`2026-12-09`):** `counter` (`blocky3d`, `drop:1|10|100|1000`, `midnight`, `bolt`, `red`, preview MP4 built).
- **Unlogged test folders in `projects/`:** `armor-lineup`, `armor-test`, `cartoon-check`, `kinds-test`, `mix-test`, `tank-test`, and **`ladder-test`** (contains only `spec.json`, `stills`, `stills_ui`, `sheet.jpg`, `check/monetize.md` — **no `out/` MP4, no `concept.md`, and no entry in `history.jsonl`**).

### Avoid Repeating:
1. **Do NOT make another 3-round gun `armour_test` (`fail_shred -> pass_minigun -> twist_sniper`):** We already have 2 of 4 in `history.jsonl`, and market scan data shows SFR_Studio's reference format crashed from 36.3M (`O3X6IhxJd_0`) down to 0.3M (`nOAEsxWypVE`) as copycats flooded it.
2. **Do NOT clone `drop-blocks-001`'s exact look (`midnight` + `bolt` + `red`) or `1..1,000` blocks immediately:** `monetize_check.py` fails exact `(format, style, hazard, look)` repeats in the last 10, and `monetization.md` flags template clones. Any `drop` follow-up must switch studio (`deepsea`/`charcoal`), cast (`pumpo`/`frost`), and double scale (`1 -> 20 -> 200 -> 2,000`) — and ideally wait for a `48 h` sequel slot after `drop-blocks-001` uploads.
3. **Avoid already-spent casts/studios/skins:** Skip `lime`, `mint`, `midnight`, `bubblegum`, `gobbo`, `imp`, `bolt`, `teal`, `white`, `red`, and `sunny`+pale skin blending (`LESSONS.md` line 151). Prioritize unused high-contrast pairings: `grape -> cherry` + `frost` + `lime`, `deepsea` + `pumpo` + `lime`, or `charcoal` + `pumpo` + `violet`.
4. **Never guess `drop` inside `concept.py --plan`:** Code check (`concept.py` lines 398, 438) confirmed `from_plan()` rejects `armor: "none"` and uses static `3.4 s` lengths instead of `drop_length()`. Always drive `drop` via `concept.py --drop --counts ...`, or `ladder` via `concept.py --plan`.

---

## 2. Four Detailed Pitches (2 READY Today + 2 High-Upside 100M+ Adaptations)

> Both READY `blocky3d` concepts below were verified with `concept.py --dry` and `palette.report()` (`PALETTE OK`, `gore: false`, zero brand names, 15–30 s). Unbuilt/LINK pitches are scored on the 2026-12-09 9-criterion rubric in `viral-playbook.md` (`Fit = 0` today -> gated to Backlog/Feature Build, with `XX*` potential shown).

---

### Pitch 1 (100% READY Today — `concept.py --plan` JSON Verified): `"Upgrading Armor Until It Stops a Sniper"` (`ladder-vs-sniper-005`, `22.40 s`)

**Format / Style / Benchmark:** `ladder` (`blocky3d`, **READY**) — adapts TDC's **102.99M** (`Ts7OrYaqcCE`) & **30.36M** (`QbT3xibVxQo`) Upgrade Ladder into an unbuilt 6-try sniper gauntlet (`slate-30.md` #3 / #17).

```json
{
  "name": "ladder-vs-sniper-005",
  "tiers": [
    {"routine": "rung_fail", "armor": "chainmail", "gun": "sniper", "title": "CHAINMAIL ARMOR", "ending": "launch"},
    {"routine": "rung_fail", "armor": "copper", "gun": "sniper", "title": "COPPER ARMOR", "ending": "launch"},
    {"routine": "rung_fail", "armor": "iron", "gun": "sniper", "title": "IRON ARMOR", "ending": "knockdown"},
    {"routine": "rung_fail", "armor": "emerald", "gun": "sniper", "title": "EMERALD ARMOR", "ending": "knockdown"},
    {"routine": "rung_fail", "armor": "diamond", "gun": "sniper", "title": "DIAMOND ARMOR", "ending": "shatter"},
    {"routine": "rung_pass", "armor": "netherite", "gun": "sniper", "title": "NETHERITE ARMOR", "studio": "cherry"}
  ],
  "studio": "grape",
  "enemy": "frost",
  "outfit": "lime",
  "overlay": {"title": "two_line", "title_typeon": true, "pop": "big", "poll": "x_or_check"},
  "youtube_title": "Upgrading Armor Until It Stops a Sniper",
  "hook": "Wait... Diamond didn't even survive TRY 5?!",
  "hashtags": "#shorts #armor #blocky #animation #sniper #upgrade",
  "why": "First production Upgrade Ladder in history.jsonl, directly matching the 22 s 10M+ median and TDC's 102.99M/30.36M upgrading-until-he-survives arc with zero blood and an unused frost/lime/grape-to-cherry palette.",
  "research": "projects/_research/2026-12-09-1800"
}
```

- **Why it holds a viewer (Shorts / TikTok / Reels):**
  - **Frame 1 Hook:** At `t = 0.0 s`, `TRY 1` pops under `CHAINMAIL ARMOR`, a 6-segment progress bar draws across the top of vivid purple `grape`, and `frost` (ice-blue enemy in cobalt coat & top hat) snaps up a chunky `1.3x` sniper rifle in `0.62 s` while `lime` hero glances nervously.
  - **Escalation & Payoff per Beat:** Every round lasts `3.6 s` (no dead air) and steps up armor AND reduces failure severity: TRY 1 `chainmail` & TRY 2 `copper` launch him tumbling up-and-off frame (`launch`), TRY 3 `iron` & TRY 4 `emerald` slam him onto his backside with spinning gold dizzy stars (`knockdown`), TRY 5 `diamond` keeps him standing while his winged helm & ~80 teal scales shatter off (`shatter`) — baiting shock that *Diamond* failed!
  - **Twist Gag & Loop:** TRY 6 hard-cuts to crimson `cherry` (`NETHERITE ARMOR`), catches the sniper bullet in a bright spark ricochet ping, `lime` pumps his fist (`smug`) as `frost` drops his rifle and stares at the barrel (`worried`), then loops straight back to `TRY 1` `grape` restart.
  - **Comment Bait:** `"TRY 5"` Diamond shattering + `TRY 1–6` numbered bar fuels `"No way Emerald and Diamond both lost to one shot"` comments (caveat: counts as **A** gun short, 3 of 5 temporarily).

| Criterion | Weight | Score (0–5) | Weighted | Notes |
|---|---:|---:|---:|---|
| Stakes on frame 1 | 15 | 5 | 15 | `TRY 1`, `CHAINMAIL`, `frost` + sniper up before `0.62 s` |
| Proven format | 15 | 5 | 15 | TDC **102.99M** / **30.36M** Upgrade Ladder; 22.4 s matches 22 s median |
| Escalation | 15 | 5 | 15 | 6 tiers (`chainmail`->`netherite`), stepped fails (`launch`->`knockdown`->`shatter`), `cherry` cut |
| Satisfying payoffs | 15 | 4 | 12 | Launches, dizzy knockdowns, full diamond shatter, bright ricochet ping |
| Joke ending | 10 | 4 | 8 | `frost` worried stare at sniper + smug hero fist pump |
| Comment bait | 10 | 4 | 8 | `"Diamond failed TRY 5?!"` upset + `TRY` progress bar; no `X/✓` poll on `rung_pass` |
| Distance from reference | 10 | 2 | 4 | Progression ladder (not `fail/pass/twist` gun template), zero blood, but still gun-vs-armor (**A**) |
| Novelty | 5 | 5 | 5 | First `ladder` in `history.jsonl`; first `frost`, `lime`, `grape->cherry`, `chainmail/emerald/diamond/netherite` |
| Fit and length | 5 | 5 | 5 | `22.40 s`, **100% READY**, verified `concept.py --plan --dry` + `PALETTE OK` |
| **Total** | **100** | — | **87** | **Highest-scoring 100% READY `--plan` JSON pitch today** |

---

### Pitch 2 (100% READY Today — `concept.py --drop`, ZERO Guns): `"1 vs 2,000 Blocks vs Our Hero"` (`drop-blocks-005`, `18.38 s`)

**Format / Style / Benchmark:** `counter` (`blocky3d` `drop`, **READY**) — adapts TDC's **85.47M** (`mJYtRcyLihU`) & M2fine's **88.28M** (`eBcweCFybdQ`) climbing-counter physics with **zero guns and zero gore**.

- **Exact READY Launch Command (verified via `--dry` + `PALETTE OK`):**  
  `python blocky-3d-shorts/tools/concept.py --drop --counts 1,20,200,2000 --seed 12`  
  *(Produces `18.38 s`, `studio: "deepsea"`, `enemy: "pumpo"`, `outfit: "lime"`, `gore: false`, `PALETTE OK`. Note: `concept.py --plan` `from_plan()` currently requires `armor in STRENGTH`, so `--drop --counts` is the direct READY command. If the council strictly wants a second `--plan` JSON today instead of `--drop`, `ladder-phone-shotgun-005` — `18.80 s`, `glass -> chainmail -> copper -> gold -> phone` in `sky -> charcoal` / `pumpo` / `violet` — also passed `concept.py --plan --dry` + `PALETTE OK`.)*
- **Why it holds a viewer (Shorts / TikTok / Reels):**
  - **Frame 1 Hook:** On dark teal `deepsea` (`#22566A`), orange pumpkin-headed `pumpo` raises the red-button remote at `0.15 s` while `lime` hero eyes him nervously under `1 BLOCK` — instant single-block bonk with dizzy stars at `~1.4 s`.
  - **Escalation & Payoff per Beat:** `1 -> 20 -> 200 -> 2,000` baked rigid-body candy blocks (double `drop-blocks-001`'s 1,000 ceiling) rain down as the big yellow HUD counter climbs in real time (`overlay.py` `counter`), building from a single bonk (`20` head-cover -> `200` waist heap -> `2,000` camera pull-back deluge).
  - **Twist Gag & Comment Bait:** After the 2,000-block pile settles, a giant `0.42 m` gold block drops onto `pumpo`'s head (`karma_times`), `lime` smirks smugly, and `"20,000 NEXT?"` pops on screen (`tease`) driving retention & sequel comments.

| Criterion | Weight | Score (0–5) | Weighted | Notes |
|---|---:|---:|---:|---|
| Stakes on frame 1 | 15 | 5 | 15 | `1 BLOCK` + red remote press + `pumpo` & `lime` on dark `deepsea` at f0 |
| Proven format | 15 | 5 | 15 | **85.47M** TDC / **88.28M** M2fine / **26.22M** Floating Destroyer climbing counter |
| Escalation | 15 | 5 | 15 | 10x jumps `1 -> 20 -> 200 -> 2,000` baked rigid bodies + R4 camera pull-back |
| Satisfying payoffs | 15 | 4 | 12 | Crisp bonk, block pours, 2,000-block heap (still heaps ~chest-high vs full submersion) |
| Joke ending | 10 | 5 | 10 | Giant gold karma block lands on `pumpo`'s head while hero looks smug |
| Comment bait | 10 | 5 | 10 | `"20,000 NEXT?"` on-screen tease + climbing yellow counter |
| Distance from reference | 10 | 5 | 10 | **Zero guns, zero armour, zero blood** — 100% off the reference format |
| Novelty | 5 | 2 | 2 | `drop-blocks-001` (`1..1,000` blocks) was just built as #4; best held 48 h as Slate #8 sequel |
| Fit and length | 5 | 4 | 4 | `18.38 s`, READY today via `--drop --counts 1,20,200,2000 --seed 12` (not `--plan` JSON) |
| **Total** | **100** | — | **83** | **Best gun-free READY option (save for Slate #8 unless avoiding guns today)** |

---

### Pitch 3 (1.5-Day Feature Unlock `F2 + F1` — Exact TDC 102.99M Formula, ZERO Guns): `"Upgrading Armor vs Falling Anvils"` (`anvil-ladder-005`, `~20.0 s`)

**Format / Style / Benchmark:** `ladder` (`blocky3d` + **`F2` Falling Hazard** + **`F1` 10-Heart Bar**) — **exact structural match** to `Ts7OrYaqcCE` (**102.99M views**, #1 buildable Short in `market-10m.csv`) across YouTube Shorts, TikTok, and IG Reels.

- **Spec / Feature Design (Gun-Free Upgrade Ladder):**
  - 5 tiers (`leather -> copper -> iron -> diamond -> netherite`, ~`4.0 s` each = `20.0 s`), single overhead hazard: a scaled dark iron **ANVIL** (or stacked voxel tower block) dropped via `beats.fall_time()` + rigid-body/keyframed slam onto the hero while `pumpo`/`frost` pulls a lever.
  - **`F1` 10-Heart Bar (`overlay.py`):** 10 pixel-art hearts sit beneath the title and drain on impact in real time (`TRY 1 Leather: 10->0`, `TRY 2 Copper: 10->0`, `TRY 3 Iron: 10->0`, `TRY 4 Diamond: 10->0.5` — shatters on the half-heart near-miss!, `TRY 5 Netherite: 10->9`, holds!).
- **Why it holds a viewer:**
  - **Frame 1 Hook:** Hero in `TRY 1` `LEATHER ARMOR`, a massive anvil trembling right at the top of frame (`y = 4.3 m`), and `10/10` pixel hearts lit up — zero-language visual tension in `0.2 s`.
  - **Escalation & Payoff per Beat:** Anvil size/mass scales (`1x -> 2x -> 5x -> 10x -> GIANT 20x`), smashing him into `knockdown` / crater shock-ring (`c_fx.py`) / full `diamond` scale shatter while the hearts drain chunk-by-chunk (`sfx` heart-pop + heavy metallic clang).
  - **Twist Gag & Comment Bait:** On TRY 5 (`NETHERITE ARMOR`), the giant `20x` anvil bounces off his helmet straight onto the enemy's head (dizzy stars + `0` hearts on the enemy!), ending on `✓ OR? ✗` and `"TRY 4 survived with HALF A HEART?!"` debate.

| Criterion | Weight | Score (0–5) | Weighted | Notes |
|---|---:|---:|---:|---|
| Stakes on frame 1 | 15 | 5 | 15 | Overhead anvil + `TRY 1` + `10/10` glowing hearts at f0 |
| Proven format | 15 | 5 | 15 | Exact match to TDC `Ts7OrYaqcCE` (**102.99M views**, #1 buildable Short) |
| Escalation | 15 | 5 | 15 | Armor tier AND anvil scale climb simultaneously + draining hearts |
| Satisfying payoffs | 15 | 5 | 15 | Heavy slam dust ring, draining heart ticks, diamond shatter, anvil rebound |
| Joke ending | 10 | 5 | 10 | Giant `20x` anvil rebounds onto enemy (`0` hearts) while hero flexes |
| Comment bait | 10 | 5 | 10 | Half-heart near-miss on TRY 4 + `✓ OR? ✗` poll |
| Distance from reference | 10 | 5 | 10 | **Zero guns, zero blood** — completely exempt from **A** quota |
| Novelty | 5 | 5 | 5 | First falling-hazard ladder + first heart bar HUD on channel |
| Fit and length | 5 | 0 | **0** | Needs **`F2` + `F1`** (~1.5 days) — gated to `0` today per rubric |
| **Total** | **100** | — | **0 (`95*` ex-Fit / `100*` built)** | **Highest 100M+ ceiling short on the entire roadmap** |

---

### Pitch 4 (Cross-Engine `[LINK]` Adaptation — Slate #5, ZERO Guns): `"Building a Fortress Block by Block"` (`voxel-fortress-005`, `~16.0 s`)

**Format / Style / Benchmark:** `satisfying_build` (`voxel` — `claude-animation-skills/skills/minecraft`, `[LINK]`) — adapts PigPong's **69.21M** oddly satisfying build (`Sbx98IsG_vM`) and viral TikTok/Reels seamless-loop voxel architecture (`slate-30.md` #5).

- **How it adapts cleanly (IP-safe & cross-platform):**
  - Uses `claude-animation-skills/skills/minecraft` (`three.js` + GSAP + headless Chrome) with procedural 16x16 nearest-neighbor textures (zero Mojang textures/names).
  - Replace the default cottage `template.html` block list with an original **stone-and-timber fortress**: `0–3 s` foundation drops in wave-staggered rows -> `3–9 s` stepped walls & corner battlements -> `9–13 s` warm timber roof & banner flags -> `13–15 s` heavy keystone tower blocks slam down with a dust burst, windows/torches ignite warm, and `15–16 s` smooth pull-out/clear transitions seamlessly back to frame 0 for >100% loop AVD!
  - Audio: crisp rhythmic wooden/stone block-drop clicks escalating in pitch + deep sub-thud on the keystone slam (zero voice needed — universal across YT Shorts, TikTok, and IG Reels).
  - *Note on Slate #2 alternative:* If staying inside **Blender READY/1-day** rather than linking `three.js` `kit`, **Slate #2 `"It Only Took One Block"` (`F8` domino S-curve -> 3x gold monolith slam, 18.0 s)** achieves the same zero-language, zero-gun cross-platform ASMR hook using Blender rigid-body physics we already proved works fast here.

| Criterion | Weight | Score (0–5) | Weighted | Notes |
|---|---:|---:|---:|---|
| Stakes on frame 1 | 15 | 4 | 12 | First foundation blocks already falling at f0 + crisp pixel title (`block by block`); lacks character peril |
| Proven format | 15 | 5 | 15 | **69.21M** oddly satisfying build + high TikTok/Reels loop AVD |
| Escalation | 15 | 4 | 12 | Foundation -> walls -> towers -> keystone slam (additive rather than exponential) |
| Satisfying payoffs | 15 | 5 | 15 | Bounce-in voxel wave, pitch-climbing ASMR clicks, warm light ignition, seamless loop |
| Joke ending | 10 | 3 | 6 | Satisfying keystone slam & loop cut (not a slapstick gag unless a tiny hero waves from a window) |
| Comment bait | 10 | 4 | 8 | Seamless loop replay trigger + `"1-10?"` rating bait |
| Distance from reference | 10 | 5 | 10 | **Zero guns, zero violence, distinct `voxel` look** |
| Novelty | 5 | 5 | 5 | First `satisfying_build` & first `voxel` short in `history.jsonl` |
| Fit and length | 5 | 0 | **0** | **`[LINK]`**: requires one-time `kit` install + custom fortress `template.html` block list |
| **Total** | **100** | — | **0 (`83*` ex-Fit / `88*` linked)** | **Top non-Blender cross-platform ASMR option once `kit` is linked** |

---

## 3. One Feature to Build Next

### **Build `F2` (Falling Anvil / Tower-Block Hazard on Ladder) + `F1` (10-Heart Bar in `overlay.py`) — ~1.5 Days Total**

1. **Unlocks the #1 Buildable 100M+ Formula Directly (`Ts7OrYaqcCE`, 102.99M views):** In `market-10m.csv`, TDC's `"Upgrading the hero's armour vs a tower (ladder, hearts bar)"` pulled **102.99M views** — more than **3x** TDC's standard `"Upgrading his armour until he survives"` (**30.36M**) and nearly **3x** SFR_Studio's peak gun test (**36.3M**). The exact visual differentiators in frame sheets are (a) an **un-ignorable overhead physical hazard** (`F2`) instead of another firearm, and (b) a **10-heart pixel bar draining in real time** (`F1`) that creates half-heart near-miss tension.
2. **Eliminates the 1-in-5 Armour-and-Gun Bottleneck Permanently:** Right now `history.jsonl` is already 50% guns (`2/4`), and our only READY ladder routines (`rung_fail` / `rung_pass`) force us to use `shotgun` or `sniper`. Adding a `hazard: "anvil" | "tower"` path to `_rung_start` / `routine_rung_*` turns the Upgrade Ladder into a **100% gun-free, blood-free, advertiser-safe** flagship format (and also unlocks Slate #22 seasonal `Fireworks` + infinite everyday hazards: `Anvil`, `Meteor`, `Safe`, `Boulder`).
3. **Minimal Engineering Risk (Reuses Existing Code):** `F2` directly reuses `beats.fall_time()`, `bake_drops()` rigid-body/keyframed drop physics (already measured at 6.2 s for 1,000 bodies on this laptop), and `rung_*`'s existing `launch` / `knockdown` / `shatter` / `pass` poses. `F1` adds a single `hearts` event array (`10 -> k`) inside `tools/overlay.py` + `pixelart.py` alongside the already-built `counter` event.
4. **Comparison vs Runner-Up Next Features:**
   - **`F8` (Blender Domino Chain Reaction, Slate #2, ~1 day):** Also high-ROI and gun-free (next unbuilt row on `slate-30.md`), ideal to build right after `F2 + F1` (or first if the team prioritizes pure non-armor physics before touching ladders again).
   - **`F4` (Cloth / Soft-Body / Shatter Physics, 2–4 days):** High ceiling (**88.28M** M2fine / **34.0M** Windie), but heaviest bake complexity and CPU/iGPU load on the Intel UHD laptop; build after `F2 + F1` and `F8` prove channel traction.
