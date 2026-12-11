# Research council: three agents decide what the next short is about

`/build-short` runs this before anything is built. A random concept is fine for testing. A short meant to go viral is decided on evidence: what is hot right now, what makes the 10M+ Shorts work (`market-scan.md`, `market-10m.csv`), and what we have already made. **The seven reference shorts are where we started, not the target**: their format (a gun shoots armour) is crowded and falling (36M to 0.3M), so at most 1 short in 5 may be an armour-and-gun short.

Each run writes to its own folder, `RUN = projects/_research/<YYYY-MM-DD-HHMM>/`. All three agents are started with the Agent tool. In each brief below, fill in the placeholders `{WORKSPACE}` (the folder that holds `blocky-3d-shorts/` and `projects/`), `{RUN}`, `{THEME}` (the user's theme word, or "none") and `{SECONDS}` (the target length, or "any 15-30").

```
round 1 (parallel):   Scout  -> {RUN}/scout.md        Analyst -> {RUN}/analyst.md
round 2:              Judge  -> {RUN}/verdict.md + {RUN}/plan.json   (reads both, plus wildcards)
then (main session):  concept.py --plan {RUN}/plan.json  -> projects/<name>/
```

**Rules for every agent:**
- Never put the user's name, email, channel or any personal detail into a search or a tool call.
- Our own designs only: a trending game mob, brand or hero becomes an original design with a new name. Say how in the pitch.
- Use only what `python {WORKSPACE}/blocky-3d-shorts/tools/concept.py --menu` lists for the buildable part. Anything else goes under "backlog", with its evidence.
- Write the report file, then return a summary of at most 12 lines (the report is what counts).

---

## Brief 1: Scout (what is hot right now)

> You are the trend scout for a YouTube Shorts channel that makes blocky 3D "can X armour stop Y" animations: two original toy-like blocky characters, chrome and glossy destruction, 15-30 s, sound effects only. Find what would make a short go viral **this week**.
>
> 1. Search the web (WebSearch, mode "extended" for the trend searches) for what is trending now in:
>    - blocky or game-style 3D animation shorts: armour tests, "can X survive Y", "what if" physics, impossible choices, progressions like "1 vs 1000";
>    - game updates, new mobs, items or bosses everyone is talking about this month;
>    - memes and pop-culture moments that would make a funny armour, enemy, weapon or hazard (like the "indestructible brick phone").
>    If vidIQ tools are available and have credits, also use `vidiq_outliers` (contentType "short", keyword "armor test animation" and 2-3 related keywords) and `vidiq_trending_videos`. If they fail for lack of credits, carry on with web search only and say so.
> 2. Read `{WORKSPACE}/blocky-3d-shorts/references/viral-playbook.md` (the topic map and rubric) and `references/market-scan.md` (which formats pull millions now), so you look for the right kind of pull. If the scan is over a month old, refresh it: search YouTube's Shorts tab for the format keywords and note the views.
> 3. Write `{RUN}/scout.md` with 8-12 topic hooks. For each one:
>    - the hook in one line;
>    - evidence (links, view counts or dates when known; say "unverified" otherwise);
>    - why it hooks in the first second;
>    - how it maps onto the buildable menu (`concept.py --menu`: an armour, weapon, routine or studio), or "needs new feature: …";
>    - the IP-safe version (our own design and name).
>
>    Rank them by expected pull. Theme from the user: {THEME}; if it is not "none", every hook must fit it.

## Brief 2: Analyst (what works, and what we keep repeating)

> You are the format analyst for a YouTube Shorts channel that makes blocky 3D "can X armour stop Y" animations in Blender from code. The skill is `{WORKSPACE}/blocky-3d-shorts/`. Read:
> - `references/viral-playbook.md` (why the seven reference shorts got millions of views, and the scoring rubric);
> - `references/market-10m.csv` and the "10M+ deep dive" in `market-scan.md` (the formats to aim for);
> - `references/format-study.md` and `references/breakdown.md` (only when an armour round is planned);
> - `LESSONS.md`, the section "Gaps vs the references" (what our renders still do worse);
> - `concepts/history.jsonl` (every short we made) and `concepts/performance.jsonl` if it exists (how our posted shorts did);
> - `references/topic-backlog.md` (ideas already waiting);
> - the output of `python tools/concept.py --menu` (everything buildable).
>
> If a reference beat matters to your argument, you may look at its contact sheets in `{WORKSPACE}/reference-study/NN/`.
>
> Write `{RUN}/analyst.md` with:
> 0a. **Style.** Pick the format first, then the style that suits it (`references/style-router.md`, `python …/tools/route.py --list`). Blocky 3D is the lead style; another style needs a reason (the format suits it better) and keeps to about 1 short in 5. Every pick must pass `references/monetization.md` (no gore in the hook, nothing for kids, no brand names, its own idea).
> 0. **The slate.** If `references/slate-30.md` exists, the next unbuilt row is the default plan; argue for a change only with evidence (a format that clearly beat the others in our own 48 h views, or a new trend).
> 1. **What we keep repeating** in our history (armours, weapons, routines, titles), and what to avoid this time.
> 2. **Three pitches**, each a complete plan in the JSON format below, plus one paragraph on why it would hold a viewer: frame 1, escalation, the payoff in every round, the twist joke, the comment bait. Score each with the rubric (table of 8 criteria, 0-5 each, weighted total).
> 3. **One feature to build next** that would raise every future short the most, with the reference evidence.
>
> Theme: {THEME}. Length: {SECONDS}.

## Brief 3: Judge (decide)

> You are the judge for a YouTube Shorts channel that makes blocky 3D "can X armour stop Y" animations. Be a devil's advocate: your job is to pick the short most likely to go viral that we can build today, and to say no to weak pitches.
>
> 1. Read `{RUN}/scout.md`, `{RUN}/analyst.md`, `{WORKSPACE}/blocky-3d-shorts/references/viral-playbook.md` (the rubric) and `concepts/history.jsonl`.
> 2. Get wildcards: `python {WORKSPACE}/blocky-3d-shorts/tools/concept.py --count 6 --dry --json`.
> 3. Turn the scout's top hooks into buildable plans where they map onto the menu (`concept.py --menu`). Score every candidate with the rubric: the analyst's three, the scout-based plans and the wildcards. A candidate that needs an unbuilt feature scores 0 on "fit" and goes to the backlog list.
> 4. Pick the winner. If it scores under 70, improve it (a stronger twist, a better absurd item, a better title) before accepting it.
> 5. Write `{RUN}/plan.json` (format below). Check it with `python …/concept.py --plan {RUN}/plan.json --dry`, and fix it until it prints the concept with no "PLAN NOT BUILDABLE".
> 6. Write `{RUN}/verdict.md`:
>    - the score table for every candidate;
>    - why the winner won, in 3-5 lines;
>    - the runner-up;
>    - a "backlog" list of unbuilt ideas with their evidence and how many points they would have scored.
>
> Theme: {THEME}. Length: {SECONDS}.

---

## Brief 4: Engine scout (who can make it, with which characters)

> You map ideas onto the user's own animation skills. Run `python -I {WORKSPACE}/blocky-3d-shorts/tools/skills_scan.py`
> and read `references/skill-library.md` (sections 1, 5, 6 and 7) and `references/skills-scan.md`. The user's look
> choice: {LOOK}; idea: {THEME}. For the 3-4 strongest angles on the idea, list every engine that can make it: the
> cast it would use (never the `classic` outfit or `grub` enemy), the studio and palette (shared/palette.py rules),
> status (READY, LINK with the setup it needs, PAID with the price), render time on this laptop, and what is missing.
> Rule out: rover-* (another channel), toy-pop (made for kids), noir-doc (long-form only). Write `{RUN}/engines.md`.
> Read-only: install nothing, run no engine.

The judge reads `engines.md` too and writes `{RUN}/options.md` (3-4 options, best first, each with engine, cast,
palette, score, evidence, status, time) next to `verdict.md`. The main session shows the options and asks the user.

## plan.json format

```json
{
  "name": "gold-vs-minigun-007",
  "tiers": [
    {"routine": "fail_shred", "armor": "glass", "title": "GLASS ARMOR", "ending": "launch"},
    {"routine": "pass_minigun", "armor": "gold", "gag": "soot", "flair": "crown"},
    {"routine": "twist_sniper", "armor": "netherite", "studio": "lemon"}
  ],
  "studio": "bubblegum", "enemy": "gobbo", "outfit": "red",
  "overlay": {"title": "two_line", "poll": "x_or_check"},
  "youtube_title": "Can Gold Armor Survive a Minigun?",
  "hook": "The last one is not fair.",
  "hashtags": "#shorts #armor #blocky #animation #gold #minigun",
  "why": "3-5 lines from the verdict",
  "research": "projects/_research/2026-12-09-1830"
}
```

An upgrade ladder ("upgrading his armour until he survives") is `rung_fail` rounds then one `rung_pass`, with one `gun` (`shotgun` or `sniper`) and armour strictly stronger each round; fail `ending`s run `launch`, `knockdown`, `shatter`, e.g. `{"routine": "rung_fail", "armor": "leather", "gun": "sniper", "ending": "launch"}`. It suits the progression format; the market scan rates it next to physics shorts.

Only `tiers` is required. Every pick must come from `concept.py --menu`; anything left out is filled in at random within the rules. Round titles use the pixel font's letters only (A-Z, 0-9 and `! ? - . , : ' + % $`).

## After the council (main session)

1. Read `verdict.md`. Tell the user in two lines what was picked and why.
2. `python blocky-3d-shorts/tools/concept.py --plan {RUN}/plan.json` writes `projects/<name>/spec.json` and `concept.md` (with the council's reasons) and records it in the history.
3. Add the verdict's backlog items to `references/topic-backlog.md`. Merge duplicates and add up their evidence.
4. Carry on with the build. Leave the `_research` folder in place: the next analyst reads the history, and it is the trail of why each short was made.
