# Lessons: what this skill has learned

Read this before building. Add to it every time a stills check, render or reference comparison turns something up. That includes fixes, measurements, failed approaches and render gotchas. Keep each lesson to one line or two in the form **symptom → cause → fix**, under the right heading, with the date. A lesson that changes a default belongs in the code too. This file says why the default is what it is.

## Materials and look

- **Faces, visors or bump maps render black** → a generated image was given its colour space after its pixels were written, and that blanks it in Blender 4.2 → create it with `is_data=True, float_buffer=True` first (`np_image`). (2026-12-08)
- **Chrome reads flat white against the studio** → it reflects a flat world → `chrome_color()` fakes a studio reflection from the reflection vector's height (light floor, a thin near-black band at 0.475, light wall, white softbox band at 0.655–0.745, dark ceiling), multiplied by the tint. Front faces reflect horizontally, so the white band must sit above horizontal. (2026-12-08, bands retuned 2026-12-09)
- **Iron read as pink or dark-blue plastic, not chrome** → a wide black band turned it dark blue; brightening the bands then barely changed it, because the metal mostly mirrors the real cyc (one mid colour) → `chrome_glow()`: on full chrome (env 1) the fake bands also glow at 0.45, so softbox streaks read white and the metal silver, while the black band glows nothing. Coloured metals keep their hue without it. (2026-12-09)
- **Coloured metals go pale or muddy** → too much of the white studio reflection → lower `env` (iron 1.0, gold 0.5, diamond 0.45, copper 0.35, dragon 0.3) and darken the base colour. (2026-12-08)
- **A helmet reads as a glowing white box next to scale armour** → big flat faces mirror the key light → scale helmets get their own darker, rougher material (`helm` colour, roughness 0.24). Scale sets' greaves use it too. (2026-12-08)
- **Copper looked like pale pink skin** → base `#E08A52` with env 0.5 → `#C8642F`, env 0.35. (2026-12-08)
- **Glass looked like frosted white plastic** → face-on alpha 0.28 is too opaque under a bright key → face-on alpha 0.16, rising to 0.8 at grazing angles (Layer Weight → Alpha), so the block edges still read. (2026-12-08)
- **Phone armour must match the reference's idea without the brand** → navy body, silver key panel on the chest, and the green screen on the helmet over the eyes (see-through, so the face shows). Never a logo. (2026-12-08)
- **Dragon armour in the reference is tan bone scales, not purple** → match the icon. A 3D look and its icon must use the same colours. (2026-12-08)
- **The first renders looked washed out ("lacking colour")** → measured with `tools/colorcheck.py`: saturation 0.33 vs the references' 0.40-0.45, and shadows lifted (darkest 5 % at 0.31-0.43 vs 0.16-0.25). AgX greys out bright colours and the world light (0.6) plus fill filled every shadow → the spec `grade` block: a compositor saturation lift, world 0.45, fill x0.75, plus a coloured rim. Run `colorcheck.py` on every stills pass; it must say `COLOUR OK`. (2026-12-08)
- **The compositor saturation lift is very strong** (it acts before AgX): on the lime studio 1.0 → sat 0.46, 1.1 → 0.61, 1.2 → 0.76 (neon: copper turned red, skin orange). **1.1 is the default.** Try grades on a built scene with `tools/grade_ab.py` instead of rebuilding; softening the studio colours by 22 % only moved sat 0.78 → 0.77. (2026-12-08)
- **A blue studio still put pink in the chrome** → `chrome_color()` and the world had fixed pink stops → every studio-coloured stop is computed from the backdrop and registered in `TONED`; `tier_backdrops()` keys them with the cyc, so a studio switch recolours the reflections too. (2026-12-08)
- **ColorRamp stops pointed at the wrong colour** → `elements.new()` reallocates the array, so a stop fetched before the last `new()` is stale → `toned_ramp()` adds every stop first, then fetches them by index. (2026-12-08)
- **Decals (bullet holes) looked pale and pink, like stickers** → a glossy decal mirrors the pink studio → roughness 0.55, specular 0.25, very dark core colours. Torn armour curls round the rim give the hole a real edge. (2026-12-08)

## Studio and lights

- **Floor bleaches to near white** → the floor faces the lights → `floor_albedo` 0.32 multiplies only the floor's diffuse, and key and fill use a narrow `spread` (45° and 70°). (2026-12-08)
- **Per-round studio colour** → keyframe the cyc's ColorRamp stops as CONSTANT at each tier's first frame (`tier_backdrops`). The purple glass round in reference 03 works this way: a hard cut, with the new colour on the first frame. (2026-12-08)
- **House studios** (`shared/style.py` STUDIOS): twelve vivid two-tone rooms, each with a complementary `rim` light colour and an HUD `accent`. The rim is mixed 30 % toward white so it outlines without dyeing the characters. (2026-12-08)
- **Camera** at (0, -6.2, 1.36), level, 50 mm, puts the characters at about 42 % of frame height with feet near 78 %, as in the references. (2026-12-08)
- **The `pass_minigun` push-in crowded a tall crown into the green check mark** → pushing to `(-0.45, -4.9, 1.30)` zoomed the hero up until crown spikes grazed the bottom of `✓` → `c1 = (-0.42, -5.25, 1.34)` keeps the push-in dramatic while leaving clean space below the HUD. (2026-12-09)

## Effects

- **Every gun effect comes from the effects library** in `build_scene.py` (`muzzle_flash`, `fireball`, `shard_burst`, `ricochet`, `smoke_trail`, `embers`, `flying_streak`, `flicker`), built on `sprite()`. Never build a flash, spark or smoke from icospheres, curves or torus meshes again: they read as balls, wires and tyres (audit 2026-12-08, `projects/_versus/fx_E*` before, `fx_N*` after). (2026-12-08)
- **Sprites:** a camera-facing plane with a procedural texture (smoke, fire, flash star, glow, streak). It copies the camera's rotation with `COPY_ROTATION` mix mode `BEFORE` (as if the camera were its parent), so its own Z rotation spins it in the picture and it keeps facing the lens through shake. One shared material per kind; tint and opacity are the object colour (`Object Info` Color/Alpha, keyable per object), so 1,900 effect objects build in 20 s. Set `visible_shadow = False`. (2026-12-08)
- **The muzzle flash whited the hero out** (a flat white blob for ~6 frames, which read as a glitch) → a 600 W light 0.55 m from him that jumped to full in one frame, plus an emission ball → `muzzle_flash()`: a warm light (1.0, 0.66, 0.3) about 0.7 m in front of the barrel that swells over 3 frames and dies over 5, a star + forward tongue at the barrel, and a thin white streak to the chest for 2 frames. Measured with `versus.py flash`: rise 100 ms (original 100 ms, ours was 17-50), frame lift +0.045 on the shred (reference 02 +0.042) and +0.08 on the shotgun (original +0.18, golden). (2026-12-08)
- **Sprite emission above ~7 blooms into a white blob** next to a character (the compositor glare has threshold 1) → flash 7, glow 6, fire 4, streak 10. The fireball starts pale orange, not white. (2026-12-08)
- **Point-blank guns hide their own muzzle** → the shotgun barrel reaches into the hero's chest and the 1.4 m sniper barrel passes behind his back, so a flash, bullet or smoke at the real muzzle is hidden by his body → `fx_muzzle(muz, chest)`: where the barrel meets his silhouette (torso side, enemy's side, at his front). (2026-12-08)
- **Smoke from the chest vanished** → `chest_pt` sits on the armour surface and the head and helmet stick out further, so puffs climbed straight into the helmet → `smoke_trail(front=0.22)` starts every trail 0.22 m toward the camera; the gas gag starts beside him, not at `back_pt`. (2026-12-08)
- **Dark smoke barely showed** → small puffs that left the source at twice their mean speed and a soft texture that covered half the sprite → texture fills ~90 % of the sprite, puffs climb gently (`0.6 u + 0.4 ease`), a dense plume is born every frame at 0.12-0.45 m with alpha 0.9. White wound smoke: every 2 frames, 0.06-0.28 m, alpha 0.5. (2026-12-08)
- **AgX swallows see-through dark smoke** → black at alpha 0.5 darkened the sky only ~8 % in a controlled test, so a "dense" plume read as a faint haze → the smoke material multiplies its alpha by 1.5 (clamped to 1), so a puff has a solid core and soft edges. Dark smoke needs alpha 0.95-1.0 and size from birth: the sniper plume is two streams born at 0.2-0.24 m that grow to 0.6-0.75 m, like the reference's head-wide column. (2026-12-09)
- **A cloud behind the body is invisible** (the green gas gag rendered as nothing twice: once inside him, then 0.85 m puffs that still sat behind his silhouette, found with a probe that printed each puff's screen position) → start it behind his hip on the side with open space (here the gap toward the enemy) and drift it out sideways (0.75 m/s), dense (alpha 1.0) and saturated. Growing it bigger or making it climb does not help when the hero stands at the frame edge. (2026-12-09)
- **The sniper flash turned a pale helmet pure white** for a frame at 190 W (×2.5) → 110. Pale and chrome armour need about half the flash power of dark armour. (2026-12-09)
- **Ricochets were invisible** → a tiny spark and fragments too small to see → `ricochet()`: red-orange glow + one-frame white star at the impact, a long white streak flying off at 14-24 m/s (length = distance per frame x 1.3, like motion blur), 10 spark streaks, 4 dark specks. Rapid fire shares one barrel light and one impact light (`flicker`) instead of a light per round. (2026-12-08)
- **Shotgun hits were a sticker** → `shard_burst()`: 70-160 armour-coloured shards per hit that tumble fast and glint (emission where a face turns to the camera, Layer Weight Facing < 0.25), shrinking away after ~0.3-0.6 s, plus `fireball()` inside the chest that cools from pale orange to dark red. (2026-12-08)
- **Check effects without a preview:** render only the frames round each effect (`make.py stills NAME --frames 73,74,...`, about 2 s a frame at 50 %), then `versus.py strip`/`flash` with the frames folder in place of a video (`OURS new=projects/NAME/stills_ui+offset`). A whole preview takes 25-40 min. (2026-12-08)
- **A blood stream looked like a red plastic rod** → one metaball capsule is perfectly straight → `blood_stream()`: a chain of capsules along a wobbly path from the hole down the front of a leg, each switching on a little later so the blood flows down. (2026-12-08)
- **A metaball's visible size is only about 60 % of its radius** at threshold 0.6 → a reference-size pool (1.2 m across, thick) needs ellipsoid radii of 0.3–0.4 with size_z 0.75, plus small balls on top for the jelly lumps. (2026-12-08)
- **Minigun chips:** a round every frame, 3 white emissive chips per round thrown toward the camera and up, plus brass out of the gun's right side. It reads like reference 02's white storm at 30 fps. (2026-12-08)
- **The `pass_minigun` `sparkle` gag barely showed on sculpted armour** → placing stars `-0.06 m` from `H.chest_pt` buried them inside `gold`'s protruding pecs (`A['front_y']`) and `0.05–0.09 m` stars were too small → place from `A['front_y']` (`min(-0.12, (A['front_y'] + 3.3) * PX - 0.08)`) at `0.15–0.25 m`. (2026-12-09)

- **The animation felt stiff next to the references** → nothing moved between beats → `life_layer()`: breathing (body scale), eyelid blinks every 2.2-4 s on calm faces only (timed from `FACE_LOG`), a slow hero hip sway; and `shake()` on every recoil, SMG round, impact and blow-up (decaying camera-aim wobble, baked once by `bake_shakes()`). 1° of shake moves the picture about 48 px at 50 mm. (2026-12-08)

## Characters

- **The references' faces are parts, not paint** (close-ups at 2x, `projects/_versus/faces_closeup.jpg`): plain cubes with smooth features on top: white eyes with an iris (hero: eyes 2.4 x 1.25 px at 55 % of the head, iris 1 px), thick 3D brows 0.6-0.9 px tall that tilt, a mouth line ~0.25 px thin, and the enemy's 3D nose. Painted 8x8 faces can't get there → `face_rig()`: separate eye whites, irises, brows, mouth shapes, lids, half lids, soot plate and cheeks, keyed by `bake_faces()`. Before/after: `projects/_versus/char_N1_faces.jpg`. (2026-12-09)
- **Skins painted in code** → `blender/skins.py` paints each box's net at 4 texels per character pixel, so half-pixel details (seams, stitches, a buckle, strand tips) read while the base stays blocky. Smooth skin (2 % mottle + soft blotches, top-lit gradient), cloth with folds, hems, seams, collar, pocket and belt, the enemy weathered (6 % mottle + dark blotches) with a rope belt, a stitched patch and a ragged hem. Bevel every part a little (0.003-0.006 m) so the edges catch light. (2026-12-09)
- **Two hair pieces read as a headband** (a dark seam where the top met the fringe, plus a painted underside line) → one hair piece over the top and forehead down to z 6.3, stepped corners below it, strand tips on its lower edge. (2026-12-09)
- **Raising the eyes broke the helmets:** the leather cap's brim sat over the new eye line and the open visor's forehead band hid the brows → every visor opening is drawn against the face line (eyes z 3.9-5.2, brows 5.35-5.95, mouth ~2.3; `visor_mask` docstring), and caps and hoods stop at z 5.95-6.3. Check every helmet on a still after moving a face feature. (2026-12-09)
- **Net layout must be in whole texels:** a 0.65 px hair side is 2.6 texels; laying out faces in px and rounding each one overlapped them and crashed the build → `skins.net` rounds every size once to texels and places by texels. (2026-12-09)
- **Feature depth order** (px in front of the face): eye white 0.02-0.05, iris 0.05-0.085, lids 0.09-0.13, soot plate 0.012-0.032 (under the eyes, so soot shows white eyes), brows 0.4-0.55 proud. 2 mm gaps were enough for EEVEE at this distance; no z-fighting. (2026-12-09)

## Motion (nobody is ever a statue)

- **Our characters were statues between beats** (2026-12-09): hero still 65-77 % of frames, enemy 69-91 %; the references 16-44 % and 29-72 %. Routines keyed a one-frame jolt and froze, and the old breathing and hip sway (1-1.5 degrees over 1-2.6 s) moved a corner under 0.5 px a frame, too little to register → `life_layer()` is now a full layer, baked on top of every routine's keys (each rig channel is sampled, the offset is added and the curve is rewritten one key per frame; CONSTANT cuts stay cuts). Routines only report events: `react(R, f, k)` for a round that lands (`kind='recoil'` when R fires), `look(R, f, yaw, pitch, hold)` for an acted head turn (yaw may be `'camera'` or `'other'`), `hush(R, f0, f1)` while a rig is thrown or blown apart, `slowmo(f0, f1, rate)`. A new routine must report its hits and hushes, or the layer cannot react.
- **A reaction lasts seconds** → each hit is a snap that rings out (1.8 Hz, gone in 0.8 s) plus a slow part that builds in 0.25 s and is still at half after 2 s (lean back, turn away, head droop 0.35 s later). Every bullet twists the body its own random way; hard hits (k >= 0.9) lift a leg in a stumble. Bursts add up through `tanh`, so 40 minigun rounds push him back about 8 degrees, not 80. Strength guide: minigun round 0.1, SMG round 0.35, sniper 1.3, shotgun 1.8-2.0, firing recoil 0.08-1.6.
- **What actually registers is speed, not size**: slow sines alone stayed under 1 px a frame. Two fast fidget terms (0.65-0.9 s and 1.05-1.35 s periods) on top of the slow sway, head turns of up to 42 degrees every 1-2.5 s through a damped spring (1.7 Hz, zeta 0.62: eased with a little overshoot, like keyed animation), and weight shifts every 1.3-2.4 s (hips one way, shoulders the other) took the probe from 75 % / 59 % still to 26 % / 27 % on tank-test.
- **Never move what the effects were placed on**: muzzle flashes, ricochets and blood streams are placed at world points during the routine, before the layer runs. So there is no root translation, the enemy's arms and gun get nothing (the gun rides on the body), its body sways at 0.7 while aiming, and its posture returns to neutral within 0.3 s before and 0.5 s after every shot. The enemy may glance at the camera while aiming, never in the half second round a shot.
- **Idle head looks skip busy frames** → frames where a routine is turning the head, 0.35 s before to 0.25 s after a hit, inside acted looks and in slow motion. The acted looks carry the story: down at the wound after a hit, at the camera after a pass, the enemy staring at its gun.
- **Check it without rendering** → `python tools/make.py motion NAME` (`blender/motion_probe.py`, about a minute): it projects every character mesh corner through the camera and prints the still % and the longest still stretch per tier. At 1.0 px the hero matches the rendered `versus.py motion` within about 5 points; the enemy reads 20-30 points livelier. Targets: both <= 35 %, no still stretch over ~1 s.

## Armour

- **Armour was a thin chest plate and a box helmet; the references dress the whole body** (`projects/_versus/char_N2_armour.jpg`: reference row vs ours) → `ARMOR_LOOK` gives each kind a whole outfit: a helmet style, a chest, shoulders, hips, legs and a cape. The tiers now read as a progression at a glance (cap → coif → bucket → knight → crowned king, skull, horns). (2026-12-09)
- **Sculpted forms must be geometry** → a bump map stays flat at the silhouette and the chrome bands run straight over it → `bm_rbox` (a subdivided rounded box) plus `warp` (move vertices in px): the muscle cuirass pushes its front out 0.45 px (pillow) + 0.8 px (`ABS_MAP` pecs and abs), so the abs catch real reflections. 36 cuts is enough for the abs. (2026-12-09)
- **A small corner radius on a subdivided box went faceted** → a uniform grid puts one vertex on the round → `bm_rbox` puts the outer 40 % of the grid on the rounded band. (2026-12-09)
- **Curved strip pauldrons read as thin black hoops** → a cylinder strip seen from the front shows only its edge → stacked domes (half spheres, solidified 0.3 px), each lower one smaller and tipped further out. (2026-12-09)
- **Front-only textures smear into stripes on the sides and top** → quilt and chain are box-projected tiles on object coordinates (`box_tex`), so a cap, hood or roll is patterned all round. (2026-12-09)
- **Chainmail read as black mail** → dark ring gaps covered most of the tile → gaps `#5A5E66`, ring mask 0.05-0.35. (2026-12-09)
- **Diamond's wings pointed into the helmet** (a bug in the old code too) → in Euler XYZ a positive Y turn leans a +X piece outward → `rot y = +angle * side`. Blades 0.03 m wide read as a comb of needles; 0.068 m reads as feathers. (2026-12-09)
- **Holes and blood must sit on the sculpted surface** → a fixed `front_y` hid decals inside the pecs and scales → `front_extent()` measures the chest pieces' most forward vertex over the hole area (`A['front_y']` = that - 0.08 px) and the boots' front (`A['leg_front_y']` = that - 0.15 px; -2.2 without leg armour), which `fail_shred`'s blood streams end on. (2026-12-09)
- **Helmet faces are cut, not dropped** → deleting the whole front face of a rounded shell left no rim → `cut_window` deletes only faces inside the face rectangle, and a 0.3 px Solidify gives the cut edge thickness. Visor holes are see-through (`hole='clear'`), so expressions show through every helm. (2026-12-09)
- **Check all eleven kinds on three test projects**: `armor-lineup` (leather, diamond, iron, copper, chainmail), `kinds-test` (chainmail, copper, phone, dragon, emerald, glass) and `mix-test` (gold, netherite, iron). Render each at tier start + 1 s, 100 %, 16 samples. Action checks: tank-test frame 150 (shred holes and blood), 313 (minigun swaps helm for crown) and armor-lineup 215 (leather rolls pour off). (2026-12-09)

## Props

- **Guns read as sticks on a phone** → true scale is too thin → `GUN_SCALE`: shotgun 1.45, SMG 1.7, sniper 1.3. The references' guns are chunky and toy-like. (2026-12-08)
- **The minigun read as a skinny rifle** at scale 1.25 with long thin barrels → scale 1.7, barrel radius 0.012 on a 0.038 circle, barrels 0.40 long. Chunky and short reads as a minigun on a phone. (2026-12-08)
- **A helmet hides face gags** (soot face, blush) → `pass_minigun` hides the armour's helmet and drops a crown instead, as reference 02 does. (2026-12-08)

- **Our own cast** → the same rig with an accessory per enemy (`build_accessory`: horns, antenna, ears, top hat, stem) and hero outfits; pass-round flair (crown, party hat, halo) and gags (soot, shades, sparkle) vary per short. A gag's sound cues carry `{"when": {"gag": ...}}` so the sound follows the picture. (2026-12-08)

## Overlay

- **Two-line titles overlapped** → line gap too small → `TITLE2_Y = (140, 254)`, at most 12 characters a line. (2026-12-08)
- **A dark armour's title word vanished on a bright studio** (navy BRICK PHONE on lime) → the title uses the icon colour → `TITLE_COLORS` overrides dark kinds with a lighter tint (phone `#8FB0FF`, netherite `#C9A6F2`). (2026-12-08)
- **Measured pops** (60 fps reference): the icon goes 0.3 → 1.6 → 1.0 in 0.33 s, and a stamp goes 0.25 → 1.35 → 1.0 in 0.27 s. Slower pops feel lazy next to the references. (2026-12-08)

- **House HUD**: a segmented progress bar (one block per round) at y 54 in the studio accent colour (at y 72 it crowded the two-line title, which starts at ~88). `ImageDraw` on an RGBA canvas replaces pixels instead of blending, so the empty track is a solid colour, never translucent. (2026-12-08)
- **Tier-cut frames drew two HUDs or lagged 1 frame behind Blender** → `overlay.py` checked `e['start'] <= t < e['end'] + 1e-6`, which left the outgoing tier live at exact round boundaries (`f513`, `[D]GOLD ARMOR`), and `238/30 = 7.933 < 7.95` lagged behind Blender's `round(7.95 * 30) = 238` → sync `Overlay.draw` and `draw_progress` to `round(start * fps) .. round(end * fps)` and clamp `t = max(t, tier['start'])`. (2026-12-09)

## Pipeline

- **`UnicodeEncodeError` printing reference file names** (they contain emoji) → every tool reconfigures stdout to UTF-8; ad-hoc scripts need `PYTHONIOENCODING=utf-8`. (2026-12-08)
- **No ffprobe on this machine** → parse `ffmpeg -i` output instead. (2026-12-08)
- **Do not render two Blender jobs at once** on the laptop iGPU. Build and stills wait until a preview finishes. (2026-12-08)
- **A routine may move the camera or blow a rig apart** → `reset_tier` puts every rig transform (`R.rest_xf`), the camera and its focus back on each tier's first frame. A new routine never has to clean up after itself. (2026-12-08)
- **Motion blur smeared across tier cuts** (`f238`, `f513`) → EEVEE's centered shutter spanned `f - 0.25 .. f + 0.25` across `reset_tier`'s `CONSTANT` teleports → `build_scene.py` stores `sc['cut_frames']` and `render.py` turns `use_motion_blur` off on cut frames while keeping it on everywhere else. (2026-12-09)
- **Euler XYZ for a piece that should stick out of a surface at angle a** → `rot=(tilt, pi/2 - a, 0)`. X tilts it out of the surface, then Y turns it to point outward. `a - pi/2` points it inward. (2026-12-08)

- **Concepts never repeat** → `tools/concept.py` writes a fingerprint per concept to `concepts/history.jsonl` and also refuses a story (routines + armour) used in the last 25. Never the same routine twice in one short. (2026-12-08)

- **First full `/build-short` run** (phone-vs-minigun-001, 21.3 s): the concept built on the first try, and the stills found two problems (neon saturation, an unreadable navy title), both fixed in the skill. The draft took about 20 min, and the finished video measured sat 0.60, dark5 0.25: `COLOUR OK`. (2026-12-08)

## Borrowed from the user's skills (all read in full 2026-12-09; map in `references/skill-library.md`)
- **Read the user's skills before routing to them.** The first router was written from folder names: it pointed 2.5D at
  rover-explains and never mentioned kit-src, and called Finn's Blender workflows "needs the MCP server" (they are
  plain bpy scripts we can run headless). The user had to point it out. Every new skill or kit gets read (SKILL.md,
  README, rulebook, the main code) and a row in skill-library.md before any short uses it.
- **Pick the engine for the format.** The research says counters, physics, chain reactions, scale and builds; the
  reference format (a gun shoots armour) is crowded. Our Blender rig is one engine, not the default answer.
- **Physics is cheap here** (measured in background Blender 4.2 on this i3): rigid bodies 100 bake in 0.3 s, 400 in 2.1 s,
  1,000 in 6.2 s; particles 10,000 in 0.4 s, 50,000 in 2.4 s. A copied rigid-body object is already in the
  RigidBodyWorld collection: linking it again raises "already in collection" (check `ob.name not in rbw.collection.objects`).
  Bake with `with bpy.context.temp_override(scene=sc, point_cache=sc.rigidbody_world.point_cache): bpy.ops.ptcache.bake(bake=True)`.
- **Physics rules (Finn G10):** apply scale first; things that wait to be hit start deactivated; raise substeps for
  fast objects; never retime a bake by hand (change count, spacing, mass, start and re-bake); after two failed tries,
  fake it with eased keys. One mesh, many instances (shared data); count in code and print it.
- **Counters:** text bodies can't be keyed and frame-change scripts don't auto-run in a background render. Either one
  text object per shown value with keyed visibility, or (ours) draw the number in the overlay pass.
- **kit-src ink outline:** SOLIDIFY modifier, thickness = ink x scale, offset 1, flip normals, rim off, material
  offset to a dark ink material in the last slot. Its FX pool (fading puff spheres, emissive shock-ring torus, octa
  sparks) is built once and hidden until a beat uses it.
- **Timing (Finn G10):** pop-in 8-12 frames; overshoot 5-10 % then settle in 4-6; stagger 3-6 frames with a group capped
  near 1 s; about 4 moving things is all an eye follows.
- **Engines that need setup (LINK):** claude-animation-skills quick skills look for `~/.claude/kit/anim.py`, which is not
  there, and need `npm install` + GSAP + HyperFrames. Playwright's Chromium is already cached, `GSAP-master.zip` has
  `dist/gsap.min.js`. Setting up downloads packages: ask the user first.
- **Untrusted zips** (`3d animation\repo for refrence\*.zip`) are read in place with `zipfile` from `python -I`; never extracted
  into a working folder or run.

## Colour, cast and asking first (2026-12-09)
- **The user asked:** fix the palette; don't stick to Minecraft-style characters; ask what to build, research it,
  recommend the best viral option, and use all the skill folders. Done: `shared/palette.py` (8 rules, `PALETTE`
  lines at build and check), `tools/skills_scan.py`, skill-library sections 6 (casts) and 7 (colour), and /build-short
  steps 1b and 3 (ask, then options, then ask which).
- **Pastel pile:** a mid-bright saturated room (the reference pink) keeps only 2-3 of 8 candy colours readable. For
  many-coloured props use a dark room: `midnight` measured sat 0.55, dark5 0.18, COLOUR OK; the pink room measured
  dark5 0.35 (washed out). `charcoal` (grey) read well but measured sat 0.30: greys need contrast, not hue.
- **Game lookalikes:** the default hero (brown hair, cyan tee, navy jeans) and the `grub` enemy (green skin, brown
  robe) are the block game's hero and zombie villager. concept.py never picks them now; the drop short uses the red
  outfit and the `bolt` robot (who holds the remote).
- **Head on body:** the `sunny` outfit's pale skin over a yellow tee read as one beige block (rule 8).

## Physics drop (built 2026-12-09: `drop` routine, `concept.py --drop`, slate #1 "1 vs 1,000 Blocks")
- **The first short off the reference loop.** Rounds of 1, 10, 100, 1,000 real rigid-body blocks fall on the hero after
  the enemy presses a big red button on a toy remote (`build_gun('remote')`, poses `remote`, `remote_up`,
  `remote_press`). A big yellow counter climbs as they land (overlay `counter` event), the last round ends on a karma
  twist (one gold block on the enemy's head) and a "10,000 NEXT?" tease for comments.
- **One clock for picture, sound and counter:** `beats.drop_plan(T)` (spawn grid, fall times with drag via
  `fall_time`) and `beats.karma_times(T)`. Tier lengths come from it; never retime the bake by hand.
- **Spawn on a jittered grid, never at random.** Random spawns overlapped, and overlapping rigid bodies explode on
  release: blocks flew off the set and through the floor (lowest -116 m). Grid gap 0.28 m for 0.2 m blocks, rotations
  within 20 degrees.
- **Odd layers half a cell over, like bricks.** A straight grid column dropped onto his flat head collider stacked into a
  7-block tower.
- **Grippy, dull, with air drag** (friction 0.95, restitution 0.08, linear damping 0.3): bouncy blocks scattered over
  the floor. Even so, 1,000 blocks of 0.2 m heap only chest-high (a cube pile is about a 45-degree cone: about 14 m³
  loose needs r = h ≈ 2.4 m). "Buried, then his head pops out" did not read; the karma twist did.
- **Each round has its own collision layer** (`rigid_body.collision_collections`), so an old, hidden pile never touches
  the next round. Blocks wait as kinematic bodies (key `rigid_body.kinematic` True to False at release). Copies share
  the prototype's action, so there is one prototype per colour per round.
- **Hide blocks with `hide_render` only** (`_render_window`). `window()` also keys `hide_viewport`, which can drop an
  object from the simulation.
- **Colliders are invisible boxes** (floor 60 x 60 m, back wall, one box per character at rest). The characters stand
  still in these rounds, so static boxes are enough.
- **The bake is saved in the .blend.** Measured: 1,111 blocks bake inside the build in seconds; the build prints
  `DROP round n: N blocks, k near the set, top over the hero, lowest` (count in code: Finn G10). make.py shows
  `DROP` lines (BLENDER_LINES).
- **The enemy rig has only angry, blush and worried faces** (no googly). Check `EXPR['enemy']` before keying a face.
- `build_gun` ends in `else:  # sniper`, so a new gun kind goes before that `else`, not after it.
- concepts/history.jsonl holds route.py rows without a fingerprint or story: read them with `if 'fingerprint' in h`.
- Measured motion: hero 11 % still, enemy 16 % (the statue check limit is 35 %).

## Monetization and styles (2026-12-09)

- **The rules, read from YouTube's pages** (`references/monetization.md`):
  - From 2027-02-01, Shorts revenue needs 10M qualified views every 90 days.
  - "Inauthentic content" (generic, template-based, easily made with CGI or templates, little variation) is not monetizable, and it is judged per channel.
  - Playful bloodless violence is ad-safe; blood as the focus, or graphic content in the first 7 s, is not.
  - A violent cartoon labelled for kids breaks the child-safety policy.
  - Music no longer cuts our share. (2026-12-09)
- **The gate caught two of our own shorts.** `dragon-vs-sniper-002` and `phone-vs-minigun-001` had gore on, with blood from `fail_shred` in the first 7 s. → `concept.py` now writes `"gore": false`, and `make.py check` runs `monetize_check.py` after qc. Never skip it. (2026-12-09)
- **One lead style, varied ideas.** Any format can go to the user's other skills (2D, 2.5D, stick, 3D cartoon, voxel) through `tools/route.py`, but the channel keeps one lead look, and others stay around 1 in 5. Variety must be in the substance (idea, hazard, payoff), not just the numbers. (2026-12-09)
- **Shatter left the helmet on**: the "is it leg armour?" walk up the parent chain stopped at the hips, and the hips are an ancestor of the whole body, so every piece counted as leg armour. → Stop the walk at the body first. Any parent-chain test on the rig has to: hips → body → arms and head. (2026-12-09)

## 10M+ scan (2026-12-09)

- **Find 10M+ Shorts without vidIQ.** In the built-in browser, fetch `/results?search_query=<q>&sp=EgIQCQ%253D%253D` (the Shorts tab), parse `ytInitialData` and walk it for `shortsLockupViewModel` (title, "N views"). 51 searches give about 1,400 Shorts. Then fetch `/shorts/<id>` for `publishDate`, `lengthSeconds`, `viewCount` and `ownerChannelName`. Results change between passes, so run two and merge. Posting to YouTube's internal `youtubei` API was refused by the permission check: for a channel's most popular Shorts, open `/@channel/shorts` and click its "Popular" tab like a user. (2026-12-09)
- **Frame sheets in the browser**: on a Short's page, pause the `<video>`, seek to 12 points, draw each onto a canvas grid, overlay the grid as an image and take one screenshot. It shows the whole structure of a Short in one image without downloading it. (2026-12-09)
- **What the scan found.** Only about 16 % of 10M+ blocky Shorts are in our lane (physics, escalation, armour). The rest is gameplay, live action or skits with the game's characters. The ones in our lane all climb: one hazard, and a number or tier rises every beat, shown big on screen. Sequels often beat the original (Windie 1.4M → 34M, Oyen 17M → 48M). Even the top channels' typical upload gets 50K-700K: a hit comes from volume plus quick sequels. Our reference channel's armour tests fell from 36M to 0.3M over three months as copies flooded the format. → `references/slate-30.md` leads with ladders and counters, adds physics armour, and keeps sequel slots. (2026-12-09)

## Upgrade ladder (built 2026-12-09 from the market scan)

- **Format**: "upgrading his armour until he survives" pulled 5-30M on several channels (references/market-scan.md) → `rung_fail` and `rung_pass`: one gun for every round, the armour stronger each try, and each fail less bad than the last (launch, then knockdown, then shatter). A fail is 3.6 s (shot at 1.15 s, ✗ at 2.55 s) and the pass is 4.4 s (✓ at 2.6 s, fist pump, sparkles). Short rounds keep 4-6 tries inside 15-22 s. (2026-12-09)
- **A fall flat on his back read as a lump at the frame edge.** He stands at x -0.65, and the frame's half-width there is about 1.25 m, so he has ~0.6 m of room to the left. Lying down needs ~1.8 m, so the fall went into depth and was foreshortened to a box. → `knockdown`: slammed onto his backside (root down 10 px, legs out at -85°, leaning back), dazed head wobble, dizzy stars. It stays in frame and reads at once. Check any lying-down pose against the frame width at that depth: half-width = 1.25 m × (6.2 + depth) / 6.2. (2026-12-09)
- **The launch left the frame in 0.18 s**: velocity (-3.4, -0.5, 5.8) went out sideways before anyone could see it. Up first, (-1.0, -0.4, 6.6), keeps him on screen for ~0.5 s. (2026-12-09)
- **One cue list for every armour and gun**: cue names `suit` (leather → equip, chainmail → jingle, everything else → clank), `ready` (pump, bolt, cock or spin-up) and `shot` are resolved per tier in `beats.sfx_cues`, so a ladder's rounds sound right without separate routines. (2026-12-09)
- **The busy-Blender guard fired twice on its first day**: another session was rendering `dragon-vs-sniper-002`. → Don't override it. Queue the job behind a background wait loop (`while tasklist … blender.exe; do sleep 20; done; make.py …`) and do the non-Blender work meanwhile. (2026-12-09)
- **`gore: false` forced every `rung_fail` ending to `launch`** → `beats.py` checked `"launch" in r["endings"]` instead of checking for dismemberment (`"apart"`), so `knockdown` and `shatter` never ran on ladders → check `d.get("ending", ...) == "apart"` before replacing with `"launch"`. (2026-12-09)
- **Mixed audio terms of different lengths raise `ValueError` in `sfx.py`** → `s_anvil()` added `metal_hit(..., 1.0)` and `ping(..., 0.75)` → match array durations (`1.0` s) or combine via `cat()`. (2026-12-09)
- **`monetize_check.py` mismeasured `drop` duration (`13.6 s` vs `18.4 s`)** → summed static `ROUTINES[r]['length']` instead of `BT.tiers(spec)` → read `T['end']` from `BT.tiers(spec)`. (2026-12-09)
- **`F2` falling anvil + `F1` 10-heart bar (`anvil-ladder-005`)**: `gun: "anvil"` swaps guns for `remote` + sculpted cast-iron `build_anvil` (hovering above hero in Frame 1, anticipation lift, `0.44 s` button press, `1.15 s` slam, and `netherite` parabolic karma rebound onto enemy); `hearts: [10, 0.5, 0]` draws a half-heart near-miss before shatter in `overlay.py` + `pixelart.py` (`heart_bar`) without overlapping the title, icon, or `TRY n`. (2026-12-09)
- **Headless Google Colab (`colab_render.py`):** Blender 4.2 EEVEE needs `xvfb-run` on headless Linux without `DISPLAY`; non-Blender `route.py` projects using `qc.py` need `"tiers": []` in `spec.json` so `BT.sfx_cues` does not inherit `DEFAULT_SPEC` gun tiers. (2026-12-09)
- **Colab T4 GPU EGL (`236-284 s` Mesa CPU -> `3.4-4.0 s` T4 GPU):** Colab mounts `/usr/lib64-nvidia/libEGL_nvidia.so.0` without an ICD JSON in `/usr/share/glvnd/egl_vendor.d/`, so `BLENDER_EEVEE_NEXT` falls back to Mesa CPU unless `__EGL_VENDOR_LIBRARY_FILENAMES=/tmp/10_nvidia.json` (`{"file_format_version":"1.0.0","ICD":{"library_path":"libEGL_nvidia.so.0"}}`) and `LD_LIBRARY_PATH=/usr/lib64-nvidia:...` are set; Playwright also needs `playwright install-deps chromium` on Colab. (2026-12-09)

## From armor-test-studio (a downloaded MIT kit for this format, studied 2026-12-09)

What it does better, now ported. Notes on the kit are in `references/sources.md`.
- **No check on the finished video** → `make.py check` (`tools/qc.py`): format, length, loudness, black frames, frozen stretches, one-frame flickers away from any sound cue, a 1 fps contact sheet and a 390 px phone sheet. On its first run it caught a 0.77 s freeze at the end of the old tank-test preview (the statue problem again). (2026-12-09)
- **Loudness was whatever the mix gave**: phone-vs-minigun measured -12.2 LUFS and tank-test -16.2. YouTube plays everything at about -14, so loud mixes get turned down and quiet ones sound weak → `sfx.py` masters every mix with gentle compression and a two-pass linear loudnorm to -14 LUFS, -1.5 dBTP. It measured -14.0 LUFS, peak -1.1. (2026-12-09)
- **Synthesised sound is the weakest part of the short.** The kit uses only real clips → any cue can be a real clip (`<project>/sfx/<cue>.wav` or `sounds/<cue>.wav`). `burst_round` is placed once per SMG round, and a held sound (minigun) is cut to its beat. `audio/sound_plan.md` lists every cue, its frame and its clip name. Missing clips fall back to synthesis. (2026-12-09)
- **Two Blender jobs at once was only a rule** → `make.py` checks the running processes and refuses (`BLENDER BUSY`). (2026-12-09)
- **No acting before the hit**: our hero stood angry until the shot. The kit's hero acts every beat: nervous while the gun levels, smug after a pass, confused at the debris → `EXPR` has `nervous`, `smug` and `confused`, and every routine sets them. A full head turn to the gun (`look(..., 'other')`) showed the side of the head and hid the face → `'glance'` turns 45 % and the irises do the rest. (2026-12-09)
- **Blood limits ads on some channels.** The kit ships none → spec `"gore": false` makes a cartoon cut: scorched holes, dark flecks, no pools or streams, dizzy stars, the launch ending, a dizzy chirp instead of the wet sounds. Gore stays on by default because the references use blood. Emission at 3.2 bleached the gold stars to cream under AgX; 1.8 keeps them gold. Stars 0.08 m wide on a 0.28 m ring read at phone size; 0.055 m did not. (2026-12-09)
- **Not taken, on purpose:**
  - its Standard view transform (we grade with AgX plus a saturation lift, measured against the references);
  - its UV face atlas (our face rig animates brows, irises and lids);
  - its own HUD font (we have ours).
- **Still worth trying:** its invisible reflection cards for chrome. These are bright strips and dark baffles that are visible in reflections only (`visible_camera = False`), so metal gets crisp white and black areas. That is our open "chrome" gap.

## Studying references

- **Run `tools/study.py` first, then close-ups** of each beat (`--range a:b --every 0.08..0.18 --tag beat`). Most beats can be timed to ±1 frame from a close-up plus the hit list in `study.txt`. (2026-12-08)
- **Don't judge a size from the narrow cells of `compare.jpg`.** The pool looked small there but was right; crop the full still before changing anything. (2026-12-08)
- **Market scan without vidIQ** (2026-12-09; vidIQ had 3 credits, and a search costs 5): open `youtube.com/results?search_query=…&sp=EgIQCQ%253D%253D` (the Shorts tab) in the built-in browser, scroll 5 times, and read each `ytm-shorts-lockup-view-model`'s text (title, "12M views · 3mo ago"). The "Popularity" sort (`sp=CAMSAhAJ`) drops the Shorts and shows long videos, so don't use it. Ten searches take about 3 minutes. Results go in `references/market-scan.md`.
- **Reference 02 timings** (seconds from the round start). Shred: shots at 2.70, 4.38, 6.32 (+ a second barrel at 6.45); blood down the legs from 3.2; the pool floods out after the second shot; he is blown apart at the third; ✗ at 7.30. Minigun: spin-up at 2.69, fire 4.13–5.46, camera push during the fire, the enemy thrown back 5.46–6.6, soot face at 6.0, ✓ at 8.25. (2026-12-08)

## Gaps vs the references (audit 2026-12-08, `tools/versus.py`; sheets in `projects/_versus/`)

Open problems. Each one is fixed when a versus sheet no longer shows it.
- **Characters look blurry** → drafts render at 50 % with 8 samples and are upscaled. Fine detail (Laplacian variance in the character band) is 3.6-9 for ours vs 18 (original), 90-200 (refs 02, 03, 05) → judge clarity only on 100 % renders, and give drafts at least 75 %.
- **Armour, what is left** (after the 2026-12-09 rebuild, `char_N2_armour.jpg`): diamond's chest is scales, where the ref has an ornate leaf-sculpted plate; the refs' chrome has crisper, larger white areas; the chainmail mantle could drape wider over the shoulders.
- **Blood reads as a toy** → a thin bead line and a polka-dot pool (white highlights on lumps). The refs use a thick glossy sheet that pours and spreads. (Smoke: fixed, see below.)
- *Fixed 2026-12-09 by `life_layer()` (LESSONS "Motion"): "Behaviour: statues", hero still 65-77 % (refs 16-44 %), enemy 69-91 % (refs 29-72 %). Rendered tank-test measured hero 69 → 7 % still, enemy 78 → 62 % (25 % draft); the probe now reads hero 28 %, enemy 24 %, longest still 1.0 s. Kept for the record.*
- **Can't we just download the character?** (checked 2026-12-09) The refs' heroes and enemies are the game's own player and villager designs with game-style skins and custom armour, so we can't take them. Free rigs exist (MCprep: a GPL add-on whose rigs are CC-BY, credit needed; old CC0 rigs on BlendSwap; paid rigs at $5-25), but our body already uses the same 8/12/12 px proportions, so a rig alone adds bendy limbs and face controls, not looks. The look comes from the art: painted 64x64 skins with 3+ shades per part, an outer layer 0.5 px proud (hair, hood, sleeves), eye whites and brows, and sculpted armour. Blockbench (free, GPL) exports glTF to Blender if a character is ever designed by hand. The finn-x-blender-mcp kit and the minecraft/low-poly/toy-pop-3d skills have no character recipe (three.js scenes and documentary prompts).
- *Fixed 2026-12-09 by the armour rebuild (`char_N2_armour.jpg`): "armour is a thin chest plate and a box helmet; our chrome reads as pink plastic". Kept for the record.*
- *Fixed 2026-12-09 by painted skins + the face rig (`char_N1_faces.jpg`): faces, flat heads and bodies, the plain enemy head. Kept for the record.*
- **Faces read crude and blank** → 8x8 faces with huge blocks, no brows, a block nose and a block mouth. The refs draw finer faces: thin angled brows for expression, eye whites, iris, an eyelid line, a thin mouth and skin shading.
- **Heads and bodies read flat** → hard cube edges, flat colour + faint noise, front and side faces nearly as bright. The refs use slightly rounded edges that catch light, many shades per part (wear, dirt, gradient), a 3D hair or hat layer, and darker side faces.
- **Enemy is a plain square head** → the refs' enemy has 3D features (protruding nose, brow ridge), a taller head, weathered multi-shade skin and a tattered layered robe. Keep our own design, at that level of detail.
- *Fixed 2026-12-09 by the effects library (before/after sheets `fx_N1`-`fx_N7`): the four effect gaps below (flash, shotgun hits, ricochets, smoke). Kept for the record.*
- **Muzzle flash whites the hero out** → our flash is a 600 W light plus a glowing ball, and it jumps in one frame: the hero becomes a flat white silhouette for about 6 frames, which reads as a glitch. In the original the flash is a warm golden light that rises over about 100 ms, and the hero keeps every detail (golden tint), with a thin white streak from the barrel. Reference 02's shots barely brighten the frame (+0.04 vs our +0.08-0.10). Then a hot orange glow bursts at the impact point (`fx_E1a`, `fx_E2a`).
- **Shotgun hits leave a sticker** → we draw a static star-shaped hole decal while the armour stays whole. Reference 02's chainmail bursts into hundreds of tiny glittering metal bits that spray outward over about 0.3 s, showing the shirt under it (`fx_E2a`).
- **Ricochets are invisible** → our SMG and phone hits make a tiny spark and fragments too small to see. The references show long white tracer streaks bouncing off and flying across the whole frame for several frames each, red-orange flashes at the impact points, a big star-shaped muzzle flash, and (reference 03) a storm of sparks and black specks covering half the frame (`fx_E3`, `fx_E4`).
- **Smoke reads as wire** → our wisps are thin, opaque, constant-width lines wobbling in place, and the sniper "smoke" is a solid black ring. The references use soft, translucent curls that rise, drift, widen and fade (chest wound, smoking barrel). The sniper impact is a dense black plume with orange embers streaming up and away. Big moments use rolling, billowing clouds (tank smoke, thruster ground smoke) (`fx_E5`-`fx_E7`).
