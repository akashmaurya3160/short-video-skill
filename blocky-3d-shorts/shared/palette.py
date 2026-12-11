"""Colour rules every blocky short is checked against (pure Python: Blender, concept.py and make.py all import it).

Why it exists (2026-12-09): drop-blocks-001's first stills used the reference's pink room, a hero in the game hero's
colours (brown hair, cyan tee, navy jeans) and a green-skinned enemy in a brown robe; its six block colours sat near
the floor's brightness under the pink bounce light, so the pile read as pastel mush (colorcheck: dark5 0.35, sat 0.41).

The rules (check(spec) returns one line per broken rule):
  1 room      never the reference's pink room unless the spec says "reference_room": true
  2 figure    each character's main colour stands off the wall: hue gap >= 40 deg, or luminance contrast >= 1.6
  3 pair      hero and enemy differ from each other the same way (hue gap >= 40 or contrast >= 1.5)
  4 props     every prop colour stands off the floor: (hue gap >= 30 and contrast >= 1.3) or contrast >= 2.0
  5 distinct  no two prop colours closer than 12 (OKLab distance x 100; yellow vs green is about 18)
  6 hero      the hero's shirt is not a prop colour (hue gap >= 25), or he vanishes into the pile
  8 head      the hero's skin stands off his shirt (hue gap >= 25 or contrast >= 1.4): a pale skin over a yellow tee
              read as one beige block (drop-blocks-001, sunny outfit)
  7 game      no game lookalikes: no hero in brown hair + cyan/blue tee + navy jeans; no green enemy in a brown robe
Studios for many-coloured props: pick_studio() prefers the one where the most candy colours pass rule 4.
"""
import colorsys
import math

REFERENCE_ROOM = ('#E06F96', '#D3758E', '#DF6592', '#D36B8F')   # the reference pink floors/walls (and bubblegum's)

# Saturated toy colours. pick_props() keeps the ones that pass rules 4-6 for a given studio and hero.
CANDY = ('#F2334B', '#FF8A1F', '#FFD21F', '#35C24A', '#2D7BF4', '#9B4DEB', '#FF5FB0', '#1EC8D8')
GOLD = '#F2B705'


def rgb(hx):
    hx = hx.lstrip('#')
    return tuple(int(hx[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lum(hx):
    """WCAG relative luminance, 0 (black) to 1 (white)."""
    r, g, b = (_lin(c) for c in rgb(hx))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def hsv(hx):
    h, s, v = colorsys.rgb_to_hsv(*rgb(hx))
    return h * 360.0, s, v


def hue_gap(a, b):
    """Hue distance in degrees; a grey (saturation < 0.15) is 180 away from everything."""
    (ha, sa, _), (hb, sb, _) = hsv(a), hsv(b)
    if sa < 0.15 or sb < 0.15:
        return 180.0
    d = abs(ha - hb) % 360
    return min(d, 360 - d)


def oklab(hx):
    r, g, b = (_lin(c) for c in rgb(hx))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def delta(a, b):
    return 100 * math.dist(oklab(a), oklab(b))


def stands_off(fg, bg, gap=40, ratio=1.6):
    """A grey has no hue to separate it, so it must stand off on brightness alone (a dark-grey hoodie on a charcoal
    wall passed on 'hue' before this; 2026-12-09)."""
    if min(hsv(fg)[1], hsv(bg)[1]) < 0.15:
        return contrast(fg, bg) >= ratio
    return hue_gap(fg, bg) >= gap or contrast(fg, bg) >= ratio


def prop_ok(c, floor):
    if min(hsv(c)[1], hsv(floor)[1]) < 0.15:
        return contrast(c, floor) >= 1.5
    return (hue_gap(c, floor) >= 30 and contrast(c, floor) >= 1.3) or contrast(c, floor) >= 2.0


def pick_props(floor, avoid=(), n=6, pool=CANDY):
    """Up to n prop colours that pass rules 4-6 on this floor, skipping hues near the `avoid` colours (the hero)."""
    out = []
    for c in pool:
        if not prop_ok(c, floor) or any(hue_gap(c, a) < 25 for a in avoid if hsv(a)[1] >= 0.15):
            continue
        if all(delta(c, o) >= 12 for o in out):
            out.append(c)
    return out[:n]


def pick_studio(studios, avoid=()):
    """The studio name where the most candy colours pass (ties: the darker floor, which deepens the shadows)."""
    def score(name):
        st = studios[name]
        if st['floor'].upper() in REFERENCE_ROOM:
            return (-1, 0)
        return (len(pick_props(st['floor'], avoid, n=8)), -lum(st['floor']))
    return max(sorted(studios), key=score)


def scene_props(spec):
    """The prop colours a spec's scene uses: its own "props" list, else candy colours picked for its floor and hero."""
    if spec.get('props'):
        return list(spec['props'])
    bd, hero = spec.get('backdrop', {}), spec.get('hero', {})
    got = pick_props(bd.get('floor', '#808080'), [hero['shirt']] if hero.get('shirt') else [])
    return got if len(got) >= 3 else list(CANDY[:6])


def uses_props(spec):
    return any(t.get('routine') == 'drop' for t in spec.get('tiers', []))


def report(spec):
    """check() on a whole spec, with the scene's props when it has any. Lines start with 'PALETTE '."""
    bad = check(spec, scene_props(spec) if uses_props(spec) else None)
    return ['PALETTE ' + x for x in bad] or ['PALETTE OK']


def game_lookalike(hero=None, enemy=None):
    """Names the game lookalike a cast falls into, or ''."""
    out = []
    if hero:
        hh, hs, hv = hsv(hero.get('hair', '#000000'))
        sh, ss, _ = hsv(hero.get('shirt', '#000000'))
        ph, ps, pv = hsv(hero.get('pants', '#000000'))
        if 10 <= hh <= 45 and hv < 0.45 and 180 <= sh <= 215 and ss > 0.35 and 215 <= ph <= 255 and pv < 0.5:
            out.append("hero: brown hair, cyan/blue tee and navy jeans is the block game's hero; pick another outfit")
    if enemy:
        kh, ks, _ = hsv(enemy.get('skin', '#000000'))
        rh, rs, rv = hsv(enemy.get('robe', '#000000'))
        if 75 <= kh <= 145 and ks > 0.3 and 10 <= rh <= 45 and rv < 0.5:
            out.append("enemy: green skin in a brown robe is the block game's zombie villager; pick another enemy")
    return out


def check(spec, props=None):
    """Broken rules as text lines (empty = the palette is fine). `props` = the prop colours the scene uses."""
    bd, hero, enemy = spec.get('backdrop', {}), spec.get('hero', {}), spec.get('enemy', {})
    wall, floor = bd.get('wall', '#808080'), bd.get('floor', '#808080')
    bad = []
    if not spec.get('reference_room') and (floor.upper() in REFERENCE_ROOM or wall.upper() in REFERENCE_ROOM):
        bad.append('room: this is the reference pink room; pick a studio (style.STUDIOS)')
    hs, es = hero.get('shirt'), enemy.get('skin')
    if hs and not stands_off(hs, wall):
        bad.append(f'figure: hero shirt {hs} melts into the wall {wall}')
    if es and not stands_off(es, wall):
        bad.append(f'figure: enemy skin {es} melts into the wall {wall}')
    if hs and es and not stands_off(hs, es, 40, 1.5):
        bad.append(f'pair: hero shirt {hs} and enemy skin {es} look alike')
    for c in props or ():
        if not prop_ok(c, floor):
            bad.append(f'props: {c} does not stand off the floor {floor}')
        if hs and hue_gap(c, hs) < 25 and hsv(hs)[1] >= 0.15:
            bad.append(f'hero: prop {c} is the hero shirt colour {hs}; he vanishes into the pile')
    sk = hero.get('skin')
    if hs and sk and not stands_off(sk, hs, 25, 1.4):
        bad.append(f'head: hero skin {sk} and shirt {hs} blend; his head and body read as one block')
    pl = list(props or ())
    for i, a in enumerate(pl):
        for b in pl[i + 1:]:
            if delta(a, b) < 12:
                bad.append(f'distinct: props {a} and {b} look alike')
    bad += ['game: ' + x for x in game_lookalike(hero, enemy)]
    return bad
