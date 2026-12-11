<!-- Frame-by-frame study of the reference short (1080x1920, 60 fps, 19.74 s), written before the
build. The numbers in shared/beats.py come from this. Tier-relative times = absolute minus the
tier start (leather 0.000, iron 6.017, diamond 10.200). The 'Replication spec' section at the end
was the plan; blender/build_scene.py is what was actually built from it. -->

# Breakdown: the "armor test" Minecraft short

**Source:** 1080×1920, 60 fps, 19.74 s (1,184 frames). Sound effects only: there's no music and no voiceover, and the audio is fully silent from 0.70 to 1.25 s. I timed it from frames sampled at 4 fps for the whole clip and 10–60 fps around every fast moment, plus a loudness trace of the audio. Frame numbers below are at 60 fps, counting from 0. The frames I used are in [reference-frames/](reference-frames/): the `sheet_*` files cover every 0.25 s, the `closeup_*` files every 20–100 ms.

**The idea:** three shots with the same framing. In each, Steve gets a tier of armor, a zombie villager shoots him with a stronger gun, and a pass or fail stamp appears. Leather fails, iron passes, diamond seems to pass and then breaks. It ends on an "✗ or ✓?" question to pull comments.

---

## 1. Timeline and beats

### Shot A: leather (0.000–6.017 s, f0–361)
| t (s) | f | What changes |
|---|---|---|
| 0.00 | 0 | Opens mid-action. Steve on the left in a leather chestplate. Zombie on the right holds a pump shotgun diagonally across his chest, muzzle up-left. A leather cap floats about 200 px above Steve's head, tilted about 10°. The title is already on screen. The chestplate icon is at about 25% scale. |
| 0.05 | 3 | Icon reaches 100%. |
| 0.00–0.15 | 0–9 | Cap drops onto the head, speeding up as it falls. |
| 0.15–0.30 | 9–18 | Cap lands with a settle of about 10 px and levels out. Clank sounds run 0.05–0.60. |
| 0.30–0.75 | 18–45 | Hold. Steve frowns (angled brows). The zombie sways slightly. |
| 0.75–1.05 | 45–63 | Zombie swings the shotgun about 45°, from diagonal to level, aimed at Steve's chest. At about 1.0 Steve's eyes go wide and his head turns slightly toward the zombie. |
| 1.30–1.55 | 78–93 | Shotgun pump sound. Aim held. |
| **1.70** | **102** | **Fire.** A white flash blows out about 60% of the frame on the right and the floor. The chestplate glows orange-white. This is the only point where shot detection registers a "cut". |
| 1.85–1.95 | 111–117 | Flash fades. The chestplate tears into strips that fly to screen-left and wrap over Steve's right shoulder. His torso twists about 15–20° toward the camera. |
| 2.0–4.6 | 120–276 | The leftover leather settles into a diagonal strap across his chest. White smoke curls rise off his chest and drift up-left, fading after about 1.5 s each. Steve keeps wide eyes and no brows. |
| 2.40–2.75 | 144–165 | Glossy red liquid (reads as blood) runs from the screen-left side of his torso, down his leg, to the floor. |
| 2.75–5.50 | 165–330 | Thick liquid pools and spreads into a puddle about 350 px wide. |
| 4.65 | 279 | The fail sound starts. |
| 4.98–5.03 | 299–302 | A red pixel **✗** stamps onto the centre of the icon: 25% → 60% → 100% over 3 frames. A buzzer peaks at 5.00–5.20. |
| **6.017** | **361** | **Hard cut.** |

### Shot B: iron (6.017–10.200 s, f361–612)
| t (s) | f | What changes |
|---|---|---|
| 6.017 | 361 | Steve now wears a chrome chest piece and shoulder pads, head bare. An iron helmet floats about 170 px above him. The zombie holds a black compact SMG low. The title changes on the cut frame, with no icon yet. |
| 6.03–6.07 | 362–364 | Icon pops from 25% to 100%. |
| 6.02–6.17 | 361–370 | Helmet drops (speeding up) and lands. |
| 6.20–6.30 | 372–378 | The face plate swings down and closes. Clank at 6.20. |
| 6.9–7.35 | 414–441 | SMG cocking sounds: clicks at 7.0 and 7.3. |
| 7.60–7.78 | 456–467 | Zombie snaps the SMG up to chest-height aim. |
| 7.80–9.10 | 468–546 | **Full-auto burst**, about 12–13 rounds per second. Each round is a small white tracer that reaches the chest in about 2 frames. On impact you get an orange spark on the metal and a white fragment that bounces off at a random angle, mostly up, down or back toward the zombie, then falls under gravity for about 0.5 s. Steve's arms jitter about ±3° per hit, but his feet stay planted. |
| 9.16–9.22 | 550–553 | A green **✓** pops in at the lower right of the icon, extending past its edge: 20% → 60% → 90% → 100%. A chime plays. |
| 9.45–9.75 | 567–585 | The zombie lowers the SMG toward the floor and his brows tilt to worried. Clatter 9.45–9.9. |
| **10.200** | **612** | **Hard cut.** |

### Shot C: diamond (10.200–19.74 s, f612–1184)
| t (s) | f | What changes |
|---|---|---|
| 10.20 | 612 | Steve wears a teal scale-armor chest piece and shoulder pads, head bare. A winged helmet floats up-left at icon height, about 280 px above his head. The zombie holds a long sniper rifle upright on his right side, other arm out. Shimmer sound at 10.15. |
| 10.25 | 615 | Icon at full size. |
| 10.20–10.45 | 612–627 | **Wind-up:** the helmet hovers with a small bob and turn, sinking about 40 px. |
| 10.45–10.65 | 627–639 | Helmet drops fast onto his head. |
| 10.75 | 645 | Visor closes with a clank. |
| 11.25–11.55 | 675–693 | Zombie swings the rifle about 90° from upright to level. The muzzle ends about 230 px from Steve's chest. Bolt sounds at 11.30 and 11.70–11.95. |
| 11.55–12.95 | 693–777 | Tense hold. A rising whoosh starts at 12.4. |
| 12.95–13.10 | 777–786 | **Fire.** A burst of black smoke between the muzzle and Steve's chest, plus a shockwave ring at the muzzle. |
| 13.10–13.55 | 786–813 | **Slow motion:** a small brass bullet comes out of the smoke and creeps toward his chest. |
| 13.55–14.35 | 813–861 | **Impact:** a white-hot glowing point on the right of his chest, orange sparks, and black smoke churning in a ring around the hit. |
| 14.25–14.75 | 855–885 | The smoke ring grows to about 300 px wide, sinks down-left and clears. Normal speed resumes. |
| 14.75–15.15 | 885–909 | Steve's face switches to **huge eyes with tiny pupils and an open mouth**. A pink-copper bullet tip swells out of his mouth like a bubble. |
| 15.20–15.40 | 912–924 | The bullet **shoots out of his mouth toward the camera**: it grows from 1× to about 8× in 6 frames and exits at the top right. At the same time the zombie's rifle drops to point at the floor, he flinches, and pink blush marks appear. Whoosh peaks at about 15.55. |
| 15.40–16.50 | 924–990 | Steve's helmet tips forward over his eyes (dazed). The zombie turns three-quarters away with eyes shut. |
| 16.55–16.65 | 993–999 | Helmet springs back up. |
| 16.65–17.40 | 999–1044 | **The chest armor shatters** from the top down, and the pieces pour down past his legs. Glass sounds 16.75–17.35. |
| 17.20–17.75 | 1032–1065 | Pieces hit the floor, scatter about ±250 px and settle. The shoulder pads, helmet and waist trim stay on. |
| 18.25–18.75 | 1095–1125 | A see-through green gas puff appears behind Steve's hips, drifts left and fades: a fart joke, with its sound at 18.30–18.90. |
| 18.65–18.80 | 1119–1128 | The icon becomes a row: red ✗, then the diamond icon with **"or"** on it, then green ✓. The ✗ and ✓ go 40% → 100% → 115% → 100%. |
| 18.80–19.74 | 1128–1184 | Hold to the end. There's no outro. |

---

## 2. Subjects and layers

**Front to back:** on-screen graphics (always on top) → effects (flash, smoke, sparks, bullets, liquid, shards) → Steve → zombie → backdrop.

| Element | Position (1080×1920) | Scale / rotation | Look |
|---|---|---|---|
| Title | Centred, y ≈ 170, x 80–1000 | Capitals about 70 px tall, no animation; it changes on the cut | Minecraft-style pixel font, white with a dark grey drop shadow to the lower right. The leather title is spelled "LETHER" in the source (a typo). |
| Tier icon | Centre (540, 378), about 240×220 | 16 px pixel-art chestplate scaled about 15× with no smoothing | Brown, silver or cyan with a black outline. |
| ✗ / ✓ stamps | ✗ on the icon's centre; ✓ at its lower right, extending past the edge; in the end row ✗ at x ≈ 270 and ✓ at x ≈ 780 | Pop in with a small overshoot | Red ✗ and bright green ✓, both pixel art with a black outline. |
| Steve | Centre x ≈ 230. Top of head ≈ 620 (with helmet), feet ≈ 1490 | About 45% of frame height, turned about 20–25° toward the zombie | Standard blocky body, blue shirt, purple trousers. Face changes: frowning → wide eyes → huge eyes and open mouth. |
| Zombie villager | Centre x ≈ 870. Top of head ≈ 705, feet ≈ 1480 | Same scale, turned about 30–35° toward Steve | Green skin, red eyes, ragged brown robe. Brows change from angry to worried, and blush appears at the end. |
| Armor | Fitted to Steve's body | — | **This is the visual hook: very detailed, realistic armor on blocky characters.** Leather: quilted burgundy-brown with fur-trimmed shoulders. Iron: mirror chrome with a sculpted abs-and-ribs chest and a T-visor helmet, reflecting the pink set. Diamond: teal, faceted and reflective, scale and feather detailing, winged helmet. |
| Guns | In the zombie's hands | — | Shotgun with an orange-red stock, then a black compact SMG, then a long grey sniper rifle. |
| Backdrop | Full frame | — | Seamless pink studio backdrop. Wall top #BA5370, wall middle #D3758E, floor near camera #E599B2, darker at the top edge. Soft shadows under the feet. |

---

## 3. Motion and easing

| Motion | Duration | Curve | Notes |
|---|---|---|---|
| Helmet drop (leather, iron) | 9 frames | Ease-in (quad/cubic) | Falls about twice as fast as real gravity, so it's keyframed, not simulated. Lands with a 4–6 frame, ~5% settle and its tilt goes to 0. |
| Helmet drop (diamond) | 15 frames of hover, then 12 frames of drop | Gentle ease-out drift with a small bob, then ease-in | The wind-up signals "better tier". |
| Visor close | 6 frames | Ease-out | Lands exactly on the clank sound. |
| Gun raise | 15–20 frames (SMG about 10) | Ease-in-out (sine) | Arms move first and the gun follows 1–2 frames behind, then settles with a slight overshoot. |
| Hit reactions | Starts within 0–2 frames | Instant, then ease-out recovery | Steve never braces before a hit; the reaction is instant every time. |
| Icon pop | 3–4 frames | Ease-out with about 10% overshoot | ✗ and ✓ use the same pop. The end row overshoots more, about 15%. |
| Shotgun flash | Rises in 1–2 frames, holds about 9, fades about 6 | Fast attack, exponential fade | — |
| Slow-motion bullet | About 1.6 s (13.0–14.7) | Linear and slow, then back to normal speed | Only the bullet and smoke slow down; the characters just hold still. |
| Bullet at camera | 6 frames | Ease-in (linear movement toward the lens, which makes it grow) | — |
| Effects that trail the main action | — | — | The leather strips trail the torso twist by 3–6 frames. Smoke rises and curls. The liquid is thick and slow. Ricochets fly on arcs. The shards fall under gravity and bounce. The zombie's flinch overlaps Steve spitting the bullet out. |
| Pacing | — | — | Every gag gets a 0.5–1.0 s pause before the next beat. Shot lengths escalate: 6.0 s, then 4.2 s, then 9.5 s. |

---

## 4. Camera and framing

- **One locked-off camera** for all three shots. There are no pans, zooms or shake, and the feet stay within 2 px of the same spot all the way through.
- **Cuts:** two hard cuts with identical framing, at **6.017** and **10.200**. Everything resets on those frames: the armor, the gun and the title.
- **Lens:** looks like about 50 mm, held level at roughly chest height. Shallow depth of field softens the backdrop.
- **Composition:** graphics in the top 25%, characters in the middle 45%, and the bottom 22% (y 1490–1920) left as empty floor. That empty floor is where the liquid, ricochets and shards land.
- **Lighting:** a large soft light from front-left and above, a softer fill from the right, and a pink environment that the metal armor reflects.

---

## 5. How to rebuild it (Blender plus a graphics pass)

1. **Project:** 1080×1920, 60 fps (or render at 30 and interpolate), frames 0–1184. Use AgX colour with medium-high contrast and turn on motion blur (shutter 0.5).
2. **Set:** a curved backdrop (a plane with a large bevel where floor meets wall). Floor material #E599B2 blending to wall #C9667F, a pink world colour, and a 3 m area light front-left above, plus a fill on the right.
3. **Camera:** 50 mm at (0, −5.5 m, 1.1 m), level, pointing along +Y. Depth of field focused at 5.5 m, f/2.8. That puts 1.8 m characters at about 45% of frame height with the feet at about 78% down.
4. **Characters:** Steve at x −0.65 m, turned 25° toward the zombie. Zombie villager at x +0.69 m, turned −35°. Use rigs with bendable limbs and swappable face textures (frown, wide eyes, huge eyes with open mouth, eyes shut, blush).
5. **Armor:** detailed meshes parented to the bones.
   - Leather: roughness 0.6.
   - Iron: metallic 1, roughness 0.05, base #E8E8EE.
   - Diamond: metallic 1, roughness 0.12, teal base #4FD1C5, plus a faceted normal map.
6. **Shots:** build three collections that share the same camera, keyframe them using the tables in section 1, and cut them together in Blender's video editor at f361 and f612.
7. **Effects:**
   - **Leather:**
     - Flash: an emission sphere (strength about 200) and a flash light for f102–117, with glow added in compositing.
     - Tear: a cloth sim, or pre-cut strips pushed by wind toward −X.
     - Smoke: white smoke-sprite planes at about 30% opacity.
     - Liquid: Blender's liquid sim with high viscosity, or animated metaballs, in glossy red #C0001A with a clear coat.
   - **Iron:** a particle emitter at the muzzle firing small white glowing cubes that collide with the chest piece (bounce 0.7, random direction), plus an orange spark sprite on each impact.
   - **Diamond:**
     - Smoke: a black smoke sim at the impact point.
     - Shockwave: a torus that scales up and fades.
     - Slow motion: keyframe the bullet slowly rather than re-timing the scene.
     - Bullet spit: animate the bullet from the mouth to about 0.5 m in front of the lens over 6 frames, and let perspective do the growing.
     - Shatter: break the chest piece into pieces with the Cell Fracture add-on and give them physics, released top-down between f999 and f1030.
     - Fart: green smoke puffs.
8. **Graphics (composited on top):**
   - Title: a pixel font, about 90 px, white with a #3F3F3F shadow offset (6, 6), centred at y 170.
   - Icons: 16 px sprites scaled to 240 px with nearest-neighbour scaling, centred at (540, 378).
   - Stamps: scale keyframes 0.25 → 1.1 → 1.0 over 4 frames.
   - Fix the "LETHER" spelling unless you want the typo.
9. **Sound timings:**
   - Leather: equip clanks 0.05, pump 1.30, blast 1.75, buzzer 4.98.
   - Iron: clank 6.20, cocking 6.9 and 7.3, full-auto 7.80–9.10, chime 9.16, clatter 9.45.
   - Diamond: shimmer 10.15, clank 10.75, bolt 11.30 and 11.70, slow-motion build 12.4, shot about 13.0, whoosh 15.3–15.55, shatter 16.75, fart 18.30.

Which should I write code for next: a Blender Python script that sets up the scene, camera and keyframes, or a Remotion/CSS file for the title, icon and stamp graphics?