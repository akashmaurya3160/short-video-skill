"""blocky-3d-shorts / concept.py: invent a new short that has never been made before.

    python concept.py                       # one new concept -> projects/<slug>/spec.json + concept.md
    python concept.py --seconds 20          # aim for about 20 s (always kept within 15-30 s)
    python concept.py --theme minigun       # must use a minigun (also: an armour, studio, enemy or outfit name)
    python concept.py --count 10 --dry      # show 10 concepts without writing anything
    python concept.py --space               # how many different concepts the current skill can make
    python concept.py --menu                # everything buildable, as JSON (for the research council)
    python concept.py --count 8 --dry --json  # candidate concepts as JSON lines, nothing written
    python concept.py --plan plan.json      # build the concept the research council decided on
    python concept.py --plan plan.json --dry  # only check that a plan is valid and new

How a concept is put together (all picks come from shared/beats.py and shared/style.py):
- a story: 2-4 rounds in the order fail -> pass -> twist, each a routine (fail_shred, pass_minigun...) with its
  variant (the gag, the ending, the flair), on armour that gets stronger round by round;
- a cast: one of our enemies, its colours kept away from the studio's hue, and a hero outfit;
- a look: one of the house studios (sometimes a studio switch for the twist round), the HUD style and poll;
- the words: a title per round and a YouTube title, hook line and hashtags in concept.md.

Every concept's fingerprint goes into concepts/history.jsonl, and a concept is only accepted when its
fingerprint is new and its story (routines + armour) differs from the last 25. That is what stops repeats.
"""
import argparse
import colorsys
import datetime
import hashlib
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
WORKSPACE = os.path.dirname(SKILL)
sys.path.insert(0, os.path.join(SKILL, 'shared'))
import beats as BT  # noqa: E402
import style as ST  # noqa: E402
import palette as PAL  # noqa: E402

HISTORY = os.path.join(SKILL, 'concepts', 'history.jsonl')
MIN_S, MAX_S = 15.0, 30.0
RECENT_STORIES = 25

# weakest to strongest: fail rounds take armour from the low end, pass rounds from higher up, the twist the top
STRENGTH = ('leather', 'glass', 'chainmail', 'copper', 'gold', 'phone', 'iron', 'emerald', 'diamond', 'dragon',
            'netherite')
ARMOR_WORD = {'phone': 'BRICK PHONE', 'chainmail': 'CHAINMAIL'}
# story shapes: which roles, in order. Each is checked against the length window after routines are picked.
SHAPES = (('fail', 'pass', 'twist'), ('fail', 'fail', 'pass', 'twist'), ('fail', 'pass', 'pass', 'twist'),
          ('fail', 'twist'), ('pass', 'twist'), ('fail', 'fail', 'pass'), ('fail', 'pass', 'pass'),
          ('fail', 'fail', 'twist'))
OVERLAY = {'title': ('one_line', 'two_line'), 'title_typeon': (False, True), 'pop': ('big', 'snap'),
           'poll': ('icon_or', 'x_or_check', 'check_or_x')}
# upgrade ladder (rung_ routines): one gun, the armour climbs until it holds. Market scan 2026-12-09: 5-30M.
LADDER_P = 0.35                          # share of random concepts that are ladders
LADDER_GUNS = ('shotgun', 'sniper', 'anvil')
LADDER_HOOKS = ('Count the tries!', 'Guess which one finally holds!', 'How many tries did you guess?',
                'Try {n} is the one.', 'He never gives up.')
HOOKS = ('Only one armour makes it.', 'Wait for the last one...', 'The last round is not fair.',
         'Guess before the end!', 'Round {n} breaks everything.', 'Which one would you wear?',
         'I did not expect round {n}.', 'Comment your guess!')


def roles():
    out = {}
    for name, r in BT.ROUTINES.items():
        out.setdefault(name.split('_')[0], []).append(name)
    return out


def hue(hx):
    r, g, b = (int(hx.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s, l


def hue_gap(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def darken(hx, k):
    r, g, b = (int(hx.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    return '#%02X%02X%02X' % tuple(int(c * (1 - k)) for c in (r, g, b))


def variants(routine):
    """Every (key, options) a routine offers: gag, ending, flair."""
    r = BT.ROUTINES[routine]
    out = []
    for k in ('gag', 'ending'):
        if r.get(k + 's'):
            out.append((k, tuple(r[k + 's'])))
    if routine == 'pass_minigun':
        out.append(('flair', ('crown', 'party_hat', 'halo')))
    return out


def load_history():
    if not os.path.exists(HISTORY):
        return []
    with open(HISTORY, encoding='utf-8') as fh:
        return [json.loads(ln) for ln in fh if ln.strip()]


def theme_match(theme, c):
    if not theme:
        return True
    t = theme.lower()
    words = set()
    for T in c['tiers']:
        words |= {T['armor'], T['routine'], T.get('gun') or BT.ROUTINES[T['routine']]['gun']}
        if T['routine'].startswith('rung_'):
            words.add('ladder')
        words |= {str(v) for k, v in T.items() if k in ('gag', 'ending', 'flair')}
    words |= {c['studio'], c['enemy_name'], c['outfit']}
    return any(t == w or t in w for w in words)


def ladder_endings(rnd, m):
    """Fail endings for m fail rungs: each try less bad than the last. The first is thrown off screen, the
    last before the pass only loses the armour, the middle ones are knocked flat or thrown."""
    if m == 1:
        return ['shatter']
    first = rnd.choice(('knockdown', 'launch'))           # the middle alternates, so no ending plays twice in a row
    mid = [first if i % 2 == 0 else ('launch' if first == 'knockdown' else 'knockdown') for i in range(m - 2)]
    if mid and mid[0] == 'launch':
        mid[0] = 'knockdown'
        mid = ['knockdown' if i % 2 == 0 else 'launch' for i in range(m - 2)]
    return ['launch'] + mid + ['shatter']


# Physics drop (slate #1, the counter format): 1, 10, 100, 1,000 real rigid-body blocks fall on the hero.
DROP_COUNTS = ((1, 10, 100, 1000), (1, 10, 100, 1000), (1, 5, 50, 500, 1000), (1, 20, 200, 2000))
DROP_TITLES = ('1 vs {N} Blocks vs Our Hero', 'How Many Blocks Can He Take?', 'Dropping 1 to {N} Blocks on Him',
               '{N} Blocks vs One Guy')
DROP_HOOKS = ('Guess where he ends up!', 'Which round would you survive?', 'Count them: every block is real physics.',
              'Should the next one be {T}?')


def is_drop(c):
    return all(T['routine'] == 'drop' for T in c['tiers'])


def pick_drop(rnd, counts=None):
    counts = tuple(counts) if counts else rnd.choice(DROP_COUNTS)
    tiers = [{'routine': 'drop', 'armor': 'none', 'count': n, 'title': f"{n:,} BLOCK" + ('S' if n > 1 else '')}
             for n in counts]
    tiers[-1]['tease'] = f"{counts[-1] * 10:,} NEXT?"
    # palette: a dark studio where all candy colours read, a hero shirt and enemy skin that stand off it and
    # each other, and blocks that skip the hero's colour (shared/palette.py)
    for _ in range(200):
        c = cast(rnd, {'tiers': tiers})
        o, e = ST.HERO_OUTFITS[c['outfit']], ST.ENEMIES[c['enemy_name']]
        rich = [k for k, st in ST.STUDIOS.items() if len(PAL.pick_props(st['floor'], [o['shirt']])) >= 5]
        c['studio'] = rnd.choice(sorted(rich)) if rich else PAL.pick_studio(ST.STUDIOS, [o['shirt']])
        st = ST.STUDIOS[c['studio']]
        spec_like = {'backdrop': st, 'hero': o, 'enemy': e}
        c['props'] = PAL.pick_props(st['floor'], [o['shirt']])
        if not PAL.check(spec_like, c['props']):
            break
    c['overlay'] = {'title': 'one_line', 'title_typeon': True, 'pop': 'big'}     # the counter sits under one line
    c['length'] = round(BT.total({'tiers': tiers, 'end_poll': False}), 2)
    return c


def is_ladder(c):
    return any(T['routine'].startswith('rung_') for T in c['tiers'])


def pick_ladder(rnd, seconds=None, studio_cast=None):
    """An upgrade ladder: n rungs (n - 1 fails, then a pass) with one gun, armour strictly stronger each rung."""
    lf, lp = BT.ROUTINES['rung_fail']['length'], BT.ROUTINES['rung_pass']['length']
    lo, hi = MIN_S, MAX_S
    if seconds:
        lo, hi = max(MIN_S, seconds - 4.0), min(MAX_S, seconds + 4.0)
    ns = [n for n in range(4, 7) if lo <= (n - 1) * lf + lp <= hi]     # 4-6 rungs: 15.2-22.4 s; 7 repeats itself
    if not ns:
        return None
    n = rnd.choice(ns)
    picks = sorted(rnd.sample(range(len(STRENGTH)), n))
    if picks[0] > 3 or STRENGTH[picks[-1]] in ('glass', 'phone'):
        return None
    armours = [STRENGTH[i] for i in picks]
    gun = rnd.choice(LADDER_GUNS)
    ends = ladder_endings(rnd, n - 1)
    tiers = []
    for i, armour in enumerate(armours):
        last = i == n - 1
        T = {'routine': 'rung_pass' if last else 'rung_fail', 'armor': armour, 'gun': gun,
             'title': f"{ARMOR_WORD.get(armour, armour.upper())} ARMOR"}
        if not last:
            T['ending'] = ends[i]
        tiers.append(T)
    return tiers, round((n - 1) * lf + lp, 2)


def pick(rnd, seconds=None, ladder=None):
    """One random concept. Returns None when the picks do not fit the length window. ladder: True forces an
    upgrade ladder, False forbids one, None lets chance decide (LADDER_P)."""
    if ladder or (ladder is None and rnd.random() < LADDER_P):
        got = pick_ladder(rnd, seconds)
        if not got:
            return None
        tiers, length = got
        return cast(rnd, {'shape': [T['routine'].split('_')[0] for T in tiers], 'tiers': tiers, 'length': length})
    R = roles()
    shape = rnd.choice(SHAPES)
    routines = [rnd.choice(R[role]) for role in shape]
    if len(set(routines)) < len(routines):     # never the same routine twice in one short
        return None
    if 'twist' in shape and routines.count('pass_smg') + routines.count('pass_minigun') == 0 and rnd.random() < 0.5:
        return None
    length = sum(BT.ROUTINES[x]['length'] for x in routines)
    lo, hi = MIN_S, MAX_S
    if seconds:
        lo, hi = max(MIN_S, seconds - 4.0), min(MAX_S, seconds + 4.0)
    if not lo <= length <= hi:
        return None
    # armour: strictly stronger each round, fail rounds from the weaker half, twist from the top
    n = len(routines)
    picks = sorted(rnd.sample(range(len(STRENGTH)), n))
    if shape[0] == 'fail' and picks[0] > 5:
        return None
    armours = [STRENGTH[i] for i in picks]
    if rnd.random() < 0.15:                    # a joke armour (glass or the brick phone) in a pass or twist round
        joke = rnd.choice(('glass', 'phone'))
        if joke not in armours:
            armours[rnd.randrange(1, n)] = joke
    tiers = []
    for i, (routine, armour) in enumerate(zip(routines, armours)):
        T = {'routine': routine, 'armor': armour, 'title': f"{ARMOR_WORD.get(armour, armour.upper())} ARMOR"}
        for k, opts in variants(routine):
            T[k] = rnd.choice(opts)
        tiers.append(T)
    c = cast(rnd, {'shape': list(shape), 'tiers': tiers, 'length': round(length, 2)})
    if tiers[-1]['routine'].startswith('twist') and rnd.random() < 0.3:    # studio switch for the twist round
        other = rnd.choice([k for k in sorted(ST.STUDIOS) if k != c['studio']])
        o = ST.STUDIOS[other]
        tiers[-1]['backdrop'] = {k: o[k] for k in ('floor', 'wall', 'wall_top', 'rim', 'accent')}
        tiers[-1]['studio'] = other
    return c


LOOKALIKE_OUTFITS = [k for k, o in ST.HERO_OUTFITS.items() if PAL.game_lookalike(hero=o)]     # 'classic'
LOOKALIKE_ENEMIES = [k for k, e in ST.ENEMIES.items() if PAL.game_lookalike(enemy=e)]        # 'grub'


def cast(rnd, c):
    """Studio, enemy, hero outfit and HUD look for a concept (colours that stand apart from the studio).
    Never a game lookalike (palette rule 7): the 'classic' outfit and the 'grub' enemy stay only for old specs."""
    studio = rnd.choice(sorted(ST.STUDIOS))
    st = ST.STUDIOS[studio]
    sh = hue(st['wall'])[0]
    enemies = [k for k, e in ST.ENEMIES.items() if (hue_gap(e['hue'], sh) > 40 or hue(st['wall'])[1] < 0.25)
               and k not in LOOKALIKE_ENEMIES]
    outfits = [k for k, o in ST.HERO_OUTFITS.items() if (hue_gap(hue(o['shirt'])[0], sh) > 30 or hue(o['shirt'])[1] < 0.2)
               and k not in LOOKALIKE_OUTFITS]
    overlay = {k: rnd.choice(v) for k, v in OVERLAY.items()}
    return dict(c, studio=studio, enemy_name=rnd.choice(sorted(enemies)), outfit=rnd.choice(sorted(outfits)),
                overlay=overlay, seed=rnd.randrange(1, 10 ** 6))


def fingerprint(c):
    key = json.dumps([c['tiers'], c['studio'], c['enemy_name'], c['outfit'], c['overlay']], sort_keys=True)
    return hashlib.sha1(key.encode()).hexdigest()[:12]


def story(c):
    return '|'.join(f"{T['routine']}:{T.get('count', T['armor'])}" for T in c['tiers'])


def main_gun(c):
    main = max(c['tiers'], key=lambda T: BT.ROUTINES[T['routine']]['length'])
    return main.get('gun') or BT.ROUTINES[main['routine']]['gun']


def words(c, rnd):
    last = c['tiers'][-1]
    if is_drop(c):
        N = f"{last['count']:,}"
        title = rnd.choice(DROP_TITLES).format(N=N)
        hook = rnd.choice(DROP_HOOKS).format(T=last.get('tease', '').replace(' NEXT?', ''))
        return title, hook, "#shorts #physics #satisfying #blocky #animation #simulation"
    A = ARMOR_WORD.get(last['armor'], last['armor'].upper()).title()
    W = ST.WEAPON_WORDS.get(main_gun(c), 'GUN').title()
    if W == 'Smg':
        W = 'SMG'
    ladder = is_ladder(c)
    title = rnd.choice(ST.LADDER_TITLES if ladder else ST.TITLE_TEMPLATES).format(A=A, W=W)
    hook = rnd.choice(LADDER_HOOKS if ladder else HOOKS).format(n=len(c['tiers']))
    tags = ['#shorts', '#armor', '#blocky', '#animation', '#' + last['armor'], '#' + W.lower().replace(' ', '')]
    return title, hook, ' '.join(tags)


def slugify(c, n):
    last = c['tiers'][-1]
    if is_drop(c):
        return f"drop-blocks-{n:03d}"
    head = 'ladder' if is_ladder(c) else last['armor']
    return re.sub(r'[^a-z0-9-]', '', f"{head}-vs-{main_gun(c)}-{n:03d}")


def to_spec(c, name):
    st = ST.STUDIOS[c['studio']]
    o = ST.HERO_OUTFITS[c['outfit']]
    e = dict(ST.ENEMIES[c['enemy_name']])
    e.pop('hue', None)
    hero = dict(BT.DEFAULT_SPEC['hero'], shirt=o['shirt'], pants=o['pants'], hair=o['hair'], skin=o['skin'],
                nose=darken(o['skin'], 0.16), brow=darken(o['hair'], 0.25))
    tiers = []
    for T in c['tiers']:
        t = {k: v for k, v in T.items() if k != 'studio'}
        tiers.append(t)
    return {
        'name': name, 'seed': c['seed'],
        'hero': hero, 'enemy': e,
        'backdrop': dict(BT.DEFAULT_SPEC['backdrop'], floor=st['floor'], wall=st['wall'], wall_top=st['wall_top'],
                         rim=st['rim'], accent=st['accent']),
        'overlay': dict(c['overlay'], progress=True),
        'gore': bool(c.get('gore', False)),     # off by default: blood as a focal point limits ads (monetization.md)
        'end_poll': not is_drop(c),
        **({'props': c['props']} if c.get('props') else {}),
        'tiers': tiers,
        'concept': {'studio': c['studio'], 'enemy': c['enemy_name'], 'outfit': c['outfit'],
                    'fingerprint': c['fingerprint'], 'story': story(c)},
    }


def describe(c):
    rows = []
    for i, T in enumerate(c['tiers']):
        extra = ', '.join(f"{k} {T[k]}" for k in ('gag', 'ending', 'flair', 'gun') if k in T)
        studio = f" (studio switch: {T['studio']})" if 'studio' in T else ''
        rows.append(f"{i + 1}. {T['title']} - {T['routine']}{' (' + extra + ')' if extra else ''}{studio}")
    return rows


def space():
    """Count distinct concepts: stories x variants x cast x look (an exact count over the current lists)."""
    R = roles()
    n_story = 0
    for shape in SHAPES:
        from itertools import combinations, product
        for routines in product(*[R[r] for r in shape]):
            length = sum(BT.ROUTINES[x]['length'] for x in routines)
            if not MIN_S <= length <= MAX_S or len(set(routines)) < len(routines):
                continue
            v = 1
            for x in routines:
                for _, opts in variants(x):
                    v *= len(opts)
            arm = sum(1 for combo in combinations(range(len(STRENGTH)), len(shape))
                      if not (shape[0] == 'fail' and combo[0] > 5))
            n_story += v * arm
    cast = sum(len([1 for e in ST.ENEMIES.values() if hue_gap(e['hue'], hue(s['wall'])[0]) > 40])
               * len(ST.HERO_OUTFITS) for s in ST.STUDIOS.values())
    look = 1
    for v in OVERLAY.values():
        look *= len(v)
    return n_story, cast, look


def menu():
    """Everything the skill can build right now: what a plan may use (see references/research-council.md)."""
    return {
        'routines': {n: {'role': n.split('_')[0], 'length_s': r['length'], 'gun': r['gun'],
                         'variants': {k: list(v) for k, v in variants(n)}} for n, r in BT.ROUTINES.items()},
        'armor_weak_to_strong': list(STRENGTH),
        'joke_armor': ['glass', 'phone'],
        'studios': sorted(ST.STUDIOS), 'enemies': sorted(ST.ENEMIES), 'outfits': sorted(ST.HERO_OUTFITS),
        'overlay': {k: list(v) for k, v in OVERLAY.items()},
        'story_shapes': [list(x) for x in SHAPES],
        'seconds': [MIN_S, MAX_S],
        'title_templates': list(ST.TITLE_TEMPLATES),
        'rules': ['rounds go fail -> pass -> twist (a shape from story_shapes)',
                  'never the same routine twice in one short',
                  'total length (sum of routine lengths) within seconds',
                  'armour gets stronger round by round (armor_weak_to_strong); a joke armour may sit in a '
                  'pass or twist round',
                  'a tier may switch studio ("studio": name), best on the twist round',
                  'titles are drawn in the pixel font: A-Z, 0-9 and ! ? - . , : \' + % $ only',
                  'our own designs only: no game, brand or character names or logos in the picture'],
    }


def from_plan(p, rnd):
    """A concept from a research-council plan. Every pick is checked against menu(); anything left out
    is filled in the usual way. Exits with the list of problems when the plan is not buildable."""
    errs = []
    tiers = []
    for i, T in enumerate(p.get('tiers', [])):
        r, a = T.get('routine'), T.get('armor')
        if r not in BT.ROUTINES:
            errs.append(f'round {i + 1}: unknown routine {r!r} (choose from {sorted(BT.ROUTINES)})')
            continue
        if a not in STRENGTH:
            errs.append(f'round {i + 1}: unknown armour {a!r} (choose from {list(STRENGTH)})')
            continue
        t = {'routine': r, 'armor': a, 'title': (T.get('title') or f"{ARMOR_WORD.get(a, a.upper())} ARMOR").upper()}
        if r.startswith('rung_'):
            g = T.get('gun') or p.get('gun') or 'shotgun'
            if g not in LADDER_GUNS:
                errs.append(f'round {i + 1}: a ladder gun must be one of {list(LADDER_GUNS)}, not {g!r}')
            t['gun'] = g
            for extra_k in ('hearts', 'scale'):
                if extra_k in T:
                    t[extra_k] = T[extra_k]
        bad = set(re.sub(r"[A-Z0-9!?\-.,:'+%$ ]", '', t['title']))
        if bad:
            errs.append(f'round {i + 1}: title {t["title"]!r} has letters the pixel font cannot draw: {sorted(bad)}')
        for k, opts in variants(r):
            v = T.get(k)
            if v is None:
                v = rnd.choice(opts)
            elif v not in opts:
                errs.append(f'round {i + 1}: {k} {v!r} is not one of {list(opts)}')
            t[k] = v
        if T.get('studio'):
            if T['studio'] not in ST.STUDIOS:
                errs.append(f'round {i + 1}: unknown studio {T["studio"]!r}')
            else:
                o = ST.STUDIOS[T['studio']]
                t['backdrop'] = {k: o[k] for k in ('floor', 'wall', 'wall_top', 'rim', 'accent')}
                t['studio'] = T['studio']
        tiers.append(t)
    if not tiers:
        errs.append('the plan has no rounds')
    routines = [t['routine'] for t in tiers]
    ladder = any(x.startswith('rung_') for x in routines)
    if ladder:
        if routines[-1] != 'rung_pass' or any(x != 'rung_fail' for x in routines[:-1]):
            errs.append('a ladder is rung_fail rounds then one rung_pass, nothing else')
        if len({t.get('gun') for t in tiers}) > 1:
            errs.append('a ladder uses one gun for every round')
        if any(STRENGTH.index(a['armor']) >= STRENGTH.index(b['armor']) for a, b in zip(tiers, tiers[1:])):
            errs.append('ladder armour must get strictly stronger every round (see STRENGTH)')
    elif len(set(routines)) < len(routines):
        errs.append('the same routine is used twice')
    length = sum(BT.ROUTINES[x]['length'] for x in routines)
    if tiers and not MIN_S <= length <= MAX_S:
        errs.append(f'length {length:.2f} s is outside {MIN_S:.0f}-{MAX_S:.0f} s (routine lengths: '
                    f'{[BT.ROUTINES[x]["length"] for x in routines]})')
    shape = [x.split('_')[0] for x in routines]
    if tiers and not ladder and tuple(shape) not in SHAPES:
        errs.append(f'story shape {shape} is not one of {[list(x) for x in SHAPES]}')
    for key, pool in (('studio', ST.STUDIOS), ('enemy', ST.ENEMIES), ('outfit', ST.HERO_OUTFITS)):
        if p.get(key) and p[key] not in pool:
            errs.append(f'unknown {key} {p[key]!r} (choose from {sorted(pool)})')
    overlay = {k: rnd.choice(v) for k, v in OVERLAY.items()}
    for k, v in (p.get('overlay') or {}).items():
        if k not in OVERLAY or v not in OVERLAY[k]:
            errs.append(f'overlay {k}={v!r} is not allowed ({ {kk: list(vv) for kk, vv in OVERLAY.items()} })')
        else:
            overlay[k] = v
    if errs:
        sys.exit('PLAN NOT BUILDABLE:\n  - ' + '\n  - '.join(errs))
    studio = p.get('studio') or rnd.choice(sorted(ST.STUDIOS))
    sh = hue(ST.STUDIOS[studio]['wall'])[0]
    enemy = p.get('enemy') or rnd.choice(sorted(k for k, e in ST.ENEMIES.items() if hue_gap(e['hue'], sh) > 40))
    outfit = p.get('outfit') or rnd.choice(sorted(ST.HERO_OUTFITS))
    if hue_gap(ST.ENEMIES[enemy]['hue'], sh) <= 40:
        print(f'WARNING: enemy {enemy} is close in hue to studio {studio}; it may not stand out')
    return {'shape': shape, 'tiers': tiers, 'studio': studio, 'enemy_name': enemy, 'outfit': outfit,
            'overlay': overlay, 'length': round(length, 2), 'seed': p.get('seed') or rnd.randrange(1, 10 ** 6)}


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--seconds', type=float, help='target length (kept within 15-30 s)')
    ap.add_argument('--theme', help='an armour, weapon, routine, studio, enemy, outfit, gag or flair name')
    ap.add_argument('--count', type=int, default=1)
    ap.add_argument('--dry', action='store_true', help='print only; write nothing, record nothing')
    ap.add_argument('--seed', type=int, help='repeatable picks (default: fresh randomness)')
    ap.add_argument('--name', help='project folder name (default: <armour>-vs-<weapon>-NNN)')
    ap.add_argument('--space', action='store_true')
    ap.add_argument('--menu', action='store_true', help='print everything buildable as JSON')
    ap.add_argument('--json', action='store_true', help='with --dry: print each concept as one JSON line')
    ap.add_argument('--ladder', action='store_true', help='an upgrade ladder: same gun, armour climbs until it holds')
    ap.add_argument('--no-ladder', action='store_true', help='never an upgrade ladder')
    ap.add_argument('--plan', help='a research-council plan.json to build exactly (see references/research-council.md)')
    ap.add_argument('--drop', action='store_true', help='a physics drop counter: 1, 10, 100, 1,000 blocks fall on him')
    ap.add_argument('--counts', help='with --drop: the block count per round, e.g. 1,10,100,1000')
    a = ap.parse_args()

    if a.menu:
        print(json.dumps(menu(), indent=1))
        return

    if a.space:
        s, c, lk = space()
        print(f'stories (routines x variants x armour): {s:,}\ncast (studio x enemy x outfit): {c:,}\n'
              f'HUD looks: {lk}\ntotal distinct concepts: {s * c * lk:,}\n'
              f'distinct action stories (routines + variants only): {story_count():,}\n'
              f'upgrade ladders (armour runs x gun x endings): {ladder_count():,}')
        return

    rnd = random.Random(a.seed)
    hist = load_history()
    seen = {h['fingerprint'] for h in hist if 'fingerprint' in h}      # route.py rows (other styles) have none
    recent = [h['story'] for h in hist if 'story' in h][-RECENT_STORIES:]
    made = []
    plan = None
    if a.plan:
        with open(a.plan, encoding='utf-8') as fh:
            plan = json.load(fh)
        a.count = 1
    for _ in range(a.count):
        if plan is not None:
            c = from_plan(plan, rnd)
            c['fingerprint'] = fingerprint(c)
            if c['fingerprint'] in seen:
                sys.exit('PLAN ALREADY MADE: this exact concept is in concepts/history.jsonl; change a pick')
            if story(c) in recent:
                print(f'WARNING: story {story(c)} was used in the last {RECENT_STORIES} shorts')
        for _try in range(0 if plan is not None else 20000):
            if a.drop:
                c = pick_drop(rnd, [int(x) for x in a.counts.split(',')] if a.counts else None)
            else:
                c = pick(rnd, a.seconds, True if a.ladder else (False if a.no_ladder else None))
            if not c or (not a.drop and not theme_match(a.theme, c)):
                continue
            c['fingerprint'] = fingerprint(c)
            if c['fingerprint'] in seen or story(c) in recent:
                continue
            break
        else:
            if plan is None:
                sys.exit(f'no new concept found for theme {a.theme!r} and {a.seconds} s: try another theme or length')
        seen.add(c['fingerprint'])
        recent.append(story(c))
        n = len(hist) + len(made) + 1
        title, hook, tags = words(c, rnd)
        if plan is not None:
            title = plan.get('youtube_title') or title
            hook = plan.get('hook') or hook
            tags = plan.get('hashtags') or tags
        if a.json:
            print(json.dumps({'plan': {'tiers': [{k: v for k, v in T.items() if k != 'backdrop'} for T in c['tiers']],
                                       'studio': c['studio'], 'enemy': c['enemy_name'], 'outfit': c['outfit'],
                                       'overlay': c['overlay']},
                              'length_s': c['length'], 'youtube_title': title, 'hook': hook}))
            continue
        name = a.name if (a.name and a.count == 1) else (plan or {}).get('name') or slugify(c, n)
        made.append(name)
        print(f'\n=== {name}  ({c["length"]:.1f} s, {len(c["tiers"])} rounds)')
        print(f'YouTube title: {title}\nhook: {hook}')
        print(f'studio {c["studio"]}, enemy {c["enemy_name"]}, hero outfit {c["outfit"]}, HUD {c["overlay"]}')
        for row in describe(c):
            print('  ' + row)
        if a.dry:
            continue
        proj = os.path.join(WORKSPACE, 'projects', name)
        os.makedirs(proj, exist_ok=True)
        with open(os.path.join(proj, 'spec.json'), 'w', encoding='utf-8') as fh:
            json.dump(to_spec(c, name), fh, indent=2)
        with open(os.path.join(proj, 'concept.md'), 'w', encoding='utf-8') as fh:
            fh.write(f'# {title}\n\n**Hook (pin as first comment or say in the description):** {hook}\n\n'
                     f'**Length:** {c["length"]:.1f} s, {len(c["tiers"])} rounds  \n'
                     f'**Cast:** {c["enemy_name"]} enemy, {c["outfit"]} hero outfit  \n'
                     f'**Studio:** {c["studio"]}  \n**HUD:** {c["overlay"]}\n\n## Rounds\n\n'
                     + '\n'.join(describe(c)) +
                     f'\n\n## Description\n\n{title} {hook}\n\n{tags}\n\n'
                     + (f'## Why this one (research council)\n\n{plan.get("why", "")}\n\n'
                        f'Research notes: `{plan.get("research", "")}`\n\n' if plan else '') +
                     f'_fingerprint {c["fingerprint"]}, made {datetime.date.today().isoformat()}_\n')
        os.makedirs(os.path.dirname(HISTORY), exist_ok=True)
        with open(HISTORY, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps({'name': name, 'fingerprint': c['fingerprint'], 'story': story(c),
                                 'title': title, 'date': datetime.date.today().isoformat(),
                                 'decided_by': 'council' if plan else 'random'}) + '\n')
        for line in PAL.report(to_spec(c, name)):
            print(line)
        print(f'WROTE {proj}\\spec.json and concept.md')
    if not a.dry and made:
        print('\nPROJECTS ' + ' '.join(made))


def ladder_count():
    """Distinct ladders: armour runs of 4-6 that start in the weakest four and do not end on a joke armour, times
    the gun, times the two ways the middle endings can alternate."""
    import itertools
    n_runs = sum(1 for n in range(4, 7) for c in itertools.combinations(range(len(STRENGTH)), n)
                 if c[0] <= 3 and STRENGTH[c[-1]] not in ('glass', 'phone'))
    return n_runs * len(LADDER_GUNS) * 2


def story_count():
    """Action stories only: routine sequence plus variants, ignoring armour, cast and look."""
    R = roles()
    from itertools import product
    n = 0
    for shape in SHAPES:
        for routines in product(*[R[r] for r in shape]):
            if MIN_S <= sum(BT.ROUTINES[x]['length'] for x in routines) <= MAX_S and len(set(routines)) == len(routines):
                v = 1
                for x in routines:
                    for _, opts in variants(x):
                        v *= len(opts)
                n += v
    return n


if __name__ == '__main__':
    main()
