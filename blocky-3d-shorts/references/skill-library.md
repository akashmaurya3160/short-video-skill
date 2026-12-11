# Skill library: every skill and kit the user gave us, read in full on 2026-12-09

This replaces the one-line guesses in the first router. Every row below comes from reading the skill's own SKILL.md, README
or code. `/build-short` reads this file before it picks how to make a short. **Pick the engine for the format, not the
other way round.** Our blocky Blender rig is one engine of many, not the answer to everything.

Status on this laptop (i3, Intel UHD, Windows 11), checked 2026-12-09:
- **READY**: renders today.
- **LINK**: the engine works, but its packages need linking or installing once (see "Setting up the browser engines").
- **PAID**: it costs money per short, so ask first.

The two folders `documentary SKill\` and `3d animation\` hold identical copies of kit-src and claude-animation-skills
(diff is empty), so either path works.

## 1. Engines, and the 10M+ formats each one serves

| Engine (where) | What it makes | Formats it serves | Status | How to drive it |
|---|---|---|---|---|
| **blocky-3d-shorts** (ours, Blender 4.2) | Our block hero, armour, enemies, HUD, studio; EEVEE 9:16 | ladder, armour_test, counter, physics, scale, chain_reaction, block_story | READY | `tools/make.py` (concept.py for armour/ladder; new routines for the rest) |
| **Blender physics** (ours + Finn handbook + prompt 42) | Real rigid-body drops, piles and dominoes, baked before render | counter, physics, chain_reaction | READY: 1,000 rigid bodies bake in 6.2 s, 50,000 particles in 2.4 s (measured). The `drop` routine is built (`concept.py --drop`); dominoes (F8) next | `bpy.ops.ptcache.bake` with `temp_override(scene, point_cache)`; see section 3 |
| **kit-src / ricksclips-style** (`kit-src\ricksclips-style`) | **2.5D**: 2D bean-head characters as cards inside inked toon 3D sets built in Blender; one continuous camera; voice + 1-2 word captions | story with a trick or twist, "Levels of X" (his "Levels of Pirate Cannonballs"), "unstoppable vs unbreakable" | Blender half READY (`blender/parts`); the character cards need its three.js page, so LINK | `blender/README.md`: `python build.py`, then `blender -b -P scene.py -- --demo` renders example sets. RULEBOOK.md is mandatory for this style |
| **zach-d-films / zach-3d-films** (`claude-animation-skills\skills\zach-d-films`) | 3D cartoon "what if" explainer: poseable people (vest, chainmail, plate, knight, archer), guns, swords, arrows, bullets with a flatten morph, slow-motion, a red force ripple | what_if, physics (impact), armour_test in another look | LINK (Playwright + three) | copy `engine/` to a project; `src/shots.js` is the edit; `node render.mjs stills ...` then `video` |
| **zack-d-films-style** (`zack-d-films-style\zack-d-films-style`) | Realistic men and hands, body cutaways, soft blue backdrop, edge-tts voice | "what happens inside your body when..." | LINK (npm install in its kit) | interview → `story.json` → `film.js` → gates → render. No script advice by design |
| **minecraft** (claude-animation-skills) | Voxel cottage builds itself block by block (~165 blocks drop with a bounce, chimney slams, windows light, pixel font) | satisfying_build | LINK (HyperFrames + three + GSAP) | spec `{"lines": [...]}`; a new build = copy `template.html`, change the block list (foundation, walls, roof, last block) |
| **graph** (claude-animation-skills) | A line draws itself and one big number counts up with its tip | counter (insert or end card) | LINK (HyperFrames + GSAP) | spec `{label, values, final, prefix, suffix}`; never invent data |
| **kurzgesagt** (claude-animation-skills) | Flat-vector space, glowing planets; the built-in scene stacks planets to scale | scale | LINK | spec JSON → build.py |
| **low-poly** (claude-animation-skills) | PS1-era 3D, wobble, dither, small yellow captions | what_if (emotional), change of pace | LINK | spec JSON → build.py |
| **breakdown** (claude-animation-skills) | 3D exploded view: a phone comes apart with labelled leader lines | "what's inside X", teardown | LINK | spec JSON → build.py |
| **map-route, dan-koe, minimalistic-graphics** | Map route with ETA; branching line tree; hairline steps | inserts only | LINK | spec JSON |
| **stick-figure** (claude-animation-skills) | Stick-figure explainer reel: bright world, big faces, whip transitions, code-made music and SFX, Kokoro voice | what_if, explainer | LINK (Playwright; Kokoro ~1 GB) | `engine/make.sh`, template is a 37 s pirate reel |
| **stick-figure-studio** (`stick-figure-studio\stick-figure-studio`) | Faceless line-art figures, five templates: **metaphor-short** (no voice, one scene, crowd and one figure who breaks away), **split-compare** (two figures, counters, verdict, "Comment 1 or 2"), list-reel, voice-story, talk-clip | impossible choice, metaphor, split compare | LINK (HyperFrames) | `scripts/new_project.py <template> <slug>`; runs an intake interview first |
| **doodle-survival** (`doodle-survival`, installed as a skill) | 2D doodle stick-figure survival horror: rules, a HUD with DAY and clock, a twist, two-choice ending | rules_story (long-form 16:9; a Shorts cut is possible) | LINK (Playwright) + ElevenLabs | `tools/build_story.py`; 12-episode season plan included |
| **make-born-as-video-v14** (`3d animation\make-born-as-video-v14`) | 2D flat vector cut-out puppets, rigged in code, dense living sets, reacting crowds | what_if life story (long-form 16:9) | READY engine (its `studio/node_modules` has Playwright) | `studio/kit.js`; references/puppet-api.md |
| **born-in-lore-skill** (`3d animation\born-in-lore-skill`) | Measured style bible + Achilles example + `tools/measure_video.py`, `frame_stats.py` | long-form; **its measuring tools are reusable for our QA** | READY (Python) | `tools/measure_video.py <video>` |
| **noir-doc** (`noir-doc`) | Monochrome + one red, faceless glossy mannequins, Blender EEVEE, 10-25 min | long-form documentary only | READY (Blender) | excluded from Shorts; its `kit/blender/post.py` (grain, letterbox, transitions) is borrowable |
| **lemo-opuscar** (`lemo-opuscar`, 99 styles) | A film-style library in code (mostly 16:9): brick-toy, tilt-shift miniature, data-physical, white-model, game-show, pixel-rpg, isometric-picture-book... plus a Blender "Twenty Thousand Dominoes" film | a fresh look for one-off shorts; its styles are 16:9 by default | LINK | name a style: `styles/<slug>/STYLE.md` + `DEMO.md`; re-frame to 9:16 |
| **zelva-style-story** (`zelva-style-story-skill`) | Flat-ink "2D world with a 3D camera" from Nano Banana keyframes + MiniMax H3 video on Kie.ai | story shorts | PAID (~$0.10 per second, ~$3 a short) | `story.py`; ask the user before spending |
| **flow-generate** (installed skill) | Images and video clips from Google Flow (Nano Banana, Veo 3.1) in the user's own signed-in browser, no API cost; first/last-frame video, extend, merge | keyframes, b-roll, a character sheet to draw a new cast from | LINK (needs the `flow-auto` CLI, an npm install, and the Flow browser extension: ask first) | `flow-auto` CLI. AI-made picture: not for whole shorts (YouTube's "inauthentic content" rule), and a realistic person or event needs the altered-content label |
| **mythic-explainer** (installed skill) | Indian-mythology "sourced question" explainers, 4 min: code-drawn flat vector puppets in painted sets, palm-leaf manuscript cut-aways | long-form, another niche | READY engine (its own `node_modules`) | its puppet builder (`reference/CHARACTERS.md`: specs, pose sheets) is a source of 2D puppet casts for split_choice or story shorts |
| **world-taste** (`3d animation\world-taste`) | A method for three.js 3D worlds that read as real places at a time of day: 20 art directions with numbers (sun angle and colour, fog, exposure, palette), reference photos, a screenshot check after every system | a set or world for any 3D short; its art-direction numbers feed our palette and lighting | LINK (three.js; a local dev server) | `skills/world-taste/SKILL.md`; borrow an art direction's numbers for a Blender studio |

## 2. Prompt and workflow libraries (techniques, not engines)

**blender-3d-prompts.pdf (48 pages, 45 prompts) = the shot library in finn-x-blender-mcp.md.**
Every prompt follows: approve a reference frame → build → one test frame → full render.

For Shorts, the useful prompts:
- **42 Domino Chain.** About 60 tiles in an S-curve with real baked physics; the last small tile hits a 3x gold tile at about 4 s; the camera travels low with the falling front; dust where tiles land. Our `chain_reaction` format.
- **26 Crowd Statistic.** Exactly 100 figures in a 10x10 grid; 10 light up one by one while a big "1 in 10" counts. Count in code and print it.
- **23 Bar Chart Rise / 43 Money Stacks.** Heights exactly proportional to numbers, each with a count-up and an overshoot settle; the point of the shot gets the accent colour. Our `scale` and `counter` formats.
- **27 Versus Comparison.** Split by a light line, two subjects on pedestals, stat bars growing out from the centre. Our `split_choice` in 3D.
- **29 Exploded View, 06 X-Ray, 16 Shattered Glass title card, 44 Miniature Room** (tilt-shift long lens).

**finn-x-blender-mcp.md (15k lines).** The rules worth keeping are in `LESSONS.md` "Borrowed from the user's skills". The workflows:
- **W04: block-world story shorts in Blender.** The author claims "10M+ on brand new channels". A 640 px talking-avatar strip on top in the speaker's colour, block animation below, pure dialogue, a FLASHBACK in sepia, a cut every 0.7-2.3 s, one-word captions. Our rig can do this. It is a claim from an X post: check it with a scan before scaling.
- **W06/W08: blocky-avatar town-rule stories in Blender** ("in this town, if you ___, you ___"). Cut every 0.6-2.5 s, a kid narrator, Montserrat captions at 64 % height. No platform assets.
- **W07: 2D blocky-avatar "what if"** on canvas (the author claims 500K and monetised on video one).
- **W09: stickman survival** with a DAY HUD, rules and a two-choice ending (= doodle-survival).
- **W05: the Ricks 2.5D master prompt** (= kit-src).
- **G10: technique handbook.** Physics, many objects, numbers that count, vertical video, Blender version traps.

**repo for refrence (zips, read in place, never run).** These are downloaded code: read only, no installs.
- `sakuga-vfx`: drawn anime impact FX (smoke puffs, impact bursts, crystal chips, slashes, splashes, smoke rings, manga SFX lettering) on one canvas. Our overlay pass can borrow the shapes.
- `claude-animated-shorts`: the Ricks-type 2.5D in three.js + Remotion.
- `papercraft`: a pop-up paper style.
- `rossark-motion-skill`: idle life for drawn things (breathe, blink, look).
- `make-the-film`, `anidoodle` (32 hand-drawn styles), `mg-styles-15`: style references.
- `mcp-for-blender`: the Blender MCP server. We drive Blender with scripts instead, which needs no server.
- `GSAP`, `lottie-web`, `theatre`, `three.js`, `hyperframes`, `impeccable`, Remotion `skills`: libraries. `GSAP-master/dist/gsap.min.js` can fill the animation kit's `vendor/` without a download.

**Media:**
- `ay2V9h8yC6qWbm78.mp4` (7 min) is a tutorial for the noir 3D documentary workflow.
- `.png` is a Blender spotlight test on five spheres.
- `music\` holds 20 dark or horror tracks (credits.csv). Fine for horror or tension beats; not for playful shorts.

## 3. Techniques we now use in our own Blender engine (with the source)

| Technique | Source | Where it goes in ours |
|---|---|---|
| Bake rigid bodies before rendering: apply scale, start deactivated, raise substeps for fast objects. Never retime a bake by hand: change count, spacing or mass and re-bake. After two failed tries, fake it with keys | Finn G10 Physics, prompt 42 | the `physics_drop` routine |
| One mesh, many instances; vary rotation, scale and a random material value; **count in code and print it** | Finn G10 Many objects, prompt 26 | the drop routine prints the real count per round |
| Numbers that count up: text can't be keyed, so make one text object per shown value (10-15 steps) and key visibility. We count in the overlay pass instead (ffmpeg drawtext), which is simpler | Finn G10 | overlay.py big counter (F1) |
| Ink outline: a SOLIDIFY modifier with flipped normals and a dark material in the last slot | kit-src `blender/parts/a_lib.py obj()` | optional `--ink` look for blocky sets |
| 3D FX pool built once and hidden until used: smoke puffs (fading spheres), shock rings (emissive torus), sparks (octahedra), sweat drops | kit-src `blender/parts/c_fx.py` | dust puff and shock ring when a pile lands |
| Pop-in 8-12 frames; overshoot 5-10 % then settle in 4-6 frames; stagger 3-6 frames, a whole group capped at about 1 s; people follow about 4 moving things at once | Finn G10 Motion and timing | drop timing, counter pops |
| Data shots: geometry from the numbers, baseline at zero, long lens square-on, one accent colour for the point | Finn G10 Data shots, prompts 23/43 | the scale format |
| Satisfying build order: foundation, walls, roof, last block slams with a dust puff, lights come on | minecraft SKILL.md | `satisfying_build` in Blender (our voxel blocks) |
| Composition changes every 2.2 s or less; 4 or more motion layers per shot; something new about every 1 s; no empty frame | kit-src RULEBOOK E/F | our motion check targets |
| Never an explainer: a story with a person, a trick and a twist. "Levels of X" and "Unstoppable vs Unbreakable" are his two escalation hits | kit-src docs/07 | the story and levels formats |

## 4. Setting up the browser engines (once, needs the user's OK: it downloads packages)

- Node 22, ffmpeg and Python 3.10 are installed.
- Playwright's Chromium is already cached (`%LOCALAPPDATA%\ms-playwright\chromium-1255`).
- `three` is in `~/.claude/skills/toy-pop-3d/node_modules` and `playwright` is in `make-born-as-video-v14\studio\node_modules`.
- The animation kit (`claude-animation-skills\kit`) needs:
  1. `npm install` in `kit\`: three, playwright and a font package, about 30 MB;
  2. `kit\vendor\gsap.min.js`, which can come from the local `GSAP-master.zip`;
  3. HyperFrames for the quick skills (`npx hyperframes@0.8.34`, downloaded on first run).
- The installed quick skills look for `~/.claude/kit/anim.py`, which does not exist. Point them at the kit by copying or linking the kit folder to `~/.claude/kit`.
- The free voice (Kokoro + Parakeet, about 1 GB) is only for the narrated engines.

## 5. Picking: format → engine (default first)

| Format | First choice | Second choice |
|---|---|---|
| counter (1 → 10 → 100 → 1,000) | Blender physics drop + overlay counter | zach-d-films |
| physics (material on a toy) | Blender physics | zach-d-films |
| chain_reaction (dominoes, it only took one) | Blender physics (prompt 42) | none |
| scale (small to big) | Blender (prompts 23/43 data rules) | kurzgesagt |
| satisfying_build | Blender voxel build (the minecraft-skill order) | minecraft skill |
| split_choice / impossible choice | stick-figure-studio split-compare | Blender versus (prompt 27) |
| metaphor (no voice) | stick-figure-studio metaphor-short | none |
| what_if | zach-d-films | stick-figure, low-poly |
| block_story / rules_story | Blender with our rig (Finn W04/W08) | doodle-survival (stick) |
| story with a trick or "Levels of X" | kit-src 2.5D | rover-explains |
| ladder, armour_test | blocky-3d-shorts (at most 1 short in 5) | zach-d-films |

## 6. Characters: which cast each engine can give a short

Our block rig is one cast of many. Pick the cast for the idea and the audience, then the engine that has it. The user
asked for this on 2026-12-09: "we can change character, we should not stick with only minecraft concept".

| Cast | Engine | Looks like | Good for |
|---|---|---|---|
| Block hero (8 outfits) + 6 enemies (robot, imp, goblin, frost, pumpkin, grub) | blocky-3d-shorts | chunky toy blocks with a face rig | physics, counters, ladders, block stories. **Never** the `classic` outfit or the `grub` enemy (game lookalikes, palette rule 7) |
| 2D bean-head people as cards in inked 3D sets | kit-src 2.5D | hand-drawn cartoon in a toy diorama | stories with a trick, "Levels of X" |
| Poseable 3D cartoon people (vest, chainmail, plate, knight, archer) | zach-d-films / zach-3d-films | smooth 3D cartoon | what-if, impact physics, armour tests in a fresh look |
| Realistic men and hands, body cutaways | zack-d-films-style | soft realistic 3D | "what happens inside your body" |
| Big-face stick people in a bright world | stick-figure | thick-outline cartoon | explainers, what-if |
| Faceless line-art figures | stick-figure-studio | minimal line art | would you rather (split-compare), metaphor shorts |
| Doodle stick figures | doodle-survival | scribbled 2D | rules and survival stories |
| Flat vector cut-out puppets | make-born-as-video-v14, mythic-explainer | flat 2D puppets in dense sets | life stories, split choice |
| PS1-era low-poly people | low-poly | wobbly retro 3D | emotional what-if |
| Planets, cells, animals in flat vector | kurzgesagt | flat vector space | scale shorts |
| Glossy mannequins | noir-doc | monochrome + red | long-form only |
| Brick toys, tilt-shift miniatures, white models, pixel RPG | lemo-opuscar | 99 film styles | a fresh look for a one-off |
| A cast drawn from a character sheet | flow-generate (keyframes) + our engines | anything | only as a design source; build the cast in code |

Craft guides to read when designing or animating a cast (not engines): `character-appeal` (personality and silhouette),
`appeal-mastery`, `exaggeration-mastery`, `squash-stretch-mastery`, `anticipation-mastery`, `timing-principle-mastery`,
`emotional-narrative`, `staging-mastery`, `filmmaker`.

## 7. Colour

Every blocky short passes `shared/palette.py` (make.py prints `PALETTE ...` at build and check): not the reference pink
room, characters standing off the wall and each other, the hero's head standing off his shirt, props standing off the
floor and each other, the hero's colour kept out of the props, no game lookalikes. For many-coloured props (piles,
dominoes, ball pits) use a dark room (`midnight`, `charcoal`, `deepsea`): a mid-bright saturated room keeps only 2-3 of
the 8 candy colours. For another engine, carry the same rules into its brief (route.py), plus one of world-taste's art
directions when the short needs a real-place light.
