# The next 30 shorts (planned 2026-12-09)

Built from `market-scan.md` ("10M+ deep dive"), whose data is in `market-10m.csv`. Of 157 blocky Shorts over 10M views, the ones we can make are:
- **escalation** (one hazard, a number or armour tier climbs): TDC's ladder got 102M;
- **physics on a toy** (cloth, armour that breaks like its material): median 34M;
- **our armour test**: the reference got 36M, but it is crowded now.

Everything else (gameplay, live action, skits with the game's characters) is out of our lane.

## Rules for every short in this slate

1. **One idea that climbs.** One hazard, and every beat is a bigger number, a bigger size or a stronger tier. No unrelated rounds. **Armour-and-gun at most 1 short in 5.**
2. **The number is on screen**: a "TRY n", a counter or a draining heart bar.
3. **Sequels fast.** Check views 48 h after each upload. One that is clearly ahead of the others gets a "2" within two days. Spend a reserved slot on it, or push the plan down a row. A part 2 often beats part 1: Windie's armour physics went 1.4M to 34M, Oyen's fluid 17M to 48M.
4. **Gore off** (`"gore": false`) unless a short needs otherwise: it keeps every short ad-safe.
5. **Titles**: a number or "vs", no game names (IP rule). The working titles are below; `concept.py` writes the final one.
6. **One Blender job at a time.** Final renders go overnight. One short a day is the target, and the order matters more than the dates.

## The slate (reordered 2026-12-09: the new formats lead, armour-and-gun at most 1 in 5)

The first order put ten armour ladders and tests first, so `/build-short` kept making the reference video. Now the
formats the 10M+ research found lead, each in the engine `skill-library.md` picks for it, and armour-and-gun shorts are
6 of 30 (marked **A**). The date is the target upload at one a day from 2026-12-10.

| # | Date | Working title | Format | Engine | Set-up | Needs | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | 12-10 | 1 vs 1,000 Blocks vs Our Hero (**built**: `projects/drop-blocks-001`) | counter | Blender physics | rounds of 1, 10, 100, 1,000 baked rigid-body blocks drop on the hero; a big counter; he digs out or gets buried | F7, F1 | spears 26M, "1 vs 100,000" 19M, physics median 34M |
| 2 | 12-11 | It Only Took One Block | chain reaction | Blender physics | ~60 block dominoes in an S across the studio, the last hits a giant block that falls next to the hero | F8 | prompt 42; satisfying physics |
| 3 | 12-12 | Upgrading His Armour Until He Survives **A** (**built**: `projects/ladder-vs-sniper-005` + gun-free `projects/anvil-ladder-005`) | ladder | blocky 3D | sniper 6-try (`ladder-vs-sniper-005`) & `F2` anvil + `F1` hearts (`anvil-ladder-005`) | built | TDC 102M |
| 4 | 12-13 | 1 vs 10,000 Bouncy Balls (`drop-blocks-005` built `1→2,000` sequel slot ready for #8) | counter | Blender physics | balls fill the studio around the hero, 1 → 10,000, up to his neck | F7, F1 | fluid 100 → 1M 48M |
| 5 | 12-14 | Building a Castle Block by Block (**routed/built**: `projects/voxel-fortress-005`) | satisfying build | `voxel` (`minecraft` skill, Colab-ready) or Blender voxel | foundation, walls, towers; the last block slams with a dust puff; lanterns light | built (`template.html` + ASMR SFX) | "oddly satisfying" 69M / ~100M TikTok |
| 6 | 12-15 | Would You Rather: 1,000 Small Anvils or 1 Giant Anvil? | split choice | stick-figure-studio split-compare (or Blender versus) | guess prompt at 0 s, both play out, "Comment 1 or 2" | LINK setup or F10 | impossible-choice lane |
| 7 | 12-16 | Small to Big Blocks vs Our Hero | scale | Blender physics | one block, bigger every beat, size label; the last is absurd | F7 | TDC small to big 20-39M |
| 8 | 12-17 | (reserved) | | | part 2 of the best of #1-7 | | sequel rule |
| 9 | 12-18 | How Many Blocks to Fill the Room? | counter | Blender physics | the studio fills; the counter races; a door opens at the end | F7, F1 | "How many X to Y?" 21M |
| 10 | 12-19 | Can Leather Armour Stop a Shotgun? **A** | armour test | blocky 3D | fail, pass, twist | built | reference 36M |
| 11 | 12-20 | 100 Dominoes vs 1 Giant Domino | chain reaction | Blender physics | part 2 of #2, longer chain, a bigger final piece | F8 | sequel rule |
| 12 | 12-21 | He Was Mean to Everyone... Until Karma | block story | Blender (our rig) | Finn W04 grammar: in danger at 0 s, a helper, a sepia flashback, payback | F11 | finn W04 (claim: 10M+ new channels) |
| 13 | 12-22 | Realistic Block Physics: Jelly vs Glass vs Stone | physics | Blender physics | the same drop on three materials: wobble, shatter, thud | F4 | Windie 34M |
| 14 | 12-23 | Building a Gingerbread House Block by Block | satisfying build | Blender voxel | Christmas: icing blocks, candy roof | F9 | seasonal |
| 15 | 12-24 | Different Gravity vs Our Hero | counter | Blender physics | the hero drops on the Moon, Earth, Jupiter, the Sun; the crater scales | F6 | TDC "different gravity" 62M |
| 16 | 12-25 | (reserved) | | | best sequel | | |
| 17 | 12-26 | Upgrading Armour Until It Stops a Sniper **A** | ladder | blocky 3D | sniper; 6 tries | built | TDC 102M |
| 18 | 12-27 | 1 vs 10,000 Arrows vs Diamond Armour **A** | counter | Blender physics | an arrow volley: 1, 10, 100, 1,000, 10,000 | F3, F1 | 20,000 spears 26M |
| 19 | 12-28 | In This Town, If You Jump, You Float | rules story | kit-src 2.5D or Blender (our rig) | Finn W06/W08 grammar, kid narrator | F11 or LINK | blocky-avatar story channels |
| 20 | 12-29 | What If Armour Weighed 1,000 kg? | what-if | zach-d-films | a chain of bigger consequences | LINK | 3D cartoon what-if 35-37M |
| 21 | 12-30 | 1,000 Marbles Down a Block Staircase | chain reaction | Blender physics | marbles cascade down a voxel staircase into a bucket | F8 | satisfying physics |
| 22 | 12-31 | Fireworks vs Our Hero **A** | ladder | blocky 3D | New Year: rockets as the hazard | F2 | seasonal |
| 23 | 01-01 | Small to Big Planets vs a Tower | scale | kurzgesagt | planets to scale | LINK | planets 22M |
| 24 | 01-02 | Realistic Armour Physics **A** | physics | Blender physics | cloth leather and chainmail, rigid plates, diamond fractures | F4 | Windie 34M |
| 25 | 01-03 | Levels of Cannonballs vs a Block Castle | ladder (not armour) | Blender physics | the castle from #5 against bigger and bigger cannonballs | F7, F9 | Ricks "Levels of Pirate Cannonballs" |
| 26 | 01-04 | (reserved) | | | best sequel | | |
| 27 | 01-05 | 1,000,000 Blocks vs Our Hero | counter | Blender physics (particles) | the counter goes past a million: particles, not rigid bodies | F7, F1 | "1 vs 100,000" 19M |
| 28-30 | 01-06 to 01-08 | (reserved) | | | best sequels | | |

The mix:
- 7 counters, 4 chain reactions, 3 satisfying builds, 2 scale, 2 physics, 2 stories, 1 split choice and 1 what-if;
- 6 armour-and-gun shorts (**A**);
- 7 reserved for sequels.

Three are seasonal: #14, #22 and #27.

## Features, in the order the slate needs them

| Id | Feature | Where | Size | First needed |
|---|---|---|---|---|
| F7 | **Physics drop routine** (built 2026-12-09: `drop`, `concept.py --drop`): N rigid-body blocks (or particles past ~2,000) drop on or around the hero, baked; rounds of 1, 10, 100, 1,000; the hero reacts; dust puffs | `blender/build_scene.py` + bake (timings in LESSONS "Borrowed") | 1 day | #1 (12-10) |
| F1 | **Big counter & 10-heart bar in the HUD** (counter & `heart_bar` built 2026-12-09): big climbing number + draining 10 pixel hearts (`hearts: [10, 0.5, 0]`) | `tools/overlay.py` + `tools/pixelart.py` | done | #1 / #3 |
| F8 | **Domino or chain routine**: tiles placed on a curve, baked, the camera follows the front | `build_scene.py` | 1 day | #2 (12-11) |
| F9 | **Voxel build routine**: blocks drop in order with a bounce (minecraft-skill order), the last slams, lights on | `build_scene.py` | 1 day | #5 (12-14) |
| F10 | **Split screen**: two lanes, two counters, a verdict | overlay + two cameras, or stick-figure-studio | 1 day | #6 (12-15) |
| F11 | **Dialogue story kit**: talking-avatar strip, a free voice per character, one-word captions | Kokoro setup + overlay | 2 days | #12 (12-21) |
| F2 | **Falling hazard for ladders** (`gun: "anvil"` built 2026-12-09): overhead falling anvil triggered by remote, scales per try, karma rebound on pass | `build_scene.py` + `beats.py` + `sfx.py` | done | #3 / #22 |
| F3 | Volleys of instanced arrows or swords | instancing | 1-2 days | #18 |
| F4 | Physics materials (soft body, fracture, cloth) | bakes | 2-4 days | #13 |
| F6 | Fall routine with a scaling crater | `build_scene.py` | 1 day | #15 |

## Experiments to run along the way

- **Music:** TDC lays a track under its destruction; our reference had none. On #4, #9 and #12, add a track from YouTube's own Shorts audio library at upload (licensed for Shorts), and compare against the shorts without one.
- **A name for our hero:** almost every 10M+ title names the game's hero, and we can't. A fixed name for our own hero, used in every title ("Upgrading Bricky's Armour…"), builds a character people can search for. This is the user's call; until then, titles say "his armour" or "our hero".
- **Length:** the 10M+ Shorts in our lane run 12-36 s (median 22 s). Ladders are 15-22 s, which is right in it.

## Cross-style experiments (at most about 1 in 5; see style-router.md)

These can take a reserved slot once the blocky series is running. Each goes through `tools/route.py`.

| Idea | Format | Style (skill) | Status |
|---|---|---|---|
| 1 vs 10,000 Arrows vs Plate Armour | counter | 3D cartoon (`zach-d-films`) | brief written: `projects/xstyle-arrows-cartoon3d` |
| Small to Big Planets vs a Tower | scale | flat-vector space (`kurzgesagt`) | idea |
| Building a Castle Block by Block | satisfying build | voxel (`minecraft`) | idea |
| What If Armour Weighed 1,000 kg? | what-if | stick figure (`stick-figure`) | idea |

Every short, in any style, must pass `make.py check` (qc and the monetization gate) before upload.

## After each upload

Write the 48-hour views next to the row (or in `concepts/history.jsonl`). After #10 and #20, look at which formats lead, then reorder the rest. The plan is a starting order, not a promise.
