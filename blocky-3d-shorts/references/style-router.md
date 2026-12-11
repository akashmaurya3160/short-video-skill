# Style router: any format, in the style that suits it

The user's goal (2026-12-09): make Shorts like the ones that pass 10M views, in whatever look suits each one (2D, 2.5D, 3D, stick figures), as long as they are **satisfying** and **monetizable**.

**Read `skill-library.md` first**: it is the full map of the user's skills (read in full 2026-12-09), what each one makes, and which render here today.

This skill is the planner: it picks the format and the idea, and checks the rules. The user's other skills draw the styles this one can't. The data is in `shared/styles.py`, and the tool is `tools/route.py`.

## How a short gets made

1. **Pick the format** from the research (`market-scan.md`, `slate-30.md`): ladder, counter, physics, armour test, what-if, scale, or satisfying build. Add the choice layer (a guess card or poll) to any of them.
2. **Pick the style** that suits the format (table below). Our blocky 3D style is the default for this channel.
3. **Blocky 3D:** `concept.py` makes the concept (`--ladder`, `--plan`, …) and `make.py` builds it as always.
4. **Any other style:** `python tools/route.py --format F --style S --idea "…" --title "…" --hazard … --look … --why "…"`. It writes `projects/<slug>/brief.md` and records the plan. Then run the named skill with that brief, and put its video at `projects/<slug>/out/<slug>.mp4`.
5. **Gate:** `python tools/make.py check <slug>` runs qc.py (format, loudness, frozen and black frames) and `monetize_check.py` (gore, kids, brands, licences, variety). Fix every FAIL before upload.

## Which style suits which format

`python tools/route.py --list` prints this from the code.

| Style | Skill | Engine | Fits | Notes |
|---|---|---|---|---|
| **blocky 3D** (ours) | `/build-short` | Blender EEVEE, 9:16 | ladder, counter, physics, armour test, scale | our cast, armour, HUD; physics needs F4, counters F1/F3 |
| 3D cartoon explainer | `zach-d-films` (or `zack-d-films-style`) | three.js, 9:16, free Kokoro / edge-tts voice | what-if, counter, physics | its worked example is an arrow on plate armour |
| voxel build | `minecraft` | three.js | satisfying build, scale | procedural textures; never the game's name or textures on screen |
| stick figure | `stick-figure` (or `stick-figure-studio`) | Canvas 2D, 9:16, 30-45 s | what-if, counter, scale | faceless line art has a no-voice mode |
| low-poly (PS1 look) | `low-poly` | three.js | what-if, satisfying build | quiet and emotional; a change of pace |
| flat-vector space | `kurzgesagt` | code vector | scale, what-if | its built-in scene is planets to scale |
| number counter | `graph` | code | counter (as an insert or end card) | |
| 2D cut-out puppets | make-born-as folder | Canvas 2D, 16:9 | what-if | long-form engine, needs a 9:16 re-frame |
| 2.5D (3D sets, 2D characters) | `rover-explains` (or finn-x-blender-mcp) | three.js / Blender MCP | what-if | long-form engines; shots can be re-framed |
| AI 2D, painterly | `lemo-opuscar`, zelva-style-story | Kie.ai / library | what-if | zelva costs ~$3 a short: ask first. Generic AI clips are the riskiest for "inauthentic content" |

**Never routed from this channel:**
- toy-pop and toy-pop-3d: made-for-kids content, which must never sit next to cartoon violence. Kids content belongs on its own channel.
- noir-doc: long-form documentaries.
- rover-shorts and rover-studio: the Marvel channel, which keeps its own identity.

**Every style gets the polish pass:** anticipation, timing, squash and stretch, follow-through, exaggeration, slow-in/out, arcs, staging, appeal (the animation-principle skills).

## What "satisfying" means here (from the 10M+ Shorts)

- **Escalation that pays off:** a number or tier that climbs, then something finally gives or holds.
- **Physics that looks real on a toy:** cloth drapes, plates dent, crystal shatters, water fills.
- **Clean sound:** one click per block, a thud for the last; no clutter.
- **A plain set and a steady camera,** so the eye goes to the action.
- **A small gag at the end:** a reaction, someone walks in, the tub cracks.

## Channel identity vs variety

YouTube judges "template" content per channel (`monetization.md`): the substance of each short must differ. But audiences subscribe to a recognisable look.

So: **one lead style per channel** (blocky 3D here), and the ideas vary every time. Other styles go in as a clearly separate, consistent series of **at most about 1 short in 5**, or on another channel. They never replace the lead style at random. The variety gate warns when one format passes 60 % of the last 10.

## IP

Styles and formats are free to use; names are not. "Zack D. Films-type" and "Kurzgesagt-type" are notes for us. No other channel's name, logo, characters or exact titles go on screen or in the metadata. The game rules in SKILL.md "Rules" apply in every style.
