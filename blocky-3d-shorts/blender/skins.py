"""blocky-3d-shorts / skins.py

Every character texture painted in code: our own skins, never a game skin. Pure numpy (no Blender), so a
skin can be previewed as a PNG (tools/skinsheet.py) before a build.

A box part (head, torso, sleeve, leg...) gets one image, its "net": the four sides in a row (front, +x side,
back, -x side) and the top and bottom below them, with a one-pixel gutter. RES texels per character pixel
(4), so a face detail can be half a pixel wide while the base still reads as blocky pixels.

What the references taught (2026-12-09 audit, `projects/_versus/faces_closeup.jpg`): their heads are plain
cubes like ours; the look is the art on them. Skin is smooth with a soft top-to-bottom shade, cloth has
folds, seams, hems and a belt, hair has strands and a darker underside, the enemy is weathered in many
shades. Faces are separate geometry (build_scene.face_rig), not painted, so they can move.
"""
import numpy as np

RES = 4          # texels per character pixel
GUTTER = 1       # px between faces in a net


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    return a * (1 - t) + b * t


def to_linear(img):
    """sRGB 0-1 -> linear, for Blender images stored as data."""
    return np.where(img <= 0.04045, img / 12.92, ((img + 0.055) / 1.055) ** 2.4).astype(np.float32)


def upx(a):
    """Per-pixel array (h, w) -> texels (h*RES, w*RES)."""
    return np.repeat(np.repeat(a, RES, 0), RES, 1)


def soft_noise(rng, h, w, scale_px=3.0):
    """Smooth blotches (texel grid), mean 0, about -1..1."""
    gh, gw = max(2, int(h / scale_px) + 2), max(2, int(w / scale_px) + 2)
    g = rng.random((gh, gw)).astype(np.float32) * 2 - 1
    ys = np.linspace(0, gh - 1.001, h * RES)
    xs = np.linspace(0, gw - 1.001, w * RES)
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0] * (1 - fx) + g[y0][:, x0 + 1] * fx
    b = g[y0 + 1][:, x0] * (1 - fx) + g[y0 + 1][:, x0 + 1] * fx
    return a * (1 - fy) + b * fy


class Face:
    """One side of a box, being painted: img is (h*RES, w*RES, 3) sRGB, rows top to bottom."""

    def __init__(self, name, w, h, color, rng):
        self.name, self.w, self.h, self.rng = name, w, h, rng
        self.img = np.ones((int(round(h * RES)), int(round(w * RES)), 3), np.float32) * color

    # --- whole-face passes
    def mottle(self, var):
        """Blocky per-pixel shade, the base of every skin."""
        hp, wp = int(np.ceil(self.h)), int(np.ceil(self.w))
        k = 1 + var * (self.rng.random((hp, wp)).astype(np.float32) * 2 - 1)
        self.img *= upx(k)[:self.img.shape[0], :self.img.shape[1], None]
        return self

    def blotch(self, other, amount, scale_px=2.5):
        n = np.clip(soft_noise(self.rng, int(np.ceil(self.h)), int(np.ceil(self.w)), scale_px), 0, 1)
        n = n[:self.img.shape[0], :self.img.shape[1], None]
        self.img = mix(self.img, other, n * amount)
        return self

    def vgrad(self, top=1.03, bottom=0.95):
        t = np.linspace(0, 1, self.img.shape[0])[:, None, None]
        self.img *= top * (1 - t) + bottom * t
        return self

    def edge(self, k=0.06, px=0.5):
        """Darker rim: reads as a softened, light-catching edge once lit."""
        h, w = self.img.shape[:2]
        n = max(1, int(px * RES))
        yy = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]
        xx = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
        d = np.minimum(np.minimum(yy, xx), n) / n
        self.img *= (1 - k * (1 - d))[..., None]
        return self

    def streaks(self, var=0.1, width_px=0.5, axis=1, soft=False):
        """Column (axis=1) or row (axis=0) brightness: hair strands, cloth weave, folds."""
        n = self.img.shape[axis]
        step = max(1, int(width_px * RES))
        k = np.repeat(1 + var * (self.rng.random(n // step + 1).astype(np.float32) * 2 - 1), step)[:n]
        if soft:
            k = np.convolve(np.pad(k, 3, mode='edge'), np.ones(7) / 7, mode='valid')[:n]
        self.img *= (k[None, :, None] if axis == 1 else k[:, None, None])
        return self

    # --- details, in character pixels from the face's top-left corner
    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        r0, r1 = int(round(y0 * RES)), int(round(y1 * RES))
        c0, c1 = int(round(x0 * RES)), int(round(x1 * RES))
        r0, c0 = max(r0, 0), max(c0, 0)
        if r1 > r0 and c1 > c0:
            self.img[r0:r1, c0:c1] = mix(self.img[r0:r1, c0:c1], color, alpha)
        return self

    def shade_rect(self, x0, y0, x1, y1, k):
        r0, r1 = max(int(round(y0 * RES)), 0), int(round(y1 * RES))
        c0, c1 = max(int(round(x0 * RES)), 0), int(round(x1 * RES))
        self.img[r0:r1, c0:c1] *= k
        return self

    def hline(self, y, color, x0=0.0, x1=None, t=0.25, alpha=1.0):
        return self.rect(x0, y, self.w if x1 is None else x1, y + t, color, alpha)

    def vline(self, x, color, y0=0.0, y1=None, t=0.25, alpha=1.0):
        return self.rect(x, y0, x + t, self.h if y1 is None else y1, color, alpha)

    def dashes(self, y, color, x0, x1, on=0.5, off=0.5, t=0.25):
        x = x0
        while x < x1:
            self.rect(x, y, min(x + on, x1), y + t, color)
            x += on + off
        return self


# face names: yn front (-y), xp (+x side), yp back, xn (-x side), zp top, zn bottom
SIDES = ('yn', 'xp', 'yp', 'xn')


def face_size(face, X, Y, Z):
    return {'yn': (X, Z), 'yp': (X, Z), 'xp': (Y, Z), 'xn': (Y, Z), 'zp': (X, Y), 'zn': (X, Y)}[face]


def net(dims, paint, seed=0):
    """Paint all six faces of a box (X wide, Y deep, Z tall, in px) into one image.
    paint(face: Face) draws on face.img in place. Returns (image sRGB (H, W, 3), uv rects {face: (u0, v0, u1, v1)})
    with v measured from the bottom, as Blender wants."""
    X, Y, Z = dims
    rng = np.random.default_rng(seed)
    g = GUTTER * RES                                   # all layout in whole texels, so odd sizes (0.65 px) fit
    tx = lambda v: max(1, int(round(v * RES)))          # noqa: E731
    Xt, Yt, Zt = tx(X), tx(Y), tx(Z)
    widths = {'yn': Xt, 'xp': Yt, 'yp': Xt, 'xn': Yt}
    Wt = 2 * (Xt + Yt) + 5 * g
    Ht = Zt + Yt + 3 * g
    out = np.zeros((Ht, Wt, 3), np.float32)
    place, x = {}, g
    for f in SIDES:
        place[f] = (x, g)
        x += widths[f] + g
    place['zp'] = (g, Zt + 2 * g)
    place['zn'] = (Xt + 2 * g, Zt + 2 * g)
    uv = {}
    for f, (c0, r0) in place.items():
        w, h = face_size(f, X, Y, Z)
        fc = Face(f, w, h, np.zeros(3, np.float32), rng)
        paint(fc)
        hh, ww = fc.img.shape[:2]
        out[r0:r0 + hh, c0:c0 + ww] = fc.img
        # gutter: repeat the edge texels so the Closest filter never samples black at a seam
        out[max(r0 - 2, 0):r0, c0:c0 + ww] = fc.img[:1]
        out[r0 + hh:r0 + hh + 2, c0:c0 + ww] = fc.img[-1:]
        out[r0:r0 + hh, max(c0 - 2, 0):c0] = fc.img[:, :1]
        out[r0:r0 + hh, c0 + ww:c0 + ww + 2] = fc.img[:, -1:]
        uv[f] = (c0 / Wt, 1 - (r0 + hh) / Ht, (c0 + ww) / Wt, 1 - r0 / Ht)
    return np.clip(out, 0, 1), uv


# ============================================================== painters (one per kind of part)
# Each returns paint(face). pal holds hex colours; extra arguments say which part it is.


def skin(pal, kind='hero', part='head', hair=None):
    base = rgb(pal['skin'])
    dark = rgb(pal.get('skin_dark', pal['skin'])) if kind == 'enemy' else base * 0.82
    hair_c = rgb(hair) if hair else None

    def paint(f):
        f.img[:] = base
        if kind == 'enemy':                     # weathered: many shades, darker blotches
            f.mottle(0.06).blotch(dark, 0.45, 2.2).blotch(base * 1.12, 0.25, 1.6)
        else:                                   # smooth, like the references' skin
            f.mottle(0.022).blotch(base * 0.93, 0.25, 3.0)
        if part == 'head' and hair_c is not None:   # hair under the 3D hair pieces, so no skin shows at a seam
            hc = Face(f.name, f.w, f.h, hair_c, f.rng)
            hc.streaks(0.12, 0.5)
            m = np.zeros(f.img.shape[:2], bool)
            R = RES
            if f.name == 'zp':
                m[:] = True
            elif f.name == 'yp':
                m[:int(6.5 * R)] = True
            elif f.name in ('xp', 'xn'):
                cols = slice(int(1.0 * R), None) if f.name == 'xp' else slice(None, int(7.0 * R))
                m[:int(4.0 * R), cols] = True
                m[:int(2.0 * R)] = True
            elif f.name == 'yn':
                m[:int(1.4 * R)] = True
            f.img[m] = hc.img[m]
        if part == 'hand' and f.name == 'zn':
            f.img *= 0.85
        f.vgrad(1.03, 0.95).edge(0.05)
    return paint


def hair(pal, piece='top'):
    """Strands in half-pixel columns, lighter on top, a jagged lower edge on the front of the fringe piece."""
    base = rgb(pal['hair'])

    def paint(f):
        f.img[:] = base
        f.mottle(0.05)
        f.streaks(0.16, 0.5, axis=1)
        f.streaks(0.06, 0.25, axis=1)
        if f.name == 'zp':
            f.img *= 1.08                       # the top catches the light
        else:
            f.vgrad(1.08, 0.9)
        if piece == 'fringe' and f.name in SIDES:   # strand tips: a few half-pixel columns end a little darker
            for c in range(int(f.w * 2)):
                if f.rng.random() < 0.45:
                    f.shade_rect(c * 0.5, f.h - f.rng.uniform(0.25, 0.6), c * 0.5 + 0.5, f.h, 0.78)
        f.edge(0.05, 0.3)
    return paint


def cloth(pal, key='shirt', part='torso', side=None, kind='hero'):
    """Shirt, robe, sleeves and pants: weave, folds, hems, seams, a collar, a belt."""
    base = rgb(pal[key])
    dk, lt = base * 0.72, np.minimum(base * 1.25 + 0.04, 1)
    robe = kind == 'enemy'

    def paint(f):
        f.img[:] = base
        f.mottle(0.06 if robe else 0.035)
        f.streaks(0.05 if robe else 0.03, 0.25, axis=1)
        if robe:
            f.blotch(dk, 0.3, 2.0)
        if f.name in SIDES:
            f.streaks(0.07, 1.0, axis=1, soft=True)   # long soft folds
        if part == 'torso' and f.name in SIDES:
            f.hline(f.h - 0.75, dk, t=0.75)            # hem
            f.dashes(f.h - 1.0, lt, 0.2, f.w - 0.2, 0.4, 0.35, 0.18)
            if f.name == 'yn':
                if robe:                               # rope belt with a knot, low on the robe's torso
                    rope = rgb('#C9A86A')
                    f.hline(f.h - 1.9, rope, t=0.6)
                    f.dashes(f.h - 1.9, rope * 0.7, 0, f.w, 0.25, 0.35, 0.6)
                    f.rect(f.w / 2 - 0.6, f.h - 2.2, f.w / 2 + 0.6, f.h - 1.0, rope * 0.9)
                    f.rect(f.w / 2 - 0.3, f.h - 1.0, f.w / 2 - 0.05, f.h + 0.2, rope * 0.85)
                    f.rect(f.w / 2 + 0.1, f.h - 1.0, f.w / 2 + 0.35, f.h - 0.1, rope * 0.8)
                    # a patch, stitched on
                    px, py = 1.2, 3.0
                    f.rect(px, py, px + 2.0, py + 1.8, mix(base, rgb('#B08A50'), 0.45))
                    for yy in (py, py + 1.6):
                        f.dashes(yy, dk * 0.8, px, px + 2.0, 0.3, 0.2, 0.18)
                else:                                  # round collar, a chest pocket
                    f.rect(f.w / 2 - 1.6, 0, f.w / 2 + 1.6, 0.6, dk)
                    f.rect(f.w / 2 - 1.0, 0, f.w / 2 + 1.0, 0.9, rgb(pal.get('skin', '#C68A62')))
                    f.rect(f.w / 2 - 1.2, 0.9, f.w / 2 + 1.2, 1.15, dk)
                    f.rect(f.w - 3.2, 2.6, f.w - 1.2, 4.4, base * 0.9)
                    f.hline(2.6, dk, f.w - 3.2, f.w - 1.2, 0.25)
                    f.vline(f.w - 3.2, dk, 2.6, 4.4, 0.18)
                    f.vline(f.w - 1.38, dk, 2.6, 4.4, 0.18)
                    f.hline(4.25, dk, f.w - 3.2, f.w - 1.2, 0.18)
            if f.name in ('xp', 'xn'):
                f.vline(f.w / 2 - 0.1, dk, 0, f.h, 0.2, 0.5)   # side seam
        if part == 'robe' and f.name in SIDES:         # tattered hem: ragged darker teeth
            for c in range(int(f.w * 2)):
                d = f.rng.uniform(0.4, 1.6)
                f.rect(c * 0.5, f.h - d, c * 0.5 + 0.5, f.h, dk * f.rng.uniform(0.6, 0.85))
            f.streaks(0.1, 0.75, axis=1, soft=True)
        if part == 'sleeve' and f.name in SIDES:
            f.hline(f.h - 0.7, dk, t=0.7)              # cuff
            f.hline(f.h - 0.95, lt, t=0.15, alpha=0.5)
        if part == 'sleeve' and f.name == 'zp':
            f.img *= 1.06
        if part == 'leg' and f.name in SIDES:
            belt = rgb('#2B2019') if not robe else dk
            if not robe:
                f.hline(0, belt, t=1.0)                # belt
                f.hline(0.12, belt * 1.6, t=0.12, alpha=0.6)
                if f.name == 'yn':
                    inner = (0, 0.9) if side == 'L' else (f.w - 0.9, f.w)
                    gold = rgb('#D8B04A')
                    f.rect(inner[0], 0.05, inner[1], 0.95, gold)
                    f.rect(inner[0] + 0.25 if side == 'L' else inner[0], 0.3,
                           inner[1] if side == 'L' else inner[1] - 0.25, 0.7, gold * 0.55)
                    f.vline(f.w / 2 - 0.1, dk, 1.2, f.h - 0.6, 0.2, 0.7)   # crease
                    f.rect(0.3 if side == 'R' else f.w - 1.5, 1.4, 1.5 if side == 'R' else f.w - 0.3, 1.65, dk)  # pocket
            f.hline(f.h - 0.6, dk, t=0.6)              # cuff
        f.vgrad(1.03, 0.94).edge(0.06 if part != 'robe' else 0.04)
    return paint


def shoe(pal, kind='hero'):
    if kind == 'enemy':                                # bare feet: skin with toe lines
        base = rgb(pal['skin'])
        dark = rgb(pal.get('skin_dark', pal['skin']))

        def paint(f):
            f.img[:] = base
            f.mottle(0.06).blotch(dark, 0.4, 1.5)
            if f.name == 'yn':
                for x in (1.0, 2.0, 3.0):
                    f.vline(x, dark * 0.8, f.h - 0.9, f.h, 0.18)
            f.edge(0.08)
        return paint
    base = rgb(pal.get('shoes', '#3A3A3A'))

    def paint(f):
        f.img[:] = base
        f.mottle(0.04)
        if f.name in SIDES:
            f.hline(f.h - 0.45, rgb('#E6E2DA'), t=0.45)    # sole
            f.hline(f.h - 0.6, base * 0.6, t=0.15)
            if f.name == 'yn':
                for x in (1.2, 2.1):
                    f.rect(x, 0.15, x + 0.6, 0.35, rgb('#EDEDED'))   # laces
        if f.name == 'zp':
            f.img *= 1.15
        f.edge(0.08)
    return paint
