"""blocky-3d-shorts / motion_probe.py: how often is each character a statue? (no rendering, about a minute)

    blender -b work/scene.blend -P motion_probe.py -- [--thr 1.0] [--csv out.csv]

Run it with `python tools/make.py motion NAME`. Every frame, the corners of every visible mesh of the hero and
of the enemy (armour and gun included) are projected through the camera into 1080 x 1920 pixels. A frame is
"still" for a character when its corners moved less than --thr pixels on average since the frame before.

Calibrated 2026-12-09 against `versus.py motion` on rendered previews (luminance change < 0.6 % in the
character band). At 1.0 px, before the life layer, the probe gave the hero 75 % still on tank-test (render:
69 %) and 69 % on phone (render: 65 %), so the hero's numbers match the renders within about 5 points. The
enemy reads 20-30 points livelier than its render (59 % vs 78 %, 49 % vs 69 %): its legs sway with the hips and
it is counted while it flies off screen, so aim lower for the enemy. Targets: hero <= 35 %, enemy <= 35 %, no
still stretch over about 1 s. The references measure 16-44 % (hero) and 29-72 % (enemy). Prints per tier and
overall, and the longest still stretch, which is what a viewer notices.
"""
import argparse
import os
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--thr', type=float, default=1.0)
ap.add_argument('--csv')
ap.add_argument('--tiers', default='', help='comma-separated tier start frames, for the per-tier table')
a = ap.parse_args(argv)

sc = bpy.context.scene
cam = sc.camera
W, H = 1080, 1920


def chain_root(ob):
    while ob.parent is not None:
        ob = ob.parent
    return ob


rigs = {'hero': [], 'enemy': []}
for ob in bpy.data.objects:
    top = chain_root(ob).name
    if top in rigs and ob.type == 'MESH':
        rigs[top].append(ob)
keep = set(o for v in rigs.values() for o in v)
for ob in bpy.data.objects:
    p, ancestors = ob, set()
    while p is not None:
        ancestors.add(p)
        p = p.parent
    if ob is cam or ancestors & keep or chain_root(ob).name in rigs:
        continue
    # effects, studio and lights cost evaluation time and are not what we measure
    if ob.type in ('MESH', 'META', 'CURVE', 'FONT', 'EMPTY', 'LIGHT'):
        ob.animation_data_clear()
        ob.hide_viewport = True

corners = {k: [(ob, [Vector(c) for c in ob.bound_box]) for ob in obs] for k, obs in rigs.items()}
f0, f1 = sc.frame_start, sc.frame_end
prev = {k: None for k in rigs}
moves = {k: [] for k in rigs}
for f in range(f0, f1 + 1):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for k, items in corners.items():
        pts = {}
        for ob, cs in items:
            ev = ob.evaluated_get(dg)
            if ob.hide_render:                    # windows key the original; evaluated copies say nothing
                continue
            mw = ev.matrix_world
            for i, c in enumerate(cs):
                v = world_to_camera_view(sc, cam, mw @ c)
                if v.z > 0 and -0.2 < v.x < 1.2 and -0.2 < v.y < 1.2:
                    pts[(ob.name, i)] = (v.x * W, v.y * H)
        if prev[k] is None:
            moves[k].append(0.0)
        else:
            common = [key for key in pts if key in prev[k]]
            if common:
                d = [np.hypot(pts[q][0] - prev[k][q][0], pts[q][1] - prev[k][q][1]) for q in common]
                moves[k].append(float(np.mean(d)))
            else:
                moves[k].append(0.0)
        prev[k] = pts

fps = sc.render.fps
M = {k: np.array(v) for k, v in moves.items()}
starts = [int(s) for s in a.tiers.split(',') if s.strip()] or [f0]
bounds = starts + [f1 + 1]


def longest(still):
    best = run = 0
    for s in still:
        run = run + 1 if s else 0
        best = max(best, run)
    return best / fps


print(f'MOTION threshold {a.thr} px   (refs: hero 16-44 % still, enemy 29-72 %; ours before the fix 65-77 / 69-91)')
print(f"MOTION {'part':8s} {'hero still':>10s} {'enemy still':>11s} {'hero longest':>12s} {'enemy longest':>13s} "
      f"{'hero mean px':>12s} {'enemy mean px':>13s}")
for i in range(len(bounds) - 1):
    a0, a1 = bounds[i] - f0, bounds[i + 1] - f0
    h, e = M['hero'][a0:a1], M['enemy'][a0:a1]
    print(f'MOTION tier {i + 1:<3d} {np.mean(h < a.thr) * 100:9.0f}% {np.mean(e < a.thr) * 100:10.0f}% '
          f'{longest(h < a.thr):11.1f}s {longest(e < a.thr):12.1f}s {h.mean():12.2f} {e.mean():13.2f}')
h, e = M['hero'], M['enemy']
print(f'MOTION {"all":8s} {np.mean(h < a.thr) * 100:9.0f}% {np.mean(e < a.thr) * 100:10.0f}% '
      f'{longest(h < a.thr):11.1f}s {longest(e < a.thr):12.1f}s {h.mean():12.2f} {e.mean():13.2f}')
if a.csv:
    os.makedirs(os.path.dirname(os.path.abspath(a.csv)), exist_ok=True)
    with open(a.csv, 'w') as fh:
        fh.write('frame,hero_px,enemy_px\n')
        for i in range(len(h)):
            fh.write(f'{f0 + i},{h[i]:.3f},{e[i]:.3f}\n')
    print(f'MOTION csv {a.csv}')
