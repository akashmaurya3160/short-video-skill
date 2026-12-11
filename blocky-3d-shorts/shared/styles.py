"""Formats and styles: what a short is (the format, from the 10M+ research) and how it looks (the style, made by
one of the user's skills). tools/route.py turns a format + style + idea into a brief for that skill;
tools/monetize_check.py reads FORMATS to check variety. See references/style-router.md for the reasoning and
references/skill-library.md for what every skill really does (read in full 2026-12-09).
status: READY renders on this laptop today; LINK needs its packages linked or installed once (skill-library.md section 4);
PAID costs money per short (ask first)."""

DOCS = r'C:\Users\akash\Documents\documentary SKill'
ANIM = r'C:\Users\akash\Documents\3d animation'

# ---- formats: the grammar of the Shorts that pass 10M views (references/market-scan.md, market-10m.csv) ----
FORMATS = {
    'ladder': dict(
        kind='escalation', seconds=(15, 26),
        grammar=['one hazard for every try; the armour (or shield, wall, car...) gets stronger each try',
                 'a "TRY n" label and a bar that turns red or green at each verdict',
                 'each fail is less bad than the last; the last try holds; a smug or relieved payoff'],
        titles=['Upgrading His {A} Until He Survives', 'Upgrading {A} Until It Stops a {W}', 'How Much {A} to Survive a {W}?'],
        evidence='TDC "upgrading armour vs tower" 102M, "until he survives" 30M'),
    'counter': dict(
        kind='escalation', seconds=(15, 30),
        grammar=['one hazard; a big number at the top climbs every beat (1, 10, 100, 1,000, 10,000)',
                 'the number is the hook: each step must look clearly bigger than the last',
                 'it ends when something finally gives, with a reaction gag'],
        titles=['1 vs 10,000 {W}', 'How Many {W} to Break {A}?', '{N} {W} vs Our Hero'],
        evidence='TDC "1 subscriber = 1 hero" 85M, cloth 1 to 16,384 faces 88M, water 100 to 1M 48M, spears 26M'),
    'physics': dict(
        kind='physics', seconds=(14, 30),
        grammar=['real-looking material physics on a toy character: cloth drapes, plates dent, crystal shatters, water fills',
                 'one plain studio, a fixed or slowly drifting camera, a label per material',
                 'escalate the material or the force; end on a small gag (someone walks in, the tub cracks)'],
        titles=['Realistic {A} Physics', 'Realistic {A} vs a {W}', '{A} Physics {N}'],
        evidence='median 34M: armour physics 34M, cloth 88M/50M/40M, fluid 48M'),
    'armour_test': dict(
        kind='armour', seconds=(15, 30),
        grammar=['fail first (the hook), pass second, a twist last, ending on a poll ("X or check?")'],
        titles=['Can {A} Stop a {W}?', 'Can {A} Survive a {W}?'],
        evidence='our reference: 36M, 22M, 15.5M (crowded now; falling to 0.3M)'),
    'what_if': dict(
        kind='explainer', seconds=(20, 45),
        grammar=['a "what if" question in the first second, answered with a chain of bigger and bigger consequences',
                 'slow-motion at the key impact, 1 to 3 word captions, a voiceover or none',
                 'the last consequence is absurd or surprising; end on a question'],
        titles=['What If {X}?', 'What Happens If {X}?'],
        evidence='"what if skeletons regenerated" 35M, "what if the game had Halloween" 37M; 3D cartoon explainers'),
    'scale': dict(
        kind='escalation', seconds=(15, 30),
        grammar=['small to big: the same kind of object, bigger every beat, against one fixed target',
                 'a size label each beat; the last one is absurdly big'],
        titles=['Small to Big {W} vs {T}', 'Every Size of {W} vs {T}'],
        evidence='TDC small to big: mobs 39M, structures 35M, planets 22M, cars 20M'),
    'satisfying_build': dict(
        kind='satisfying', seconds=(12, 25),
        grammar=['something builds itself piece by piece with a bounce and a click each piece',
                 'the camera rises or orbits as it grows; the last piece slams in; lights come on',
                 'ASMR-clean sound: one click per piece, a thud for the last'],
        titles=['Building a {X} Block by Block', 'The Most Satisfying {X} Build'],
        evidence='"oddly satisfying" 69M; builds and upgrades 20-31M'),
    'chain_reaction': dict(
        kind='physics', seconds=(10, 25),
        grammar=['one push starts a long chain (dominoes, blocks, marbles) that runs across the set with real baked physics',
                 'the camera travels low with the falling front; dust where pieces land',
                 'the last small piece hits one huge piece, which rocks, hangs, and falls toward the camera'],
        titles=['{N} Dominoes vs One Giant Domino', 'It Only Took One Block', 'The Most Satisfying Chain Reaction'],
        evidence='prompt 42 Domino Chain (blender-3d-prompts.pdf); lemo-opuscar "Twenty Thousand Dominoes"; satisfying-physics 10M+ category'),
    'split_choice': dict(
        kind='choice', seconds=(15, 30),
        grammar=['two options side by side (split screen), each with a number that climbs or a bar that grows',
                 'a guess prompt on frame 1 ("Which would you pick?"), then a verdict, then "Comment 1 or 2"',
                 'the winning side lights up; the loser gets a small gag'],
        titles=['Would You Rather: {X} or {Y}?', '{X} vs {Y}: Which Wins?'],
        evidence='impossible-choice lane (content direction 2026-12-09); stick-figure-studio split-compare template; prompt 27 Versus'),
    'block_story': dict(
        kind='story', seconds=(25, 60),
        grammar=['frame 1: the mean character is already in danger and yells for help',
                 'a helper walks in; a FLASHBACK (sepia) shows the mean thing he did, with a big physical payoff',
                 'back to now: the helper gives him a taste of his own medicine; a cut every 0.7-2.3 s, one-word captions'],
        titles=['He Was Mean to Everyone... Until {X}', 'Karma Hits the Meanest Block Guy'],
        evidence='finn-x-blender-mcp W04 (author claim: block-world story shorts 10M+ on new channels; verify with a scan)'),
    'rules_story': dict(
        kind='story', seconds=(30, 60),
        grammar=['"In this town, if you ___, you ___" in the first line, over someone already paying for it',
                 '2-3 quick examples, the narrator breaks the rule, it escalates in 3 cuts, then a twist explains the rule',
                 'kid narrator says sound words out loud; captions one word at a time'],
        titles=['In This Town, If You {X}, You {Y}'],
        evidence='finn-x-blender-mcp W06/W08 (blocky-avatar story channels, biggest 400M+ total per the author)'),
}
CHOICE_LAYER = 'guess card in the first second ("Which one holds?") or a poll at the end: add it to any format'

# ---- styles: who makes the picture ----
# skill: the Skill tool name (None when only a folder); path: where its SKILL.md lives; fit: formats it suits.
STYLES = {
    'blocky3d': dict(
        label='blocky 3D (our house style)', skill='build-short', path=r'C:\Users\akash\Documents\short video skill\blocky-3d-shorts',
        engine='Blender 4.2 EEVEE', aspect='9:16', voice='none (SFX only)', cost='free',
        fit=['ladder', 'counter', 'physics', 'armour_test', 'scale'],
        status='READY', fit_extra=['satisfying_build', 'chain_reaction', 'block_story', 'rules_story'],
        notes='the only style with our cast, armour kinds and HUD. Physics drops bake fast here (1,000 bodies in 6.2 s). '
              'Borrow: Finn G10 physics/counters, kit-src ink outline + FX pool, minecraft build order (skill-library.md section 3).'),
    'cartoon3d': dict(
        label='3D cartoon explainer (Zack D. Films-type look)', skill='zach-d-films', path=DOCS + r'\claude-animation-skills\skills\zach-d-films',
        engine='three.js in headless Chrome (Playwright)', aspect='9:16 1080x1920', voice='Kokoro (free, ~1 GB once)', cost='free',
        fit=['what_if', 'counter', 'physics'], status='LINK',
        notes='its worked example is an arrow hitting plate armour: closest to our niche. Alternative with bundled realistic '
              'models and edge-tts: zack-d-films-style (' + DOCS + r'\zack-d-films-style\zack-d-films-style).'),
    'voxel': dict(
        label='voxel build', skill='minecraft', path=DOCS + r'\claude-animation-skills\skills\minecraft',
        engine='three.js (one build.py + template.html)', aspect='reel', voice='none', cost='free',
        fit=['satisfying_build', 'scale'], status='LINK',
        notes='procedural textures (ours). Never the game name, logo or its block textures on screen.'),
    'stick': dict(
        label='stick-figure explainer', skill='stick-figure', path=DOCS + r'\claude-animation-skills\skills\stick-figure',
        engine='Canvas 2D, word-timed', aspect='9:16 (30-45 s)', voice='Kokoro (free) or ElevenLabs', cost='free',
        fit=['what_if', 'counter', 'scale'], status='LINK',
        notes='faceless line-art alternative with a no-voice mode: stick-figure-studio (' + DOCS + r'\stick-figure-studio\stick-figure-studio).'),
    'lowpoly': dict(
        label='PS1-era low-poly 3D', skill='low-poly', path=DOCS + r'\claude-animation-skills\skills\low-poly',
        engine='three.js', aspect='reel', voice='captions only', cost='free',
        fit=['what_if', 'satisfying_build'], status='LINK',
        notes='quiet, emotional beats; a change of pace, not an escalation engine.'),
    'flatspace': dict(
        label='flat-vector space explainer (Kurzgesagt-type look)', skill='kurzgesagt', path=DOCS + r'\claude-animation-skills\skills\kurzgesagt',
        engine='code-drawn flat vector', aspect='reel', voice='captions', cost='free',
        fit=['scale', 'what_if'], status='LINK',
        notes='its built-in scene stacks planets to scale: a ready "small to big" short.'),
    'counter_graph': dict(
        label='minimal number counter', skill='graph', path=DOCS + r'\claude-animation-skills\skills\graph',
        engine='code-drawn', aspect='reel', voice='none', cost='free',
        fit=['counter'], status='LINK',
        notes='a line and one big number; use as an insert or end card, not a whole short for this channel.'),
    'flat2d_puppets': dict(
        label='2D flat cut-out puppets', skill=None, path=ANIM + r'\make-born-as-video-v14',
        engine='Canvas 2D', aspect='16:9 long-form', voice='narration', cost='free',
        fit=['what_if'], status='READY (studio/node_modules has Playwright)',
        notes='long-form engine; a short needs a 9:16 re-frame. Rover Shorts (flat vector 9:16) is the Marvel channel: keep it separate.'),
    'two_half_d': dict(
        label='2.5D: 2D bean-head cards acting inside inked toon 3D sets (Ricks Clips-type look)', skill=None,
        path=DOCS + r'\kit-src\ricksclips-style', engine='Blender sets (blender/parts) + three.js card export',
        aspect='9:16 1080x1920', voice='ElevenLabs (one take, cost first) or Kokoro', cost='free + voice',
        fit=['what_if', 'scale'], fit_extra=['rules_story'], status='Blender sets READY; card export LINK',
        notes='RULEBOOK.md is mandatory: a story with a person, a trick and a twist, never an explainer; "Levels of X" and '
              '"Unstoppable vs Unbreakable" were his escalation hits. rover-explains is the other 2.5D engine (16:9).'),
    'stick_studio': dict(
        label='faceless line-art stick figures (metaphor, split compare, list)', skill=None,
        path=DOCS + r'\stick-figure-studio\stick-figure-studio', engine='HyperFrames (HTML templates)',
        aspect='9:16', voice='none, free AI voice or own', cost='free', fit=['split_choice', 'counter'], status='LINK',
        notes='templates: metaphor-short (no voice, a crowd and one figure who breaks away), split-compare (two figures, '
              'counters, verdict, "Comment 1 or 2"), list-reel. Runs an intake interview first.'),
    'doodle': dict(
        label='2D doodle stick figures (horror)', skill='doodle-survival', path=DOCS + r'\doodle-survival',
        engine='Canvas 2D', aspect='16:9 long-form', voice='ElevenLabs', cost='voice',
        fit=['rules_story'], status='LINK + ElevenLabs',
        notes='16:9 long-form horror with rules, a DAY HUD and a two-choice ending; a 9:16 Shorts cut needs re-framing. '
              'Same grammar as finn W09 stickman survival.'),
    'paid_ai': dict(
        label='AI-generated 2D/painterly (flat ink with a 3D camera, oil, watercolour...)', skill='lemo-opuscar', path=DOCS + r'\zelva-style-story-skill\zelva-style-story',
        engine='Kie.ai (zelva-style-story) or the lemo-opuscar library', aspect='9:16', voice='yes', cost='zelva ~$0.10 per second (~$3 a short): ask first',
        fit=['what_if'], status='PAID',
        notes='highest "inauthentic content" risk if the clips look generic: use for one-off story shorts, never as the daily engine. '
              'flow-generate (Google Flow in the user browser) is a free route for keyframes.'),
}
for _s in STYLES.values():                     # one fit list per style; every style states whether it renders here today
    _s['fit'] = _s['fit'] + _s.pop('fit_extra', [])
    _s.setdefault('status', 'LINK')
# never routed to from this channel
EXCLUDED = {
    'toy-pop / toy-pop-3d': 'made-for-kids preschool content: a kids channel only; never next to cartoon violence',
    'noir-doc': 'long-form true-story documentaries (its kit/blender/post.py grain and transitions are borrowable)',
    'rover-shorts / rover-studio': 'the Marvel channel: its own identity',
}
# animation-principle skills: use in the polish pass of any style
POLISH = ['anticipation-mastery', 'timing-calibration', 'squash-stretch-mastery', 'follow-through-overlapping',
          'exaggeration-mastery', 'slow-in-out-mastery', 'arc-mastery', 'secondary-action-mastery', 'staging-mastery',
          'appeal-mastery', 'character-appeal', 'rhythm-pacing']
