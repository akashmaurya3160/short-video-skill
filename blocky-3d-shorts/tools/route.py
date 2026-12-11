"""Route a short to the right format and style, and hand it to the skill that draws that style.

    python tools/route.py --list                                    # formats x styles, with what fits
    python tools/route.py --format what_if --style cartoon3d \\
        --idea "What if 10,000 arrows hit plate armour?" [--title ...] [--hazard arrows] [--look blue-sky]
        [--seconds 30] [--name slug] [--why "..."] [--dry]

Blocky 3D shorts (our house style) come from concept.py, not from here. For every other style this writes
projects/<slug>/brief.json, brief.md and concept.md: the format's grammar from the 10M+ research, the style's skill
and how to call it, the IP and monetization rules. It records the plan in concepts/history.jsonl (so the variety
check sees it) and runs tools/monetize_check.py on it. Formats and styles live in shared/styles.py; the reasoning in
references/style-router.md.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
WORKSPACE = os.path.dirname(SKILL)
sys.path.insert(0, os.path.join(SKILL, 'shared'))
import styles as SY  # noqa: E402

HISTORY = os.path.join(SKILL, 'concepts', 'history.jsonl')


def slugify(s):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', s.lower())).strip('-')[:48]


def list_matrix():
    fmts = list(SY.FORMATS)
    print(f"{'style':16s}" + ''.join(f'{f[:11]:>13s}' for f in fmts))
    for k, s in SY.STYLES.items():
        print(f'{k:16s}' + ''.join(f"{'fits' if f in s['fit'] else '.':>13s}" for f in fmts) + f"   [{s['status']}]")
    print('\nexcluded from this channel:')
    for k, why in SY.EXCLUDED.items():
        print(f'  {k}: {why}')
    print(f'\nchoice layer (any format): {SY.CHOICE_LAYER}')


def brief_md(b, F, S):
    out = [f"# {b['title']}", '', f"**Idea:** {b['idea']}", '',
           f"**Format:** {b['format']} ({F['kind']}), {F['seconds'][0]}-{F['seconds'][1]} s; target {b['seconds']} s",
           f"**Style:** {S['label']}: `{b['style']}`", '',
           '## The format (what the 10M+ Shorts of this kind do)', '']
    out += [f'- {g}' for g in F['grammar']]
    out += [f'- Evidence: {F["evidence"]}', f'- Optional: {SY.CHOICE_LAYER}', '',
            '## Who makes it', '',
            f"- Skill: `{S['skill'] or '(no slash command)'}` at `{S['path']}`",
            f"- Engine: {S['engine']}; aspect {S['aspect']}; voice {S['voice']}; cost {S['cost']}",
            f"- Status on this laptop: {S['status']} (references/skill-library.md: what it really does and how to set it up)",
            f"- Notes: {S['notes']}",
            '- Hand it this brief: the idea, the beats below, the length, 9:16 at 1080x1920 and 30 fps, short captions,',
            '  and the number or label on screen at every beat. Put the finished video at `out/<name>.mp4` in this project.',
            f"- Polish pass, in any style: {', '.join(SY.POLISH[:6])} (and the other animation-principle skills).", '',
            '## Beats (fill in before handing over)', '',
            '1. 0-1 s: the hook. The question or the first number is on screen in frame 1, and something already moves.',
            '2. Each beat: a clearly bigger number, a stronger tier or a worse consequence. A change every 2-3 s.',
            '3. The payoff: it finally gives (or holds), with a reaction gag.',
            '4. The end: a question or a poll, so people comment.', '',
            '## Rules (references/monetization.md)', '',
            '- Its own idea, not the last short with new numbers: the channel is judged for "template" content.',
            '- Playful, bloodless violence; nothing distressing for its own sake; never blood in the first 7 s.',
            "- Never a game, brand or other channel's name or character on screen or in the metadata. The style",
            '  names here are for our own reference only.',
            '- Never mark it for kids, and no kid words in the title, description or tags. Audience: not made for kids.',
            '- Sound and music: synthesised, ours, or licensed with a row in CREDITS.csv. 60 s or less.', '',
            f"_routed {b['date']} by tools/route.py_"]
    return '\n'.join(out) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--format', choices=sorted(SY.FORMATS))
    ap.add_argument('--style', choices=sorted(SY.STYLES))
    ap.add_argument('--idea')
    ap.add_argument('--title')
    ap.add_argument('--hazard', default='')
    ap.add_argument('--look', default='', help='set or palette name, for the variety check')
    ap.add_argument('--seconds', type=float)
    ap.add_argument('--name')
    ap.add_argument('--why', default='')
    ap.add_argument('--hashtags', default='#shorts #animation')
    ap.add_argument('--dry', action='store_true', help='print the brief; write nothing')
    a = ap.parse_args()
    if a.list:
        return list_matrix()
    if not (a.format and a.style and a.idea):
        ap.error('--format, --style and --idea are needed (or --list)')
    if a.style == 'blocky3d':
        sys.exit('blocky 3D shorts come from concept.py (e.g. concept.py --ladder, or --plan for a council plan)')
    F, S = SY.FORMATS[a.format], SY.STYLES[a.style]
    if not S['fit']:
        sys.exit(f"{a.style} is not a Shorts engine for this channel: {S['notes']}")
    if a.format not in S['fit']:
        print(f"WARNING: {a.style} is not listed for {a.format} (fits: {S['fit']}); it may need extra work")
    seconds = a.seconds or round(sum(F['seconds']) / 2)
    title = a.title or a.idea.rstrip('.')
    name = a.name or slugify(f'{a.format}-{a.style}-{title}')
    b = {'name': name, 'format': a.format, 'style': a.style, 'idea': a.idea, 'title': title,
         'hazard': a.hazard or a.format, 'look': a.look or a.style, 'seconds': seconds, 'why': a.why,
         'description': f'{title}', 'hashtags': a.hashtags, 'onscreen': title, 'gore': False,
         'skill': S['skill'], 'skill_path': S['path'], 'date': datetime.date.today().isoformat()}
    md = brief_md(b, F, S)
    if a.dry:
        print(md)
        return
    proj = os.path.join(WORKSPACE, 'projects', name)
    os.makedirs(proj, exist_ok=True)
    with open(os.path.join(proj, 'brief.json'), 'w', encoding='utf-8') as f:
        json.dump(b, f, indent=2)
    with open(os.path.join(proj, 'brief.md'), 'w', encoding='utf-8') as f:
        f.write(md)
    with open(os.path.join(proj, 'concept.md'), 'w', encoding='utf-8') as f:
        f.write(f"# {title}\n\n## Description\n\n{title}\n\n{a.hashtags}\n\n## Why this one\n\n{a.why or '(fill in)'}\n")
    names = []
    if os.path.exists(HISTORY):
        with open(HISTORY, encoding='utf-8') as f:
            names = [json.loads(x).get('name') for x in f if x.strip()]
    if name not in names:
        with open(HISTORY, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'name': name, 'format': a.format, 'style': a.style, 'hazard': b['hazard'],
                                'look': b['look'], 'title': title, 'date': b['date'], 'status': 'planned',
                                'decided_by': 'route'}) + '\n')
    print(f'BRIEF -> {os.path.join(proj, "brief.md")}  (hand it to the {S["skill"] or S["path"]} skill)')
    subprocess.run([sys.executable, os.path.join(HERE, 'monetize_check.py'), proj])


if __name__ == '__main__':
    main()
