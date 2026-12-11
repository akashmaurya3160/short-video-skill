# Format Analyst Report (`2026-12-09-1446`)

## 1. What we keep repeating — and what to avoid this time

### History & performance audit
- **`concepts/performance.jsonl` does not exist yet**, so no posted short has retention, 48h view, or comment metrics to optimize against yet; every choice rests on `viral-playbook.md`, `format-study.md`, `breakdown.md`, and `LESSONS.md`.
- **`concepts/history.jsonl` has 1 generated short** (`phone-vs-minigun-001`, 21.3 s, `2026-12-08`):
  - **Story:** `fail_shred:glass | pass_minigun:copper | pass_smg:phone`
  - **Cast & Look:** `lime` studio, `gobbo` enemy, `teal` hero outfit, `ending: launch`, `gag: soot`, `flair: halo`, `two_line` title, `snap` pop, `icon_or` poll.
  - **Title:** `"I Tested Every Armor Against a Minigun"`
- **Workspace test/reference projects** (`armor-test`, `tank-test`, `mix-test`, `cartoon-check`) have also repeatedly exercised `bubblegum`/pink studios, `leather`, `chainmail`, `iron`, `gold`, `diamond`, and `netherite`, while **`emerald` and `dragon` have never appeared in any generated story or full-motion test** (only in the `kinds-test` lineup).

### Patterns and mistakes to avoid
1. **Shrinking weapon escalation (`phone-vs-minigun-001` bug):** Putting `pass_minigun` (9.15 s) in Round 2 and `pass_smg` (4.18 s) in Round 3 broke Viral Playbook Rule #4 (*"Never let the second round be smaller than the first"*). Every round must escalate in weapon danger, armor tier, or spectacle.
2. **Skipping the twist & comment poll:** `phone-vs-minigun-001` used `fail -> pass -> pass` with no `twist_*` round, dropping the late-shatter comedy and the `✗ OR? ✓` / `✓ OR? ✗` comment-bait poll (only `twist_sniper` triggers `end_poll` in `shared/beats.py`).
3. **Title-to-content mismatch:** Titling `phone-vs-minigun-001` `"I Tested Every Armor Against a Minigun"` promised a minigun gauntlet when 2 of 3 rounds used a shotgun and SMG. Use question titles (`"Can X Survive This?"`, `"Can X Survive a Sniper?"`, `"Which Armor Survives Every Gun?"`) that match the actual climax.
4. **Wasting joke/glass tiers & mismatched armor-routine pairs:**
   - Do not repeat `glass`, `copper` (as pass), `lime`, `gobbo`, `teal`, `launch`+`soot`+`halo`, or `snap`/`icon_or` back-to-back with `phone-vs-minigun-001`.
   - Keep `phone` out of `pass_minigun` (which hides the helmet for a flair and drops the iconic green-screen visor) and put `phone` in `pass_smg` where the full Brick Phone helmet + keypad chestplate shine.
   - Keep `twist_sniper` strictly on **scale armours** (`dragon`, `emerald`, `diamond`, `netherite`), because `routine_twist_sniper` shatters individual objects in `chest_parts` top-down (~80+ individual scales), whereas single-mesh plate/mantle/glass armours fall as one unbroken chunk.
5. **Render gaps still open (`LESSONS.md`):** Blood pools still read slightly lumpy/polka-dotted compared to Reference 02's thick liquid sheet, and chrome still lacks crisp white/black studio reflection cards—so choosing vivid contrasting studios (`grape`, `ocean`, `coral`, `midnight`, `lemon`, `cherry`) helps pools, edges, and titles read cleanly at phone size.

---

## 2. Three buildable pitches

> All three pitches were verified with `concept.from_plan()` against `concept.py --menu` with unique routines, lengths in 15–30 s, strictly increasing `armor_weak_to_strong` order, zero hue-contrast warnings, and valid pixel-font round titles.

---

### Pitch 1: `"Can Brick Phone Armor Survive This?"` (`dragon-vs-sniper-002`, 21.67 s)

```json
{
  "name": "dragon-vs-sniper-002",
  "tiers": [
    {"routine": "fail_shred", "armor": "leather", "title": "LEATHER ARMOR", "ending": "apart"},
    {"routine": "pass_smg", "armor": "phone", "title": "BRICK PHONE ARMOR"},
    {"routine": "twist_sniper", "armor": "dragon", "title": "DRAGON ARMOR", "studio": "cherry"}
  ],
  "studio": "grape",
  "enemy": "frost",
  "outfit": "sunny",
  "overlay": {"title": "two_line", "title_typeon": false, "pop": "big", "poll": "check_or_x"},
  "youtube_title": "Can Brick Phone Armor Survive This?",
  "hook": "Wait for the dragon armor round...",
  "hashtags": "#shorts #armor #blocky #animation #brickphone #dragon",
  "why": "Pairs the viral indestructible brick phone meme in the pass round with the first full-story appearance of our horned Dragon Armor on a dramatic purple-to-crimson studio switch.",
  "research": "projects/_research/2026-12-09-1446"
}
```

- **IP-safe original designs:** The viral Nokia 3310 "indestructible brick phone" meme (Ref 03) becomes **`BRICK PHONE ARMOR`** (`phone`—generic navy chassis, silver keypad panel, transparent green screen visor, zero brand text or logo). The Minecraft-style Villager shooter becomes **`frost`** (our pale icy character in a cobalt coat, top hat, and button nose), the hero wears our original **`sunny`** yellow outfit, and the boss tier **`DRAGON ARMOR`** (`dragon`) uses our procedural horned skull and spiky tan bone scales.
- **Why it holds a viewer:** On frame 1, the viewer immediately sees quilted `LEATHER ARMOR`, `frost` leveling a shotgun on vivid purple `grape`, and a curiosity-gap question title promising the brick phone gag. Escalation climbs cleanly across weapons and stakes—pump shotgun (`fail_shred`) → full-auto SMG (`pass_smg`) → slow-mo sniper (`twist_sniper`)—and across tiers (`leather` 0 → `phone` 5 → `dragon` 9). Every round delivers a rewatchable payoff: Round 1 rips leather strips with back-spray flecks, a glossy crimson blood pool, and blows the hero apart (`ending: "apart"`, unused in `history.jsonl`); Round 2 springs the meme reversal as `BRICK PHONE ARMOR` tanks 16 SMG rounds with bright white ricochet streaks flying across the purple frame while the hero watches through the green visor; Round 3 hard-cuts to a crimson `cherry` studio (`ref 03` style) where `DRAGON ARMOR` catches a slow-mo sniper bullet in the hero's mouth, spits it into the camera lens, then shatters ~80 spiky bone scales top-down and drops a green fart cloud. Ending on `✓ OR? ✗` (`check_or_x`) over the dimmed Dragon icon baits comments debating whether Dragon actually won (it stopped the shot!) or lost (it shattered anyway) and whether Brick Phone secretly outperformed Dragon.

| Criterion | Weight | Score (0–5) | Weighted | Notes |
|---|---:|---:|---:|---|
| Stakes on frame 1 | 15 | 5 | 15 | Leather + shotgun + `frost` + question title up at f0 |
| Topic pull | 20 | 5 | 20 | Viral brick phone meme + never-seen Dragon boss tier |
| Escalation | 10 | 4 | 8 | Shotgun → SMG → sniper & `cherry` cut (R2 is shorter at 4.18 s) |
| Satisfying payoffs | 15 | 4 | 12 | 3-shot shred/apart, SMG ricochet storm, ~80 dragon scale shatter |
| Twist and joke ending | 15 | 5 | 15 | Slow-mo bullet spit into lens + late shatter + fart gag |
| Comment bait | 10 | 5 | 10 | `✓ OR? ✗` poll + Phone-beat-Dragon debate |
| Novelty | 10 | 4 | 8 | First `dragon` & `leather` in history; `phone` was in #001 (wrong slot) |
| Fit and length | 5 | 5 | 5 | 21.67 s (matches Ref 01/03/05 sweet spot), 100% buildable |
| **Total** | **100** | — | **93** | |

---

### Pitch 2: `"Can Emerald Armor Survive a Sniper?"` (`emerald-vs-sniper-003`, 26.64 s)

```json
{
  "name": "emerald-vs-sniper-003",
  "tiers": [
    {"routine": "fail_shred", "armor": "copper", "title": "COPPER ARMOR", "ending": "launch"},
    {"routine": "pass_minigun", "armor": "iron", "title": "IRON ARMOR", "flair": "halo", "gag": "sparkle"},
    {"routine": "twist_sniper", "armor": "emerald", "title": "EMERALD ARMOR", "studio": "midnight"}
  ],
  "studio": "ocean",
  "enemy": "imp",
  "outfit": "white",
  "overlay": {"title": "two_line", "title_typeon": true, "pop": "big", "poll": "x_or_check"},
  "youtube_title": "Can Emerald Armor Survive a Sniper?",
  "hook": "Everyone thinks emerald beats iron.",
  "hashtags": "#shorts #armor #blocky #animation #emerald #sniper",
  "why": "Turns the fan-favorite emerald armor myth into a high-contrast ocean-to-midnight showcase with max-spectacle routines in every round (launch shred, minigun sparkle, top-down emerald scale shatter).",
  "research": "projects/_research/2026-12-09-1446"
}
```

- **IP-safe original designs:** The classic sandbox-game "secret Emerald Armor" fantasy becomes **`EMERALD ARMOR`** (`emerald`—original winged green helm, faceted emerald scale array, and leaf hip fringe painted in code). The classic nether-demon shooter becomes **`imp`** (our crimson-skinned horned character in dark purple robes with hook nose and gold eyes), facing our hero in the **`white`** shirt outfit, sculpted riveted **`COPPER ARMOR`**, and mirror-chrome **`IRON ARMOR`** muscle cuirass.
- **Why it holds a viewer:** Frame 1 pops on high-contrast `ocean` blue: crimson horned `imp`, bright bronze `COPPER ARMOR`, and a direct sniper challenge (`"Can Emerald Armor Survive a Sniper?"`) that withholds the promised Emerald tier and sniper until the final act. Round lengths strictly escalate (`7.95 s → 9.15 s → 9.54 s`), and each round uses our highest-spectacle routine: Round 1 tears `COPPER ARMOR` with three shotgun blasts, blood streaming onto the blue floor before launching the hero off-screen (`ending: "launch"`); Round 2 swaps Iron's helmet for a floating `halo`, spins up the minigun in a blizzard of white ricochet chips, blows the `imp` backward off-screen, and hits the clean `sparkle` gag (`✗` avoided—shiny `✓`); Round 3 hard-cuts to dark `midnight` indigo (`#323A68`) with a neon pink rim (`#FF4FD8`), making the glowing green `EMERALD ARMOR` look mythical right before the slow-mo sniper bullet shoots out the hero's mouth into the lens, all ~80 green scales shatter top-down, and the green gas gag + `✗ OR? ✓` poll (`x_or_check`) invite comments arguing why Iron tanked a minigun while "stronger" Emerald shattered to one sniper round.

| Criterion | Weight | Score (0–5) | Weighted | Notes |
|---|---:|---:|---:|---|
| Stakes on frame 1 | 15 | 5 | 15 | High-contrast `ocean` + `imp` + `copper` + sniper question hook |
| Topic pull | 20 | 4 | 16 | Strong "secret Emerald tier vs Iron" curiosity hook; no everyday meme |
| Escalation | 10 | 4 | 8 | Lengths climb `7.95 → 9.15 → 9.54 s` & `midnight` cut (`minigun → sniper` shifts from spray to pierce) |
| Satisfying payoffs | 15 | 5 | 15 | Max spectacle in all 3 rounds: 3-shot launch, minigun chip storm, emerald shatter |
| Twist and joke ending | 15 | 5 | 15 | Bullet spit at lens + helmet droop + emerald shatter + fart gag |
| Comment bait | 10 | 4 | 8 | `✗ OR? ✓` poll + Iron-vs-Emerald power debate |
| Novelty | 10 | 5 | 10 | First `emerald`, `imp`, `white`, `ocean → midnight`, `halo`+`sparkle` in history |
| Fit and length | 5 | 5 | 5 | 26.64 s, 100% buildable |
| **Total** | **100** | — | **92** | |

---

### Pitch 3: `"Which Armor Survives Every Gun?"` (`netherite-vs-sniper-004`, 28.89 s)

```json
{
  "name": "netherite-vs-sniper-004",
  "tiers": [
    {"routine": "fail_shotgun", "armor": "chainmail", "title": "CHAINMAIL ARMOR"},
    {"routine": "pass_smg", "armor": "gold", "title": "GOLD ARMOR"},
    {"routine": "pass_minigun", "armor": "diamond", "title": "DIAMOND ARMOR", "flair": "crown", "gag": "shades"},
    {"routine": "twist_sniper", "armor": "netherite", "title": "NETHERITE ARMOR", "studio": "lemon"}
  ],
  "studio": "coral",
  "enemy": "bolt",
  "outfit": "violet",
  "overlay": {"title": "two_line", "title_typeon": true, "pop": "big", "poll": "x_or_check"},
  "youtube_title": "Which Armor Survives Every Gun?",
  "hook": "No way gold actually survived round 2.",
  "hashtags": "#shorts #armor #blocky #animation #netherite #minigun",
  "why": "Uses all four buildable weapons in strict escalation (shotgun -> SMG -> minigun -> sniper) across a 4-tier ladder that surprises viewers when Gold stops the SMG and Netherite shatters on a coral-to-lemon cut.",
  "research": "projects/_research/2026-12-09-1446"
}
```

- **IP-safe original designs:** Every classic material tier (`chainmail`, `gold`, `diamond`, `netherite`) is procedurally generated geometry (link coif/mantle, crowned muscle cuirass with red cape, teal winged scale set, horned dark obsidian scale set) with zero game textures. The shooter is **`bolt`**, our original steel-grey sci-fi cyber-bot wearing a cobalt tunic with glowing cyan eyes and head antenna (not any branded game robot), facing our **`violet`** hero.
- **Why it holds a viewer:** Frame 1 establishes a vivid `coral` arena with `bolt`, silver `CHAINMAIL ARMOR`, and a 4-segment progress bar teasing a full gauntlet (`"Which Armor Survives Every Gun?"`). It is the only buildable shape that puts **all 4 weapons in strictly escalating firepower** (`shotgun` → `SMG` → `minigun` → `sniper`) across 4 distinct tiers (`chainmail` → `gold` → `diamond` → `netherite`). Round 1 hooks fast in 6.02 s with a shotgun chest tear and blood pool on coral; Round 2 (`4.18 s`) sparks instant disbelief and comments when `GOLD ARMOR`—notoriously "weak" in sandbox lore—stops 16 SMG rounds; Round 3 (`9.15 s`) unleashes `DIAMOND ARMOR` with a `crown` and `pass_minigun`, blowing `bolt` off-screen in a white chip storm and dropping the cool `shades` gag; Round 4 (`9.54 s`) hard-cuts to a bright yellow `lemon` studio with purple rim light so dark obsidian `NETHERITE ARMOR` pops cleanly for the slow-mo sniper pierce, mouth spit, ~80-scale shatter, fart cloud, and `✗ OR? ✓` poll.

| Criterion | Weight | Score (0–5) | Weighted | Notes |
|---|---:|---:|---:|---|
| Stakes on frame 1 | 15 | 4 | 12 | Crisp `coral` + `bolt` + `chainmail`; broader `"Every Gun"` title than single-armor dare |
| Topic pull | 20 | 4 | 16 | Full iconic 4-tier ladder + "Gold stopped an SMG?!" surprise; no meme item |
| Escalation | 10 | 5 | 10 | Strict 4-gun ramp (`shotgun → SMG → minigun → sniper`) + 4 tiers + `lemon` cut |
| Satisfying payoffs | 15 | 4 | 12 | Minigun chip storm + Netherite shatter shine; R1 single-blast `fail_shotgun` is milder than `fail_shred` |
| Twist and joke ending | 15 | 5 | 15 | Bullet spit into lens + late obsidian scale shatter + fart gag |
| Comment bait | 10 | 5 | 10 | `✗ OR? ✓` poll + guaranteed comments arguing over Gold surviving |
| Novelty | 10 | 4 | 8 | First 4-round short, `bolt`, `coral → lemon`, `violet`; armours overlap `armor-test`/`tank-test` |
| Fit and length | 5 | 4 | 4 | 28.89 s (near 30 s cap; two consecutive pass rounds risk slight mid-video sag) |
| **Total** | **100** | — | **87** | |

---

## 3. One feature to build next

**Build an Absurd-Weapon Twist routine (`twist_tank` / `twist_laser` / `twist_anvil`, Backlog #1) with a camera cut, big impact smoke reveal, and a "skeleton-inside-intact-armour" or "crater" gag.**

### Why this raises every future short the most
Right now, `shared/beats.py` has **five routines total, and only ONE `twist_` routine (`twist_sniper`)**. That single bottleneck constrains every future short in three measurable ways:
1. **Twist fatigue after short #1:** Every short that wants a twist + comment-bait poll (`end_poll`) is forced to repeat the exact same slow-mo bullet → mouth spit → top-down scale shatter → fart cloud ending.
2. **Broken climax when paired with `pass_minigun`:** Our highest-spectacle mid-round routine (`pass_minigun`, 40 rounds/sec + camera push + blowback) has nothing bigger behind it except a single sniper rifle. Look at Reference 02 (`Can Netherite Armor Stop a TANK`, 34.86 s, `reference-study/02/sheet_02.jpg` & `sheet_03.jpg`): cutting at 19.07 s to a wide shot of a **tank**, following the shell (23.5–25.5 s), detonating a screen-filling white fireball + billowing black smoke column (27.5–30.0 s), and revealing **a skeleton standing inside intact Netherite armor** (30.5–34.5 s) is why a 35 s short held viewers through Round 2's minigun without feeling repetitive or shrinking.
3. **Unlocks our highest-pull title & spectacle archetype:** Reference 05 (`Can Iron Man Armor Survive The TEST`, 21.08 s) likewise owes its climax to a boss enemy dropping in with an orbital laser + crater decal (`format-study.md` line 128). Adding just **one** absurd-weapon twist routine—reusing `reset_tier`'s existing per-tier camera reset (`LESSONS.md` line 102) and our dense black smoke/fireball sprite library (`fx_N6` / `smoke_trail`)—immediately lets `pass_minigun` escalate into an undeniable finale, removes the scale-armor-only restriction on twist endings (an intact cuirass with a charred skeleton inside works on *every* armor kind, including `iron`, `gold`, and `phone`!), and unlocks `"Can X Stop a TANK / LASER / ANVIL?"` titles across every future short.

*(Secondary visual note from `LESSONS.md` "Gaps vs the references": once `twist_tank` / `twist_anvil` breaks the routine bottleneck, adding invisible `visible_camera = False` reflection cards for crisp white/black chrome contrast and flattening the `fail_shred` blood pool from lumpy metaballs into a glossy thin sheet will polish every metallic armor and fail round across the board.)*
