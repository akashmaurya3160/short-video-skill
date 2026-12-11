# Format study: six reference shorts

Six reference shorts are studied here, in `reference videos/`. Each one's contact sheets, sound graph and onset list are in `reference-study/NN/`.

To make the same study of a new reference, run:

```
python tools/study.py "reference videos/NN - name.mp4" --out reference-study/NN
python tools/study.py VIDEO --out DIR --range 7.9:9.0 --every 0.02 --tag equip   # close-up of one beat
```

All six are 1080×1920 at 60 fps. Our renders are 30 fps, which is enough because the references hold most poses for 2 or more frames.

## The shared grammar (what makes a video "look like this")

1. **One locked shot.** A medium-wide camera sits at chest height with a slight downward look.
   - Hero on the left (about 30 % of the width), enemy on the right (about 65 %).
   - The camera moves only in the "big twist" round of 02 (a cut to a wide shot, then a follow-cam on the shell).
2. **A seamless coloured studio.**
   - The floor curves into the wall with no horizon.
   - Colours are pink/magenta (01, 02, 05), light grey (04) and purple (03, glass round).
   - The floor is darker and more saturated than the wall. Light is a soft key from the upper left plus a top light.
3. **HUD in the top 20 %, never over the characters.**
   - A title (pixel font with a dark outline) sits above a big item icon (16×16 pixel art scaled about ×14).
   - The verdict ✓ or ✗ appears over the icon's lower right.
4. **Rounds of 3 to 8 s**, joined by a hard cut or an instant swap: the new armour appears on its first frame.
5. **Each round has five beats:**
   - **equip**: the helmet hovers above the head, then drops on with a bounce about 0.25 s later.
   - **wind-up**: 0.5 to 1.5 s.
   - **action**: shot, blast, spray or drop.
   - **reaction**: blood, shatter, knock-back, or "nothing happened".
   - **verdict pop**.
6. **Three rounds: fail → pass → twist.**
   - The twist round breaks the pattern: the enemy gets hurt, the hero gets a weapon, or the armour survives but the body does not.
   - It ends on a poll (`✗ OR? ✓`, or with the item icon) instead of a verdict.
7. **SFX only.** There is no voice and no music bed (music shows in 26–36 % of the time at most, and only under effects).
   - Hits peak at −9 to −12 dBFS and gaps are near-silent.
   - The busiest moment, a minigun, has about 18 onsets in 1.3 s.
8. **Length:** 13 to 35 s. Shorter is the norm. 02 earns its 35 s with a two-location twist.

## Overlay timings (measured at 60 fps)

| element | timing |
|---|---|
| Icon "big" pop | scale 0.3 → 1.0 (0.05 s) → 1.6 (0.10) → 1.45 (0.18) → 1.15 (0.26) → 1.0 (0.33) |
| Verdict / stamp pop | 0.25 → 1.0 (0.07) → 1.35 (0.14) → 1.15 (0.20) → 1.0 (0.27) |
| Title | instant (01, 03) or typed on left-to-right in 0.2 s (02 round 3) |
| Two-line title | e.g. `CHAINMAIL` / `ARMOR`; the material word is coloured, `ARMOR` is white |
| Poll | `icon OR? ✗` (01), `✗ OR? ✓` (02), `✓ OR? ✗` with the dimmed icon (03) |
| VS banner (05) | yellow bar: hero item icon, `VS` with a lightning glow, enemy weapon icon; each side gets its own ✓/✗, overshoot to 1.4 |

These are all in `tools/overlay.py`. Pick them in the spec's `overlay` block:

```json
"overlay": {"title": "one_line" | "two_line", "title_typeon": true, "pop": "big" | "snap", "poll": "icon_or" | "x_or_check" | "check_or_x"}
```

## Per video

### 01 Leather vs shotgun (the original study)
The full breakdown is in `references/breakdown.md`. Our default `armor-test` spec reproduces it.

### 02 Netherite vs tank (34.86 s; cuts at 19.07 and 25.82)

**Round 1, CHAINMAIL (0 to 7.95):**
- Two-line title.
- A chunky golden shotgun fires at 2.70 and makes a big blood pool.
- The armour shreds; the hero falls apart at about 6.5.
- ✗ at 7.34.

**Round 2, GOLD (7.95 to 17.10):**
- A crown drops at 8.0, plus a cape.
- The minigun spins up at 10.64 and fires from 12.08 to 13.41; white chips bounce off the armour.
- The enemy is blown away at 14.0; the hero has a soot face.
- ✓ at 16.20.

**Round 3, NETHERITE (17.13 to end):**
- The title types on and the helmet lands at 17.40.
- Cut to a wide shot of a hut with a sign, and a tank with a crew member. The cannon fires at 22.86.
- Follow-cam on the shell, then a cut back to the hero. Impact at 27.71: a white fireball, then black smoke from 28 to 31.5.
- The armour stands but the body is a skeleton.
- The poll `✗ OR? ✓` comes up with no title or icon.

**New routines it suggests:** `fail_shred` (blood pool + shred + fall apart), `pass_minigun` (spin-up, chip spray, enemy blown back, soot face), `twist_tank` (camera cuts, projectile follow, smoke reveal, skeleton gag).

### 03 Brick-phone armour (19.30 s; cut at 12.82)

**Round 1, DRAGON (0 to 5.15):**
- One-line title; the icon is big from frame 1.
- The double-barrel fires at 1.89. The armour bursts into particles and the hero disintegrates by 3.5.
- ✗ at about 3.9.

**Round 2, PHONE (5.15 to 12.82):**
- The helmet lands by 5.30.
- Bullets burst from 7.52 to 8.45 and bounce off. A ricochet hits the enemy at about 9.5.
- The hero pulls a blaster and vaporises the enemy at 10.5.
- ✓ at 11.5.

**Round 3, GLASS (12.82 to end):**
- Cut to a **purple** studio. A hazard-striped minigun fires; the glass cracks and blood fountains from 15.0.
- The helmet pops off at 17.2 and shatters on landing at 18.23.
- Poll `✓ OR? ✗` with the dimmed icon.

**New routines it suggests:** `fail_disintegrate`, `pass_reversal` (ricochet + hero fights back), `twist_glass` (cracks, fountains, helmet shatters).
The per-tier `backdrop` key (below) covers the colour change.

### 04 Liquids (15.93 s; cut at 7.53)

**Layout:**
- Light-grey studio with no title.
- The HUD is a bottom hotbar of 4 slots (water, red liquid, black oil, honey); the active slot is highlighted.
- The enemy uses a hose.

**Rounds:** four of about 4 s each: copper + water, iron + red, gold + oil, diamond + honey. Fluid sims, no verdicts.

**Feasibility:** hard on this laptop. Mantaflow FLIP at a usable resolution is hours per round. A cheap stand-in is a metaball or particle stream plus a growing puddle decal.

### 05 VS format (21.08 s; no cuts)

**Layout:**
- Pink studio with a silent cloaked spectator in the middle.
- The HUD is a yellow `VS` banner: hero helmet icon vs weapon icon. It resets with a tiny-to-pop each round.

**Round 1, vs dual SMGs:** a thruster landing; the verdict at 3.73 is ✓ for the hero and ✗ for the weapon.

**Round 2, vs a sniper:** a donut-eating gag. The shot at 8.45 does nothing; the hero punches back. Verdict at 11.5.

**Round 3, vs a robot boss:** it drops in and fires an orbital laser. Explosion at 18.62, then a crater with cracks. Verdict at about 19.2.

**What it needs:** a `vs` overlay mode, a jetpack/mech suit as an original design, a boss enemy, and a crater decal.

### 06 Cloth escalation (12.74 s; no cuts)

**Layout:**
- An elevated 3/4 camera looks at a sleeper on a red bed.
- The caption is bold italic sans in the middle of the frame: `1 FACE` → `64 FACES` → `2048 FACES` → `16 384 FACES` → `32 768 FACES`, every 2 to 3 s.

**Action:** a sheet drops at each step, getting smoother each time. A cameo creature appears at 11.0. The sound is soft cloth whooshes at about −20 to −30 dBFS.

**Feasibility:** easy-to-medium. Blender cloth on a subdivided plane is real-time to minutes. This is a separate format from the armour test, with its own camera and caption.

## What the skill now covers vs what is open

| feature | status |
|---|---|
| Locked shot, cyc, lights, chrome metal, hero and enemy rigs | done |
| Leather, chainmail, copper, iron, gold, phone, glass, diamond, emerald, dragon, netherite in 3D, plus matching icons | done |
| Per-tier studio colour (`"backdrop"` inside a tier) | done |
| One- or two-line titles, type-on, big pop, three poll styles, coloured material word | done |
| Routines `fail_shotgun`, `pass_smg`, `twist_sniper` | done |
| `fail_shred` and `pass_minigun` (reference 02, rounds 1 and 2) | done |
| House style of our own: 12 studios with coloured rim light, enemy cast with accessories, hero outfits, flair, gags, segmented progress bar | done (`shared/style.py`, 2026-12-08) |
| Concept engine (never-repeated concepts) and `/build-short` | done (`tools/concept.py`) |
| Colour grade matched to the references' saturation and shadow depth | done (`grade` block, `tools/colorcheck.py`) |
| Life layer: blinks, breathing, sway, camera shake | done |
| Disintegrate, reversal, glass twist | next (one routine each) |
| Original hazard routines (fire, lava, anvil drop, lightning, TNT, ice, laser) | ideas: each one multiplies the concept count |
| Camera cuts and follow-cam (tank twist) | needs camera markers |
| VS banner format | needs an overlay mode and new enemies |
| Cloth escalation | separate format |
| Liquids | expensive; would need a stand-in |

## IP substitutions (always)

| in the reference | what we use |
|---|---|
| Mojang/Minecraft characters, textures, sounds | our own blocky hero and green-robed enemy, our own pixel icons and font |
| Nokia brick phone | a generic grey brick phone (`phone`) |
| Iron Man / War Machine suit | an original red/silver mech suit (not built yet) |
| Creeper cameo | an original cameo creature |
| Channel watermark, subscribe sign | none, or the user's own channel name |
