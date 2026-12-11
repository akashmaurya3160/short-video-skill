"""Preview the painted skins of a spec without Blender: each part's net, plus a flat front view.

    python tools/skinsheet.py projects/NAME/spec.json [--out skins.png]

The front view puts every part's front face where it sits on the character (no face rig: that is geometry),
at 8x so the half-pixel details read. Judge colours and detail here, light and shape on a render.
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender'))
import skins as SK  # noqa: E402

# (part name, dims px, painter args, front-view position (x, z) of the face's top-left, in px)
def parts(pal, kind):
    hero = kind == 'hero'
    sl = 4 if hero else 6
    p = [
        ('head', (8, 8, 8), SK.skin(pal, kind, 'head', pal.get('hair') if hero else None), (4, 32)),
        ('torso', (8, 4, 12), SK.cloth(pal, 'shirt' if hero else 'robe', 'torso', kind=kind), (4, 24)),
        ('sleeveR', (4.1, 4.1, sl + 0.05), SK.cloth(pal, 'shirt' if hero else 'robe', 'sleeve', kind=kind), (0, 24)),
        ('sleeveL', (4.1, 4.1, sl + 0.05), SK.cloth(pal, 'shirt' if hero else 'robe', 'sleeve', kind=kind), (12, 24)),
        ('handR', (4, 4, 12 - sl), SK.skin(pal, kind, 'hand'), (0, 24 - sl)),
        ('handL', (4, 4, 12 - sl), SK.skin(pal, kind, 'hand'), (12, 24 - sl)),
        ('legR', (4, 4, 10.5), SK.cloth(pal, 'pants', 'leg', 'R', kind), (4, 12)),
        ('legL', (4, 4, 10.5), SK.cloth(pal, 'pants', 'leg', 'L', kind), (8, 12)),
        ('shoeR', (4.1, 4.1, 1.5), SK.shoe(pal, kind), (4, 1.5)),
        ('shoeL', (4.1, 4.1, 1.5), SK.shoe(pal, kind), (8, 1.5)),
    ]
    if not hero:
        p.insert(2, ('robe', (8.6, 4.6, 7.4), SK.cloth(pal, 'robe', 'robe', kind=kind), (3.7, 12.4)))
    return p


def front_view(pal, kind, seed=3):
    W, H, S = 16, 34, SK.RES
    img = np.ones((int(H * S), int(W * S), 3), np.float32) * 0.85
    for i, (name, dims, paint, (x, z)) in enumerate(parts(pal, kind)):
        X, Y, Z = dims
        f = SK.Face('yn', X, Z, np.zeros(3, np.float32), np.random.default_rng(seed + i))
        paint(f)
        r0, c0 = int(round((H - z) * S)), int(round(x * S))
        hh, ww = f.img.shape[:2]
        img[r0:r0 + hh, c0:c0 + ww] = f.img[:img.shape[0] - r0, :img.shape[1] - c0]
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('--out')
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding='utf-8'))
    tiles = []
    for kind in ('hero', 'enemy'):
        fv = front_view(spec[kind], kind)
        tiles.append(Image.fromarray((fv * 255).astype(np.uint8)).resize((fv.shape[1] * 3, fv.shape[0] * 3), Image.NEAREST))
        for name, dims, paint, _ in parts(spec[kind], kind)[:2]:
            n, _ = SK.net(dims, paint, seed=5)
            tiles.append(Image.fromarray((n * 255).astype(np.uint8)).resize((n.shape[1] * 3, n.shape[0] * 3), Image.NEAREST))
    W = sum(t.width for t in tiles) + 20 * len(tiles)
    H = max(t.height for t in tiles)
    sheet = Image.new('RGB', (W, H), (40, 40, 46))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width + 20
    out = a.out or os.path.join(os.path.dirname(a.spec), 'skins.png')
    sheet.save(out)
    print('SKINS', out)


if __name__ == '__main__':
    main()
