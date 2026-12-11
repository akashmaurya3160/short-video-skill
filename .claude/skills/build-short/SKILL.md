---
name: build-short
description: Build one brand-new short (15-30 s, 9:16) in a format the 10M+ research says pulls millions (physics drops, counters, small-to-big, satisfying builds; armour tests at most 1 in 5), in our blocky 3D style or, through route.py, another style skill. By default it takes the next row of the slate (references/slate-30.md); a research council of three agents (trend scout, format analyst, judge) checks it against this week's trends, the 10M+ market data and our own history. Then it builds the concept in Blender, checks stills and colour, renders, adds sound and HUD, sends the mp4, and writes every lesson back into the skill. Usage /build-short [seconds] [theme] [draft|final] [quick]. Theme can be an armour (gold), a weapon (minigun), a studio (ocean), an enemy (imp) or an outfit; quick skips the council (random concept, for tests).
---

# /build-short

Makes one new short, start to finish, in our own house style (not a copy of the reference videos).
The skill that does the work is `blocky-3d-shorts/` next to this `.claude` folder; call that folder `SKILL`.
Projects go in `projects/<name>/`. Blender: see `SKILL/SKILL.md` ("What you need").

## Arguments

Read them from what the user typed after `/build-short`, in any order:

- a number = target length in seconds (kept within 15-30; default: any length in 15-30);
- `draft` (default) = 50 % size, 8 samples, about 25-40 min on this laptop; `final` = full 1080x1920,
  24 samples, several hours (render in the background, resumable);
- `quick` = skip the research council and take a random new concept (for pipeline tests only);
- no topic given = take the next unbuilt row of `blocky-3d-shorts/references/slate-30.md` (the council
  checks it; a reserved row means a sequel of whatever did best). Mark the row built when done;
- `drop` = a physics drop counter (1, 10, 100, 1,000 real rigid-body blocks fall on him; big counter; karma
  twist). With `quick` it runs `concept.py --drop [--counts 1,10,100,1000]`; the council may pick it too;
- `ladder` = make an upgrade ladder ("upgrading his armour until he survives": one gun, the armour climbs a
  rung each try until it holds). With `quick` it runs `concept.py --ladder`; the council plans rung tiers;
- any other word = a theme (armour, weapon, routine, studio, enemy, outfit, gag or flair name). The council
  must honour it; with `quick` it goes to `concept.py --theme`.

## Steps

Keep the task list on screen; one step each.

1. **Never two renders at once.** `make.py` refuses to start Blender while another one runs (`BLENDER BUSY`);
   if you see that, wait for the running job or tell the user.
1b. **Ask the user what to build** (skip only when their words already name the idea and the look, or with `quick`
   or `auto`). The user asked for this on 2026-12-09: the skill asks, researches, then recommends. Use
   AskUserQuestion, two questions in one call:
   - "What should this short be about?" (header Idea): "You pick the best viral idea (Recommended)", "Physics or
     satisfying (drops, dominoes, builds)", "Story with characters (a trick and a twist, Levels of X)", "Would you
     rather or a choice". Their own idea comes in through Other;
   - "Which look and characters?" (header Look, multiSelect): "Any: whatever the research says", "Blocky 3D (our
     rig)", "2D or 2.5D cartoon (kit-src, stick figures, doodles, puppets)", "3D cartoon people (zach-d-films)".
   Write the answers to `projects/_research/<run>/ask.json`; they are the council's {THEME} and {LOOK}.
2. **Run `python -I SKILL/tools/skills_scan.py --write`.** It lists every skill folder in `documentary SKill`,
   `3d animation` and `~/.claude/skills`. If it prints `SKILLS MISSING`, read each missing skill's SKILL.md or
   README and give it a row in `SKILL/references/skill-library.md` (sections 1 and 6) before anything is picked.
   **Read `SKILL/LESSONS.md`** (all of it, it is short) **and `SKILL/references/skill-library.md`**: what every one of
   the user's skills and kits really makes, which 10M+ format each serves, and which render on this laptop today
   (READY / LINK / PAID). Pick the engine for the format (its section 5 table), not the other way round: an armour
   test is at most 1 short in 5, and the Blender techniques in its section 3 (baked physics, counters, ink outline,
   FX pool, build order) go into every blocky build.
3. **Decide the topic with the research council** (skip only with `quick`). Read
   `SKILL/references/research-council.md` and `SKILL/references/viral-playbook.md`, make the run folder
   `projects/_research/<YYYY-MM-DD-HHMM>/`, then use the Agent tool:
   - **round 1, in one message, two agents in parallel:** Scout (brief 1) and Analyst (brief 2), with the
     placeholders filled in (workspace path, run folder, theme, seconds);
   - **round 2:** Judge (brief 3), once both reports exist. It writes `plan.json` and `verdict.md` and checks
     the plan with `concept.py --plan … --dry`.
   Round 1 also gets a third agent, the **Engine scout** (brief 4 in research-council.md): for each angle, which
   of the user's engines can make it, with which cast (skill-library section 6), status, setup and render time.
   The judge writes `options.md`: 3-4 options that differ in angle, engine or cast, each with a title, format,
   engine, cast, studio/palette, rubric score, 10M+ evidence, status and time.
   **Recommend, then ask.** Show the user the options as a short table (title, look and cast, score, why, time)
   and say which you recommend and why in two lines, then AskUserQuestion "Which one should I build?" with the
   options, the recommended one first and marked "(Recommended)". Build only what they pick. A LINK engine pick
   means its setup downloads packages: the pick is not that OK, so ask for it separately.
   Read `verdict.md` yourself and sanity-check it against the rubric: the winner must be buildable, 15-30 s,
   and score 70 or more. If it is not, send the judge back once with what is wrong. For a blocky pick,
   `python SKILL/tools/concept.py --plan projects/_research/<run>/plan.json`. That writes
   `projects/<name>/spec.json` and `concept.md` (YouTube title, hook, hashtags, the council's reasons) and
   prints a `PROJECTS <name>` line. Add the verdict's backlog ideas to `SKILL/references/topic-backlog.md`.
   With `quick`: `python SKILL/tools/concept.py [--seconds N] [--theme WORD]` instead.
   **Another style** (the format's first-choice engine in skill-library.md is not blocky 3D, or the user asks for
   2D, 2.5D, stick figures, a 3D cartoon, a voxel build...): read `SKILL/references/style-router.md` and that
   skill's own SKILL.md/RULEBOOK (kit-src: RULEBOOK.md is mandatory), then
   `python SKILL/tools/route.py --format F --style S --idea "..." --title "..." --hazard H --look L --why "..."`.
   It writes `projects/<slug>/brief.md` and runs the monetization gate. Then invoke the skill the brief names
   (Skill tool, or the kit's own commands when it has no slash command) with the brief, render 9:16 at 1080x1920
   into `projects/<slug>/out/<slug>.mp4`, and jump to step 7. Steps 4-6 are for blocky 3D only. A LINK engine
   needs its one-time setup (skill-library.md section 4); it downloads packages, so ask the user first, and fall
   back to the format's Blender choice if they say no.
4. **Build:** `python SKILL/tools/make.py build <name>`. On an error, fix the code in
   `SKILL/blender/build_scene.py` (not the spec), add a lesson, rebuild.
5. **Stills and checks:** `python SKILL/tools/make.py stills <name>`, then look at
   `projects/<name>/sheet.jpg` (Read it) and run
   `python SKILL/tools/colorcheck.py --project projects/<name>` and
   `python SKILL/tools/make.py motion <name>` (statue check: hero and enemy at most 35 % still, no still
   stretch over about 1 s; a round that fails it is missing `react`/`look` calls, see LESSONS "Motion").
   Check, round by round: both characters in frame and not cut by the HUD; the enemy's accessory and
   the hero's outfit read; the armour looks like its icon; nothing black or untextured; the HUD bar and
   titles do not overlap; colour says `COLOUR OK`. Fix what is wrong in the skill's code or defaults,
   rebuild and re-check. Two rounds of fixes at most, then carry on and report what is left.
6. **Render** in the background (`run_in_background`), never twice at once:
   - draft: `python SKILL/tools/make.py sfx <name>` then `python SKILL/tools/make.py preview <name>`
     -> `projects/<name>/out/<name>_preview.mp4`;
   - final: `python SKILL/tools/make.py render <name>` then `python SKILL/tools/make.py finish <name>`
     -> `projects/<name>/out/<name>.mp4`. Run `make.py time <name>` first and tell the user the estimate.
   While it renders, do the learning step (8) and keep the user posted in one line now and then.
7. **Check and send.** Make a contact sheet of the video
   (`python SKILL/tools/sheet.py --video OUT.mp4 --out projects/<name>/video_sheet.jpg` if available,
   else extract a few frames with ffmpeg), look at it, run `colorcheck.py --video OUT.mp4` and
   `python SKILL/tools/make.py check <name>` (format, -14 LUFS loudness, black/frozen/flicker frames; open
   `check/phone_390.jpg` and make sure the title, icon and stamp read at phone size; then the monetization
   gate, `check/monetize.md`: gore, kids, brands, licences, variety; rules in
   `SKILL/references/monetization.md`). Fix every FAIL, then send
   the mp4 with SendUserFile. In the message: the YouTube title, the hook, the hashtags (from concept.md),
   the length, the upload reminders (audience "not made for kids", no altered-content label), and one honest
   line on anything that still looks off.
8. **Learn.** Every fix, measurement or surprise from this run goes into `SKILL/LESSONS.md` as
   symptom -> cause -> fix with today's date, and into the code defaults when it changes one. A new
   routine, armour, studio or gag also goes into `SKILL/SKILL.md` and `SKILL/shared/style.py`.
   When the user reports how a posted short did, add a line to `SKILL/concepts/performance.jsonl` and what
   it teaches to "Our results" in `SKILL/references/viral-playbook.md`. When a backlog idea keeps winning
   the council, tell the user it is worth building next.

## House style (keep it ours)

- Never copy a reference video's exact scene, title wording, characters or brand. Studios, cast,
  outfits, gags and the segmented progress bar come from `SKILL/shared/style.py`.
- No Mojang/Minecraft assets, logos, sounds or names in the picture; no real brands; no watermark.
- Variety comes from `concept.py`. To grow it, add routines (a new hazard or weapon), gags, studios,
  enemies or outfits to the skill; `concept.py --space` shows how many concepts it can now make.
