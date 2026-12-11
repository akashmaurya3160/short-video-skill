"""blocky-3d-shorts / render.py: render frames from the built .blend, resumable.

    blender -b work/scene.blend -P render.py -- --out frames_raw --range 0:592
    blender -b work/scene.blend -P render.py -- --out stills --frames 3,54,105 --pct 50 --samples 8

Each frame is written to a temp file and renamed, so a stopped render never leaves a broken frame;
with --resume, frames that already exist are skipped. (Pattern from mg-styles-15 render.py.)
"""
import os
import sys
import time

import bpy

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None):
    flag = '--' + name
    if flag in argv:
        i = argv.index(flag)
        return argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith('--') else True
    return default


sc = bpy.context.scene
out = os.path.abspath(arg('out', 'frames_raw'))
os.makedirs(out, exist_ok=True)
if arg('range'):
    a, b = (int(x) for x in arg('range').split(':'))
    frames = list(range(a, b + 1))
elif arg('frames'):
    frames = [int(x) for x in arg('frames').split(',') if x != '']
else:
    frames = list(range(sc.frame_start, sc.frame_end + 1))
sc.render.resolution_percentage = int(arg('pct', 100))
if arg('samples'):
    if sc.render.engine == 'CYCLES':
        sc.cycles.samples = int(arg('samples'))
    else:
        sc.eevee.taa_render_samples = int(arg('samples'))
if arg('nomb'):
    sc.render.use_motion_blur = False
mb = sc.render.use_motion_blur
cuts = set(sc.get('cut_frames') or ())
resume = bool(arg('resume'))
print(f'RENDER {len(frames)} frames -> {out} ({sc.render.engine}, {sc.render.resolution_percentage}%)', flush=True)
t_all = time.time()
for f in frames:
    path = os.path.join(out, f'f{f:04d}.png')
    if resume and os.path.exists(path):
        continue
    t0 = time.time()
    sc.render.use_motion_blur = False if f in cuts else mb
    sc.frame_set(f)
    sc.render.filepath = path + '.tmp.png'
    bpy.ops.render.render(write_still=True)
    os.replace(path + '.tmp.png', path)
    print(f'FRAME {f} {time.time() - t0:.1f}s', flush=True)
sc.render.use_motion_blur = mb
print(f'DONE {time.time() - t_all:.0f}s', flush=True)
