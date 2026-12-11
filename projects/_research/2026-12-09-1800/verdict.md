# Judge Verdict (`2026-12-09-1800`)

**Council Goal:** Pick the highest-pull, IP-safe, monetizable 100M+-style Minecraft/blocky short concept across YouTube Shorts, TikTok, and Instagram Reels, acting as strict devil's advocate against `viral-playbook.md` (9-criterion 100-point rubric), `monetization.md`, `slate-30.md`, `history.jsonl`, and `shared/palette.py`.

---

## 1. Strict Audit Findings (Before Scoring)

1. **Armour-and-Gun Saturation (`history.jsonl`):** Two of four logged entries (`phone-vs-minigun-001`, `dragon-vs-sniper-002`) are already gun `armour_test` shorts (**50%** vs the `<= 1 in 5` rule in `viral-playbook.md` and `slate-30.md`). All `armour_test` gun pitches receive **`0 / 10`** on `Distance from the reference`, and gun-based `ladder` pitches are capped at **`<= 2/5 (4 / 10)`** (and temporarily push gun shorts to **3/5 = 60%** if built next).
2. **`palette.py` Rejections Caught in Review:**
   - **Scout #1** (`deepsea + frost + sunny`): **FAILS** `palette.py` (`pair`: `sunny` `#F2C23A` blends with `frost` `#E4ECF2`; `head`: `sunny` skin `#E8B48C` blends with yellow shirt).
   - **Scout #12** (`ocean -> sunset + pumpo + hoodie`): **FAILS** `palette.py` on the twist round (`figure`: `pumpo` `#F08A2A` melts into `sunset` wall `#DD7944`).
   - **Wildcards W1, W2, W3**: **ALL FAIL** `palette.py` (W1 uses reference pink `bubblegum` room; W2 `bolt` melts into `coral` and `sky`; W3 `white` shirt blends with `frost` skin).
3. **Code Verification (`beats.py` & `concept.py`):**
   - `concept.py --plan` (`from_plan()`) only supports `rung_*` ladders and `armour_test` routines (rejects `drop` `armor: "none"`). `drop` is driven via `concept.py --drop --counts ...`.
   - **Important `beats.py` line 262 catch on `ladder`:** `beats.tiers()` executes `if not gore and "launch" in (r.get("endings") or ()): d["ending"] = "launch"`. Because `rung_fail` includes `"launch"` in its `endings` tuple (`launch`, `knockdown`, `shatter`), setting `"gore": false` currently forces **every** `rung_fail` tier to play `launch` unless line 262 is narrowed to `apart`-only dismemberment (`d.get("ending") == "apart"`). Flagged for a 1-line fix before building any `ladder`.
   - `rung_pass` has `"poll": None` in `beats.py`, so ladder shorts show a green `✓` stamp rather than an end `✗ OR? ✓` poll.

---

## 2. Full Candidate Score Table (100-Point Rubric)

Criteria & weights (`viral-playbook.md`, each scored `0–5` and multiplied by `weight / 5`):
- **S** Stakes frame 1 (`15`) | **P** Proven format (`15`) | **E** Escalation (`15`) | **Y** Satisfying payoffs (`15`) | **J** Joke ending (`10`) | **C** Comment bait (`10`) | **D** Distance from ref (`10`) | **N** Novelty (`5`) | **F** Fit & length 15–30 s READY today (`5`)
- Candidates needing an unbuilt feature or `LINK` setup score **`0`** on `F` and **`0` Today** (`ex-Fit*` / `Built*` potential shown). Below `70` = rejected.

| Candidate (Source) | Style / Status | S (15) | P (15) | E (15) | Y (15) | J (10) | C (10) | D (10) | N (5) | F (5) | **Score Today** | **Potential** | Verdict / Notes |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`drop-blocks-005`**: *How Many Blocks Can He Take?* (Analyst #2 / Engine B1, `18.38 s`) | `blocky3d --drop` **READY** | 12 | 15 | 15 | 12 | 10 | 8 | 10 | 1 | 4 | **87** | 87 | **READY Winner (Overall, Zero Guns).** `1->20->200->2,000`, `deepsea+pumpo+lime`, `PALETTE OK`, `monetize_check` PASS. Docked `N=1` (same-day `drop` cube follow-up to `drop-blocks-001`); `F=4` (`--drop` CLI, not `--plan`). |
| **`ladder-vs-sniper-005`**: *Upgrading 6 Armors vs 1 Sniper?* (Judge-refined Analyst #1, `22.40 s`) | `blocky3d --plan` **READY** | 12 | 15 | 12 | 12 | 8 | 8 | 4 | 5 | 5 | **81** | 81 | **READY `--plan` Winner & Runner-Up Overall.** First `ladder` in `history.jsonl`, `grape->cherry+frost+lime`, `PALETTE OK`, `22.4 s` median. `D=4` (`<=2/5` gun ladder, `3/5` gun shorts temporarily); needs 1-line `beats.py:262` fix for `knockdown`/`shatter`. |
| **Engine A1**: *Upgrading Armor Until He Survives* (`ocean+red+frost`, 5 rungs, `18.80 s`) | `blocky3d --plan` **READY** | 12 | 15 | 9 | 12 | 8 | 8 | 4 | 4 | 5 | **77** | 77 | Passable (`PALETTE OK`), weaker than `ladder-vs-sniper-005` (no studio switch, repeats `red` & `leather`). |
| **Wildcard W4**: *Upgrading Armor Until It Stops a Sniper* (`charcoal+pumpo+violet`, 4 rungs, `15.20 s`) | `blocky3d --plan` **READY** | 12 | 15 | 9 | 12 | 8 | 8 | 4 | 4 | 5 | **77** | 77 | Passable (`PALETTE OK`), too short (`15.2 s`) and `phone` failing TRY 2 undermines the meme. |
| **Scout #2**: *Glass to Dragon Sniper Ladder* (`slate+frost+teal`, 5 rungs, `18.80 s`) | `blocky3d --plan` **READY** | 12 | 15 | 9 | 12 | 8 | 8 | 4 | 3 | 5 | **76** | 76 | Passable (`PALETTE OK`), repeats `dragon` vs `sniper` payoff and `teal`; flat grey room. |
| **Wildcard W5**: *Which Armor Survives the Sniper?* (`ocean+gobbo+hoodie`, `23.51 s`) | `blocky3d --plan` **READY** | 12 | 9 | 9 | 12 | 8 | 10 | 0 | 3 | 5 | **68** | 68 | **REJECT (< 70).** Gun `armour_test` (`D=0`), `phone` fails shotgun. |
| **Scout #1**: *2,000 Blocks vs One Guy* (`deepsea+frost+sunny`, `18.38 s`) | `blocky3d --drop` (`PAL` fail) | 12 | 15 | 15 | 12 | 10 | 8 | 10 | 1 | 0 | **0** | 83* (87 fixed) | **FAILS `palette.py`** (`sunny`+`frost` clash & `sunny` head/shirt blend). Fixed via `lime`/`white` = `drop-blocks-005` (`87`). |
| **Scout #12**: *Brick Phone vs Minigun Reversal* (`ocean->sunset+pumpo+hoodie`, `24.71 s`) | `blocky3d --plan` (`PAL` fail) | 12 | 9 | 12 | 12 | 8 | 10 | 0 | 1 | 0 | **0** | 64* (68 fixed) | **REJECT (< 70 + `PAL` fail).** `pumpo` melts into `sunset`; `D=0`; repeats `phone` + `minigun`. |
| **Wildcards W1 / W3**: *Diamond / Netherite vs Sniper* (`24.71 s`) | `blocky3d --plan` (`PAL` fail) | 12 | 9 | 12 | 12 | 8 | 10 | 0 | 3 | 0 | **0** | 66* | **REJECT (< 70 + `PAL` fail).** W1 hits `bubblegum` pink room; W3 `white` blends with `frost`; `D=0`. |
| **Wildcard W2**: *I Tested Every Armor Against a Sniper* (`17.49 s`) | `blocky3d --plan` (`PAL` fail) | 12 | 9 | 9 | 9 | 8 | 10 | 0 | 3 | 0 | **0** | 60* | **REJECT (< 70 + `PAL` fail).** `bolt` melts into `coral` and `sky`; `D=0`. |
| **Wildcard W6**: *Testing Emerald Armor With a Shotgun* (`coral+gobbo+hoodie`, `18.15 s`) | `blocky3d --plan` **READY** | 12 | 9 | 3 | 9 | 4 | 8 | 0 | 4 | 5 | **54** | 54 | **REJECT (< 70).** Shrinking threat (`shotgun -> shotgun -> smg`), no twist, `D=0`. |
| **Analyst #3**: *Upgrading Armor vs Falling Anvils* (`anvil-ladder-005`, `~20.0 s`) | `blocky3d` **Needs `F2+F1`** | 15 | 15 | 15 | 15 | 10 | 10 | 10 | 5 | 0 | **0** | **95* / 100*** | **#1 Backlog Feature Unlock (~1.5d dev).** Exact TDC **102.99M** formula, **zero guns**. |
| **Scout #5**: *1 to 32,768 Faces: Cloth Blanket Drop* (`~15 s`) | `blocky3d` **Needs `F4+F1`** | 15 | 15 | 15 | 15 | 8 | 8 | 10 | 5 | 0 | **0** | **91* / 96*** | **Backlog (~2–4d dev).** M2fine **88.28M** (`eBcweCFybdQ`); heavier CPU/iGPU cloth bake. |
| **Scout #10**: *100 to 1,000,000 Water Beads vs Glass Cube* (`~16 s`) | `blocky3d` **Needs `F7+F4`** | 15 | 12 | 15 | 15 | 8 | 8 | 10 | 5 | 0 | **0** | **88* / 93*** | **Backlog (~2–3d dev).** Oyen **48.0M** (`n94P9nqugmI`); uses fast 2.4 s particles + glass shatter. |
| **Analyst #4 / Scout #3**: *Building a Cozy Fortress Block by Block* (`~16–20 s`) | `voxel` (`minecraft`) **`LINK`** | 12 | 15 | 12 | 15 | 6 | 8 | 10 | 5 | 0 | **0** | **83* / 88*** | **#1 `LINK` Engine Pick (~4–10m render).** TikTok **~100M** (unverified exact) / PigPong **69.21M**. |
| **Scout #4 / Slate #2**: *It Only Took One Block* (`charcoal+white+pumpo`, `~18 s`) | `blocky3d` **Needs `F8`** | 12 | 12 | 12 | 15 | 8 | 8 | 10 | 5 | 0 | **0** | **82* / 87*** | **#2 Backlog Dev Unlock (~1d dev).** Next Slate #2 row; pure zero-language physics. |
| **Scout #9**: *Small to Colossal Absorb-Cube vs Tower* (`~20 s`) | `F7` Scale / `kurzgesagt` **`LINK`** | 12 | 12 | 15 | 12 | 8 | 8 | 10 | 5 | 0 | **0** | **82* / 87*** | **Backlog.** TDC **39.97M** (`CL33AdLdb2s`) + June 2026 Sulfur Cube mechanic. |
| **Scout #11**: *Levels of Fake Floors: Don't Stand Still!* (`~25–40 s`) | `two_half_d` **`LINK`** / `flat2d` | 15 | 12 | 12 | 12 | 8 | 8 | 10 | 5 | 0 | **0** | **82* / 87*** | **Backlog (~0.5–1.5d).** CJL **60.0M** + Deep Freeze Brittle Ice; `kit-src` JS export `LINK`, voice `PAID/LINK`. |
| **Scout #8**: *If Game Armor Had Real Physics* (`~21 s`) | `cartoon3d` **`LINK`** / `F4` | 12 | 12 | 12 | 15 | 8 | 8 | 8 | 5 | 0 | **0** | **80* / 85*** | **Backlog.** Windie **34.0M** (`NwL9OaMEYr4`). |
| **Engine D1**: *What If Armor Weighed 1,000 kg?* (Slate #20) | `cartoon3d` **`LINK`** | 12 | 12 | 12 | 12 | 8 | 8 | 10 | 5 | 0 | **0** | **79* / 84*** | **Backlog (`LINK`).** `zach-d-films` needs `kit/node_modules`, Windows `render.mjs` fix, `shots.js`. |
| **Scout #6**: *1 vs 10,000 Spears vs Plate Shield* (`~20 s`) | `cartoon3d` **`LINK`** / `F3` | 12 | 12 | 15 | 12 | 6 | 8 | 8 | 3 | 0 | **0** | **76* / 81*** | **Backlog.** Floating Destroyer **26.22M**; overlaps planned `xstyle-arrows-cartoon3d`. |
| **Scout #7 / Engine D3**: *Would You Rather: 1,000 Blocks or 1 Anvil?* | `stick_studio` **`LINK`** / `F10` | 15 | 12 | 9 | 6 | 6 | 10 | 10 | 5 | 0 | **0** | **73* / 78*** | **Backlog (`LINK`).** 18.0M–18.8M choices; minimal 2D line art lowers visual physics payoff. |

---

## 3. Why the READY Winner Won — and the `--plan` Runner-Up

- **Overall READY Winner — `drop-blocks-005` (`87 / 100`, `--drop --counts 1,20,200,2000 --seed 12`):**
  Wins today because it is **100% gun-free and bloodless** (`10/10` Distance from reference), keeps our channel inside the **1-in-5 armour-and-gun cap**, nails the **85.5M–88.3M** climbing-counter physics grammar (`1 → 20 → 200 → 2,000` real rigid bodies + gold karma block bonk + `"20,000 NEXT?"` tease), and verified cleanly under `PALETTE OK` (`deepsea + pumpo + lime`, 6/6 candy props) and `monetize_check.py`. Its sole weakness is **Novelty (`1/5`)**: `drop-blocks-001` (`1..1,000`) was built earlier today, so `drop-blocks-005` should be spaced at least 48 h after `drop-blocks-001`'s upload per `slate-30.md` #8 (`monetization.md` warns against back-to-back `"same template with numbers changed"` clones).
- **Highest-Scoring `--plan` READY Runner-Up — `ladder-vs-sniper-005` (`81 / 100`, verified in `plan.json`):**
  If you want **zero conceptual overlap with `drop-blocks-001` today**, `ladder-vs-sniper-005` (`22.40 s`, `grape → cherry`, `frost`, `lime`) is the strongest `--plan`-compatible short: it puts our **first `ladder`** into `history.jsonl` (`Novelty 5/5`), directly adapts TDC's **102.99M / 30.36M** `TRY n` upgrade grammar at the **22 s** median, alternates fail endings (`launch / knockdown / launch / knockdown / shatter`), and verifies cleanly with `concept.py --plan --dry` + `PALETTE OK`. Caveat: it temporarily pushes `history.jsonl` to **3/5 (60%)** gun shorts and needs a 1-line patch to `beats.py:262` so `knockdown`/`shatter` run with `gore: false`.

---

## 4. Backlog (Unbuilt & `LINK` Concepts Worth Unlocking Next)

| Priority | Concept & Benchmark Evidence | Ex-Fit* / Built* | What It Needs to Build |
|---:|---|---:|---|
| **1** | **Upgrading Armor vs Falling Anvils** (`anvil-ladder-005`) — TDC `Ts7OrYaqcCE` **102.99M** (2025-05-20, 36 s, `#1` buildable Short) | **95* / 100*** | **`F2 + F1` (~1.5 days in `build_scene.py`, `beats.py`, `overlay.py`):** add `hazard: "anvil" \| "tower"` falling rigid/keyframed slam + 10-pixel draining heart bar (`0.5` heart near-miss). Eliminates guns from ladders permanently. |
| **2** | **1 to 32,768 Faces: Realistic Cloth Blanket Drop** — M2fine `eBcweCFybdQ` **88.28M** (2025-03-29, 26 s) + `PEdnpYFx8to` **40.67M** + Blendy 3D **50.66M** | **91* / 96*** | **`F4 + F1` (~2–4 days):** Blender low-res cloth-subdivision bake routine (`1 → 64 → 1,024 → 16,384 → 32,768` faces) + sleeper bed rig + prank yank ending. |
| **3** | **100 to 1,000,000 Water Beads vs Glass Tank** — Oyen 3D `n94P9nqugmI` **48.0M** (2026-05, 16 s) & `9fIwJ7osvxI` **31.71M** | **88* / 93*** | **`F7` Particle Emitter + Tank + `F4` Shatter (~2–3 days):** glass cube boundary colliders + 50,000-sphere particle emitter (`2.4 s` measured bake) + outward glass burst. |
| **4** | **Building a Cozy Fortress Block by Block** (`voxel-fortress-005`) — `@blockical` TikTok **~100M** (*exact count unverified*) + PigPong `Sbx98IsG_vM` **69.21M** | **83* / 88*** | **`LINK` (`claude-animation-skills/skills/minecraft`, ~30–60m setup):** `npm install` in `kit/`, copy offline `gsap.min.js` from `GSAP-master.zip`, link `~/.claude/kit`, patch `kit/anim.py` `ffprobe` → `ffmpeg -i`, write custom fortress `template.html` + ASMR SFX. (Or `F9` in Blender ~1 day). |
| **5** | **It Only Took One Block (S-Curve Dominoes, Slate #2)** — `100M+` collective TikTok/Reels domino trend (*single-clip count unverified*) + Finn Prompt 42 | **82* / 87*** | **`F8` (~1 day in `build_scene.py`):** place ~60 candy tiles along S-curve (`charcoal + white + pumpo`, `PALETTE OK`), low follow camera, 3× giant gold finale tile. |
| **6** | **Small to Colossal Absorb-Cube vs Tower** — TDC `CL33AdLdb2s` **39.97M** + `QsgPCipOdDY` **22.81M** + *Chaos Cubed* (June 2026) | **82* / 87*** | **`F7` Scale (~1 day):** single scaling cube smashing tiered towers + size HUD (`10 CM → 100 M`), or `kurzgesagt` **`LINK`**. |
| **7** | **Levels of Fake Floors (Until LVL 99)** — CJL `Q6ZczNOASDM` **60.0M** + Alan Becker **70M–90M+** + *Deep Freeze* (Dec 8, 2026) | **82* / 87*** | **`two_half_d` (`kit-src`) `LINK` + `0.5–1.5d` set/story build:** link `tools/node_modules` Playwright, configure Kokoro/`PAID` ElevenLabs voice, build inked floor-trap 3D set + `story.js` passing `qa_motion.py`. |
| **8** | **If Game Armor Had Real Physics** — Windie 3D `NwL9OaMEYr4` **34.0M** (2026-05-11, 21 s) | **80* / 85*** | **`cartoon3d` `LINK` or `F4` (~2–4 days):** soft cloth tunic, flexing ring-mail, and brittle crystal shatter physics. |
| **9** | **What If Armor Weighed 1,000 kg? (Slate #20)** — 35M–37M smooth 3D what-if explainers | **79* / 84*** | **`cartoon3d` (`zach-d-films`) `LINK`:** `kit/node_modules` + Windows `fileURLToPath` patch in `render.mjs` + custom `src/shots.js` + Kokoro/SFX. |
| **10** | **1 vs 10,000 Spears vs Plate Shield** — Floating Destroyer `y2jUqHVfjAQ` **26.22M** (2026-03-15, 22 s) + Fredderiko `phZc8AQ7V8A` **10.03M** | **76* / 81*** | **`cartoon3d` `LINK` or `F3` (~1–2 days):** instanced projectile volley (`1 → 100 → 1,000 → 10,000`) + shield deflection (`xstyle-arrows-cartoon3d` already queued). |
| **11** | **Would You Rather: 1,000 Blocks or 1 Anvil? (Slate #6)** — Skydaaguy `xI3yUN5yAsk` **18.79M** + AAnana `1F144LhSqa4` **18.0M** | **73* / 78*** | **`stick_studio` `LINK` or `F10` (~1 day):** `npx hyperframes@0.8.34`, `brand.json` intake, `ffprobe` workaround (or two-camera split overlay in Blender). |
