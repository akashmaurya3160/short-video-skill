"""blocky-3d-shorts / pixelart.py: every 2D sprite the overlay draws, made from code.

Our own pixel font (variable width, 7 px tall, black outline), 16x16 chestplate icons in five
armor palettes, and the red X / green check stamps. Nothing is copied from any game: shapes and
colours are drawn here. Sprites are built at 1 unit = 1 pixel and scaled up with NEAREST, so they
stay crisp at any size.
"""
from functools import lru_cache

import numpy as np
from PIL import Image

BLACK = (10, 10, 12, 255)
WHITE = (255, 255, 255, 255)

# ---- font: '#' = ink. Variable width; lowercase o/r sit on the baseline (x-height 5). ----
_G = {
    'A': ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    'B': "####.|#...#|#...#|####.|#...#|#...#|####.",
    'C': ".###.|#...#|#....|#....|#....|#...#|.###.",
    'D': "####.|#...#|#...#|#...#|#...#|#...#|####.",
    'E': "#####|#....|#....|####.|#....|#....|#####",
    'F': "#####|#....|#....|####.|#....|#....|#....",
    'G': ".###.|#...#|#....|#.###|#...#|#...#|.###.",
    'H': "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    'I': "###|.#.|.#.|.#.|.#.|.#.|###",
    'J': "....#|....#|....#|....#|#...#|#...#|.###.",
    'K': "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    'L': "#....|#....|#....|#....|#....|#....|#####",
    'M': "#...#|##.##|#.#.#|#...#|#...#|#...#|#...#",
    'N': "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
    'O': ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    'P': "####.|#...#|#...#|####.|#....|#....|#....",
    'Q': ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    'R': "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    'S': ".####|#....|#....|.###.|....#|....#|####.",
    'T': "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    'U': "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    'V': "#...#|#...#|#...#|#...#|.#.#.|.#.#.|..#..",
    'W': "#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#",
    'X': "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    'Y': "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    'Z': "#####|....#|...#.|..#..|.#...|#....|#####",
    '0': ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.",
    '1': "..#..|.##..|..#..|..#..|..#..|..#..|#####",
    '2': ".###.|#...#|....#|..##.|.#...|#....|#####",
    '3': ".###.|#...#|....#|..##.|....#|#...#|.###.",
    '4': "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
    '5': "#####|#....|####.|....#|....#|#...#|.###.",
    '6': ".###.|#....|#....|####.|#...#|#...#|.###.",
    '7': "#####|#...#|....#|...#.|..#..|..#..|..#..",
    '8': ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
    '9': ".###.|#...#|#...#|.####|....#|....#|.###.",
    'o': ".....|.....|.###.|#...#|#...#|#...#|.###.",
    'r': ".....|.....|#.##.|##..#|#....|#....|#....",
    '!': "#|#|#|#|#|.|#",
    '?': ".###.|#...#|....#|...#.|..#..|.....|..#..",
    '-': "....|....|....|####|....|....|....",
    '.': "#|#|#|#|#|#|#".replace('#', '.', 6),
    ',': "..|..|..|..|..|.#|#.",
    ':': ".|#|.|.|.|#|.",
    "'": "#|#|.|.|.|.|.",
    '+': ".....|..#..|..#..|#####|..#..|..#..|.....",
    '%': "##..#|##.#.|...#.|..#..|.#...|.#.##|#..##",
    '$': "..#..|.####|#.#..|.###.|..#.#|####.|..#..",
}
_SPACE = 3


def _glyph(ch):
    rows = _G.get(ch) or _G.get(ch.upper()) or _G['?']
    return np.array([[c == '#' for c in r] for r in rows.split('|')], dtype=bool)


def _outline(mask, width=1):
    """8-neighbour dilation of a boolean mask, `width` units."""
    h, w = mask.shape
    pad = np.pad(mask, width)
    out = np.zeros_like(pad)
    for dy in range(-width, width + 1):
        for dx in range(-width, width + 1):
            out |= np.roll(np.roll(pad, dy, 0), dx, 1)
    return out


def _to_image(idx, palette, scale):
    """idx: int array of palette indices (0 = clear). palette: list of RGBA."""
    lut = np.array([(0, 0, 0, 0)] + list(palette), dtype=np.uint8)
    img = Image.fromarray(lut[idx], 'RGBA')
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)


@lru_cache(maxsize=64)
def text(s, scale=8, fill=WHITE, outline=BLACK, gap=1):
    """Pixel text with a 1-unit black outline, as in the reference title."""
    cols = []
    for ch in s:
        if ch == ' ':
            cols.append(np.zeros((7, _SPACE), bool))
            continue
        cols.append(_glyph(ch))
        cols.append(np.zeros((7, gap), bool))
    if cols and s[-1] != ' ':
        cols.pop()
    mask = np.concatenate(cols, axis=1) if cols else np.zeros((7, 1), bool)
    ring = _outline(mask)
    idx = np.where(ring, 1, 0)
    idx[1:-1, 1:-1][mask] = 2
    return _to_image(idx, [outline, fill], scale)


def text_width(s, scale=8, gap=1):
    return text(s, scale, gap=gap).width


# ---- chestplate icon: K outline, H highlight, L light, M mid, D dark, '.' clear ----
CHEST = [
    "................",
    ".KKKKK....KKKKK.",
    "KHLLLLK..KMMMMDK",
    "KHLLMMMKKMMMMMDK",
    "KHLMMMMMMMMMMMDK",
    "KKKLMMMMMMMMDKKK",
    "..KHLMMMMMMMDK..",
    "..KHLMMMMMMMDK..",
    "..KLMMMMMMMMDK..",
    "..KLMMMMMMMMDK..",
    "..KLMMMMMMMDDK..",
    "..KDDDDDDDDDDK..",
    "..KLMMMMMMMMDK..",
    "..KMMMMMMMMDDK..",
    "..KKKKKKKKKKKK..",
    "................",
]

ICON_PALETTES = {     # H, L, M, D
    'leather':   ('#C98552', '#A45C31', '#7E3F1E', '#4E2410'),
    'chainmail': ('#F2F2F4', '#B9BABF', '#7E8087', '#45474D'),
    'copper':    ('#FFC9A0', '#E8875A', '#B65A35', '#6E2F18'),
    'iron':      ('#FFFFFF', '#E6E6E8', '#C4C4C8', '#86868C'),
    'gold':      ('#FFF7A0', '#FCE14A', '#E0B21E', '#9E6E0A'),
    'diamond':   ('#E8FFFB', '#86F3E8', '#37D4C7', '#148E86'),
    'emerald':   ('#D9FFE4', '#5FE88A', '#22B455', '#0E6A2E'),
    'netherite': ('#77696E', '#54494D', '#3B3236', '#211B1E'),
    'glass':     ('#FFFFFF', '#D6D2E8', '#A9A3C4', '#6D6787'),
    'dragon':    ('#F1E2B8', '#C9AE78', '#9C8150', '#5E4A2A'),
    'phone':     ('#8FA6D8', '#3B5596', '#24386B', '#141F3E'),
}
# extra surface patterns: chainmail is a link checker, dragon has scales, glass is see-through
ICON_PATTERNS = {'chainmail': 'checker', 'dragon': 'scale', 'glass': 'glass'}
# the colour a two-line title uses for the material word (light tone of the icon)
TITLE_COLORS = {k: v[1] for k, v in ICON_PALETTES.items()}
TITLE_COLORS.update({'iron': '#E6E6E8', 'netherite': '#C9A6F2', 'gold': '#FCE14A', 'leather': '#D9884F',
                     'phone': '#8FB0FF'})   # dark armours get a lighter title so the word reads on any studio


def _rgba(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


@lru_cache(maxsize=64)
def chest_icon(kind='iron', scale=15, label=None):
    """16x16 chestplate icon in an armor palette. label: short text printed across the chest
    (a brand-free name, as the reference prints a product name on its phone armor)."""
    pal = [BLACK] + [_rgba(c) for c in ICON_PALETTES.get(kind, ICON_PALETTES['iron'])]
    code = {'.': 0, 'K': 1, 'H': 2, 'L': 3, 'M': 4, 'D': 5}
    idx = np.array([[code[c] for c in row] for row in CHEST])
    pat = ICON_PATTERNS.get(kind)
    inner = (idx == 3) | (idx == 4)
    yy, xx = np.mgrid[0:16, 0:16]
    if pat == 'checker':
        idx[inner & ((xx + yy) % 2 == 0)] = 5
    elif pat == 'scale':
        idx[inner & ((yy % 3 == 0) & ((xx + (yy // 3) % 2) % 2 == 0))] = 5
        idx[inner & ((yy % 3 == 1) & ((xx + (yy // 3) % 2) % 2 == 1))] = 2
    elif pat == 'glass':
        pal = pal[:3] + [_rgba(ICON_PALETTES['glass'][1], 150), _rgba(ICON_PALETTES['glass'][2], 120),
                         _rgba(ICON_PALETTES['glass'][3], 220)]
        idx[inner & (xx - yy == -2)] = 2
        idx[inner & (xx - yy == -3)] = 2
    img = _to_image(idx, pal, scale)
    if label:
        word = text(label.upper(), max(1, round(scale * 0.32)))
        if word.width > img.width * 0.9:
            word = word.resize((int(img.width * 0.9), int(word.height * img.width * 0.9 / word.width)), Image.NEAREST)
        img = img.copy()
        img.alpha_composite(word, ((img.width - word.width) // 2, int(img.height * 0.40) - word.height // 2))
    return img


def _stroke_mask(n, segments, thick):
    """Boolean n x n mask of thick line segments (in pixel units)."""
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    m = np.zeros((n, n), bool)
    for (x0, y0), (x1, y1) in segments:
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(xx - (x0 + t * dx), yy - (y0 + t * dy))
        m |= d <= thick / 2.0
    return m


def _stamp(segments, fill, shade, thick=3.2, n=16):
    core = _stroke_mask(n - 2, segments, thick)
    mask = np.pad(core, 1)
    ring = _outline(mask)[1:-1, 1:-1]
    idx = np.where(ring, 1, 0)
    idx[mask] = 2
    # darker lower-right edge for a little depth
    lower = mask & ~np.roll(np.roll(mask, -1, 0), -1, 1)
    idx[lower] = 3
    return idx, [BLACK, _rgba(fill), _rgba(shade)]


@lru_cache(maxsize=16)
def cross(scale=15):
    idx, pal = _stamp([((1.2, 1.2), (12.8, 12.8)), ((12.8, 1.2), (1.2, 12.8))], '#E3201B', '#9E0D0A')
    return _to_image(idx, pal, scale)


@lru_cache(maxsize=16)
def check(scale=15):
    idx, pal = _stamp([((1.0, 7.6), (5.0, 11.6)), ((5.0, 11.6), (13.0, 2.4))], '#2BE33A', '#14941E')
    return _to_image(idx, pal, scale)


@lru_cache(maxsize=16)
def poll_icon(kind='diamond', scale=15, label=None):
    """Chest icon with a small 'or' across it, the centre of the end-of-video poll."""
    icon = chest_icon(kind, scale, label).copy()
    word = text('or', max(2, round(scale * 0.55)))
    icon.alpha_composite(word, ((icon.width - word.width) // 2, int(icon.height * 0.52) - word.height // 2))
    return icon


HEART = [
    "..KKK.KKK..",
    ".KLLLKLLLK.",
    "KHLLMMMMMDK",
    "KHLMMMMMMDK",
    "KMMMMMMMMDK",
    ".KMMMMMMDK.",
    "..KMMMMDK..",
    "...KMMDK...",
    "....KDK....",
    ".....K.....",
]
_HEART_FULL = (BLACK, _rgba('#FFFFFF'), _rgba('#FF5A6E'), _rgba('#E61E34'), _rgba('#990D20'))
_HEART_EMPTY = (BLACK, _rgba('#42394E'), _rgba('#393144'), _rgba('#2F2838'), _rgba('#221D29'))


@lru_cache(maxsize=8)
def heart_sprite(state='full', scale=4):
    """11x10 pixel heart sprite ('full', 'half', 'empty') at the given integer scale."""
    code = {'.': 0, 'K': 1, 'H': 2, 'L': 3, 'M': 4, 'D': 5}
    idx = np.array([[code[c] for c in row] for row in HEART])
    if state == 'full':
        return _to_image(idx, _HEART_FULL, scale)
    if state == 'empty':
        return _to_image(idx, _HEART_EMPTY, scale)
    # half heart: left 5 columns filled, right columns empty
    pal = list(_HEART_FULL) + list(_HEART_EMPTY[1:])
    half = idx.copy()
    mask_r = (np.arange(11)[None, :] > 5) & (idx > 1)
    half[mask_r] = idx[mask_r] + 4
    return _to_image(half, pal, scale)


@lru_cache(maxsize=64)
def heart_bar(value, total=10, scale=4, gap=2):
    """10-heart health bar rounded to half-hearts (value 0..total)."""
    v = round(max(0.0, min(float(total), float(value))) * 2.0) / 2.0
    spr_w = 11 * scale
    spr_h = 10 * scale
    step = spr_w + gap * scale
    canvas = Image.new('RGBA', (total * spr_w + (total - 1) * gap * scale, spr_h), (0, 0, 0, 0))
    for i in range(total):
        rem = v - i
        st = 'full' if rem >= 1.0 else ('half' if rem >= 0.5 else 'empty')
        canvas.alpha_composite(heart_sprite(st, scale), (i * step, 0))
    return canvas


if __name__ == '__main__':
    import os
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else 'pixelart_preview.png'
    tiles = [text('LEATHER ARMOR', 6), text('IRON ARMOR 0123456789 or', 6)]
    tiles += [chest_icon(k, 8) for k in ICON_PALETTES] + [chest_icon('phone', 8, 'BRICK')]
    tiles += [cross(8), check(8), poll_icon('diamond', 8), text('OR?', 8)]
    w = max(t.width for t in tiles[:2])
    w = max(w, sum(t.width + 16 for t in tiles[2:]))
    h = tiles[0].height + tiles[1].height + 140 + 40
    canvas = Image.new('RGBA', (w + 40, h), (211, 117, 142, 255))
    canvas.alpha_composite(tiles[0], (20, 20))
    canvas.alpha_composite(tiles[1], (20, 30 + tiles[0].height))
    x = 20
    for t in tiles[2:]:
        canvas.alpha_composite(t, (x, 50 + tiles[0].height + tiles[1].height))
        x += t.width + 16
    canvas.convert('RGB').save(out)
    print('wrote', os.path.abspath(out))
