"""blocky-3d-shorts / grade_ab.py: try colour grades on a built scene without rebuilding it.

Runs inside Blender on a project's work/scene.blend:

    blender -b projects/NAME/work/scene.blend -P tools/grade_ab.py -- --out projects/NAME/grade_ab --frames 40,200,420
        --variants '{"base": {}, "punchy": {"look": "AgX - Punchy"}, "sat14": {"saturation": 1.4, "world": 0.35}}'

Each variant overrides the spec "grade" keys (look, saturation, world, fill, rim) on the open scene and renders the
frames at 40 % with 8 samples to OUT/<variant>/f####.png. Measure them with
    python tools/colorcheck.py --project projects/NAME --dir grade_ab/<variant>
then put the winner in shared/beats.py DEFAULT_SPEC["grade"] (and a line in LESSONS.md).
"""
import json
import os
import sys

import bpy

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None):
    if '--' + name in ARGV:
        return ARGV[ARGV.index('--' + name) + 1]
    return default


def apply(sc, g, base):
    if 'look' in g:
        sc.view_settings.look = g['look']
    nt = sc.node_tree
    hs = next((n for n in nt.nodes if n.bl_idname == 'CompositorNodeHueSat'), None)
    if 'saturation' in g:
        if hs is None:                                 # scene built with saturation 1.0: insert the node
            gl = next(n for n in nt.nodes if n.bl_idname == 'CompositorNodeGlare')
            co = next(n for n in nt.nodes if n.bl_idname == 'CompositorNodeComposite')
            hs = nt.nodes.new('CompositorNodeHueSat')
            nt.links.new(gl.outputs['Image'], hs.inputs['Image'])
            nt.links.new(hs.outputs['Image'], co.inputs['Image'])
        if 'Saturation' in hs.inputs:
            hs.inputs['Saturation'].default_value = g['saturation']
        else:
            hs.color_saturation = g['saturation']
    w = sc.world.node_tree.nodes['Background']
    if 'world' in g:
        w.inputs[1].default_value = g['world']
    for name, k in (('fill', 'fill'), ('rim', 'rim')):
        if k in g and name in bpy.data.lights:
            bpy.data.lights[name].energy = base[name] * g[k]


def main():
    sc = bpy.context.scene
    out = os.path.abspath(arg('out', 'grade_ab'))
    frames = [int(x) for x in arg('frames', '40').split(',')]
    variants = json.loads(arg('variants', '{"base": {}}'))
    pct, samples = int(arg('pct', '40')), int(arg('samples', '8'))
    sc.render.resolution_percentage = pct
    try:
        sc.eevee.taa_render_samples = samples
    except AttributeError:
        pass
    base = {n: bpy.data.lights[n].energy for n in ('fill', 'rim') if n in bpy.data.lights}
    look0 = sc.view_settings.look
    for vname, g in variants.items():
        sc.view_settings.look = look0
        for n, e in base.items():
            bpy.data.lights[n].energy = e
        apply(sc, g, base)
        d = os.path.join(out, vname)
        os.makedirs(d, exist_ok=True)
        for f in frames:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(d, f'f{f:04d}.png')
            bpy.ops.render.render(write_still=True)
            print(f'GRADE {vname} f{f}', flush=True)


main()
