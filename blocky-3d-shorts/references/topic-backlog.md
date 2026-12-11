# Topic backlog: ideas that need a new feature

The research council adds an idea here when it would have scored well but cannot be built yet. Each entry gives the idea, what it needs, its evidence, and how often the council has asked for it. Build from the top. When one is built, move it to "Built" and add it to `SKILL.md`.

| # | Idea | Needs | Evidence | Asked for |
|---|---|---|---|---|
| 1 | Absurd-weapon twist: a tank, a meteor, an orbital laser, or an anvil drop as the last round | a `twist_` routine with a camera cut or a falling object, a big impact and a smoke reveal | ref 02 (tank twist), ref 05 (boss laser), Scout #11 (*Avengers: Doomsday* Dec 18 / *Roblox* boss hype) | seeded 2026-12-09 + 2026-12-09 (Analyst & Judge 1446) |
| 2 | VS fight card ("our hero vs X") | a `vs` overlay mode and per-side verdicts | ref 05; the "impossible choice" format; Scout #11 (100* potential) | seeded 2026-12-09 + 2026-12-09 (1446) |
| 3 | Disintegrate fail (the armour bursts into particles, the hero dissolves) | a `fail_disintegrate` routine | ref 03 round 1 | seeded 2026-12-09 |
| 4 | Reversal pass (ricochets hit the enemy, the hero fights back) | a `pass_reversal` routine | ref 03 round 2, ref 05 round 2 | seeded 2026-12-09 |
| 5 | Glass twist (cracks, a fountain, the helmet shatters on landing) | a `twist_glass` routine | ref 03 round 3 | seeded 2026-12-09 |
| 6 | Liquids (water, oil, sub-zero ice, magma/lava, honey poured over each armour) | a metaball-pour routine, freeze-crack shader, and a 4-slot hotbar HUD | ref 04; "what-if physics" format; Scout #10 (*Minecraft Deep Freeze* Dec 8 launch, 89* potential) | seeded 2026-12-09 + 2026-12-09 (1446) |
| 7 | Progression counter ("1 → 32 768" or "1 vs 1,000" projectile swarm) | a progression-counter HUD, plus either a cloth camera or rigid-body projectile wave routine | ref 06; "progression timelines" format; Scout #9 (*Deep Freeze* Ice Ball swarm, 88* potential) | seeded 2026-12-09 + 2026-12-09 (1446) |
| 8 | Original hero mech suit (`AEGIS MECH`) | a new armour kind (own design, with thrusters) | ref 05; Scout #11 (*Doomsday* 563M trailer views / *Roblox* mech boss, 100* potential) | seeded 2026-12-09 + 2026-12-09 (1446) |
| 9 | "Indestructible Tungsten" armor is actually cake | matte-grey tungsten block armor kind + cake-slice interior twist routine (frosted sponge reveal) | "Everything is Cake" + "Indestructible Tungsten Cube" viral satire; Scout #8 (98* potential) | 2026-12-09 (1446) |
| ~~9~~ | **Upgrade ladder** (built 2026-12-09, see Built): "upgrading his armour until he survives" (one hazard, armour climbs a rung per tier, fail ×N then pass, rung counter) | a spec `ladder` mode: same gun every tier, fail routines that scale, a counter on the HUD | market scan: 30M (QbT3xibVxQo), 7.4M, 5M; the progression format | market scan 2026-12-09 |
| 10 | **Escalation count**: 1 → 10 → 100 → 10 000 projectiles vs our hero (plus 100 → 1M water beads in glass cube tank) | instanced projectiles (arrows, swords, spears) or 50K particle emitter + glass fracture | market scan: 26M, 19M, 10M; Oyen 48M / 31.7M; Scout #6 & #10 (2026-12-09) | market scan + council 2026-12-09 |
| 11 | **Realistic armour & cloth physics**: rigid-body plate shatter and `1 → 32,768` faces cloth blanket drop | Blender rigid-body and cloth bakes at low resolution; a `twist_physics` or new format | market scan: 34M (`Windie 3D`); 88.3M (`M2fine` cloth); Scout #5 & #8 | market scan + council 2026-12-09 |
| ~~13~~ | **Heart bar and big counter HUD** (built 2026-12-09, see Built) | `overlay.py` sprites and `beats.py` events | TDC 102.99M (hearts), M2fine 88M / Oyen 48M / TDC 85M (counters) | 10M+ scan 2026-12-09 |
| ~~14~~ | **Falling hazard for ladders** (built 2026-12-09, see Built) | `gun: "anvil"` on `rung_*` tiers | TDC "armour vs tower" 102.99M, "small to big" 20-39M | 10M+ scan 2026-12-09 |
| 17 | **Domino chain reaction (`F8`)**: ~60 candy tiles along S-curve → 3× gold monolith crash | Blender rigid-body S-curve placement + low tracking camera | Slate #2, Finn Prompt 42, 100M+ collective TikTok/Reels domino trend | council 2026-12-09 |
| 18 | **Blender voxel build (`F9`)** (alternative to `voxel` `LINK` skill) | Blender block-by-block drop order + dust slam + warm lights | `@blockical` TikTok ~100M, PigPong 69.2M (`voxel-fortress-005` routed to `minecraft` skill) | council 2026-12-09 |
| 15 | **Fall and gravity** (slate F6): the hero dropped on the Moon, Earth, Jupiter, the Sun; crater scales | a fall routine and the counter | TDC "different gravity" 62M | 10M+ scan 2026-12-09 |
| 16 | **Seasonal armour kinds**: gingerbread (Christmas), others per season | new armour kinds | seasonal slots in the slate | slate 2026-12-09 |
| 12 | **Guess card**: 3-4 armour icons in the first second, "Which one survives?" | an overlay card at t = 0 and a reveal | market scan: "which armour will save him" 5.1M and 5M; which mob survives 4.7M | market scan 2026-12-09 |

## Built

- **Upgrade ladder** (backlog #9, 2026-12-09): the `rung_fail` and `rung_pass` routines, `concept.py --ladder`, and the HUD's "TRY n" with red and green bar segments. See SKILL.md "Rules". Next to grow it: more fail endings (squashed flat, spun round), and the SMG and minigun as ladder guns.
- **10-Heart Bar (`F1`) & Falling Anvil Hazard (`F2`)** (backlog #13 & #14, 2026-12-09): `gun: "anvil"` on `rung_fail`/`rung_pass` swaps firearms for the red remote + sculpted falling anvil (`build_anvil` + karma rebound onto enemy in `rung_pass`), and `hearts: [10, ...]` draws the draining 10-pixel-heart bar (supporting half-heart near-misses like `[10, 0.5, 0]`) in `pixelart.py` + `overlay.py` (`projects/anvil-ladder-005`).
