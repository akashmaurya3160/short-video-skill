---
name: blocky-3d-shorts
description: Makes blocky 3D shorts (9:16, 15-30 s) in the research formats (physics drop counters with real rigid-body blocks, upgrade ladders, and the "armor test", which is at most 1 short in 5) in its own house style, entirely from code in Blender. tools/concept.py invents a never-repeated concept (story, cast, studio, HUD, YouTube title) and /build-short runs the whole pipeline. Two original blocky characters stand in one of twelve vivid studios. The enemy tests armor tiers on the hero with guns: fail, pass, then a twist and an "X or check?" comment poll. Eleven armour kinds (leather to netherite, plus glass and a brick phone), per-round studio colours, and the reference overlay styles: one- or two-line titles, type-on, big icon pop and three poll layouts. Pixel-art HUD, procedural sound effects, one command from spec to mp4. tools/study.py reverse-engineers a new reference short into contact sheets, cuts and sound hits. Use when the user asks for a blocky or Minecraft-style 3D short, a physics counter short ("1 vs 1,000 blocks"), a "can X armor stop Y" test video, or runs /blocky-3d-shorts.
---

# blocky-3d-shorts

This skill turns a small JSON spec into a finished vertical short. The reference "armor test" videos are where it
started, not the target: `/build-short` picks a format from the 10M+ research (`references/slate-30.md`,
`references/skill-library.md`) and keeps armour-and-gun shorts to at most 1 in 5. Built formats:

- **Physics drop counter** (`drop` routine, `concept.py --drop`): the enemy presses a big red button on a toy remote and
  1, then 10, 100 and 1,000 real rigid-body blocks fall on the hero, baked in Blender. A big yellow counter climbs as
  they land; the last round ends on a karma twist (a gold block on the enemy's head) and a "10,000 NEXT?" tease.
- **Upgrade ladder** (`rung_fail`/`rung_pass`, `concept.py --ladder`): same gun, the armour climbs until it holds.
- **Armor test** (the reference grammar):

- **Leather** gets a shotgun blast. The chest piece tears off, smoke rises, blood pools, and a red **X** is stamped.
- **Iron** takes a full-auto burst. Sparks and ricochets fly off the plate, and a green **check** is stamped.
- **Diamond** takes a slow-motion sniper round. The round pops out of his mouth at the camera, the armor shatters late, a fart joke lands, and an **"X or check?"** poll asks the comments to decide.

Everything is made in code: characters, armor, guns, effects, pixel font, icons and sound. No game textures, models, characters or logos are used.

`SKILL_DIR` below means the folder this file is in.

## What you need

- **Blender 4.2 LTS or newer.** `tools/make.py` finds it from `--blender`, the `BLENDER` environment variable, the `"blender"` key in spec.json, PATH, or common install folders.
- **Python 3.10+** with numpy, scipy and Pillow, plus **ffmpeg** on PATH.
- Disk: about 1 GB per full render at 1080x1920 (PNG frames).

## The folders

```
SKILL_DIR/
  SKILL.md              this file
  LESSONS.md            everything learned so far (symptom -> cause -> fix); read before building, add after every fix
  spec.json             the default spec (the measured reference: leather fail, iron pass, diamond twist)
  shared/beats.py       spec defaults + every beat time; read by Blender, the overlay and the sound
  shared/style.py       the house style: 12 studios, our enemy cast, hero outfits, flair, gags, title templates
  concepts/history.jsonl  every concept made so far (concept.py never repeats one)
  blender/build_scene.py  spec -> scene.blend: backdrop, camera, lights, characters, armor, guns, keyframes, effects
  blender/skins.py      every character texture painted in code (pure numpy): skin, cloth, hair, shoes
  blender/render.py     scene.blend -> PNG frames, resumable
  tools/make.py         the one command (new, build, stills, time, render, preview, finish, all, compare, motion, check);
                        it refuses to start Blender while another Blender runs
  tools/concept.py      invents a new, never-made short: story, cast, studio, HUD, YouTube title -> projects/<slug>/
                        (--menu lists everything buildable; --plan builds the research council's decision)
  tools/colorcheck.py   measures saturation and shadow depth against the references; must say COLOUR OK
  tools/versus.py       ours vs the references: close-up grids, beat strips, motion graph (how still), crispness
  tools/overlay.py      pixel title, chest icon, X/check stamps, poll; streams frames + sound to ffmpeg
  tools/pixelart.py     our own pixel font, 16x16 chestplate icons, X and check sprites
  tools/sfx.py          32 synthesised sound effects, or your real clips from sfx/ or sounds/; mixed, mastered to
                        -14 LUFS, plus audio/sound_plan.md (every cue, its time and the clip name that replaces it)
  tools/qc.py           last gate on the mp4 (make.py check): format, loudness, black/frozen/flicker frames,
                        1 fps contact sheet and a 390 px phone sheet -> <project>/check/
  tools/sheet.py        contact sheets and side-by-side sheets against a reference video
  tools/skinsheet.py    preview a spec's painted skins as a PNG, no Blender needed
  tools/study.py        reverse-engineer a reference short: timed contact sheets, cuts, sound graph, hit list
  references/breakdown.md  frame-by-frame study of the reference (where the timings come from)
  references/format-study.md  six more reference shorts: shared grammar, overlay timings, routine ideas, IP swaps
  references/viral-playbook.md  why the seven references get millions of views: grammar, topic map, scoring rubric
  references/research-council.md  the three agent briefs (scout, analyst, judge) /build-short runs to pick a topic
  references/topic-backlog.md  ideas the council wanted but cannot build yet, ranked: what to build next
  references/market-scan.md  which blocky Shorts get millions, by format; the 10M+ deep dive (2026-12-09)
  references/market-10m.csv  157 blocky Shorts over 10M views: type, length, channel, can we make it
  references/slate-30.md   the next 30 shorts in order, the features each needs, and the sequel rule
  references/monetization.md  YouTube's rules every short must pass (read 2026-12-09, with sources)
  references/style-router.md  which format suits which style, and which of the user's skills draws it
  references/skill-library.md  every skill/kit the user gave us, read in full: what it makes, its format, READY/LINK/PAID here, techniques we borrow
  shared/styles.py         the formats (from the 10M+ research) and styles (the user's skills) as data
  tools/route.py           a short in another style: writes projects/<slug>/brief.md for that style's skill
  tools/monetize_check.py  the monetization gate (gore, kids, brands, licences, variety); make.py check runs it
  concepts/performance.jsonl  how our posted shorts did (filled in from the user's numbers)
  references/sources.md    what was borrowed from which repo or skill, and lessons learned
```

The reference studies live in `<workspace>/reference-study/NN/` (sheets, `sound.png`, `study.txt`). A project lives in `<workspace>/projects/<name>/` (the workspace is the folder that holds SKILL_DIR):

```
spec.json  work/scene.blend  stills/  stills_ui/  sheet.jpg  compare.jpg
frames_raw/  frames_preview/  audio/sfx.wav  out/<name>.mp4  out/<name>_preview.mp4
```

## Steps

Run these from `SKILL_DIR/tools`. Every step prints short progress lines. Blender's own log is hidden unless something fails.

**The skill learns.** Read `LESSONS.md` before step 1. Whenever a check turns something up, write it back into the skill in the same turn. That means a stills problem, a fix, a new measurement from a reference, a slow or failed approach, or a new routine:

- one line in `LESSONS.md` (symptom → cause → fix, dated)
- the code default, if the lesson changes one
- the tables in this file, if a routine, armor kind or spec key was added

Never leave a lesson only in the conversation.

**The quick way:** `/build-short [seconds] [theme] [draft|final] [quick]` (the workspace's
`.claude/skills/build-short`) first runs the research council: a trend scout and a format analyst in
parallel, then a judge that scores every pitch with the rubric in `references/viral-playbook.md` and writes a
plan. `tools/concept.py --plan` turns the plan into the project, and every step below follows. `quick` skips
the council and takes a random new concept.

0. **Study a reference** (when the user gives a new one): `python study.py VIDEO --out <workspace>/reference-study/NN`, then close-ups of single beats with `--range a:b --every 0.02 --tag beat`. Read the sheets and `study.txt`, write the beats down, and map each round onto a routine, armour, backdrop and overlay style. `references/format-study.md` shows the result for six shorts.
1. **New project:** `python make.py new <name>`. This writes `projects/<name>/spec.json` from the defaults.
2. **Fill in the spec** from what the user asked for (see "The spec" below): titles, armor kinds, routine order, colours. Keep the default timings unless the user wants a different pace.
3. **Build:** `python make.py build <name>` takes about 1 minute and saves `work/scene.blend`.
4. **Check stills:** `python make.py stills <name>` renders four frames per tier at 50 % with the overlay and writes `sheet.jpg`. **Open sheet.jpg and look at it.** Check that:
   - faces show and nothing renders black;
   - the guns read clearly and the flash does not white out the frame;
   - the armor looks like its material: pink-and-black chrome on iron, cyan on diamond;
   - the floor is pink, not white;
   - the stamps and poll are in place.

   Then check that nobody is a statue: `python make.py motion <name>` (about a minute, no render) prints how often each character stands still, per tier, and the longest still stretch. Targets: hero and enemy at most 35 %, no stretch over about 1 s (references: hero 16-44 %, enemy 29-72 %).

   Fix the cause in the spec or in `build_scene.py`, then build and run stills again.
5. **Compare with a reference** (optional, when the user gave one): `python make.py compare <name> --ref <video.mp4>`. Each column of `compare.jpg` shows the reference over our frame at the same moment.
6. **Time it:** `python make.py time <name>` renders one busy frame at full quality and estimates the full render. **Tell the user the estimate before a full render.**
7. **Draft video:** `python make.py preview <name>` renders every frame at 50 % with 8 samples and writes `out/<name>_preview.mp4`. That takes about 15–25 minutes on a laptop iGPU, so run it in the background.
8. **Final:** `python make.py render <name>` renders every frame at full size, then `python make.py finish <name>` writes `out/<name>.mp4`, with `all` doing build, render and finish in one go. Render is resumable: run it again after a stop and it carries on, so run long renders in the background. With `--hold-missing`, `finish` makes a rough cut from a partial render.

9. **Check the video:** `python make.py check <name>` (about 30 s) checks the mp4 (the final, else the preview): 1080x1920, 30 fps, H.264, 13-35 s, loudness -14 LUFS, no black frames, no frozen stretch over 0.5 s, no one-frame flicker away from a sound cue. It writes `check/report.md`, `check/contact_1fps.jpg` and `check/phone_390.jpg`. Open the phone sheet: if the title, icon or stamp does not read at 390 px, it does not read on a phone.

Send the user the stills sheet after step 4 and the video after step 7 or 8.

## The spec

`spec.json` is deep-merged over `DEFAULT_SPEC` in `shared/beats.py`, so a project spec only needs the keys it changes.

| Key | Meaning |
|---|---|
| `name` | The output file name |
| `fps` | 30 by default. The reference is 60; 30 halves render time and looks the same on a phone |
| `resolution` | `[1080, 1920]` |
| `engine`, `samples` | `EEVEE` (fast) or `CYCLES`, plus its sample count |
| `motion_blur`, `exposure`, `seed` | Motion blur, exposure, and the random seed for debris and smoke |
| `hero`, `enemy` | Colour palettes (hex) for each character's parts. The hero is a blocky guy in a shirt and pants; the enemy is one of our cast (style.ENEMIES) in a robe, with an optional `accessory` and `nose` (`snout`, `long`, `button`, `hook`, `none`). Both are our own designs |
| `backdrop` | `floor`, `wall`, `wall_top` colours, `glow` (backdrop self-light), `floor_albedo` (keep about 0.3 so the floor does not bleach), `rim` (coloured rim light, the studio's complement) and `accent` (HUD progress bar). World light and chrome reflections are derived from these |
| `grade` | `look` (AgX look), `saturation` (compositor lift, 1.1), `world` (0.45), `fill` (x0.75) and `rim` (x1.0). Tune with `tools/colorcheck.py` |
| `overlay` | `title`: `one_line` or `two_line` (material word on top in its colour, `ARMOR` below); `title_typeon`: type the title on in 0.2 s; `pop`: `big` (icon 0.3 → 1.6 → 1.0 in 0.33 s, as measured) or `snap`; `poll`: `icon_or` (`X [icon] or check`), `x_or_check` or `check_or_x`; `progress` (default true): the house segmented progress bar |
| `gore` | `false` (what `concept.py` writes since 2026-12-09) or `true` (the renderer's default for hand-written specs; the monetization gate fails it when blood can show in the first 7 s). False makes the cartoon cut for ad-safe channels: no blood pools, streams or red flecks; scorched holes; dizzy stars where the blood would be; `fail_shred` always uses the `launch` ending; the wet sounds are dropped and a dizzy chirp is added |
| `tiers` | An ordered list of `{routine, armor, title}`, any number of rounds. A `drop` tier takes `count` (blocks in that round) and `armor` `none`; the last one may add `tease` (text under the counter at the end, e.g. "10,000 NEXT?"); its length comes from `beats.drop_length`. Set `end_poll` false for drop shorts. Optional per-tier keys: `gun` (overrides the routine's gun; `rung_*` also supports `"anvil"` for a gun-free falling anvil triggered by the remote), `hearts` (e.g. `[10, 0]`, `[10, 0.5, 0]`, `[10, 9]` to draw and drain the 10-heart pixel bar), `scale` (anvil size multiplier), `icon` (the armor palette for the icon), `icon_label` (a short word drawn on the icon), `title_color` (hex for the material word), `length`, `backdrop` (any of `floor`/`wall`/`wall_top`/`rim`/`accent`; the studio switches colour on that round's first frame), and the routine variants: `gag` (`pass_minigun`: soot, shades, sparkle), `ending` (`fail_shred`: apart, launch) and `flair` (`pass_minigun`: crown, party_hat, halo) |
| `enemy.accessory` | `none`, `horns`, `antenna`, `ears`, `tophat` or `stem` (see `style.ENEMIES` for the full cast) |
| `end_poll` | Whether a `twist_sniper` tier ends with the "X or check?" poll |
| `reference_video` | The default for `compare` |
| `blender` | The path to blender.exe |

**Armor kinds** (3D look and icon for each, set in `ARMOR_LOOK` and `pixelart.ICON_PALETTES`):

Each kind is a whole outfit, so the tiers read as a progression. `ARMOR_LOOK` picks `head`, `chest`, `shoulders`, `hips`, `legs` and `cape` per kind; every shape is sculpted geometry (`bm_rbox` + `warp`), not a bump map.

| Kind | Head | Body |
|---|---|---|
| `leather` | oversized puffy quilted cap | six padded rolls, puffy shoulder pads with fur rims |
| `chainmail` | mail coif (face shows) | mail shirt to the hips with a ragged hem, mail sleeves |
| `copper` | flat-top bucket helm, T slit, rivets | banded breastplate, 2 domed pauldrons, belt |
| `iron` | rounded knight helm, Y opening with nose guard, crest | muscle cuirass, 3 stacked pauldrons, tassets, greaves and boots |
| `gold` | knight helm with a spiked crown and a stone | as iron, plus a red cape |
| `phone` | rounded phone top, screen visor (face shows), earpiece | brick-phone body with a silver keypad |
| `glass` | clear rounded helm and visor | clear banded breastplate, 2 pauldrons |
| `diamond`, `emerald` | winged helm, open visor | shatterable scales, leaf fringe at the hips, greaves and boots |
| `dragon` | a beast's skull: snout, teeth, horns | spiky scales, greaves and boots |
| `netherite` | horned helm, open visor | dark scales, greaves and boots |

Shape families (they decide the routine fields): quilt = `leather` (tint and glow), plate = one sculpted chest piece, scale = many scales that shatter one by one.

**Routines:**

| Routine | Gun | Length | Beats (seconds from the tier's start) |
|---|---|---|---|
| `fail_shotgun` | shotgun | 6.02 s | Equip, pump at 1.30, blast at 1.70 (flash, chest tear, smoke), blood from 2.38, red X at 4.98 |
| `pass_smg` | smg | 4.18 s | Helmet drops, cock at 0.9 and 1.28, 16-round burst from 1.78 with sparks and ricochets, green check at 3.14 |
| `fail_shred` | shotgun | 7.95 s | Helmet drops, pumps at 1.95/3.85/5.75, blasts at 2.70 and 4.38 open ragged holes (decals with torn curls) and spray flecks out of his back, blood runs down both legs from 3.05 into a thick pool, the third blast at 6.32 (+ 6.45) blows him apart to the left, red X at 7.30 (reference 02, round 1) |
| `pass_minigun` | minigun | 9.15 s | The helmet is swapped for a crown that drops on, the minigun is raised at 1.3, spins up at 2.69, fires 4.13–5.46 (white chip storm, brass) while the camera pushes in, the recoil throws the enemy back 5.46–6.6 and the stream sweeps his face, soot face at 6.0, blink, crumbles at 7.3, annoyed, green check at 8.25 (reference 02, round 2) |
| `twist_sniper` | sniper | 9.54 s | Helmet and visor, bolt, sniper at 2.75 with slow-mo smoke ring and bullet, bubble pop out of the mouth at 4.95, bullet into the camera, shrug and blush, late shatter at 6.47, fart at 8.05, poll at 8.45 |

Any armor works with any routine: tears, sparks and shatters act on whatever pieces the armor has. For example, gold can pass, netherite can fail, and iron can take the twist. Titles are free text, drawn in the pixel font (A–Z, 0–9, `o`, `r`, `! ? - . , : ' + % $`).

## Rules

- **Monetizable, every time** (`references/monetization.md`): playful and bloodless (`gore` defaults to false since 2026-12-09), never marketed to kids, every sound licensed, and every short its own idea: YouTube judges "template" content across the whole channel. `make.py check` fails a short that breaks one.
- **Any style, one lead look.** A format that suits another style (2D, 2.5D, stick figures, a 3D cartoon, a voxel build) goes through `tools/route.py` to the user's skill for that style (`references/style-router.md`). Blocky 3D stays the lead style; others are at most about 1 short in 5.
- **Our own IP only.** Do not use game textures, skins, models, logos or names in the picture. The characters, armor, guns, icons and font are drawn in code here. Keep them that way, even if the user supplies a game skin. Saying "Minecraft-style" in a caption is fine; using its assets is not.
- **Characters:** every part is a box wearing its own painted net (`skins.py`, 4 texels per character pixel:
  smooth skin with a soft shade, cloth with folds, hems, seams, a collar, pocket and belt, a weathered robe with a
  rope belt, patch and ragged hem, hair in strands). Faces are a rig of separate parts (`face_rig`): white eyes
  with an iris, 3D brows that tilt, mouth shapes, blink lids and half lids, a soot plate, cheeks, and the
  enemy's 3D nose and teeth. Preview skins with `tools/skinsheet.py`; judge faces on 100 % stills.
- **Keep the beat grammar.** A tier has five parts: equip, then anticipation (aim and cock), then the hit, then the reaction, then the verdict stamp. Use three tiers. Fail first is the hook, pass second, and the twist last, ending on a question so people comment. The breakdown in `references/breakdown.md` says why each beat sits where it does.
- **Or the upgrade ladder** ("upgrading his armour until he survives"; the market scan found 5-30M on several channels, and TDC reached 102.99M with a falling hazard + hearts). Tiers are `rung_fail` rounds then one `rung_pass`, all with one `gun` (`shotgun`, `sniper`, or gun-free `anvil` + `hearts` bar), and the armour gets strictly stronger each try. A fail is 3.6 s and the pass is 4.4 s, so 4-6 tries make 15-22 s. Each fail is less bad than the last: tier `ending` is `launch` (thrown up and off screen), then `knockdown` (slammed onto his backside, dazed, with stars), then `shatter` (the armour bursts off and he stands in his shirt). The HUD adds "TRY n" under the icon (plus optional 10-pixel hearts), and each bar segment turns red or green at its verdict. There is no blood in any of it, so it is ad-safe as it is. Make one with `concept.py --ladder`. Random concepts are ladders 35 % of the time; `--no-ladder` forbids them. A council plan may list rung tiers; `concept.py --plan` checks that the order, the single gun and the armour order are right.
- **Or the physics drop counter** (slate #1: counters and physics are the biggest 10M+ formats we can make). Tiers are
  `drop` rounds with `count` 1, 10, 100, 1,000 (or 1, 5, 50, 500, 1,000, or 1, 20, 200, 2,000). Round 1 is the hook (one
  block bonks him), each round is about ten times the last, the camera pulls back on the last one, and the payoff is
  the karma block on the enemy plus the tease for the next number. `beats.drop_plan` is the single clock for blocks,
  sounds and the counter. The build prints `DROP round n: N blocks, k near the set, top over the hero`: about half of
  1,000 should stay near the set and nothing should fall below 0. Spawn, damping and collision rules are in LESSONS
  "Physics drop". Make one with `concept.py --drop [--counts 1,10,100,1000]`.
- **The camera is locked:** 50 mm, level, at (0, -6.2, 1.36). The comedy reads because nothing moves but the characters, apart from what a routine does on purpose: the bullet into the lens, or `pass_minigun`'s push-in during the fire, or the drop's pull-back on its last round. `reset_tier` puts the camera and both rigs back on every tier's first frame, so a routine can move them freely.
- **Check before rendering.** Always look at the stills sheet before a long render. Rebuilding takes a minute; a bad full render costs an hour.
- **Sound:** `tools/sfx.py` synthesises every cue, and a real clip replaces any of them: save it as `<cue>.wav` (or mp3, ogg, flac, m4a) in `<project>/sfx/` for one short, or in `blocky-3d-shorts/sounds/` for every short. Use `<cue>_1`, `<cue>_2` to rotate between uses, and `burst_round.wav` for one SMG round. `audio/sound_plan.md` lists every cue and its clip name. Real clips sound better (armor-test-studio uses no synthesis at all); use only clips you may use: Pixabay, your own recordings. The mix is mastered to -14 LUFS, the level YouTube plays at. There is no music by default, matching the reference. If the user wants music, they supply a track, and it is mixed under the effects at about -18 dB.

## Changing things

- **Colours, titles, order, armor:** change the spec only.
- **Beat times:** the `sfx` lists and the `stamp`/`poll`/`burst` times in `shared/beats.py` `ROUTINES`, plus the matching `r(...)` times inside the routine in `build_scene.py`. Both read relative seconds, so keep them in step.
- **Look:**
  - lights: `build_lights`
  - backdrop: `build_cyc` and the spec
  - chrome bands: `chrome_color`
  - armor shapes and colours: `ARMOR_LOOK` (outfit per kind) and the builders `armor_head`, `armor_chest`,
    `armor_shoulders`, `armor_hips`, `armor_legs`, `armor_cape`; visor openings: `visor_mask`
  - gun sizes: `GUN_SCALE`
- **Overlay layout:** the constants at the top of `tools/overlay.py`, measured on the 1080x1920 reference.

### Adding a routine (a new test)

1. Measure it. Pick a reference short (`<workspace>/reference videos/` has six more in this format), run `tools/study.py` on it, and write the beats down like `references/breakdown.md`. `references/format-study.md` already lists the next routines worth building (disintegrate, role reversal, glass twist, tank twist with camera cuts). Copy the shape of `routine_fail_shred` or `routine_pass_minigun`: they use every newer helper (the effects library below, `fleck_burst`, `hole_image`/`mat_decal`, `blood_stream`, `mini_round`, `wpos`).
2. Add an entry to `ROUTINES` in `shared/beats.py`. Its name starts with its role (`fail_`, `pass_`, `twist_`), which is how `concept.py` places it. It needs `length`, `gun`, a `stamp` of `("fail"|"pass", t)` or None, an optional `poll`, and an `sfx` cue list of `(sound, t, pan, gain[, extra])`. Variants go in `gags`/`endings` lists (read with `BT.choice(T, 'gag')`), and a cue that belongs to one variant carries `{"when": {"gag": "x"}}`. Add any new sound as a function in `tools/sfx.py` and register it in `SOUNDS`. A new routine is picked up by `concept.py` with no other change, and every one multiplies the number of concepts.
3. Write `routine_<name>(t0, T)` in `blender/build_scene.py` and add it to `ROUTINE_FN`. Inside it, `r(t)` converts tier seconds to frames. Use the shared helpers:
   - poses and recoil: `pose_enemy`, `move_enemy`, `recoil`
   - armor beats: `helmet_drop`, `visor_close`
   - flying debris: `fall_path`, `ballistic`
   - keyframes: `tween`, `key`, `window`
   - faces: `set_face(R, f, name)` only logs; `bake_faces()` keys everything at the end, easing brows, eyes and
     irises over 2 frames and switching mouth shapes on the frame. Expressions live in `EXPR` (hero: angry,
     wide, googly, annoyed, soot, soot_blink, nervous, smug, confused; enemy: angry, worried, blush). Act every beat:
     `nervous` while the gun comes up, `wide` on the hit, `smug` after a pass, `confused` looking down at debris. A new face is one `EXPR` entry:
     brow raise and tilt, eye scale, iris offset, a mouth from `mouth_shapes`, half lid, soot, cheeks.
   - ladder rounds: `_rung_start(t0, T)` is the shared first 1.2 s (armour on, gun up, nervous glance, the shot),
     and `_armour_off(A, f0, keep_helmet)` throws the chest pieces off. A new ending is one more branch in
     `routine_rung_fail` and one more name in `endings`
   - juice: `shake(f, amp_deg, dur)` on every hit (recoil already calls it), `star()` sparkles, `fleck_burst`,
     `dizzy_stars(tag, R, f0, f1)` (gold stars circling the head; the cartoon cut uses them). Wrap blood in
     `if GORE:` and give the cartoon cut something in its place
   - life (required): `life_layer()` adds the reactions, sway, weight shifts and head turns on top of your keys, but
     only for what the routine reports. Call `react(H, f, k)` for every round that lands (k: minigun 0.1, SMG
     0.35, sniper 1.3, shotgun 1.8-2) and `react(E, f, k, 'recoil')` for every shot fired; `look(R, f, yaw,
     pitch, hold)` for acted head turns (yaw in degrees, or `'camera'` / `'other'` / `'glance'`, a 45 % turn toward
     the other rig that keeps the face readable; pitch + looks down);
     `hush(R, f0, f1)` from the moment a rig is thrown or blown apart; `slowmo(f0, f1, rate)` for slow motion.
     Never translate a rig root in the layer, and never key the enemy's arms against its gun.
   - effects library (every gun effect, one house look; never build flashes or smoke from meshes again):
     `muzzle_flash(tag, f, muz, aim, size, power, streak_to=)` (warm light swelling over 3 frames, star flash,
     white streak), `fireball` (burst inside a hit), `shard_burst` (glittering armour bits), `ricochet` (impact
     flash, long white streaks across the frame, sparks, dark specks), `smoke_trail` (soft rising curls: wound,
     barrel, plume, gas), `embers`, `flying_streak`, `flicker` (one shared light for rapid fire). They are built
     on `sprite()`: camera-facing planes with a procedural texture, tinted and faded through the object colour.
   - materials: `FX` materials and the `mat_*` builders
4. Check its frames with `stills --frames ...`, then `compare` against the reference.
5. Add the new beat times to the routine table above, and what you learned building it to `LESSONS.md`.

## Speed (measured on an i3-1115G4 laptop with Intel UHD graphics)

| Job | Time |
|---|---|
| Build | about 60 s |
| A still at 50 % with 8 samples | 1.5–3 s |
| Draft, all 593 frames | about 20 min |
| Final at 100 % | run `make.py time` first; expect several times the draft |

EEVEE runs on the GPU; Cycles falls back to the CPU here and is much slower.

## When something looks wrong

| Symptom | Cause and fix |
|---|---|
| Faces, visors or bump maps render black | A generated image was given its colour space after its pixels were written. Use `np_image(..., non_color=True)`, which sets `is_data` at creation |
| Chrome is flat white or flat grey | It is reflecting a flat world. Metals must go through `chrome_color()` |
| The floor goes white | `floor_albedo` is too high, or a light lost its `spread` |
| The frame whites out at the shot | The flash light or ball is too strong (600 W and 9 are the tested values) |
| A black ball appears after the flash | The flash ball outlived its glow. End its `window` while the glow is still above 0 |
| The guns look like sticks | Raise `GUN_SCALE` |
| `Blender not found` | Pass `--blender PATH`, set `BLENDER`, or add `"blender"` to spec.json |
| `UnicodeEncodeError` printing paths | Every tool already reconfigures stdout to UTF-8; for your own scripts, set `PYTHONIOENCODING=utf-8` |
| A new armour kind is not found | Add it to both `ARMOR_LOOK` (with its `shape` and outfit keys) in `build_scene.py` and `ICON_PALETTES` in `tools/pixelart.py` |
| Blood or a shotgun hole disappears into armour | Routines place them from `A['front_y']` (chest) and `A['leg_front_y']` (boots), measured from the geometry by `front_extent`. A new piece in front of the chest must be in `chest_parts`, or the measure misses it |
| A character stands still between beats | The routine does not report its hits (`react`), or a stretch has no free time for head turns. Run `make.py motion` and read the per-tier table (LESSONS "Motion") |
| A severed head or thrown body wobbles | That routine misses a `hush(R, f0, f1)` from the moment the rig flies |
| The face is hidden during an acted look | A full `'other'` turn shows the side of the head. Use `'glance'` |
| The short is louder or quieter than others | `sfx.py` masters to -14 LUFS; run `make.py sfx` again, then `finish`. `make.py check` measures it |
| `BLENDER BUSY` | Another Blender is running (a render in the background?). Wait for it; set `BLOCKY_ALLOW_PARALLEL=1` only if you are sure |
| `finish` says frames are missing | Run `render` again (it resumes), or use `finish --hold-missing` for a rough cut |
