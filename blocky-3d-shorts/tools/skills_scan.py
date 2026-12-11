"""blocky-3d-shorts / skills_scan.py: every skill folder the user has, what it says it makes, and whether
references/skill-library.md covers it yet.

    python -I tools/skills_scan.py            # print the table and the folders the library is missing
    python -I tools/skills_scan.py --write    # also write references/skills-scan.md

/build-short runs it before every research round, so a skill the user adds later is seen, read and given a row in
skill-library.md before anything is picked (the user, 2026-12-09: "it should refer all those 10+ skill folders").

It only reads text: SKILL.md, README.md, RULEBOOK.md or CLAUDE.md in a folder or one level down. It never runs,
imports or unpacks anything (some folders are downloads, hence `python -I`), lists zips without opening them, and
skips secret files (.elevenlabs_key, .kaggle_auth.json and the like) entirely.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SKILL, 'shared'))
from styles import ANIM, DOCS  # noqa: E402

ROOTS = [DOCS, ANIM, os.path.join(os.path.expanduser('~'), '.claude', 'skills')]
LIBRARY = os.path.join(SKILL, 'references', 'skill-library.md')
OUT = os.path.join(SKILL, 'references', 'skills-scan.md')
DOC_NAMES = ('SKILL.md', 'RULEBOOK.md', 'README.md', 'CLAUDE.md')
SECRET = re.compile(r'(key|auth|token|secret|credential|password|\.env)', re.I)

# How this channel may use a folder. Anything not listed is a candidate engine or kit and must have a library row.
RULES = [
    (r'^rover', 'other channel', 'the Marvel channel (rover-shorts, rover-studio): never on this channel'),
    (r'^toy-pop', 'excluded', 'made for kids (preschool): never on this channel (monetization.md, COPPA)'),
    (r'^(aws-|amazon-|launch-with-aws|signing-in-to-aws|setting-up-cloudwatch)', 'not video', 'cloud tooling'),
    (r'(-mastery|^timing-calibration|^animator-traditional|^character-appeal|^emotional-narrative|^filmmaker'
     r'|^motion-designer|^video-motion-graphics|^follow-through-overlapping|^rhythm-pacing)', 'craft guide',
     'animation principles: read for motion, characters and story, not an engine'),
    (r'^(blender|music|reference|brand|synced|world-taste-examples)$', 'asset', 'tools or media, not a skill'),
    (r'^repo for refrence$', 'downloads', 'downloaded zips: read in place, never run'),
]


def classify(name):
    for pat, kind, why in RULES:
        if re.search(pat, name, re.I):
            return kind, why
    return 'engine/kit', ''


def find_doc(folder):
    """The first skill document in the folder or one level down (kits nest one folder deep)."""
    for depth in (0, 1):
        dirs = [folder] if depth == 0 else sorted(
            os.path.join(folder, d) for d in os.listdir(folder)
            if os.path.isdir(os.path.join(folder, d)) and d not in ('node_modules', '.git'))
        for d in dirs:
            for n in DOC_NAMES:
                p = os.path.join(d, n)
                if os.path.isfile(p):
                    return p
    return None


def summary(path):
    """The frontmatter description, else the first plain paragraph."""
    with open(path, encoding='utf-8', errors='replace') as f:
        text = f.read(6000)
    m = re.search(r'^description:\s*[|>]-?\s*\n((?:[ \t]+.*\n?)+)', text, re.M)      # a multi-line block
    if m:
        return ' '.join(l.strip() for l in m.group(1).splitlines())
    m = re.search(r'^description:\s*(.+)$', text, re.M)
    if m:
        return m.group(1).strip().strip('"\'')
    for para in re.split(r'\n\s*\n', re.sub(r'^---.*?---', '', text, flags=re.S)):
        para = ' '.join(l.strip() for l in para.splitlines() if l.strip() and not l.startswith(('#', '|', '```', '!')))
        if len(para) > 40:
            return para
    return ''


def scan():
    lib = open(LIBRARY, encoding='utf-8').read().lower() if os.path.exists(LIBRARY) else ''
    rows, seen = [], set()
    for root in ROOTS:
        if not os.path.isdir(root):
            continue
        for name in sorted(os.listdir(root)):
            path = os.path.join(root, name)
            if SECRET.search(name) and not os.path.isdir(path):
                continue
            if name.lower().endswith('.zip'):
                rows.append(dict(name=name, root=root, kind='zip', why='not opened', doc='', what='', covered=None))
                continue
            if not os.path.isdir(path) or name.startswith('.'):
                continue
            kind, why = classify(name)
            doc = find_doc(path)
            what = summary(doc) if doc else ''
            dup = name.lower() in seen
            seen.add(name.lower())
            covered = name.lower() in lib or name.lower().replace('-', ' ') in lib
            rows.append(dict(name=name, root=root, kind=kind, why=why or ('same name as above' if dup else ''),
                             doc=doc or '', what=what, covered=covered))
    return rows


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    rows = scan()
    missing = [r for r in rows if r['kind'] == 'engine/kit' and not r['covered']]
    lines = ['# Skills scan (written by tools/skills_scan.py; do not edit by hand)', '',
             f'Roots: {", ".join(ROOTS)}', '',
             '| Folder | Root | Use on this channel | In skill-library.md | What it says it makes |', '|---|---|---|---|---|']
    for r in rows:
        if r['kind'] in ('not video',):
            continue
        root = os.path.basename(r['root']) or r['root']
        cov = '' if r['kind'] != 'engine/kit' else ('yes' if r['covered'] else '**NO: read it, add a row**')
        what = (r['what'][:220] + '...') if len(r['what']) > 220 else r['what']
        use = r['kind'] + (f": {r['why']}" if r['why'] else '')
        lines.append(f"| {r['name']} | {root} | {use} | {cov} | {what.replace('|', '/')} |")
    lines += ['', f"Engines and kits: {sum(r['kind'] == 'engine/kit' for r in rows)}; "
              f"missing from the library: {len(missing)}"]
    print('\n'.join(lines))
    if missing:
        print('\nSKILLS MISSING ' + ', '.join(sorted({r['name'] for r in missing})))
    else:
        print('\nSKILLS OK every engine and kit has a row in skill-library.md')
    if a.write:
        with open(OUT, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')
        print(f'WROTE {OUT}')


if __name__ == '__main__':
    main()
