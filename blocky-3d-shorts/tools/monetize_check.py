"""Monetization gate: does this short pass YouTube's rules as read in references/monetization.md?

    python tools/monetize_check.py <project name or folder>

Reads <project>/spec.json (a blocky short) or <project>/brief.json (a short in another style, from route.py),
<project>/concept.md, the sound folders and concepts/history.jsonl. Writes <project>/check/monetize.md.
Exit 1 on any FAIL. make.py check runs it after qc.py.
"""
import argparse
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
WORKSPACE = os.path.dirname(SKILL)
sys.path.insert(0, os.path.join(SKILL, 'shared'))
import beats as BT  # noqa: E402

HISTORY = os.path.join(SKILL, 'concepts', 'history.jsonl')
AUDIO = ('.wav', '.mp3', '.ogg', '.flac', '.m4a')
GORE_ROUTINES = {'fail_shotgun', 'fail_shred'}          # the only routines that draw blood when gore is on
KIDS = re.compile(r"(\bkids?\b|\bchildren\b|\bchild\b|\btoddlers?\b|\bnursery\b|\bpreschool(er)?s?\b|\bfor babies\b|"
                  r"family[- ]friendly|#kids\w*|#forkids|#children)", re.I)
BRANDS = re.compile(r"\b(minecraft|mojang|steve|herobrine|creeper|enderman|roblox|fortnite|notch|zack d|zach d|"
                    r"kurzgesagt|marvel|pok[eé]mon|mario|sonic|nokia|lego)\b", re.I)
ALLOWED_BRAND = re.compile(r"minecraft[- ]style", re.I)
MAX_S = 60.0


def project_dir(name):
    if os.path.isdir(name) or os.sep in name or '/' in name:
        return os.path.abspath(name)
    return os.path.join(WORKSPACE, 'projects', name)


def read_json(p):
    try:
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def concept_text(proj):
    """Title, description (with hashtags) and the 'why' from concept.md."""
    try:
        with open(os.path.join(proj, 'concept.md'), encoding='utf-8') as f:
            md = f.read()
    except OSError:
        return '', '', ''
    title = (re.search(r'^#\s+(.+)$', md, re.M) or [None, ''])[1].strip()
    desc = (re.search(r'## Description\s*\n(.*?)(\n## |\Z)', md, re.S) or [None, ''])[1].strip()
    why = (re.search(r'## Why[^\n]*\n(.*?)(\n## |\Z)', md, re.S) or [None, ''])[1].strip()
    return title, desc, why


def signature(spec=None, brief=None, story=''):
    """(format, style, hazard, look): what the variety check compares."""
    if brief:
        return (brief.get('format', '?'), brief.get('style', '?'), str(brief.get('hazard', '?')).lower(),
                str(brief.get('look', '?')).lower())
    routines = [x.split(':')[0] for x in story.split('|') if x] if story else []
    tiers = (spec or {}).get('tiers', [])
    if tiers:
        routines = [t.get('routine', '') for t in tiers]
    if routines and all(r == 'drop' for r in routines):          # physics drop: a counter short, hazard = blocks
        look = ((spec or {}).get('concept') or {}).get('studio', '?')
        return ('counter', 'blocky3d', 'blocks', look)
    fmt = 'ladder' if any(r.startswith('rung_') for r in routines) else 'armour_test'
    guns = set()
    for i, r in enumerate(routines):
        g = tiers[i].get('gun') if i < len(tiers) else None
        guns.add(g or BT.ROUTINES.get(r, {}).get('gun', '?'))
    look = ((spec or {}).get('concept') or {}).get('studio', '?')
    return (fmt, 'blocky3d', '+'.join(sorted(guns)), look)


def history_before(name):
    rows = []
    try:
        with open(HISTORY, encoding='utf-8') as f:
            rows = [json.loads(line) for line in f if line.strip()]
    except OSError:
        pass
    names = [r.get('name') for r in rows]
    if name in names:
        rows = rows[:names.index(name)]
    return rows


def hist_signature(row):
    proj = os.path.join(WORKSPACE, 'projects', row.get('name', ''))
    brief = read_json(os.path.join(proj, 'brief.json'))
    if brief or row.get('format'):
        return signature(brief=brief or row)
    return signature(spec=read_json(os.path.join(proj, 'spec.json')), story=row.get('story', ''))


def credits_ok(folder):
    """Every audio file in folder has a row (by file name) in folder/CREDITS.csv. Returns the missing names."""
    if not os.path.isdir(folder):
        return []
    files = [f for f in os.listdir(folder) if f.lower().endswith(AUDIO)]
    if not files:
        return []
    listed = set()
    try:
        with open(os.path.join(folder, 'CREDITS.csv'), encoding='utf-8') as f:
            for row in csv.reader(f):
                if row:
                    listed.add(row[0].strip().lower())
    except OSError:
        pass
    return [f for f in files if f.lower() not in listed]


def check(proj):
    name = os.path.basename(proj.rstrip('\\/'))
    spec = read_json(os.path.join(proj, 'spec.json'))
    brief = read_json(os.path.join(proj, 'brief.json'))
    if not spec and not brief:
        return [('FAIL', 'setup', f'no spec.json or brief.json in {proj}')]
    title, desc, why = concept_text(proj)
    if brief:
        title = brief.get('title') or title
        desc = '\n'.join(x for x in (brief.get('description', ''), brief.get('hashtags', '')) if x) or desc
        why = brief.get('why') or why
    out = []
    add = lambda level, rule, msg: out.append((level, rule, msg))  # noqa: E731

    # 1. gore and the first 7 seconds (advertiser-friendly)
    if spec:
        gore = spec.get('gore', True) is not False
        t, early = 0.0, []
        for T in BT.tiers(spec):
            if t < 7.0 and T.get('routine') in GORE_ROUTINES:
                early.append(T.get('routine'))
            t = T['end']
        length = t
        if gore and early:
            add('FAIL', 'gore', f'gore is on and {early[0]} can draw blood in the first 7 s: set "gore": false')
        elif gore and any(T.get('routine') in GORE_ROUTINES for T in spec.get('tiers', [])):
            add('WARN', 'gore', 'gore is on: blood as a focal point limits ads. "gore": false is the safe default')
        else:
            add('PASS', 'gore', 'no blood')
        onscreen = ' '.join(T.get('title', '') for T in spec.get('tiers', []))
    else:
        length = float(brief.get('seconds') or 0)
        onscreen = brief.get('onscreen', '')
        if brief.get('gore'):
            add('FAIL', 'gore', 'the brief asks for gore: keep violence playful and bloodless')
        else:
            add('PASS', 'gore', 'no blood in the brief')

    # 2. length
    if length > MAX_S:
        add('FAIL', 'length', f'{length:.1f} s: over 60 s, a claim can block monetization')
    elif length:
        add('PASS', 'length', f'{length:.1f} s')

    # 3. kids targeting (child safety)
    hit = KIDS.search(' '.join((title, desc)))
    if hit:
        add('FAIL', 'kids', f'"{hit.group(0)}" in the title or description: never label a cartoon with violence as for kids')
    else:
        add('PASS', 'kids', 'no kid-targeting words')

    # 4. brands: on screen is a FAIL (IP rule), in metadata a WARN
    b = BRANDS.search(onscreen)
    if b:
        add('FAIL', 'ip', f'"{b.group(0)}" is drawn on screen: game and brand names stay off the picture')
    meta = ALLOWED_BRAND.sub('', ' '.join((title, desc)))
    b = BRANDS.search(meta)
    if b:
        add('WARN', 'ip', f'"{b.group(0)}" in the metadata: another brand name in a title or tag (the user decides)')
    elif not out or out[-1][1] != 'ip':
        add('PASS', 'ip', 'no brand names on screen or in the metadata')

    # 5. sound and music licences
    missing = credits_ok(os.path.join(proj, 'sfx')) + credits_ok(os.path.join(SKILL, 'sounds'))
    music = (spec or brief or {}).get('music')
    if music and not credits_ok(os.path.dirname(os.path.abspath(music))) == []:
        missing.append(os.path.basename(music))
    if missing:
        add('FAIL', 'licence', f'no CREDITS.csv row for: {", ".join(sorted(set(missing))[:6])} (file name, source, licence)')
    else:
        add('PASS', 'licence', 'all sound is synthesised or credited')

    # 6. variety (inauthentic content is judged across the channel)
    sig = signature(spec=spec, brief=brief, story=(spec or {}).get('concept', {}).get('story', ''))
    prev = history_before(name)
    last = prev[-10:]
    sigs = [hist_signature(r) for r in last]
    if any((r.get('title') or '').strip().lower() == title.strip().lower() and title for r in prev):
        add('FAIL', 'variety', f'the YouTube title "{title}" was used before')
    if sig in sigs:
        add('FAIL', 'variety', f'same format, style, hazard and look as a recent short: {sig}')
    if len(sigs) >= 2 and sigs[-1][0] == sigs[-2][0] == sig[0]:
        add('WARN', 'variety', f'third "{sig[0]}" in a row: change the format or make the idea clearly different')
    fmts = [s[0] for s in sigs] + [sig[0]]
    top = max(set(fmts), key=fmts.count)
    if len(fmts) >= 5 and fmts.count(top) / len(fmts) > 0.6:
        add('WARN', 'variety', f'"{top}" is {fmts.count(top)} of the last {len(fmts)}: too much of one template reads as inauthentic')
    if not any(r[1] == 'variety' for r in out):
        add('PASS', 'variety', f'{sig} differs from the last {len(sigs)}')
    if not why:
        add('WARN', 'concept', 'no one-line "why" in concept.md or the brief: every short needs its own idea')

    add('TODO', 'upload', 'audience "No, it\'s not made for kids"; no altered-content label (animation); description in our own words')
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('project')
    a = ap.parse_args()
    proj = project_dir(a.project)
    res = check(proj)
    lines = [f'# Monetization check: {os.path.basename(proj)}', '', 'Rules: references/monetization.md', '']
    lines += [f'- **{lvl}** {rule}: {msg}' for lvl, rule, msg in res]
    verdict = 'FAIL' if any(r[0] == 'FAIL' for r in res) else ('WARN' if any(r[0] == 'WARN' for r in res) else 'PASS')
    lines += ['', f'**Verdict: {verdict}**']
    os.makedirs(os.path.join(proj, 'check'), exist_ok=True)
    with open(os.path.join(proj, 'check', 'monetize.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    for lvl, rule, msg in res:
        print(f'{lvl:4s}  {rule:8s} {msg}')
    print(f'MONETIZE {verdict} -> {os.path.join(proj, "check", "monetize.md")}')
    sys.exit(1 if verdict == 'FAIL' else 0)


if __name__ == '__main__':
    main()
