# Judge's Verdict — Run `2026-12-09-1446`

- **Winner:** `dragon-vs-sniper-002` — **"Can Dragon Armor Survive a Sniper?"** (**94 / 100**, `26.64 s`)
- **Runner-up:** Analyst Pitch 2 (`emerald-vs-sniper-003`) — **"Can Emerald Armor Survive a Sniper?"** (**90 / 100**, `26.64 s`)
- **Plan verification:** `python blocky-3d-shorts/tools/concept.py --plan projects/_research/2026-12-09-1446/plan.json --dry` passed cleanly with zero errors or hue-contrast warnings (`fp=054b255f8c44`).

---

## Score Table (100-Point Rubric)

Rubric weights: **Stakes on frame 1** (15), **Topic pull** (20), **Escalation** (10), **Satisfying payoffs** (15), **Twist & joke ending** (15), **Comment bait** (10), **Novelty** (10), **Fit & length** (5; unbuildable features gate to `0` on Fit and move to Backlog).

| Candidate | Length / Shape | Stakes (15) | Pull (20) | Esc (10) | Payoffs (15) | Twist (15) | Bait (10) | Novelty (10) | Fit (5) | Total | Devil's Advocate Notes |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Winner (Upgraded Scout #6 / Analyst #2): `dragon-vs-sniper-002`** | `26.64 s` `fail-pass-twist` | 15 | 16 | 8 | 15 | 15 | 10 | 10 | 5 | **94** | `leather(apart) -> gold(crown,sparkle) -> dragon(midnight)`, `mint/imp/white`; zero #001 overlap, clean escalation, title matches R3 climax. |
| **Analyst #2: `emerald-vs-sniper-003`** | `26.64 s` `fail-pass-twist` | 15 | 16 | 8 | 15 | 15 | 8 | 8 | 5 | **90** | Strong `ocean -> midnight` contrast & scale shatter; repeats `copper`, `launch`, `halo` from `#001`; `iron` beating minigun less surprising than `gold`. |
| **Analyst #3: `netherite-vs-sniper-004`** | `28.89 s` `fail-pass-pass-twist` | 12 | 16 | 10 | 12 | 15 | 10 | 8 | 4 | **87** | Best 4-gun ramp (`shotgun -> SMG -> minigun -> sniper`) + Gold upset, but `fail_shotgun` R1 is milder and 13.3 s double-pass middle nears 30 s cap. |
| **Scout #2: `doomsday-armor`** | `26.64 s` `fail-pass-twist` | 12 | 16 | 8 | 15 | 15 | 6 | 8 | 4 | **84** | Timely *Doomsday*/*Marvel Rivals 11.5* tie-in, but title `"Is Emerald Armor Minigun-Proof?"` spoils R2, ignores R3 `netherite`, and hides `emerald` helm behind `crown`. |
| **Analyst #1: `dragon-vs-sniper-002` (raw)** | `21.67 s` `fail-pass-twist` | 12 | 16 | 6 | 12 | 15 | 10 | 6 | 5 | **82** | Reject: R2 `pass_smg` (`4.18 s`) shrinks below R1 `fail_shred` (`7.95 s`), repeats `pass_smg:phone` back-to-back with `#001`, and title teases R2 instead of R3. |
| **Scout #6: `holiday-imp-dragon` (raw)** | `24.71 s` `fail-pass-twist` | 12 | 16 | 8 | 12 | 15 | 8 | 6 | 5 | **82** | Strong `mint -> midnight` + `imp` holiday vibe & `gold -> dragon`, but `fail_shotgun:copper` is mild + repeats `copper`, `red` shirt matches `imp` skin, title spoils R2. |
| **Scout #1: `brittle-ice`** | `24.71 s` `fail-pass-twist` | 12 | 16 | 8 | 12 | 15 | 8 | 4 | 5 | **80** | Rides Dec 8 *Deep Freeze* launch (`BRITTLE ICE` + `frost`), but `glass`, `soot`, `teal` repeat `#001`, `iron -> diamond` echoes Ref 01, and title misaligns with R1. |
| **Scout #3: `shatterpoint-ladder`** | `26.64 s` `fail-pass-twist` | 12 | 12 | 8 | 15 | 15 | 8 | 6 | 3 | **79** | Fortnite tie-in invisible in generic shotgun; repeats `launch/halo/snap`; tan `dragon` (`#C2A574`) on yellow `lemon` (`#D3AD3D`) lacks contrast; shotgun title mismatches sniper. |
| **Scout #7: `year-end-gauntlet`** | `28.89 s` `fail-pass-pass-twist` | 12 | 12 | 10 | 12 | 15 | 8 | 6 | 4 | **79** | 4-gun ramp, but no absurd/meme hook; `fail_shotgun:copper` repeats `#001` and is mild; `dragon` on muted `slate`; title mismatches R1-R3. |
| **Scout #4: `brick-phone-2027`** | `24.71 s` `fail-pass-twist` | 12 | 16 | 8 | 9 | 15 | 8 | 4 | 3 | **75** | Reject: `pass_minigun` hides `phone`'s green visor behind `crown`; repeats `phone` & `gobbo` from `#001`; `"Before 2027"` off-screen only; `hoodie` low contrast on `ocean`. |
| **Wildcard #6** | `28.89 s` `fail-pass-pass-twist` | 12 | 16 | 8 | 9 | 15 | 8 | 4 | 3 | **75** | Reject: `pass_minigun` hides `phone`'s green visor; `chainmail` surviving SMG feels off; repeats `glass` and `phone` from `#001`. |
| **Wildcard #4** | `24.71 s` `fail-pass-twist` | 12 | 12 | 8 | 12 | 15 | 8 | 4 | 3 | **74** | Reject: green `emerald` blends into `lime` studio; no studio switch; `lime/gobbo/soot` repeat `#001`; sniper title mismatches R1-R2. |
| **Wildcard #1** | `18.69 s` `pass-twist` | 6 | 12 | 8 | 12 | 15 | 8 | 8 | 4 | **73** | Opens on `pass_minigun` (zero frame-1 destruction stakes); `lemon -> lime` weak yellow-to-green cut; no fail round or meme hook. |
| **Scout #5: `classic-2016-remade`** | `27.69 s` `fail-fail-pass-twist` | 12 | 12 | 4 | 12 | 15 | 8 | 2 | 4 | **69** | Below 70: `fail_shred` (`7.95 s`) -> `pass_smg` (`4.18 s`) shrinks R3 weapon spectacle; near-clone of Ref 01 (`bubblegum/grub/classic/leather-iron-diamond`). |
| **Wildcard #5** | `26.64 s` `fail-pass-twist` | 9 | 8 | 8 | 12 | 15 | 8 | 4 | 3 | **67** | Below 70: shredding `phone` in R1 breaks the indestructible-phone meme; `emerald` blends on `lime`; non-question title; repeats `#001` cast. |
| **Wildcard #3** | `19.35 s` `fail-pass-pass` | 12 | 12 | 8 | 9 | 0 | 2 | 6 | 4 | **53** | Below 70: no twist ending (`0` Twist), wastes `dragon` in `4.18 s` SMG, `lemon/grub` hue gap tight (`50.2°`). |
| **Wildcard #2** | `21.28 s` `fail-pass-pass` | 9 | 12 | 2 | 9 | 0 | 2 | 4 | 4 | **42** | Below 70: `minigun -> smg` shrinks R3 (exact `#001` bug), no twist ending, title `"Is Emerald Armor Minigun-Proof?"` is false (Emerald faces SMG). |
| **Backlog: Scout #8 (`Tungsten Cake`)** | Unbuilt | (15) | (20) | (8) | (15) | (15) | (10) | (10) | **0** | **0 (98*)** | Gate: needs tungsten armor + cake-slice interior twist routine. |
| **Backlog: Scout #11 (`Mech vs Laser Boss`)** | Unbuilt | (15) | (20) | (10) | (15) | (15) | (10) | (10) | **0** | **0 (100*)** | Gate: needs thruster mech + VS fight-card overlay + orbital-laser crater twist. |
| **Backlog: Scout #10 (`Sub-Zero & Lava Liquids`)** | Unbuilt | (15) | (16) | (8) | (15) | (12) | (8) | (10) | **0** | **0 (89*)** | Gate: needs fluid/metaball pour routine + 4-slot hotbar HUD. |
| **Backlog: Scout #9 (`1 vs 1,000 Swarm`)** | Unbuilt | (15) | (16) | (10) | (12) | (12) | (8) | (10) | **0** | **0 (88*)** | Gate: needs progression-counter HUD + swarm projectile wave routine. |

*\*Potential score if the unbuilt feature existed today; gated to 0 on Fit today per rubric.*

---

## Why the Winner Won

`dragon-vs-sniper-002` fixes the real flaws in every competing pitch while maximizing visual contrast and comment bait. Unlike Analyst Pitch 1 (which shrunk from `fail_shred` `7.95 s` down to `pass_smg` `4.18 s`, repeated `pass_smg:phone` back-to-back with `phone-vs-minigun-001`, and teased Round 2 in the title), our winner climbs steadily in duration and stakes (`7.95 -> 9.15 -> 9.54 s`), keeps 100% title alignment (`"Can Dragon Armor Survive a Sniper?"`), and introduces zero `#001` repeats. Round 1 shreds `leather`'s 6 individual chest strips before dismembering (`apart`) on `mint`, Round 2 creates an immediate comment-bait upset when red-caped `gold` (`crown` + `sparkle`) tanks a 40-rps minigun, and Round 3 hard-cuts to `midnight` so `dragon`'s horned, fanged bone skull and ~80 spiky scales shatter top-down on a `✓ OR? ✗` poll.

---

## Runner-Up

**Analyst Pitch 2 — `emerald-vs-sniper-003` (`90 / 100`, `26.64 s`):**
`fail_shred:copper (launch)` → `pass_minigun:iron (halo, sparkle)` → `twist_sniper:emerald (midnight)`, `ocean`, `imp`, `white`, `"Can Emerald Armor Survive a Sniper?"`. It shares the winner's airtight `7.95 -> 9.15 -> 9.54 s` escalation, high studio contrast, and top-down ~80-scale shatter, losing by 4 points only because it repeats three `#001` picks (`copper`, `launch`, `halo`), relies on `iron` (which `LESSONS.md` notes still lacks crisp chrome reflection cards), and lacks the "weak gold beat a minigun?!" comment-bait upset and skull silhouette of `dragon`.

---

## Backlog (Unbuilt Ideas & Evidence)

1. **Scout #11 — Flying Mech Suit vs Orbital-Beam Boss (`VS` Fight Card) — Would score `100 / 100`**
   - **Missing features:** Thruster mech armor (`topic-backlog #8`), `VS` fight-card overlay (`topic-backlog #2`), and orbital-laser crater twist (`topic-backlog #1`).
   - **Evidence:** *Avengers: Doomsday* trailer hit **563M views in 24h** ahead of its **Dec 18, 2026** premiere (`indiatimes.com`); *Roblox Mega Boss Survival* Peppermint Paradox Mech (`youtube.com`); matches `viral-playbook.md` Ref 05 ("Impossible Choice" VS cards + frame-0 thruster motion hook).
   - **IP-safe design:** Original blocky `"AEGIS MECH"` hero suit vs oversized emerald-and-steel `"DOOMBOT"` boss with a cyan orbital cannon.

2. **Scout #8 — "Indestructible Tungsten" Armor Is Actually Cake — Would score `98 / 100`**
   - **Missing features:** Matte-grey tungsten block armor kind + cake-cut interior twist routine (sliced chest revealing frosted sponge layers instead of gore).
   - **Evidence:** Viral **"Everything is Cake"** illusion shorts paired with **"Indestructible Tungsten Cube / Bulletproof Ceramic"** satire circulating across Shorts and TikTok (`mic.com`, `namu.wiki`, `youtube.com`; view counts unverified).
   - **IP-safe design:** Unbranded matte-grey `TUNGSTEN` block armor concealing original striped frosting and sponge geometry inside our blocky hero.

3. **Scout #10 — "What-If" Sub-Zero & Lava Liquid Pours Over 4 Armors — Would score `89 / 100`**
   - **Missing features:** Metaball/fluid pour routine + 4-slot hotbar HUD + freeze-crack shader (`topic-backlog #6`).
   - **Evidence:** *Minecraft* **Deep Freeze** (Java `26.4` / Bedrock `26.70`) launched **Dec 8, 2026** with Brittle Ice & Freezing hype (`minecraft.net`), paired with ASMR fluid-sim Shorts format (`viral-playbook.md` Ref 04).
   - **IP-safe design:** Unbranded 4-slot HUD (`ICE`, `OIL`, `LAVA`, `HONEY`) poured directly onto original `copper`, `iron`, `gold`, and `diamond` suits.

4. **Scout #9 — "1 Hero vs 1,000 Ice Projectiles" Swarm Counter — Would score `88 / 100`**
   - **Missing features:** Progression-counter HUD (`1 -> 1,000`) + rigid-body swarm/projectile wave routine (`topic-backlog #7`).
   - **Evidence:** **"1 vs 1000"** crowd physics & progression-counter Shorts are proven retention formats (`youtube.com`, `fluxnote.io`, `viral-playbook.md` Ref 06) boosted by this week's *Deep Freeze* Frostbite/Ice Ball clips.
   - **IP-safe design:** Original `diamond`-clad hero bracing against waves of generic blue ice cubes hurled by tiny `frost` clones.
