"""blocky-3d-shorts / build_scene.py

Builds a whole "armor test" short in Blender from code: pink studio backdrop, locked 50 mm camera,
two blocky characters (our own designs, drawn in code), detailed armor sets, guns, every keyframe
and every effect. Nothing is downloaded and no game assets are used.

    blender -b --factory-startup -P build_scene.py -- --spec spec.json --blend work/scene.blend

Timing comes from shared/beats.py (measured from the reference). Written and tested on Blender 4.2 LTS.
Patterns borrowed (rewritten here): curved studio backdrop, chrome material and area-light rig from
mg-styles-15 demos/04-3d-render; split build/render + resumable frames from ricksclips-style blender/.
"""
import bpy
import bmesh
import math
import os
import random
import time
import sys
import zlib

import numpy as np
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', 'shared')))
import beats as BT  # noqa: E402
import style as ST  # noqa: E402
import palette as PAL  # noqa: E402
sys.path.insert(0, HERE)
import skins as SK  # noqa: E402

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None):
    flag = '--' + name
    if flag in ARGV:
        i = ARGV.index(flag)
        return ARGV[i + 1] if i + 1 < len(ARGV) and not ARGV[i + 1].startswith('--') else True
    return default


SPEC = BT.load_spec(arg('spec'))
GRADE = dict(BT.DEFAULT_SPEC['grade'], **SPEC.get('grade', {}))   # look, saturation, world, fill, rim
BLEND = os.path.abspath(arg('blend', 'scene.blend'))
FPS = int(SPEC['fps'])
TIERS = BT.tiers(SPEC)
TOTAL = BT.total(SPEC)
END = int(round(TOTAL * FPS))
RND = random.Random(SPEC.get('seed', 7))
PX = 1.8 / 32.0            # one character pixel: a 32 px tall character is 1.8 m
# spec "gore": false makes the cartoon cut (armor-test-studio ships no blood, for ad-safe channels): no blood
# pools, streams or red flecks, scorch holes instead of wounds, dizzy stars, and the launch ending, not "apart"
GORE = SPEC.get('gore', True) is not False
D = math.radians
CAM_LOC = Vector((0.0, -6.2, 1.36))   # measured: characters ~42 % of frame height, feet at ~78 %


def F(t):
    return int(round(t * FPS))


sc = bpy.context.scene
for _ob in list(bpy.data.objects):
    bpy.data.objects.remove(_ob, do_unlink=True)
COL = sc.collection

# ============================================================== colour + node helpers


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def col(h, a=1.0):
    h = h.lstrip('#')
    return (_lin(int(h[0:2], 16) / 255), _lin(int(h[2:4], 16) / 255), _lin(int(h[4:6], 16) / 255), a)


def hx_rgb(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]


def rgb_hx(c):
    return '#' + ''.join('%02X' % max(0, min(255, int(round(v * 255)))) for v in c)


def hmix(a, b, t):
    """Mix two hex colours in display space: t=0 gives a, t=1 gives b."""
    return rgb_hx([x + (y - x) * t for x, y in zip(hx_rgb(a), hx_rgb(b))])


def hdark(h, k):
    return hmix(h, '#000000', k)


def hlight(h, k):
    return hmix(h, '#FFFFFF', k)


# Everything that should take the studio's colour (world, chrome reflection, rim light) registers here as
# (owner, data path, fn(backdrop) -> hex or rgb). tier_backdrops() keys them all when a tier switches studio,
# so a blue studio is reflected blue in the chrome, never the old pink.
TONED = []


def toned_ramp(ramp, stops):
    """Fill a ColorRamp from ((position, fn(backdrop) -> hex), ...) and register every stop in TONED.
    Elements are fetched only after all are added: adding one reallocates the array, so a reference
    taken earlier would point at the wrong stop."""
    els = ramp.color_ramp.elements
    els[0].position, els[1].position = stops[0][0], stops[-1][0]
    for pos, _ in stops[1:-1]:
        els.new(pos)
    for i, (_, fn) in enumerate(stops):
        els[i].color = col(fn(SPEC['backdrop']))
        TONED.append((els[i], 'color', lambda b, fn=fn: col(fn(b))))


def N(nt, kind):
    return nt.nodes.new(kind)


def feed(nt, sock, val):
    if isinstance(val, bpy.types.NodeSocket):
        nt.links.new(val, sock)
    else:
        sock.default_value = val


def sock(node, ident, outputs=False):
    return next(s for s in (node.outputs if outputs else node.inputs) if s.identifier == ident)


def maprange(nt, src, a, b, c=0.0, d=1.0, smooth=False):
    m = N(nt, 'ShaderNodeMapRange')
    m.clamp = True
    if smooth:
        m.interpolation_type = 'SMOOTHSTEP'
    feed(nt, m.inputs['Value'], src)
    m.inputs['From Min'].default_value, m.inputs['From Max'].default_value = a, b
    m.inputs['To Min'].default_value, m.inputs['To Max'].default_value = c, d
    return m.outputs['Result']


def mth(nt, op, a, b=None):
    m = N(nt, 'ShaderNodeMath')
    m.operation = op
    feed(nt, m.inputs[0], a)
    if b is not None:
        feed(nt, m.inputs[1], b)
    return m.outputs[0]


def mixrgb(nt, fac, a, b, blend='MIX'):
    m = N(nt, 'ShaderNodeMix')
    m.data_type = 'RGBA'
    m.blend_type = blend
    feed(nt, sock(m, 'Factor_Float'), fac)
    feed(nt, sock(m, 'A_Color'), a)
    feed(nt, sock(m, 'B_Color'), b)
    return sock(m, 'Result_Color', True)


def obj_xyz(nt):
    tc = N(nt, 'ShaderNodeTexCoord')
    sp = N(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sp.inputs[0])
    return sp


def tex_xz(nt, img, x0, x1, z0, z1, closest=False):
    """Image mapped onto an object's local X (u) and Z (v): front-facing detail without UVs."""
    sp = obj_xyz(nt)
    cb = N(nt, 'ShaderNodeCombineXYZ')
    feed(nt, cb.inputs['X'], maprange(nt, sp.outputs['X'], x0, x1))
    feed(nt, cb.inputs['Y'], maprange(nt, sp.outputs['Z'], z0, z1))
    ti = N(nt, 'ShaderNodeTexImage')
    ti.image = img
    ti.interpolation = 'Closest' if closest else 'Linear'
    ti.extension = 'EXTEND'
    nt.links.new(cb.outputs[0], ti.inputs[0])
    return ti


def np_image(name, arr, non_color=True):
    """Blender image from a 2D numpy array (rows top->bottom), packed so the .blend keeps it."""
    a = np.asarray(arr, dtype=np.float32)
    if a.ndim == 2:
        a = np.dstack([a, a, a, np.ones_like(a)])
    h, w = a.shape[:2]
    # is_data must be set at creation: changing the colour space later regenerates (blanks) the pixels
    img = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True, is_data=non_color)
    img.pixels.foreach_set(a[::-1].ravel())
    img.pack()
    return img


def blur(a, n=2):
    for _ in range(n):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5.0
    return a

# ============================================================== materials


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes.get('Principled BSDF')


def blended(m):
    for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        try:
            setattr(m, attr, val)
            break
        except (AttributeError, TypeError):
            pass


def mat_basic(name, hexcol, rough=0.5, metal=0.0, coat=0.0):
    m, nt, b = new_mat(name)
    b.inputs['Base Color'].default_value = col(hexcol)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    return m


def mat_pixel(name, hexcol, var=0.08, rough=0.8):
    """Flat colour broken into character-sized pixels with a little random shade per pixel."""
    m, nt, b = new_mat(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    oi = N(nt, 'ShaderNodeObjectInfo')
    s1 = N(nt, 'ShaderNodeVectorMath')
    s1.operation = 'SCALE'
    nt.links.new(tc.outputs['Object'], s1.inputs[0])
    s1.inputs['Scale'].default_value = 1.0 / PX
    s2 = N(nt, 'ShaderNodeVectorMath')
    s2.operation = 'ADD'
    nt.links.new(s1.outputs['Vector'], s2.inputs[0])
    s2.inputs[1].default_value = (0.0137, 0.0137, 0.0137)     # keeps faces that sit on a pixel line stable
    fl = N(nt, 'ShaderNodeVectorMath')
    fl.operation = 'FLOOR'
    nt.links.new(s2.outputs['Vector'], fl.inputs[0])
    wn = N(nt, 'ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '4D'
    nt.links.new(fl.outputs['Vector'], wn.inputs['Vector'])
    feed(nt, wn.inputs['W'], mth(nt, 'MULTIPLY', oi.outputs['Random'], 97.0))
    vm = N(nt, 'ShaderNodeVectorMath')
    vm.operation = 'SCALE'
    vm.inputs[0].default_value = col(hexcol)[:3]
    feed(nt, vm.inputs['Scale'], maprange(nt, wn.outputs['Value'], 0, 1, 1 - var, 1 + var))
    nt.links.new(vm.outputs['Vector'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.3
    return m


def mat_face(name, rows, pal):
    h, w = len(rows), len(rows[0])
    arr = np.zeros((h, w, 4), np.float32)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            arr[y, x] = col(pal[ch])
    img = np_image(name + '_img', arr, non_color=True)   # values are already linear: no conversion
    m, nt, b = new_mat(name)
    ti = N(nt, 'ShaderNodeTexImage')
    ti.image = img
    ti.interpolation = 'Closest'
    uv = N(nt, 'ShaderNodeTexCoord')
    nt.links.new(uv.outputs['UV'], ti.inputs[0])
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8
    b.inputs['Specular IOR Level'].default_value = 0.3
    return m


IMG_CACHE = {}


def cached_image(name, fn):
    """One packed image per pattern, shared by every material that uses it."""
    if name not in IMG_CACHE:
        IMG_CACHE[name] = np_image(name, fn())
    return IMG_CACHE[name]


def box_tex(nt, img, scale, blend=0.3):
    """Image tiled over every face of an object (box projection on object coordinates): a front-only
    mapping smears into stripes on the sides and top."""
    tc = N(nt, 'ShaderNodeTexCoord')
    vm = N(nt, 'ShaderNodeVectorMath')
    vm.operation = 'SCALE'
    nt.links.new(tc.outputs['Object'], vm.inputs[0])
    vm.inputs['Scale'].default_value = scale
    ti = N(nt, 'ShaderNodeTexImage')
    ti.image = img
    ti.projection = 'BOX'
    ti.projection_blend = blend
    ti.extension = 'REPEAT'
    nt.links.new(vm.outputs['Vector'], ti.inputs['Vector'])
    return ti


def quilt_image(n=128):
    """2 x 2 tile of quilted diamonds. R = shading (dark in the stitched seams, full on the puffed middles),
    G = stitch dashes along the seams, B = puff height for the bump."""
    yy, xx = np.mgrid[0:n, 0:n] / n * 2.0
    a, b = xx + yy, xx - yy
    fa, fb = (a % 1.0) - 0.5, (b % 1.0) - 0.5
    puff = np.clip(np.cos(np.pi * fa) * np.cos(np.pi * fb), 0, 1) ** 0.55
    seam = np.maximum(np.abs(fa), np.abs(fb))
    along = np.where(np.abs(fa) > np.abs(fb), b, a)
    stitch = ((seam > 0.45) & (((along * 6.0) % 1.0) < 0.5)).astype(np.float32)
    shade = 0.42 + 0.58 * puff
    return np.dstack([shade, stitch, puff, np.ones_like(puff)]).astype(np.float32)


def mat_quilt(name, hexcol, seam_hex, period=2.4):
    """Quilted leather: puffed diamonds with stitched seams on every face. Returns (material, tint socket,
    glow socket): routines key the tint (burnt) and the glow (smoulder)."""
    m, nt, b = new_mat(name)
    ti = box_tex(nt, cached_image('quilt_tile', quilt_image), 1.0 / (2 * period * PX))
    sep = N(nt, 'ShaderNodeSeparateColor')
    nt.links.new(ti.outputs['Color'], sep.inputs['Color'])
    rgb = N(nt, 'ShaderNodeRGB')
    rgb.outputs[0].default_value = col(hexcol)
    shaded = mixrgb(nt, 1.0, rgb.outputs[0], sep.outputs['Red'], 'MULTIPLY')
    seamed = mixrgb(nt, mth(nt, 'MULTIPLY', maprange(nt, sep.outputs['Red'], 0.6, 0.42), 0.7), shaded, col(seam_hex))
    c = mixrgb(nt, mth(nt, 'MULTIPLY', sep.outputs['Green'], 0.75), seamed, col('#B48A62'))
    nt.links.new(c, b.inputs['Base Color'])
    bump = N(nt, 'ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.8
    bump.inputs['Distance'].default_value = 0.02
    nt.links.new(sep.outputs['Blue'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.58
    b.inputs['Emission Color'].default_value = col('#FFB060')
    b.inputs['Emission Strength'].default_value = 0.0
    return m, rgb.outputs[0], b.inputs['Emission Strength']


def mat_chain(name, hexcol, rough=0.3, env=0.55):
    """Chainmail: rings tiled over every face, dark gaps between the links, chrome on the rings."""
    m, nt, b = new_mat(name)
    ti = box_tex(nt, cached_image('chain_tile', chain_heightmap), 1.0 / (8 * PX), 0.2)
    ring = maprange(nt, ti.outputs['Color'], 0.05, 0.35, smooth=True)
    metal = chrome_color(nt, col(hexcol), env)
    nt.links.new(mixrgb(nt, ring, col('#5A5E66'), metal), b.inputs['Base Color'])   # dark gaps read as black mail
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = max(rough, 0.12)
    bn = N(nt, 'ShaderNodeBump')
    bn.inputs['Strength'].default_value = 0.9
    bn.inputs['Distance'].default_value = 0.02
    nt.links.new(ti.outputs['Color'], bn.inputs['Height'])
    nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])
    return m


def mat_cloth(name, hexcol, rough=0.55, sheen=0.6):
    m, nt, b = new_mat(name)
    b.inputs['Base Color'].default_value = col(hexcol)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen
    return m


def chrome_color(nt, base_out, env=1.0):
    """Fake studio reflection for mirror metal. The reflection vector's height picks: bright pink
    floor, a dark seam line, pink wall straight ahead (what flat front faces see), a white softbox
    band above, then a dark ceiling. Object-space noise bends the bands into streaks across flat
    plates. env = how much the pink room tints the metal: 1 for iron (pink-and-black chrome, as in
    the reference); about 0.5 for coloured metals, which keep their own hue (diamond stays cyan)."""
    tc = N(nt, 'ShaderNodeTexCoord')
    sp = N(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Reflection'], sp.inputs[0])
    nz = N(nt, 'ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.5
    nz.inputs['Detail'].default_value = 1.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    wob = mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', nz.outputs['Fac'], 0.5), 0.42)
    fac = mth(nt, 'ADD', maprange(nt, sp.outputs['Z'], -1.0, 1.0), wob)
    ramp = N(nt, 'ShaderNodeValToRGB')
    feed(nt, ramp.inputs['Fac'], fac)
    # a thin near-black band at the horizon, bright either side: flat front faces (which see straight ahead)
    # get black streaks through bright metal, so chrome reads as a mirror and not as plastic (a wide black band
    # turned iron into dark blue metal)
    bd_stops = (                            # reflection height -> what it sees, all from the studio colours
        (0.0, lambda b: hlight(b['floor'], 0.7)), (0.34, lambda b: hlight(b['floor'], 0.5)),
        (0.43, lambda b: hdark(b['wall'], 0.6)), (0.475, lambda b: hdark(b['wall'], 0.92)),
        (0.51, lambda b: hdark(b['wall'], 0.5)), (0.56, lambda b: hlight(b['wall'], 0.5)),
        (0.62, lambda b: hlight(b['wall_top'], 0.55)), (0.655, lambda b: '#FFFFFF'), (0.745, lambda b: '#FFFFFF'),
        (0.80, lambda b: hdark(b['wall_top'], 0.45)), (1.0, lambda b: hdark(b['wall_top'], 0.88)))
    toned_ramp(ramp, bd_stops)
    bands = ramp.outputs['Color']
    if env < 1.0:
        hs = N(nt, 'ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = 0.15
        hs.inputs['Value'].default_value = 1.25
        nt.links.new(bands, hs.inputs['Color'])
        bands = hs.outputs['Color']
    tinted = mixrgb(nt, 1.0, base_out, bands, 'MULTIPLY')
    return tinted if env >= 1.0 else mixrgb(nt, env, base_out, tinted)


def chrome_glow(nt, b, cc, env):
    """Full chrome (env 1, iron) reflects mostly the real studio, which is one mid colour (a pink cyc makes it
    magenta): the fake bands also glow faintly, so the softbox streaks read white and the metal silver.
    The black band glows nothing, so the dark streaks stay black. Coloured metals keep their own hue."""
    if env >= 1.0:
        nt.links.new(cc, b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = 0.45


def mat_metal(name, hexcol, rough=0.06, bump=None, hue_var=0.0, env=1.0):
    """Mirror metal with chrome_color bands. bump = (image, x0, x1, z0, z1, strength) maps a height image onto the front."""
    m, nt, b = new_mat(name)
    base = col(hexcol)
    if hue_var:
        oi = N(nt, 'ShaderNodeObjectInfo')
        hs = N(nt, 'ShaderNodeHueSaturation')
        hs.inputs['Color'].default_value = base
        feed(nt, hs.inputs['Hue'], maprange(nt, oi.outputs['Random'], 0, 1, 0.5 - hue_var, 0.5 + hue_var))
        feed(nt, hs.inputs['Value'], maprange(nt, oi.outputs['Random'], 0, 1, 0.85, 1.15))
        tint = hs.outputs['Color']
    else:
        tint = base
    cc = chrome_color(nt, tint, env)
    nt.links.new(cc, b.inputs['Base Color'])
    chrome_glow(nt, b, cc, env)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = max(rough, 0.12)
    if bump:
        img, x0, x1, z0, z1, strength = bump
        ti = tex_xz(nt, img, x0, x1, z0, z1)
        bn = N(nt, 'ShaderNodeBump')
        bn.inputs['Strength'].default_value = strength
        bn.inputs['Distance'].default_value = 0.03
        nt.links.new(ti.outputs['Color'], bn.inputs['Height'])
        nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])
    return m


def mat_visor(name, hexcol, rough, mask_img, ext, hole='black', env=1.0):
    """Visor plate: metal where the mask is 1. Holes are black (iron T-slit) or see-through (diamond)."""
    m, nt, b = new_mat(name)
    cc = chrome_color(nt, col(hexcol), env)
    nt.links.new(cc, b.inputs['Base Color'])
    chrome_glow(nt, b, cc, env)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = max(rough, 0.12)
    ti = tex_xz(nt, mask_img, *ext, closest=True)
    out = nt.nodes.get('Material Output')
    mix = N(nt, 'ShaderNodeMixShader')
    other = N(nt, 'ShaderNodeBsdfTransparent' if hole == 'clear' else 'ShaderNodeEmission')
    if hole != 'clear':
        other.inputs['Color'].default_value = col('#050505')
        other.inputs['Strength'].default_value = 1.0
    nt.links.new(ti.outputs['Color'], mix.inputs['Fac'])
    nt.links.new(other.outputs[0], mix.inputs[1])
    nt.links.new(b.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


def mat_glass(name, hexcol, alpha=0.16):
    """Clear tinted glass: see-through face-on, more solid at grazing angles so the block edges read."""
    m, nt, b = new_mat(name)
    b.inputs['Base Color'].default_value = col(hexcol)
    b.inputs['Roughness'].default_value = 0.04
    b.inputs['Coat Weight'].default_value = 1.0
    b.inputs['Specular IOR Level'].default_value = 0.8
    lw = N(nt, 'ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    feed(nt, b.inputs['Alpha'], maprange(nt, lw.outputs['Facing'], 0, 1, alpha, 0.8))
    blended(m)
    return m


def mat_emit(name, hexcol, strength=5.0):
    """Emission. Returns (material, strength socket)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = N(nt, 'ShaderNodeEmission')
    em.inputs['Color'].default_value = col(hexcol)
    em.inputs['Strength'].default_value = strength
    out = N(nt, 'ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m, em.inputs['Strength']


# ============================================================== mesh helpers


def bm_box(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((v.co.x + 0.5) * (x1 - x0) + x0, (v.co.y + 0.5) * (y1 - y0) + y0, (v.co.z + 0.5) * (z1 - z0) + z0))
    return bm


def pbox(x0, x1, y0, y1, z0, z1):
    """Box in character pixels."""
    return bm_box(x0 * PX, x1 * PX, y0 * PX, y1 * PX, z0 * PX, z1 * PX)


def bm_cyl_y(r, y0, y1, x=0.0, z=0.0, seg=16):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=abs(y1 - y0))
    for v in bm.verts:
        v.co = Vector((v.co.x + x, -v.co.z + (y0 + y1) / 2, v.co.y + z))
    return bm


def bm_sphere(r, u=16, v=10):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    return bm


def bm_ico(r, sub=2, lumpy=0.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    if lumpy:
        for v in bm.verts:
            v.co *= 1.0 + RND.uniform(-lumpy, lumpy)
    return bm


def bm_half_sphere(r, sx=1.0, sy=1.0, sz=1.0):
    bm = bm_sphere(r, 20, 12)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    return bm


def bm_teardrop(w, t, h):
    """Armour scale: a flattened drop, pointed at the bottom."""
    bm = bm_sphere(1.0, 12, 8)
    for v in bm.verts:
        x, y, z = v.co
        if z < 0:
            x *= 1.0 + 0.65 * z
            z *= 1.45
        v.co = Vector((x * w / 2, y * t / 2, z * h / 2))
    return bm


def bm_torus(R, r, seg=32, rseg=8):
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            ring.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        rings.append(ring)
    for i in range(seg):
        for j in range(rseg):
            bm.faces.new((rings[i][j], rings[(i + 1) % seg][j], rings[(i + 1) % seg][(j + 1) % rseg], rings[i][(j + 1) % rseg]))
    return bm


def bm_plane_xz(x0, x1, z0, z1, y=0.0):
    bm = bmesh.new()
    vs = [bm.verts.new((x0, y, z0)), bm.verts.new((x1, y, z0)), bm.verts.new((x1, y, z1)), bm.verts.new((x0, y, z1))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new('UVMap')
    for loop, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = c
    bm.normal_update()
    if f.normal.y > 0:
        bmesh.ops.reverse_faces(bm, faces=[f])
    return bm


def drop_faces(bm, normal, thresh=0.9):
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(Vector(normal)) > thresh], context='FACES')
    return bm


def bm_rbox(x0, x1, y0, y1, z0, z1, r=1.0, cuts=12, band=0.4):
    """Rounded box in character pixels (returned in metres, like pbox): a subdivided cube whose edges and
    corners are pushed onto radius r. The outer `band` of the grid goes to the rounded strip, so the round
    stays smooth even when r is small next to the box; the flat middle keeps enough vertices for warp()."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    h = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    r = min(r, *h) * 0.999
    inner = [hh - r for hh in h]

    def remap(t, i):
        a = abs(t)
        s = a / (1 - band) * inner[i] if a <= 1 - band else inner[i] + (a - (1 - band)) / band * r
        return math.copysign(s, t)
    for v in bm.verts:
        p = Vector([remap(v.co[i], i) for i in range(3)])
        q = Vector([max(-inner[i], min(inner[i], p[i])) for i in range(3)])
        d = p - q
        if d.length > 1e-9:
            p = q + d.normalized() * r
        v.co = (c + p) * PX
    return bm


def warp(bm, fn):
    """Move every vertex: fn takes a position in character pixels and returns the new one."""
    for v in bm.verts:
        v.co = Vector(fn(v.co / PX)) * PX
    bm.normal_update()
    return bm


def front_w(y, depth):
    """1 on a front face at y = -depth px, fading to 0 at the middle: how much of a front push a vertex gets."""
    return min(max(-y / depth, 0.0), 1.0) ** 2


def sample(arr, u, v):
    """Bilinear sample of a 2D array (rows top -> bottom) at u, v in 0..1, v growing upward."""
    n, m = arr.shape[:2]
    x = min(max(u, 0.0), 1.0) * (m - 1)
    y = (1.0 - min(max(v, 0.0), 1.0)) * (n - 1)
    x0, y0 = int(x), int(y)
    x1, y1 = min(x0 + 1, m - 1), min(y0 + 1, n - 1)
    fx, fy = x - x0, y - y0
    return float((arr[y0, x0] * (1 - fx) + arr[y0, x1] * fx) * (1 - fy) + (arr[y1, x0] * (1 - fx) + arr[y1, x1] * fx) * fy)


def cut_window(bm, xr, z0, z1, ymax=-3.0):
    """Delete the faces whose centre is in front (y < ymax px), within |x| < xr and z0 < z < z1 px: a face
    opening in a helmet shell."""
    gone = []
    for f in bm.faces:
        p = f.calc_center_median() / PX
        if p.y < ymax and abs(p.x) < xr and z0 < p.z < z1:
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    return bm


def bm_lame(r, a0, a1, y0, y1, sx=1, flare=0.25, seg=16, ys=6, taper=0.1):
    """Curved armour plate (one lame of a pauldron) in px, returned in metres: part of a cylinder round the
    Y axis, a = 0 at the top and positive toward +X (sx = -1 mirrors it), the radius growing by `flare` toward
    the ends of the arc and drawn in by `taper` at the front and back. One-sided: give it a Solidify."""
    bm = bmesh.new()
    rows = []
    amax = max(abs(a0), abs(a1), 1e-6)
    for j in range(ys + 1):
        y = y0 + (y1 - y0) * j / ys
        tp = 1.0 - taper * (2.0 * j / ys - 1.0) ** 2
        row = []
        for i in range(seg + 1):
            a = a0 + (a1 - a0) * i / seg
            rr = (r + flare * abs(a) / amax) * tp
            row.append(bm.verts.new((sx * rr * math.sin(a) * PX, y * PX, rr * math.cos(a) * PX)))
        rows.append(row)
    for j in range(ys):
        for i in range(seg):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    if sx < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.normal_update()
    return bm


def bm_horn(r0, L, bend, seg=12, ring=8):
    """Tapered horn in px, returned in metres: it leaves the origin along +X and curls up toward +Z through
    `bend` radians over its length L."""
    bm = bmesh.new()
    rings = []
    for j in range(seg + 1):
        t = j / seg
        a = bend * t
        c = Vector((L * math.sin(a) / bend, 0, L * (1 - math.cos(a)) / bend)) if bend > 1e-4 else Vector((L * t, 0, 0))
        n1, n2 = Vector((-math.sin(a), 0, math.cos(a))), Vector((0, 1, 0))
        rr = max(r0 * (1 - t) ** 0.8, 0.04)
        rings.append([bm.verts.new((c + rr * (math.cos(2 * math.pi * k / ring) * n1 +
                                              math.sin(2 * math.pi * k / ring) * n2)) * PX) for k in range(ring)])
    for j in range(seg):
        for k in range(ring):
            k2 = (k + 1) % ring
            bm.faces.new((rings[j][k], rings[j][k2], rings[j + 1][k2], rings[j + 1][k]))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def bm_cone_down(r, h):
    """Cone in metres with its point at the bottom (z = -h/2) and its base at the top: a tooth, a spike flipped."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=r, radius2=0.0, depth=h)
    apex = min(bm.verts, key=lambda v: v.co.x ** 2 + v.co.y ** 2 - 1e-6 * abs(v.co.z))
    if apex.co.z > 0:                       # whichever end create_cone put the point at, it goes down
        for v in bm.verts:
            v.co.z = -v.co.z
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return bm


def solidify(ob, px, offset=-1.0):
    sm = ob.modifiers.new('solid', 'SOLIDIFY')
    sm.thickness = px * PX
    sm.offset = offset
    return ob


def make(name, bm, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), smooth=False, bevel=0.0, seg=3):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth or bevel:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    COL.objects.link(ob)
    if mat:
        me.materials.append(mat)
    if parent:
        ob.parent = parent
    ob.location, ob.rotation_euler, ob.scale = loc, rot, scale
    if bevel:
        bv = ob.modifiers.new('bevel', 'BEVEL')
        bv.width = bevel
        bv.segments = seg
        bv.limit_method = 'ANGLE'
        bv.harden_normals = True
    return ob


def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), size=0.08):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = size
    COL.objects.link(ob)
    if parent:
        ob.parent = parent
    ob.location, ob.rotation_euler = loc, rot
    return ob

# ============================================================== keyframe helpers


def _fcurve(idd, path, index):
    ad = idd.animation_data
    if not ad or not ad.action:
        return None
    return ad.action.fcurves.find(path, index=index)


def key(owner, prop, f, value=None, interp='BEZIER', ease='AUTO', index=-1, back=None):
    """Insert a key and set the interpolation of the segment that STARTS at this key."""
    if value is not None:
        if index >= 0:
            getattr(owner, prop)[index] = value
        else:
            setattr(owner, prop, value)
    owner.keyframe_insert(prop, index=index, frame=f)
    idd = owner.id_data
    path = prop if owner == idd else owner.path_from_id(prop)
    try:
        n = len(getattr(owner, prop))
    except TypeError:
        n = 1
    for i in ([index] if index >= 0 else range(n)):
        fc = _fcurve(idd, path, i)
        if not fc:
            continue
        for kp in reversed(fc.keyframe_points):
            if abs(kp.co.x - f) < 0.01:
                kp.interpolation = interp
                if interp not in ('CONSTANT', 'LINEAR', 'BEZIER'):
                    kp.easing = ease
                if back is not None and interp == 'BACK':
                    kp.back = back
                break


def tween(owner, prop, f0, v0, f1, v1, interp='QUAD', ease='EASE_IN_OUT', back=None, index=-1):
    """Move v0 -> v1 between frames f0 and f1 with a Penner easing, then hold."""
    if f1 <= f0:
        key(owner, prop, f0, v1, 'CONSTANT', index=index)
        return
    key(owner, prop, f0, v0, interp, ease, index, back)
    key(owner, prop, f1, v1, 'CONSTANT', index=index)


def bake(owner, prop, frames, values):
    """Many linear keys at once (ballistic paths, flicker)."""
    idd = owner.id_data
    path = prop if owner == idd else owner.path_from_id(prop)
    ad = idd.animation_data or idd.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(idd.name + '_act')
    vals = [tuple(v) if hasattr(v, '__len__') else (v,) for v in values]
    for i in range(len(vals[0])):
        fc = ad.action.fcurves.find(path, index=i) or ad.action.fcurves.new(path, index=i)
        k0 = len(fc.keyframe_points)
        fc.keyframe_points.add(len(frames))
        for j, (f, v) in enumerate(zip(frames, vals)):
            kp = fc.keyframe_points[k0 + j]
            kp.co = (f, v[i])
            kp.interpolation = 'LINEAR'
        fc.update()


def vis(ob, f, on):
    ob.hide_render = not on
    ob.hide_viewport = not on
    ob.keyframe_insert('hide_render', frame=f)
    ob.keyframe_insert('hide_viewport', frame=f)


def window(ob, f_on, f_off):
    """Visible from f_on until f_off (exclusive)."""
    if f_on > 0:
        vis(ob, 0, False)
    vis(ob, max(f_on, 0), True)
    if f_off <= END:
        vis(ob, f_off, False)


def wp(ob, f):
    """World position of an object at frame f (after the keys so far)."""
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    return ob.evaluated_get(dg).matrix_world.translation.copy()


def eul(v):
    return Euler((D(v[0]), D(v[1]), D(v[2])))

# ============================================================== render, world, set, camera, lights


def setup_render():
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    sc.frame_start, sc.frame_end = 0, END
    sc.render.resolution_x, sc.render.resolution_y = SPEC['resolution']
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.film_transparent = False
    sc.render.use_motion_blur = bool(SPEC.get('motion_blur', True))
    sc.render.motion_blur_shutter = 0.5
    if SPEC['engine'].upper().startswith('CYCLES'):
        sc.render.engine = 'CYCLES'
        sc.cycles.samples = int(SPEC['samples'])
        sc.cycles.use_denoising = True
        sc.cycles.use_adaptive_sampling = True
    else:
        for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
            try:
                sc.render.engine = eng
                break
            except TypeError:
                pass
        ee = sc.eevee
        ee.taa_render_samples = int(SPEC['samples'])
        for attr, val in (('use_raytracing', True), ('ray_tracing_method', 'SCREEN'), ('use_gtao', True),
                          ('use_shadows', True), ('shadow_ray_count', 1), ('shadow_step_count', 6)):
            try:
                setattr(ee, attr, val)
            except (AttributeError, TypeError):
                pass
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = GRADE['look']
    except TypeError:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = float(SPEC.get('exposure', 0.0))
    # soft bloom on anything brighter than white (muzzle flash, glowing impact, sparks), then a saturation
    # lift: AgX greys out bright colours, and the first renders measured ~20 % less saturated than the references
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rl, gl, co = N(nt, 'CompositorNodeRLayers'), N(nt, 'CompositorNodeGlare'), N(nt, 'CompositorNodeComposite')
    gl.glare_type, gl.quality, gl.threshold, gl.size, gl.mix = 'FOG_GLOW', 'MEDIUM', 1.0, 8, 0.0
    nt.links.new(rl.outputs['Image'], gl.inputs['Image'])
    out = gl.outputs['Image']
    if abs(float(GRADE['saturation']) - 1.0) > 1e-3:
        hs = N(nt, 'CompositorNodeHueSat')
        for name, val in (('Hue', 0.5), ('Saturation', float(GRADE['saturation'])), ('Value', 1.0), ('Fac', 1.0)):
            if name in hs.inputs:
                hs.inputs[name].default_value = val
            elif hasattr(hs, 'color_' + name.lower()):
                setattr(hs, 'color_' + name.lower(), val)
        nt.links.new(out, hs.inputs['Image'])
        out = hs.outputs['Image']
    nt.links.new(out, co.inputs['Image'])


def build_world():
    """Studio surround: dark below, a bright band at eye level, pink above, dark overhead.
    Chrome and diamond need these darks and brights to read as mirror metal."""
    w = bpy.data.worlds.new('World')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    tc = N(nt, 'ShaderNodeTexCoord')
    sp = N(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    ramp = N(nt, 'ShaderNodeValToRGB')
    w_stops = ((0.0, lambda b: hdark(b['floor'], 0.84)), (0.42, lambda b: hdark(b['floor'], 0.62)),
               (0.5, lambda b: hlight(b['wall'], 0.85)), (0.56, lambda b: hlight(b['wall'], 0.25)),
               (0.75, lambda b: b['wall_top']), (1.0, lambda b: hdark(b['wall_top'], 0.75)))
    toned_ramp(ramp, w_stops)
    feed(nt, ramp.inputs['Fac'], maprange(nt, sp.outputs['Z'], -1.0, 1.0))
    nt.links.new(ramp.outputs['Color'], bg.inputs[0])
    bg.inputs[1].default_value = float(GRADE['world'])


def build_cyc():
    """Seamless studio backdrop: floor, a curved cove, then the wall. Colour graded by position."""
    bd = SPEC['backdrop']
    prof = [(y, 0.0) for y in np.linspace(-9, 4.0, 27)]
    rc = 2.0
    prof += [(4.0 + rc * math.sin(a), rc * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 16)[1:]]
    prof += [(4.0 + rc, z) for z in np.linspace(rc, 10, 9)[1:]]
    xs = np.linspace(-9, 9, 19)
    bm = bmesh.new()
    grid = [[bm.verts.new((x, y, z)) for (y, z) in prof] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(prof) - 1):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    m, nt, b = new_mat('cyc')
    sp = obj_xyz(nt)
    r1 = N(nt, 'ShaderNodeValToRGB')
    r1.color_ramp.elements[0].color, r1.color_ramp.elements[1].color = col(bd['floor']), col(bd['wall'])
    feed(nt, r1.inputs['Fac'], maprange(nt, sp.outputs['Y'], -2.6, 4.0))
    r2 = N(nt, 'ShaderNodeValToRGB')
    r2.color_ramp.elements[0].color, r2.color_ramp.elements[1].color = col(bd['wall']), col(bd['wall_top'])
    feed(nt, r2.inputs['Fac'], maprange(nt, sp.outputs['Z'], 0.8, 5.6))
    c = mixrgb(nt, maprange(nt, sp.outputs['Y'], 4.3, 6.0, smooth=True), r1.outputs['Color'], r2.outputs['Color'])
    # the floor faces the key, top and fill lights head on, so it would render far paler than the
    # wall; its diffuse albedo is scaled down (floor_albedo) so floor and wall read as one pink
    shade = maprange(nt, sp.outputs['Z'], 0.0, 1.6, float(bd.get('floor_albedo', 0.4)), 1.0, smooth=True)
    nt.links.new(mixrgb(nt, 1.0, c, mixrgb(nt, shade, (0, 0, 0, 1), (1, 1, 1, 1)), 'MULTIPLY'), b.inputs['Base Color'])
    nt.links.new(c, b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = float(bd.get('glow', 0.35))
    b.inputs['Roughness'].default_value = 0.95
    b.inputs['Specular IOR Level'].default_value = 0.15
    make('cyc', bm, m, smooth=True)
    # colour stops, so a tier can switch the set colour (video 03 cuts to a purple set)
    CYC.update(floor=[r1.color_ramp.elements[0]], wall=[r1.color_ramp.elements[1], r2.color_ramp.elements[0]],
               wall_top=[r2.color_ramp.elements[1]])


CYC = {}


def tier_backdrops():
    """Per-tier set colours: a tier's "backdrop" keys override the spec's, switched on its first frame."""
    if not any(T.get('backdrop') for T in TIERS):
        return
    for T in TIERS:
        bd = dict(SPEC['backdrop'], **(T.get('backdrop') or {}))
        f = 0 if T['index'] == 0 else F(T['start'])
        for name, els in CYC.items():
            for el in els:
                key(el, 'color', f, col(bd[name]), 'CONSTANT')
        for owner, prop, fn in TONED:          # world, chrome reflections and rim light follow the studio
            key(owner, prop, f, fn(bd), 'CONSTANT')


def build_camera():
    cd = bpy.data.cameras.new('cam')
    cd.lens, cd.sensor_fit, cd.sensor_width = 50, 'AUTO', 36
    cd.dof.use_dof = True
    cd.dof.focus_distance = -CAM_LOC.y
    cd.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new('cam', cd)
    COL.objects.link(cam)
    cam.location, cam.rotation_euler = CAM_LOC, (D(90), 0, 0)
    sc.camera = cam
    global CAM
    CAM = cam


def area(name, loc, target, size, power, color=(1, 1, 1), spread=180):
    """Area light aimed at target. spread (degrees) narrows the beam like a softbox grid, so a light
    near the camera lights the characters without blowing out the floor under it."""
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy, ld.size, ld.color = power, size, color
    ld.spread = D(spread)
    ob = bpy.data.objects.new(name, ld)
    COL.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def point(name, loc, power=0.0, color=(1, 1, 1), radius=0.1):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy, ld.color, ld.shadow_soft_size = power, color, radius
    ob = bpy.data.objects.new(name, ld)
    COL.objects.link(ob)
    ob.location = loc
    return ob


def rim_hex(b):
    """The rim light's colour: the studio's complementary 'rim' (style.STUDIOS), softened toward white so it
    outlines the characters without dyeing them."""
    return hlight(b.get('rim', '#FFE8F0'), 0.3)


def build_lights():
    area('key', (-3.2, -4.5, 4.2), (0, 0, 1.0), 3.0, 1100, (1.0, 0.96, 0.94), spread=45)
    area('fill', (4.5, -3.5, 2.0), (0, 0, 1.0), 4.0, 380 * float(GRADE['fill']), (1.0, 0.90, 0.95), spread=70)
    rim = area('rim', (0.5, 3.0, 3.5), (0, 0, 1.2), 3.0, 700 * float(GRADE['rim']), col(rim_hex(SPEC['backdrop']))[:3])
    TONED.append((rim.data, 'color', lambda b: col(rim_hex(b))[:3]))
    area('top', (0.0, -1.0, 5.0), (0, 0, 1.0), 4.0, 140, spread=60)

# ============================================================== characters (our own designs)
# Skins are painted in code (skins.py) onto boxes with their own UVs. Faces are a small rig of separate parts
# (eye whites with an iris, brows that tilt, mouth shapes, lids, the enemy's nose), because the references'
# faces are built that way: plain cubes with smooth features on top (audit 2026-12-09,
# projects/_versus/faces_closeup.jpg). Expressions are keyed once at the end by bake_faces().


def skin_mat(name, net_img, rough=0.75):
    a = SK.to_linear(net_img)
    img = np_image(name + '_img', np.dstack([a, np.ones(a.shape[:2], np.float32)]), non_color=True)
    m, nt, b = new_mat(name)
    ti = N(nt, 'ShaderNodeTexImage')
    ti.image = img
    ti.interpolation = 'Closest'
    uv = N(nt, 'ShaderNodeTexCoord')
    nt.links.new(uv.outputs['UV'], ti.inputs[0])
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.3
    return m


def box_quads(x0, x1, y0, y1, z0, z1):
    """Each side's corners, bottom-left first, counter-clockwise seen from outside, in the order skins.net paints
    them (front: +x to the right, sides: toward the back / front, top: front at the bottom)."""
    return {'yn': ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),
            'yp': ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)),
            'xp': ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
            'xn': ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)),
            'zp': ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
            'zn': ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))}


def skin_box(name, box, paint, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, rough=0.75):
    """A box in character pixels wearing its own painted net (skins.net)."""
    x0, x1, y0, y1, z0, z1 = box
    net_img, uv = SK.net((x1 - x0, y1 - y0, z1 - z0), paint, seed=zlib.crc32(name.encode()))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UVMap')
    verts = {}
    for fname, quad in box_quads(*box).items():
        vs = []
        for c in quad:
            if c not in verts:
                verts[c] = bm.verts.new(Vector(c) * PX)
            vs.append(verts[c])
        face = bm.faces.new(vs)
        u0, v0, u1, v1 = uv[fname]
        for lp, t in zip(face.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
            lp[uvl].uv = t
    return make(name, bm, skin_mat(name, net_img, rough), parent, loc, rot, bevel=bevel, seg=2)


def bm_boxes(boxes):
    """Several boxes (px) in one mesh: a mouth shape, lashes."""
    bm = bmesh.new()
    for x0, x1, y0, y1, z0, z1 in boxes:
        vs = [bm.verts.new((x * PX, y * PX, z * PX)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            bm.faces.new([vs[i] for i in q])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# where the features sit on the 8x8x8 head, in px: eye centre (ex, ez), eye size, iris size and drop, brow
# height / size / depth, mouth height and half-width. Measured off the references' close-ups: eyes at about
# 55 % of the head, brows just above, a thin mouth low on the face.
FACE_LAYOUT = {
    'hero':  dict(ex=2.1, ez=4.55, ew=2.4, eh=1.25, iw=1.0, ih=1.25, iz=0.0, bz=5.65, bw=2.9, bh=0.6, bd=0.4,
                  mz=2.3, mw=1.1),
    'enemy': dict(ex=2.05, ez=4.6, ew=2.0, eh=1.1, iw=0.85, ih=0.85, iz=-0.12, bz=5.75, bw=3.0, bh=0.9, bd=0.55,
                  mz=1.5, mw=1.5),
}
# our enemy cast's noses (box in px, from the face plane outward = -y); default by accessory
NOSES = {'snout': (-1.0, 1.0, -1.3, 0.0, -0.8, 0.8), 'long': (-0.8, 0.8, -2.3, 0.0, -1.8, 0.6),
         'button': (-0.6, 0.6, -0.7, 0.0, -0.5, 0.5), 'hook': (-0.7, 0.7, -1.7, 0.0, -1.3, 0.6)}
NOSE_BY_ACC = {'none': 'snout', 'horns': 'hook', 'antenna': 'none', 'ears': 'long', 'tophat': 'button', 'stem': 'none'}

# expressions: brow (raise px, tilt deg: + = angry, inner ends down), eye (scale x, z), iris (x px, z px, scale),
# mouth shape, half lid, soot face, brows shown, cheeks
EXPR = {
    'hero': {
        'angry':   dict(brow=(-0.25, 14), mouth='line'),
        'wide':    dict(brow=(0.55, -6), eye=(1.0, 1.3), iris=(0.0, 0.0, 0.85), mouth='open'),
        'googly':  dict(brow_l=(0.6, -14), brow_r=(0.25, 8), eye=(1.2, 1.35), iris_l=(-0.55, 0.3, 0.7),
                        iris_r=(0.5, -0.3, 0.7), mouth='wavy'),
        'annoyed': dict(brow=(-0.3, -2), half=True, iris=(-0.35, 0.0, 1.0), mouth='smirk'),
        'soot':    dict(soot=True, brows=False, mouth=None),
        'soot_blink': dict(soot=True, brows=False, mouth=None, eye=(1.0, 0.06)),
        # anticipation and payoff faces (armor-test-studio's Rory acts every beat: nervous while the gun levels,
        # smug after a pass, confused looking down at the debris). Iris +x looks toward the enemy.
        'nervous': dict(brow=(0.5, -16), eye=(1.05, 1.12), iris=(0.45, 0.0, 0.85), mouth='wavy'),
        'smug':    dict(brow_l=(0.35, -6), brow_r=(-0.15, 8), half=True, iris=(-0.3, 0.0, 1.0), mouth='smirk'),
        'confused': dict(brow_l=(0.55, -10), brow_r=(0.0, 6), iris=(0.0, -0.45, 0.9), mouth='line'),
    },
    'enemy': {
        'angry':   dict(brow=(-0.25, 20), mouth='frown'),
        'worried': dict(brow=(0.45, -18), eye=(1.0, 1.15), iris=(0.0, 0.15, 1.0), mouth='wavy'),
        'blush':   dict(brow=(0.4, -10), eye=(1.0, 0.22), cheeks=True, mouth='smile'),
    },
}


def mouth_shapes(kind, w):
    """Mouth shapes as boxes (x0, x1, z0, z1 px) with a colour key: m line, k inside, t teeth."""
    t = 0.24 if kind == 'hero' else 0.34
    h = t / 2
    teeth = [((-1.0, -0.65, h - 0.01, h + 0.4), 't'), ((0.65, 1.0, h - 0.01, h + 0.4), 't')] if kind == 'enemy' else []
    up = [((-w - 0.05, -w * 0.65 + 0.01, h - 0.01, h + t), 'm'), ((w * 0.65 - 0.01, w + 0.05, h - 0.01, h + t), 'm')]
    down = [((-w - 0.05, -w * 0.65 + 0.01, -h - t, -h + 0.01), 'm'), ((w * 0.65 - 0.01, w + 0.05, -h - t, -h + 0.01), 'm')]
    seg = 2 * w / 4
    wavy = [((-w + i * seg - 0.01, -w + (i + 1) * seg + 0.01, (h if i % 2 else -h) - h, (h if i % 2 else -h) + h), 'm')
            for i in range(4)]
    return {
        'line':  [((-w, w, -h, h), 'm')],
        'open':  [((-0.85, 0.85, -0.65, 0.45), 'k'), ((-0.7, 0.7, 0.22, 0.42), 't')],
        'smile': [((-w * 0.65, w * 0.65, -h, h), 'm')] + up,
        'frown': [((-w * 0.65, w * 0.65, -h, h), 'm')] + down + teeth,
        'wavy':  wavy,
        'smirk': [((-w * 0.8, w * 0.45, -h, h), 'm'), ((w * 0.45 - 0.01, w * 0.95, h - 0.01, h + t), 'm')],
    }


class Rig:
    pass


def face_rig(R, pal, kind, m_skin_flat):
    """Eyes, irises, brows, mouth shapes, lids, half lids, soot plate, cheeks (and the enemy's nose)."""
    tag, hero, L = R.tag, kind == 'hero', FACE_LAYOUT[kind]
    yf = -4.0
    white_m = mat_basic(tag + '_eyewhite', '#F3F1EC', 0.5)
    iris_m = mat_basic(tag + '_iris', pal['eyes'], 0.35)
    brow_m = mat_basic(tag + '_brow', hdark(pal.get('brow', '#2A190F'), 0.5) if hero else '#141414', 0.45)
    mcol = {'m': mat_basic(tag + '_mouthm', hdark(pal['mouth'], 0.45), 0.6),
            'k': mat_basic(tag + '_mouthk', '#2A0E0E', 0.7), 't': mat_basic(tag + '_teeth', '#F2EFE6', 0.4)}
    lash_m = mat_basic(tag + '_lash', '#141014', 0.8)
    R.eyes, R.irises, R.brows, R.brow_meshes, R.lids, R.half_lids = {}, {}, {}, [], [], []
    mz = L['mz']
    nose = None
    if not hero:
        nose = pal.get('nose') or NOSE_BY_ACC.get(pal.get('accessory', 'none'), 'snout')
        nose = None if nose == 'none' else nose
    if nose:
        box = NOSES[nose]
        nz = max(3.25, mz + 0.55 - box[4])            # never over the mouth
        R.nose = skin_box(tag + '_nose', box, SK.skin(pal, 'enemy', 'nose'), R.head, loc=(0, yf * PX, nz * PX),
                          bevel=0.004)
        if nose == 'snout':
            nost = mat_basic(tag + '_nostril', hdark(pal.get('skin_dark', pal['skin']), 0.45), 0.8)
            make(tag + '_nostrils', bm_boxes([(-0.65, -0.25, -0.03, 0.0, -0.45, 0.0), (0.25, 0.65, -0.03, 0.0, -0.45, 0.0)]),
                 nost, R.head, loc=(0, (yf + box[2] - 0.01) * PX, nz * PX))
    for side, s in (('L', 1), ('R', -1)):
        e = R.eyes[side] = empty(f'{tag}_eye{side}', R.head, (s * L['ex'] * PX, (yf - 0.02) * PX, L['ez'] * PX))
        ew, eh = L['ew'] / 2, L['eh'] / 2
        make(f'{tag}_eyew{side}', pbox(-ew, ew, -0.03, 0.0, -eh, eh), white_m, e)
        ir = R.irises[side] = empty(f'{tag}_irisE{side}', e, (0, -0.035 * PX, L['iz'] * PX))
        make(f'{tag}_iris{side}', pbox(-L['iw'] / 2, L['iw'] / 2, -0.03, 0.0, -L['ih'] / 2, L['ih'] / 2), iris_m, ir)
        # a blink: skin over the eye with a lash line; the half lid (annoyed) covers the top half
        lid = make(f'{tag}_lid{side}', pbox(-ew - 0.12, ew + 0.12, -0.03, 0.0, -eh - 0.1, eh + 0.1), m_skin_flat, e,
                   loc=(0, -0.09 * PX, 0))
        lash = make(f'{tag}_lash{side}', pbox(-ew - 0.12, ew + 0.12, -0.03, 0.0, -0.2, 0.05), lash_m, e,
                    loc=(0, -0.13 * PX, 0))
        R.lids += [lid, lash]
        hl = make(f'{tag}_hlid{side}', pbox(-ew - 0.12, ew + 0.12, -0.03, 0.0, -0.05, eh + 0.1), m_skin_flat, e,
                  loc=(0, -0.09 * PX, 0))
        hk = make(f'{tag}_hlash{side}', pbox(-ew - 0.12, ew + 0.12, -0.03, 0.0, -0.2, 0.0), lash_m, e,
                  loc=(0, -0.13 * PX, 0))
        R.half_lids += [hl, hk]
        b = R.brows[side] = empty(f'{tag}_browE{side}', R.head, (s * L['ex'] * PX, yf * PX, L['bz'] * PX))
        R.brow_meshes.append(make(f'{tag}_brow{side}', pbox(-L['bw'] / 2, L['bw'] / 2, -L['bd'], -0.01,
                                                             -L['bh'] / 2, L['bh'] / 2), brow_m, b, bevel=0.004))
    R.mouth = empty(tag + '_mouthE', R.head, (0, (yf - 0.02) * PX, mz * PX))
    R.mouths = {}
    for shape, parts in mouth_shapes(kind, L['mw']).items():
        obs = []
        for ck in sorted({c for _, c in parts}):
            boxes = [(x0, x1, -0.04 if ck != 't' else -0.06, 0.0, z0, z1) for (x0, x1, z0, z1), c in parts if c == ck]
            obs.append(make(f'{tag}_mouth_{shape}_{ck}', bm_boxes(boxes), mcol[ck], R.mouth))
        R.mouths[shape] = obs
    R.soot = make(tag + '_soot', pbox(-4.03, 4.03, -0.02, 0.0, 0.0, 8.0), mat_basic(tag + '_sootm', '#141414', 0.9),
                  R.head, loc=(0, (yf - 0.012) * PX, 0))
    cheek_m = mat_basic(tag + '_cheek', '#E58BA0', 0.6)
    R.cheeks = [make(f'{tag}_cheek{s}', pbox(-0.75, 0.75, -0.03, 0.0, -0.28, 0.28), cheek_m, R.head,
                     loc=(s * 2.75 * PX, (yf - 0.03) * PX, 3.3 * PX)) for s in (1, -1)]
    for ob in R.lids + R.half_lids + R.cheeks + [R.soot] + [o for k, v in R.mouths.items() if k != 'line' for o in v]:
        vis(ob, 0, False)


def build_char(tag, pal, kind, loc, yaw):
    R = Rig()
    R.tag, R.kind, R.yaw = tag, kind, yaw
    R.root = empty(tag, None, loc, (0, 0, yaw))
    R.hips = empty(tag + '_hips', R.root, (0, 0, 12 * PX))
    hero = kind == 'hero'
    top = 'shirt' if hero else 'robe'
    R.legs = {}
    for side, sx in (('L', 1), ('R', -1)):
        leg = R.legs[side] = empty(f'{tag}_leg{side}', R.hips, (2 * PX * sx, 0, 0))
        skin_box(f'{tag}_leg{side}_m', (-2, 2, -2, 2, -10.5, 0), SK.cloth(pal, 'pants', 'leg', side, kind), leg,
                 bevel=0.003)
        skin_box(f'{tag}_shoe{side}', (-2.05, 2.05, -2.05, 2.05, -12, -10.5), SK.shoe(pal, kind), leg, bevel=0.003)
    R.body = empty(tag + '_body', R.hips)
    skin_box(tag + '_torso', (-4, 4, -2, 2, 0, 12), SK.cloth(pal, top, 'torso', kind=kind), R.body, bevel=0.004)
    if not hero:
        skin_box(tag + '_robe', (-4.3, 4.3, -2.3, 2.3, -7, 0.4), SK.cloth(pal, 'robe', 'robe', kind=kind), R.body,
                 bevel=0.003)
    R.arms = {}
    for side, sx in (('L', 1), ('R', -1)):
        arm = empty(f'{tag}_arm{side}', R.body, (5 * PX * sx, 0, 10 * PX))
        x0, x1 = sorted((-1 * sx, 3 * sx))
        sleeve = 4 if hero else 6
        skin_box(f'{tag}_sleeve{side}', (x0 - 0.05, x1 + 0.05, -2.05, 2.05, 2 - sleeve, 2.05),
                 SK.cloth(pal, top, 'sleeve', kind=kind), arm, bevel=0.003)
        skin_box(f'{tag}_hand{side}', (x0, x1, -2, 2, -10, 2 - sleeve), SK.skin(pal, kind, 'hand'), arm, bevel=0.003)
        R.arms[side] = arm
    R.armL, R.armR = R.arms['L'], R.arms['R']
    R.head = empty(tag + '_head', R.body, (0, 0, 12 * PX))
    skin_box(tag + '_headm', (-4, 4, -4, 4, 0, 8), SK.skin(pal, kind, 'head', pal.get('hair') if hero else None),
             R.head, bevel=0.006, rough=0.6)
    if hero:   # an outer layer of hair, a quarter pixel proud: one piece over the top and forehead (two pieces
        # read as a headband), stepped corners, sides and back
        hp = SK.hair(pal)
        fr = SK.hair(pal, 'fringe')
        skin_box(tag + '_hair_top', (-4.25, 4.25, -4.32, 4.25, 6.3, 8.35), fr, R.head, bevel=0.003, rough=0.7)
        skin_box(tag + '_hair_back', (-4.25, 4.25, 3.6, 4.25, 1.5, 6.3), hp, R.head, bevel=0.002, rough=0.7)
        for s in (1, -1):
            x0, x1 = sorted((3.6 * s, 4.25 * s))
            skin_box(f'{tag}_hair_side{s}', (x0, x1, -3.6, 3.6, 3.6, 6.3), hp, R.head, bevel=0.002, rough=0.7)
            c0, c1 = sorted((2.9 * s, 4.25 * s))
            skin_box(f'{tag}_hair_step{s}', (c0, c1, -4.32, -3.6, 5.7, 6.3), hp, R.head, bevel=0.002, rough=0.7)
    m_flat = mat_basic(tag + '_skinflat', pal['skin'], 0.6)
    face_rig(R, pal, kind, m_flat)
    R.chest_pt = empty(tag + '_chest', R.body, (0, -3.3 * PX, 7.5 * PX))
    R.mouth_pt = empty(tag + '_mouth', R.head, (0, -4.6 * PX, FACE_LAYOUT[kind]['mz'] * PX))
    R.hip_pt = empty(tag + '_hipR', R.body, (-3.2 * PX, -2.4 * PX, 0.5 * PX))
    R.back_pt = empty(tag + '_back', R.body, (0, 3.6 * PX, 0.5 * PX))
    R.gun = empty(tag + '_gun', R.body, (0, -0.22, 0.45))
    R.rest = {'armL': eul((0, -3, 0)), 'armR': eul((0, 3, 0))}
    R.rest_xf = [(ob, ob.location.copy(), ob.rotation_euler.copy())
                 for ob in (R.root, R.hips, R.body, R.head, R.armL, R.armR, *R.legs.values())]
    return R


FACE_LOG = []      # (rig, frame, face) from every set_face: blinks are timed from it, bake_faces keys it


def set_face(R, f, name):
    FACE_LOG.append((R, f, name))


def face_state(kind, name):
    e = EXPR[kind].get(name, {}) if name else {}
    return {'brow_L': e.get('brow_l', e.get('brow', (0.0, 0.0))), 'brow_R': e.get('brow_r', e.get('brow', (0.0, 0.0))),
            'eye': e.get('eye', (1.0, 1.0)),
            'iris_L': e.get('iris_l', e.get('iris', (0.0, 0.0, 1.0))),
            'iris_R': e.get('iris_r', e.get('iris', (0.0, 0.0, 1.0))),
            'mouth': e.get('mouth', 'line'), 'half': e.get('half', False), 'soot': e.get('soot', False),
            'brows': e.get('brows', True), 'cheeks': e.get('cheeks', False)}


def key_face(R, f, st):
    L = FACE_LAYOUT[R.kind]
    for side, s in (('L', 1), ('R', -1)):
        dz, tilt = st['brow_' + side]
        b = R.brows[side]
        key(b, 'location', f, (b.location.x, b.location.y, (L['bz'] + dz) * PX))
        key(b, 'rotation_euler', f, (0.0, D(-s * tilt), 0.0))
        sx, sz = st['eye']
        key(R.eyes[side], 'scale', f, (sx, 1.0, sz))
        ix, iz, isc = st['iris_' + side]
        key(R.irises[side], 'location', f, (ix * PX, -0.035 * PX, (L['iz'] + iz) * PX))
        key(R.irises[side], 'scale', f, (isc, 1.0, isc))


def vis_face(R, f, st, prev):
    def flip(obs, on, was):
        if prev is None or on != was:
            for ob in obs:
                vis(ob, f, on)
    for shape, obs in R.mouths.items():
        flip(obs, st['mouth'] == shape, prev and prev['mouth'] == shape)
    flip(R.half_lids, st['half'], prev and prev['half'])
    flip([R.soot], st['soot'], prev and prev['soot'])
    flip(R.brow_meshes, st['brows'], prev and prev['brows'])
    flip(R.cheeks, st['cheeks'], prev and prev['cheeks'])


def bake_faces():
    """Key every expression change: features ease into the new face over 2 frames (brows drop, eyes widen);
    mouth shapes, half lids, soot and cheeks switch on the frame. The latest set_face on a frame wins."""
    for R in (HERO, ENEMY):
        latest = {}
        for rig, f, name in FACE_LOG:
            if rig is R:
                latest[f] = name
        prev, prev_f = None, None
        for f in sorted(latest):
            st = face_state(R.kind, latest[f])
            if prev is not None and f - prev_f > 2:
                key_face(R, f - 2, prev)
            key_face(R, f, st)
            vis_face(R, f, st, prev)
            prev, prev_f = st, f


# ============================================================== armour sets


# Every kind is a whole outfit, so the tiers read as a progression at a glance:
#   head      cap | coif | bucket | knight | crowned | phone | glass | winged | horned | skull
#   chest     strips (leather rolls) | mantle (mail shirt) | smooth | muscle | phone   (scale kinds: scales)
#   shoulders pads | chain | 2 or 3 (stacked curved lames)
#   hips      band | tassets | leaves;   legs: greaves, knee cops and boots;   cape: its colour
# shape picks the material family and the routine fields: quilt = leather (tint, glow), plate = one sculpted
# chest piece, scale = many scales that shatter one by one.
ARMOR_LOOK = {
    'leather':   {'shape': 'quilt', 'base': '#7A3A22', 'seam': '#3A1A0E', 'fur': '#9C9890',
                  'head': 'cap', 'chest': 'strips', 'shoulders': 'pads'},
    'chainmail': {'shape': 'plate', 'metal': '#A9ACB4', 'rough': 0.3, 'env': 0.55, 'pattern': 'chain',
                  'head': 'coif', 'chest': 'mantle', 'shoulders': 'chain'},
    'copper':    {'shape': 'plate', 'metal': '#C8642F', 'rough': 0.16, 'env': 0.35,
                  'head': 'bucket', 'chest': 'smooth', 'shoulders': 2, 'hips': 'band'},
    'iron':      {'shape': 'plate', 'metal': '#ECECF2', 'rough': 0.06, 'env': 1.0,
                  'head': 'knight', 'chest': 'muscle', 'shoulders': 3, 'hips': 'tassets', 'legs': True},
    'gold':      {'shape': 'plate', 'metal': '#F2C63A', 'rough': 0.12, 'env': 0.5,
                  'head': 'crowned', 'chest': 'muscle', 'shoulders': 3, 'hips': 'tassets', 'legs': True,
                  'cape': '#9A1626'},
    'phone':     {'shape': 'plate', 'metal': '#25345E', 'rough': 0.3, 'env': 0.35, 'extra': 'phone',
                  'head': 'phone', 'chest': 'phone', 'shoulders': 2, 'hips': 'band'},
    'glass':     {'shape': 'plate', 'glass': '#9FD8EC', 'head': 'glass', 'chest': 'smooth', 'shoulders': 2,
                  'hips': 'band'},
    'diamond':   {'shape': 'scale', 'metal': '#2FB5A8', 'helm': '#1C7F77', 'core': '#14595B', 'rough': 0.12,
                  'env': 0.45, 'head': 'winged', 'shoulders': 3, 'hips': 'leaves', 'legs': True},
    'emerald':   {'shape': 'scale', 'metal': '#2FC46A', 'helm': '#1E8A48', 'core': '#13552E', 'rough': 0.12,
                  'env': 0.45, 'head': 'winged', 'shoulders': 3, 'hips': 'leaves', 'legs': True},
    'dragon':    {'shape': 'scale', 'metal': '#C2A574', 'helm': '#8E7650', 'core': '#4A3A26', 'rough': 0.3,
                  'env': 0.3, 'head': 'skull', 'bone': '#E2D4B2', 'spiky': True, 'shoulders': 3, 'hips': 'leaves',
                  'legs': True},
    'netherite': {'shape': 'scale', 'metal': '#4A4044', 'helm': '#3A3236', 'core': '#231D20', 'rough': 0.2,
                  'env': 0.5, 'head': 'horned', 'shoulders': 3, 'hips': 'leaves', 'legs': True},
}


def chain_heightmap(n=128, cells=10):
    """Interlocking rings, rows offset by half a ring: the bump for chainmail."""
    yy, xx = np.mgrid[0:n, 0:n] / n * cells
    row = np.floor(yy)
    xs = xx + 0.5 * (row % 2)
    dx, dy = xs - np.floor(xs) - 0.5, yy - row - 0.5
    r = np.sqrt(dx ** 2 + (dy * 1.15) ** 2)
    return np.clip(np.exp(-((r - 0.33) / 0.09) ** 2), 0, 1).astype(np.float32)


def abs_heightmap(n=128):
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1.0)
    yy = 1.0 - yy                   # rows top->bottom, v grows upward
    h = np.zeros((n, n))

    def blob(cx, cy, rx, ry, amp):
        return amp * np.clip(1 - ((xx - cx) / rx) ** 2 - ((yy - cy) / ry) ** 2, 0, 1) ** 0.6
    h += blob(0.32, 0.80, 0.19, 0.11, 1.0) + blob(0.68, 0.80, 0.19, 0.11, 1.0)
    for cy in (0.60, 0.46, 0.32):
        h += blob(0.415, cy, 0.075, 0.058, 0.85) + blob(0.585, cy, 0.075, 0.058, 0.85)
    side = np.abs(xx - 0.5) > 0.22
    for k in range(4):
        cy = 0.64 - 0.085 * k + 0.25 * np.abs(xx - 0.5) - 0.06
        h += 0.55 * np.exp(-((yy - cy) / 0.016) ** 2) * side
    return np.clip(blur(h, 3), 0, 1)


ABS_MAP = abs_heightmap()


def visor_mask(style, n=96):
    """1 = plate, 0 = hole, over x -4.85..4.85 px and z -9.3..0 px of the visor plate (head z = 9 + Z).
    The face line: eyes z 3.9-5.2, brows 5.35-5.95, mouth about 2.3 (FACE_LAYOUT['hero'])."""
    xs = np.linspace(-4.85, 4.85, n)
    zs = np.linspace(0.0, -9.3, n)          # rows top -> bottom
    X, Z = np.meshgrid(xs, zs)
    Zh = Z + 9.0
    if style == 'screen':                   # brick phone: one big window over the eyes
        hole = (np.abs(X) < 3.7) & (Zh > 2.4) & (Zh < 7.0)
    elif style == 'T':                      # bucket helm: eye slit and a nose slit, brows hidden
        hole = ((Zh > 3.75) & (Zh < 5.3) & (np.abs(X) < 3.7)) | ((np.abs(X) < 0.6) & (Zh > 1.2) & (Zh < 5.3))
    elif style == 'knight':                 # Y opening: eyes and brows either side of a nose guard, mouth slot below
        eyes = (Zh > 3.55) & (Zh < 6.15) & (np.abs(X) < 3.8) & (np.abs(X) > 0.6)
        slot = (Zh > 0.45) & (Zh < 3.6) & (np.abs(X) < 1.75) & ~((np.abs(X) < 0.6) & (Zh > 2.9))
        hole = eyes | slot
    else:   # 'open': forehead band, nose guard and cheek guards, everything else open
        plate = (Zh > 6.45) | ((np.abs(X) < 0.6) & (Zh > 2.4)) | ((np.abs(X) > 3.45) & (Zh > 0.8))
        hole = ~plate
    return (~hole).astype(np.float32)


def front_extent(obs, x0, x1, z0, z1):
    """Most forward point (lowest y, px, in the parent's space) of the objects' vertices inside x0..x1, z0..z1
    px. Sculpted armour bulges forward, so decals and blood that lie on it are placed from this."""
    best = 0.0
    for ob in obs:
        mb = ob.matrix_basis
        for v in ob.data.vertices:
            p = (mb @ v.co) / PX
            if x0 <= p.x <= x1 and z0 <= p.z <= z1:
                best = min(best, p.y)
    return best


def visor_plate(tag, vp, mat, add, style):
    """The face plate: wraps back a little at the sides; a knight's and an open helm's nose guard stands proud."""
    def fn(p):
        x, y, z = p
        d = 0.35 * (x / 4.85) ** 2
        if style in ('knight', 'open'):
            d -= 0.7 * max(0.0, 1 - abs(x) / 0.9) * min(max((z + 7.0) / 0.9, 0.0), 1.0)
            d -= 0.3 * min(max((z + 3.0) / 0.6, 0.0), 1.0)       # brow band
        return (x, y + d, z)
    bm = warp(bm_rbox(-4.85, 4.85, -0.35, 0.15, -9.3, 0.0, 0.12, 40 if style in ('knight', 'open') else 20), fn)
    return add(make(tag + '_visorplate', bm, mat, vp, smooth=True))


def helm_shell(tag, hp, mat, add, window=(4.3, 0.2, 7.3), r=1.8, top=9.4, cuts=22, thick=0.3):
    bm = bm_rbox(-5.0, 5.0, -5.0, 5.0, -0.5, top, r, cuts)
    if window:
        cut_window(bm, *window)
    return add(solidify(make(tag + '_helm', bm, mat, hp, smooth=True), thick))


def armor_head(A, look, tag, M, add):
    hp, head = A['helmet'], look['head']
    if head == 'cap':                       # oversized puffy quilted cap, brows and temples show below it
        def puff(p):
            x, y, z = p
            if z > 8.0:
                z += 0.6 * max(0.0, 1 - (x / 5.3) ** 2) * max(0.0, 1 - (y / 5.3) ** 2) * min(1.0, (z - 8.0) / 2.0)
            return (x, y, z)
        add(make(tag + '_cap', warp(bm_rbox(-5.3, 5.3, -5.45, 5.15, 5.95, 10.2, 2.2, 16), puff), M['helm'], hp,
                 smooth=True))
        return
    if head == 'coif':                      # mail hood: the face shows from the brows to the chin
        bm = bm_rbox(-4.8, 4.8, -4.8, 4.8, -1.4, 9.2, 2.0, 22)
        cut_window(bm, 3.95, 0.3, 6.3)
        add(solidify(make(tag + '_coif', bm, M['helm'], hp, smooth=True), 0.35))
        return
    if head == 'skull':                     # a beast's skull worn as a helmet: cranium, long snout, teeth, horns
        bone = mat_basic(tag + '_bone', look['bone'], 0.5)
        dark = mat_basic(tag + '_socket', '#140C08', 0.8)
        add(make(tag + '_cranium', bm_rbox(-4.9, 4.9, -4.9, 5.0, 6.05, 10.3, 2.0, 18), bone, hp, smooth=True))

        def snout(p):
            x, y, z = p
            t = min(max((-4.0 - y) / 5.5, 0.0), 1.0)
            return (x * (1 - 0.3 * t), y, 6.9 + (z - 6.9) * (1 - 0.35 * t))
        add(make(tag + '_snout', warp(bm_rbox(-2.9, 2.9, -9.5, -3.5, 6.9, 9.9, 1.0, 14), snout), bone, hp,
                 smooth=True))
        for s in (1, -1):
            add(make(f'{tag}_socket{s}', bm_sphere(0.95 * PX, 12, 8), dark, hp, loc=(3.55 * PX * s, -4.6 * PX, 8.4 * PX)))
            add(make(f'{tag}_nostril{s}', pbox(-0.35, 0.35, -0.3, 0.3, -0.25, 0.25), dark, hp,
                     loc=(0.8 * PX * s, -9.35 * PX, 8.55 * PX)))
            for k in range(5):
                y = -8.8 + 1.0 * k
                t = min(max((-4.0 - y) / 5.5, 0.0), 1.0)
                add(make(f'{tag}_tooth{s}{k}', bm_cone_down(0.34 * PX, 1.2 * PX), bone, hp,
                         loc=(2.35 * (1 - 0.3 * t) * PX * s, y * PX, 6.45 * PX)))
            add(make(f'{tag}_horn{s}', bm_horn(1.1, 6.5, 1.3), bone, hp, loc=(3.6 * PX * s, 2.0 * PX, 9.2 * PX),
                     rot=(0, 0, D(90 - 35 * s)), smooth=True))
        return
    glassy = head == 'glass'
    style = {'knight': 'knight', 'crowned': 'knight', 'bucket': 'T', 'phone': 'screen',
             'winged': 'open', 'horned': 'open'}.get(head)
    helm_shell(tag, hp, M['helm'], add, window=(4.3, 0.2, 7.3) if not glassy else None,
               r={'bucket': 1.0, 'phone': 2.3}.get(head, 1.8), top=9.2 if head == 'bucket' else 9.4)
    A['visor'] = vp = empty(tag + '_visor', hp, (0, -4.95 * PX, 9.0 * PX))
    if glassy:
        vm = M['helm']
    else:
        mask = cached_image('visor_' + style, lambda: visor_mask(style))
        vm = mat_visor(tag + '_visorm', look.get('helm', look['metal']), 0.24 if 'helm' in look else look['rough'],
                       mask, (-4.85 * PX, 4.85 * PX, -9.3 * PX, 0.0), hole='clear', env=look['env'])
    visor_plate(tag, vp, vm, add, style)
    metal = M['chrome']
    if head == 'knight':                    # crest ridge, arched front to back
        def arch(p):
            x, y, z = p
            return (x, y, z - (1.8 * (y / 4.8) ** 2 if z > 9.6 else 0.0))
        add(make(tag + '_crest', warp(bm_rbox(-0.55, 0.55, -4.6, 4.8, 8.6, 11.7, 0.5, 12), arch), metal, hp,
                 smooth=True))
    elif head == 'bucket':                  # rivets along the brow of the plate
        for k in range(7):
            add(make(f'{tag}_rivet{k}', bm_sphere(0.28 * PX, 8, 6), metal, vp,
                     loc=((k - 3) * 1.35 * PX, -0.42 * PX, -1.5 * PX)))
    elif head == 'crowned':                 # crown band with eight spikes and a red stone
        add(make(tag + '_crown', bm_rbox(-3.9, 3.9, -3.9, 3.9, 9.0, 10.3, 0.6, 12), metal, hp, smooth=True))
        for k in range(8):
            a = k * math.pi / 4
            sx, sy = math.cos(a), math.sin(a)
            m = max(abs(sx), abs(sy))
            sp = bm_cone_down(0.6 * PX, 1.9 * PX)
            for v in sp.verts:
                v.co.z = -v.co.z
            bmesh.ops.reverse_faces(sp, faces=sp.faces[:])
            add(make(f'{tag}_spike{k}', sp, metal, hp, loc=(3.5 * sx / m * PX, 3.5 * sy / m * PX, 11.2 * PX)))
        add(make(tag + '_stone', bm_sphere(0.55 * PX, 10, 8), mat_basic(tag + '_ruby', '#C0102A', 0.1, 0.0, 1.0), hp,
                 loc=(0, -3.95 * PX, 9.65 * PX), scale=(1, 0.6, 1)))
    elif head == 'phone':                   # earpiece slot above the screen
        add(make(tag + '_earpiece', bm_rbox(-1.5, 1.5, -0.3, 0.3, -0.35, 0.35, 0.3, 6),
                 mat_basic(tag + '_slot', '#10141F', 0.5), vp, loc=(0, -0.5 * PX, -1.2 * PX)))
        lcd = mat_glass(tag + '_lcd', '#9BD34A', 0.55)
        add(make(tag + '_lcd', pbox(-3.7, 3.7, -0.62, -0.55, -6.6, -2.0), lcd, vp))
    elif head == 'winged':
        for s in (1, -1):
            for k in range(5):              # broad blades: thin ones read as a comb of needles
                L = 0.2 + 0.04 * k
                bm = bm_box(-0.034, 0.034, -0.008, 0.008, 0.0, L)
                for v in bm.verts:
                    if v.co.z > L * 0.55:
                        v.co.x *= 0.3
                add(make(f'{tag}_feather{s}{k}', bm, M['chrome'], hp, loc=(5.0 * PX * s, (1.8 - 0.8 * k) * PX, 6.4 * PX),
                         rot=(D(-18), D((14 + 15 * k) * s), 0), bevel=0.006))   # +Y turn leans a +X wing outward
    elif head == 'horned':
        for s in (1, -1):
            add(make(f'{tag}_horn{s}', bm_horn(1.15, 5.5, 1.7), M['chrome'], hp, loc=(4.7 * PX * s, -0.5 * PX, 6.6 * PX),
                     rot=(0, 0, 0 if s > 0 else math.pi), smooth=True))


def armor_chest(A, look, tag, H, M, add):
    chest = look.get('chest', 'scales')
    parts = A['chest_parts']
    if chest == 'strips':                   # leather: six padded rolls (twist_sniper keeps two as a sash)
        z0, z1, n = 0.3, 12.7, 6
        hgt = (z1 - z0) / n
        for i in range(n):
            zc = z1 - (i + 0.5) * hgt
            bm = warp(bm_rbox(-4.8, 4.8, -2.9, 2.75, -hgt / 2 + 0.03, hgt / 2 - 0.03, 0.75, 10),
                      lambda p: (p[0], p[1] - 0.35 * front_w(p[1], 2.9) * max(0.0, 1 - (p[0] / 4.8) ** 2), p[2]))
            parts.append(add(make(f'{tag}_strip{i}', bm, M['chest'], H.body, loc=(0, 0, zc * PX), smooth=True)))
        return
    if chest == 'mantle':                   # mail shirt: wide at the shoulders, flares to a ragged hem past the hips
        def fn(p):
            x, y, z = p
            t = min(max((12.9 - z) / 16.5, 0.0), 1.0)
            x *= 1.0 + 0.08 * t
            if z < -2.0:
                z -= 0.7 * (0.5 + 0.5 * math.sin(x * 2.3 + 1.0)) * (-2.0 - z) / 1.6
            return (x, y - 0.25 * front_w(y, 3.1), z)
        parts.append(add(make(tag + '_mantle', warp(bm_rbox(-5.0, 5.0, -3.1, 2.85, -3.6, 12.9, 1.1, 24), fn),
                              M['chest'], H.body, smooth=True)))
        return
    if chest == 'phone':                    # brick-phone body: very round edges, flat front for the keypad
        cuirass = add(make(tag + '_cuirass', bm_rbox(-4.75, 4.75, -2.95, 2.65, -0.2, 12.7, 1.6, 20), M['chest'],
                           H.body, smooth=True))
        parts.append(cuirass)
        silver = mat_metal(tag + '_panel', '#D7DAE0', 0.2, env=0.5)
        key_m = mat_basic(tag + '_keys', '#1E2440', 0.4)
        add(make(tag + '_panel', bm_rbox(-3.7, 3.7, -3.15, -2.8, 0.4, 10.2, 0.25, 8), silver, cuirass, smooth=True))
        add(make(tag + '_speaker', pbox(-1.4, 1.4, -3.25, -3.05, 8.9, 9.4), key_m, cuirass))
        for r_ in range(4):
            for c_ in range(3):
                add(make(f'{tag}_key{r_}{c_}', bm_rbox(-0.8, 0.8, -3.4, -3.0, -0.45, 0.45, 0.2, 4), key_m, cuirass,
                         loc=((c_ - 1) * 2.3 * PX, 0, (7.3 - r_ * 1.85) * PX), smooth=True))
        return
    if chest in ('muscle', 'smooth'):       # one sculpted shell: the forms are geometry, so the silhouette and
        muscle = chest == 'muscle'          # the chrome bands follow them (a bump map stays a flat box)

        def fn(p):
            x, y, z = p
            u, v = (x + 4.85) / 9.7, (z + 0.3) / 13.1
            pil = max(0.0, 1 - (x / 4.85) ** 2) ** 0.5 * max(0.0, 1 - ((v - 0.5) / 0.5) ** 2) ** 0.5
            if muscle:
                h = 0.45 * pil + 0.8 * sample(ABS_MAP, u, v)
            else:                           # banded: a smooth breastplate over overlapping belly bands
                band = ((7.6 - z) / 1.9) % 1.0 if z < 7.6 else 1.0
                h = 0.55 * pil * (0.55 + 0.45 * band ** 0.5)
            taper = 1.0 - 0.06 * max(0.0, (4.0 - z) / 4.3)
            return (x * taper, y - front_w(y, 2.95) * h, z)
        parts.append(add(make(tag + '_cuirass', warp(bm_rbox(-4.85, 4.85, -2.95, 2.7, -0.3, 12.8, 1.0, 36), fn),
                              M['chest'], H.body, smooth=True)))
        return
    # scale armour (diamond, emerald, dragon, netherite): every scale its own object so it can shatter
    for cx in ((-4.6, 0.0), (0.0, 4.6)):
        for cz in ((0.2, 4.3), (4.3, 8.4), (8.4, 12.6)):
            mx, mz = (cx[0] + cx[1]) / 2, (cz[0] + cz[1]) / 2
            bm = warp(bm_rbox(cx[0] - mx, cx[1] - mx, -2.75, 2.45, cz[0] - mz, cz[1] - mz, 0.6, 8),
                      lambda p: (p[0], p[1] - 0.3 * front_w(p[1], 2.75), p[2]))
            parts.append(add(make(f'{tag}_core{len(parts)}', bm, M['core'], H.body, loc=(mx * PX, 0, mz * PX),
                                  smooth=True)))
    spiky = look.get('spiky')
    w, h, tilt = (2.3, 4.2, -28) if spiky else (2.8, 3.6, -16)
    i = 0
    for row in range(7):
        z = 11.9 - row * 1.75
        xs = (-3.75, -2.25, -0.75, 0.75, 2.25, 3.75) if row % 2 == 0 else (-3.0, -1.5, 0.0, 1.5, 3.0)
        for x in xs:
            ob = make(f'{tag}_scale{i}', bm_teardrop(w * PX, 0.65 * PX, h * PX), M['chest'], H.body,
                      loc=(x * PX, (-3.25 - 0.05 * row) * PX, z * PX), rot=(D(tilt), 0, D(RND.uniform(-5, 5))),
                      smooth=True)
            parts.append(add(ob))
            i += 1
        for s in (1, -1):
            for y in (-1.3, 0.2, 1.6):
                ob = make(f'{tag}_scale{i}', bm_teardrop((w - 0.3) * PX, 0.6 * PX, (h - 0.3) * PX), M['chest'], H.body,
                          loc=(4.95 * PX * s, y * PX, z * PX), rot=(D(tilt), 0, D(90 * s)), smooth=True)
                parts.append(add(ob))
                i += 1


def armor_shoulders(A, look, tag, H, M, add):
    sh = look.get('shoulders')
    for side, sx in (('L', 1), ('R', -1)):
        arm = H.arms[side]
        if sh == 'pads':                    # leather: a puffy pad over each shoulder with a fur rim
            x0, x1 = sorted((-1.9 * sx, 3.9 * sx))
            add(make(f'{tag}_pad{side}', bm_rbox(x0, x1, -2.95, 2.95, 0.0, 3.5, 1.3, 10), M['chest'], arm, smooth=True))
            x0, x1 = sorted((-2.1 * sx, 4.1 * sx))
            add(make(f'{tag}_fur{side}', bm_rbox(x0, x1, -3.1, 3.1, -0.6, 0.6, 0.5, 6), M['fur'], arm, smooth=True))
        elif sh == 'chain':                 # short mail sleeves with a ragged edge
            x0, x1 = sorted((-1.35 * sx, 3.35 * sx))

            def rag(p):
                x, y, z = p
                if z < -0.8:
                    z -= 0.5 * (0.5 + 0.5 * math.sin(y * 2.7 + x)) * (-0.8 - z) / 1.0
                return (x, y, z)
            add(make(f'{tag}_sleeve{side}', warp(bm_rbox(x0, x1, -2.5, 2.5, -1.8, 2.7, 0.8, 12), rag), M['chest'], arm,
                     smooth=True))
        elif isinstance(sh, int):           # stacked domed plates, each lower one tucked under the one above and
            # tipped further out (curved strips seen edge-on from the front read as thin hoops, not plates)
            spec = ((1.3, 3.2, 1.0, 0.62), (0.15, 3.0, 1.25, 0.58), (-0.95, 2.8, 1.45, 0.55))[:sh]
            for k, (zc, r, xo, sz) in enumerate(spec):
                ob = make(f'{tag}_lame{side}{k}', bm_half_sphere(r * PX, 1.05, 0.98, sz), M['chrome'], arm,
                          loc=(xo * PX * sx, 0, zc * PX), rot=(0, D(-(18 + 6 * k) * sx), 0), smooth=True)
                add(solidify(ob, 0.3))


def armor_hips(A, look, tag, H, M, add):
    hips = look.get('hips')
    if not hips:
        return
    if hips in ('band', 'tassets'):
        add(make(tag + '_belt', bm_rbox(-5.0, 5.0, -3.1, 2.85, -1.4, 0.5, 0.5, 12), M['chrome'], H.body, smooth=True))
    if hips == 'tassets':                   # two overlapping plates over each thigh, the lower one tucked behind
        for s in (1, -1):
            for k, (z0, z1, yf) in enumerate(((-3.1, -0.9, -3.3), (-4.9, -2.8, -3.15))):
                x0, x1 = sorted((0.25 * s, 4.95 * s))
                bm = warp(bm_rbox(x0, x1, yf, 2.4 - 0.15 * k, z0, z1, 0.6, 12),
                          lambda p: (p[0], p[1] - 0.3 * front_w(p[1], 3.2), p[2]))
                add(make(f'{tag}_tasset{s}{k}', bm, M['chrome'], H.body, rot=(0, D(-5 * s), 0), smooth=True))
    if hips == 'leaves':                    # two rows of leaf scales round the hips (they stay on)
        for row, (n, rx, ry, z, w, h) in enumerate(((10, 4.6, 2.75, -0.4, 1.7, 2.3), (9, 4.9, 3.0, -2.3, 2.3, 3.2))):
            for k in range(n):
                a = -math.pi / 2 + (k - (n - 1) / 2) * (0.33 if row == 0 else 0.36)
                add(make(f'{tag}_trim{row}{k}', bm_teardrop(w * PX, 0.55 * PX, h * PX), M['chrome'], H.body,
                         loc=(math.cos(a) * rx * PX, math.sin(a) * ry * PX, z * PX), rot=(D(-12), 0, a + math.pi / 2),
                         smooth=True))


def armor_legs(A, look, tag, H, M, add):
    """Thigh plate, knee cop, shin greave and boot on each leg (they ride on H.legs, so they swing and fly
    with the legs). Sets A['leg_front_y']: the boot's front, where blood running down a leg has to end."""
    boots = []
    for side in ('L', 'R'):
        leg = H.legs[side]

        def front(h, depth):
            return lambda p: (p[0], p[1] - h(p) * front_w(p[1], depth), p[2])

        def toe(p):
            x, y, z = p
            if y < -1.8:
                z = -12.0 + (z + 12.0) * (1 - 0.35 * min(1.0, (-1.8 - y) / 1.5))
            return (x, y, z)
        pieces = (
            ('cuisse', warp(bm_rbox(-2.5, 2.5, -2.65, 2.5, -4.9, -0.5, 0.8, 14),
                            front(lambda p: 0.3 * max(0.0, 1 - (p[0] / 2.5) ** 2), 2.65))),
            ('knee', warp(bm_rbox(-1.9, 1.9, -3.25, -1.5, -6.7, -4.1, 0.85, 10),
                          front(lambda p: 0.25 * max(0.0, 1 - (p[0] / 1.9) ** 2), 3.25))),
            ('greave', warp(bm_rbox(-2.45, 2.45, -2.6, 2.45, -10.1, -5.4, 0.8, 14),
                            front(lambda p: 0.4 * max(0.0, 1 - abs(p[0]) / 2.45), 2.6))),
            ('boot', warp(bm_rbox(-2.55, 2.55, -3.4, 2.55, -11.97, -9.8, 0.6, 14), toe)))
        for nm, bm in pieces:
            ob = add(make(f'{tag}_{nm}{side}', bm, M['legs'], leg, smooth=True))
            if nm == 'boot':
                boots.append(ob)
    A['leg_front_y'] = front_extent(boots, -3, 3, -12, -11) - 0.15


def armor_cape(A, look, tag, H, add):
    """Cloth cape from the shoulders to just above the floor, flaring out behind him in soft folds."""
    nx, nz = 14, 22
    bm = bmesh.new()
    rows = []
    for j in range(nz + 1):
        t = j / nz
        z = 12.4 - t * 23.5
        half = 4.4 + 2.6 * t
        row = []
        for i in range(nx + 1):
            s = i / nx * 2 - 1
            y = 3.0 + 2.6 * t ** 1.4 + 0.55 * t * math.sin(s * math.pi * 2.5)
            row.append(bm.verts.new(Vector((s * half, y, z)) * PX))
        rows.append(row)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    bm.normal_update()
    add(solidify(make(tag + '_cape', bm, mat_cloth(tag + '_capem', look['cape']), H.body, smooth=True), 0.3))


def build_armor(kind, tag, H):
    look = ARMOR_LOOK[kind]
    shape = look['shape']
    A = {'meshes': [], 'chest_parts': [], 'visor': None, 'tint': None, 'glow': None, 'kind': kind}
    A['hex'] = look.get('metal') or look.get('base') or look.get('glass')

    def add(ob):
        A['meshes'].append(ob)
        return ob
    A['helmet'] = empty(tag + '_helmet', H.head)
    M = {}
    if shape == 'quilt':
        m, tint, glow = mat_quilt(tag + '_leather', look['base'], look['seam'])
        A['tint'], A['glow'], A['tint_base'] = tint, glow, look['base']
        M.update(chrome=m, chest=m, helm=m, legs=m, fur=mat_pixel(tag + '_fur', look['fur'], 0.25, 0.95))
    elif 'glass' in look:
        g = mat_glass(tag + '_glass', look['glass'])
        M.update(chrome=g, chest=g, helm=g, legs=g)
    elif look.get('pattern') == 'chain':
        c = mat_chain(tag + '_chain', look['metal'], look['rough'], look['env'])
        M.update(chrome=mat_metal(tag + '_metal', look['metal'], look['rough'], env=look['env']), chest=c, helm=c, legs=c)
    else:
        scale = shape == 'scale'
        chrome = mat_metal(tag + '_metal', look['metal'], look['rough'], hue_var=0.025 if scale else 0.0, env=look['env'])
        M.update(chrome=chrome, chest=chrome, helm=chrome, legs=chrome)
        if scale:
            # big smooth faces catch the key light like a mirror: the helmet and greaves get a darker, rougher
            # version of the metal, or they read as glowing white boxes next to the scales
            dark = mat_metal(tag + '_helmm', look['helm'], 0.24, env=look['env'])
            M.update(helm=dark, legs=dark, core=mat_basic(tag + '_core', look['core'], 0.4, 0.6))
    armor_head(A, look, tag, M, add)
    armor_chest(A, look, tag, H, M, add)
    armor_shoulders(A, look, tag, H, M, add)
    armor_hips(A, look, tag, H, M, add)
    if look.get('legs'):
        armor_legs(A, look, tag, H, M, add)
    else:
        A['leg_front_y'] = -2.2
    if look.get('cape'):
        armor_cape(A, look, tag, H, add)
    # px in front of the chest where shotgun holes and blood sit: in front of the most forward point of the
    # chest piece over the hole area, so sculpted pecs and scales never swallow a decal
    A['front_y'] = front_extent(A['chest_parts'], -4.5, 4.5, 0.0, 12.0) - 0.08
    return A

# ============================================================== guns (built along -Y, grip at the origin)


GUN_SCALE = {'shotgun': 1.45, 'smg': 1.7, 'sniper': 1.3, 'minigun': 1.7, 'remote': 1.5}


def build_gun(kind, tag, parent):
    G = {'root': empty(tag, parent), 'meshes': []}
    dark, black = mat_basic(tag + '_dark', '#2E2F33', 0.4, 0.6), mat_basic(tag + '_black', '#18181B', 0.5, 0.3)
    orange, silver = mat_basic(tag + '_orange', '#D4552B', 0.5), mat_basic(tag + '_silver', '#A3A9B2', 0.28, 0.9)
    grey = mat_basic(tag + '_grey', '#5D626B', 0.35, 0.7)

    def part(nm, bm, mat, bev=0.0):
        G['meshes'].append(make(f'{tag}_{nm}', bm, mat, G['root'], bevel=bev, seg=2))
    if kind == 'shotgun':
        part('recv', bm_box(-0.028, 0.028, -0.12, 0.06, -0.035, 0.035), dark, 0.004)
        part('barrel', bm_cyl_y(0.0135, -0.12, -0.66, z=0.016), dark)
        part('tube', bm_cyl_y(0.012, -0.12, -0.56, z=-0.013), dark)
        part('pump', bm_box(-0.025, 0.025, -0.47, -0.28, -0.036, 0.004), orange, 0.006)
        part('grip', bm_box(-0.02, 0.02, 0.03, 0.09, -0.12, -0.02), orange, 0.005)
        part('stock', bm_box(-0.023, 0.023, 0.06, 0.37, -0.085, 0.022), orange, 0.008)
        muzzle = (0, -0.67, 0.016)
    elif kind == 'smg':
        part('recv', bm_box(-0.03, 0.03, -0.20, 0.10, -0.06, 0.04), black, 0.005)
        part('rail', bm_box(-0.012, 0.012, -0.18, 0.08, 0.04, 0.056), black)
        part('barrel', bm_cyl_y(0.012, -0.20, -0.29), black)
        part('mag', bm_box(-0.018, 0.018, -0.08, -0.03, -0.21, -0.06), black, 0.004)
        part('grip', bm_box(-0.018, 0.018, 0.0, 0.05, -0.16, -0.05), black, 0.004)
        part('stock', bm_box(-0.012, 0.012, 0.10, 0.27, -0.035, 0.02), black, 0.004)
        muzzle = (0, -0.30, 0.0)
    elif kind == 'minigun':                          # six spinning barrels on G['spin'] (turns about local Y)
        olive = mat_basic(tag + '_olive', '#55602E', 0.6)
        part('housing', bm_box(-0.06, 0.06, -0.17, 0.10, -0.065, 0.06), dark, 0.008)
        part('motor', bm_cyl_y(0.035, 0.10, 0.16), black)
        part('spade', bm_box(-0.04, 0.04, 0.15, 0.17, -0.09, 0.03), black, 0.004)
        part('grip', bm_box(-0.015, 0.015, 0.11, 0.15, -0.13, -0.04), black, 0.004)
        part('handle', bm_box(-0.012, 0.012, -0.20, -0.02, 0.11, 0.13), black, 0.004)
        part('post1', bm_box(-0.01, 0.01, -0.19, -0.17, 0.05, 0.12), black)
        part('post2', bm_box(-0.01, 0.01, -0.05, -0.03, 0.05, 0.12), black)
        part('ammo', bm_box(0.055, 0.15, -0.12, 0.06, -0.14, 0.0), olive, 0.006)
        part('chute', bm_box(0.04, 0.06, -0.08, -0.02, -0.03, 0.03), black)
        G['spin'] = spin = empty(tag + '_spin', G['root'], (0, -0.17, 0))
        for k in range(6):
            a = k * math.pi / 3
            G['meshes'].append(make(f'{tag}_brl{k}', bm_cyl_y(0.012, 0.0, -0.40, x=0.038 * math.cos(a),
                                                                 z=0.038 * math.sin(a), seg=10), dark, spin))
        for nm, y0, y1, rr in (('ring1', -0.02, -0.06, 0.058), ('ring2', -0.19, -0.21, 0.054), ('ring3', -0.36, -0.39, 0.055)):
            G['meshes'].append(make(f'{tag}_{nm}', bm_cyl_y(rr, y0, y1, seg=16), black, spin))
        muzzle = (0, -0.58, 0.0)
    elif kind == 'anvil':
        G = build_gun('remote', tag, parent)
        G['is_anvil'] = True
        return G
    elif kind == 'remote':                           # drop rounds: a toy remote with one big red button
        # held with gun_rot (90, 0, 0): local +Z faces the camera (the button side), local +Y points up (antenna)
        red = mat_basic(tag + '_red', '#E3241B', 0.3)
        b = red.node_tree.nodes['Principled BSDF']
        b.inputs['Emission Color'].default_value = col('#FF3A2A')
        b.inputs['Emission Strength'].default_value = 0.0
        G['btn_glow'] = b.inputs['Emission Strength']
        part('body', bm_box(-0.065, 0.065, -0.13, 0.11, -0.03, 0.03), grey, 0.012)
        part('face', bm_box(-0.055, 0.055, -0.115, 0.095, 0.03, 0.036), black)
        part('btn', bm_box(-0.042, 0.042, -0.07, 0.014, 0.036, 0.075), red, 0.01)
        part('stem', bm_cyl_y(0.008, 0.11, 0.26, z=0.0), dark)
        part('tip', bm_box(-0.016, 0.016, 0.255, 0.287, -0.016, 0.016), red, 0.004)
        muzzle = (0, -0.028, 0.075)
    else:   # sniper
        part('recv', bm_box(-0.034, 0.034, -0.20, 0.12, -0.05, 0.04), grey, 0.005)
        part('barrel', bm_cyl_y(0.016, -0.20, -1.02), silver)
        part('brake', bm_box(-0.024, 0.024, -1.09, -1.00, -0.022, 0.022), dark, 0.004)
        part('guard', bm_box(-0.03, 0.03, -0.56, -0.20, -0.042, 0.03), grey, 0.005)
        part('scope', bm_cyl_y(0.022, -0.14, 0.16, z=0.09), black)
        part('bell1', bm_cyl_y(0.03, -0.21, -0.14, z=0.09), black)
        part('bell2', bm_cyl_y(0.027, 0.16, 0.21, z=0.09), black)
        part('mount1', bm_box(-0.012, 0.012, -0.10, -0.07, 0.035, 0.075), dark)
        part('mount2', bm_box(-0.012, 0.012, 0.08, 0.11, 0.035, 0.075), dark)
        part('mag', bm_box(-0.02, 0.02, -0.07, 0.0, -0.17, -0.05), dark, 0.004)
        part('grip', bm_box(-0.02, 0.02, 0.05, 0.10, -0.15, -0.05), dark, 0.004)
        part('stock', bm_box(-0.028, 0.028, 0.12, 0.50, -0.10, 0.03), grey, 0.008)
        part('cheek', bm_box(-0.024, 0.024, 0.20, 0.40, 0.03, 0.06), dark, 0.006)
        for s in (1, -1):
            part(f'bipod{s}', bm_cyl_y(0.006, -0.55, -0.86, x=0.016 * s, z=-0.045), dark)
        muzzle = (0, -1.10, 0.0)
    gs = GUN_SCALE.get(kind, 1.0)                    # chunky toy-like guns read at phone size
    G['root'].scale = (gs, gs, gs)
    G['muzzle'] = empty(tag + '_muzzle', parent, Vector(muzzle) * gs)
    G['muzzle_local'] = Vector(muzzle) * gs
    return G

# ============================================================== enemy poses (enemy body space, degrees)


EPOSES = {
    'port':        {'gun_loc': (0.02, -0.21, 0.42), 'gun_rot': (-90, -45, 0), 'armR': (-55, 0, -25), 'armL': (-62, 0, 35)},
    'aim':         {'gun_loc': (-0.10, -0.22, 0.50), 'gun_rot': (0, 0, -55), 'armR': (-85, 0, -45), 'armL': (-80, 0, -68)},
    'low':         {'gun_loc': (-0.05, -0.22, 0.32), 'gun_rot': (35, 0, -40), 'armR': (-45, 0, -30), 'armL': (-50, 0, -50)},
    'aim_smg':     {'gun_loc': (-0.08, -0.24, 0.47), 'gun_rot': (0, 0, -55), 'armR': (-82, 0, -45), 'armL': (-76, 0, -62)},
    'lowered':     {'gun_loc': (-0.02, -0.20, 0.25), 'gun_rot': (62, 0, -30), 'armR': (-30, 0, -20), 'armL': (-35, 0, -30)},
    'carry':       {'gun_loc': (-0.34, -0.12, 0.30), 'gun_rot': (-90, 0, 0), 'armR': (-22, 0, -8), 'armL': (-58, 0, 48)},
    'aim_sniper':  {'gun_loc': (-0.12, -0.22, 0.50), 'gun_rot': (0, 0, -55), 'armR': (-85, 0, -45), 'armL': (-80, 0, -68)},
    'hold_down':   {'gun_loc': (-0.06, -0.30, 0.36), 'gun_rot': (90, 0, 0), 'armR': (-35, 0, -15), 'armL': (-40, 0, 15)},
    'mini_low':    {'gun_loc': (-0.04, -0.16, 0.20), 'gun_rot': (30, 0, -40), 'armR': (-30, 0, -15), 'armL': (-48, 0, -40)},
    'mini_aim':    {'gun_loc': (-0.10, -0.20, 0.27), 'gun_rot': (-5, 0, -55), 'armR': (-48, 0, -35), 'armL': (-68, 0, -62)},
    # drop rounds: the remote held in both hands at the chest, shown to us, and the press (a small dip)
    'remote':      {'gun_loc': (-0.04, -0.30, 0.38), 'gun_rot': (90, 0, 0), 'armR': (-38, 0, -14), 'armL': (-42, 0, 14)},
    'remote_up':   {'gun_loc': (-0.04, -0.36, 0.50), 'gun_rot': (80, 0, 0), 'armR': (-62, 0, -12), 'armL': (-66, 0, 12)},
    'remote_press': {'gun_loc': (-0.04, -0.35, 0.45), 'gun_rot': (86, 0, 0), 'armR': (-56, 0, -12), 'armL': (-60, 0, 12)},
}


def build_anvil(tag, scale=1.0):
    """Sculpted dark cast-iron anvil (in metres, origin at bottom centre) for F2 falling-hazard ladders."""
    root = empty(tag + '_anvil', None, (0, 0, -20.0))
    iron = mat_basic(tag + '_anvilm', '#262930', rough=0.38, metal=0.72)
    top_m = mat_basic(tag + '_anvilt', '#6D7482', rough=0.26, metal=0.86)
    parts = [
        ('foot', bm_box(-0.27, 0.27, -0.15, 0.15, 0.0, 0.11), iron, 0.016),
        ('waist', bm_box(-0.18, 0.18, -0.11, 0.11, 0.10, 0.21), iron, 0.012),
        ('col', bm_box(-0.125, 0.125, -0.09, 0.09, 0.20, 0.34), iron, 0.010),
        ('body', bm_box(-0.29, 0.29, -0.16, 0.16, 0.33, 0.53), top_m, 0.018),
        ('hornL', bm_box(-0.46, -0.27, -0.095, 0.095, 0.39, 0.515), top_m, 0.015),
        ('heelR', bm_box(0.27, 0.42, -0.12, 0.12, 0.40, 0.525), top_m, 0.015),
    ]
    meshes = []
    for nm, bm, mat, bev in parts:
        meshes.append(make(f'{tag}_av_{nm}', bm, mat, root, bevel=bev, seg=2))
    root.scale = (scale, scale, scale)
    return {'root': root, 'meshes': meshes, 'scale': scale}


def pose_enemy(f, name, interp='CONSTANT', ease='AUTO', back=None, kick=None):
    E = ENEMY
    P = EPOSES[name]
    EPOSE_LOG.append((int(f), name))
    loc, rot = Vector(P['gun_loc']), eul(P['gun_rot'])
    if kick:
        loc = loc + rot.to_matrix() @ Vector((0, kick[0], 0))
        rot = Euler((rot.x - D(kick[1]), rot.y, rot.z))
    key(E.gun, 'location', f, loc, interp, ease, back=back)
    key(E.gun, 'rotation_euler', f, rot, interp, ease, back=back)
    key(E.armR, 'rotation_euler', f, eul(P['armR']), interp, ease, back=back)
    key(E.armL, 'rotation_euler', f, eul(P['armL']), interp, ease, back=back)


def move_enemy(f0, f1, a, b, interp='QUAD', ease='EASE_IN_OUT', back=None):
    pose_enemy(f0, a, interp, ease, back)
    pose_enemy(f1, b)


# ============================================================== life events (routines report, life_layer() acts)
# Measured 2026-12-09 (make.py motion, versus.py motion): our hero stood still 65-77 % of the time, the enemy
# 69-91 %; the references 16-44 % and 29-72 %. Their characters keep reacting for seconds after a hit, turn their
# heads between beats, shift their weight, and every bullet twists the body. Routines key the acting and report
# what happened here; life_layer() adds the rest on top of their keys.

HITS = []        # (rig, frame, strength, kind): 'hit' = a round lands on the rig, 'recoil' = the rig fires
HUSH = []        # (rig, f0, f1): the rig is thrown or blown apart; the life layer leaves it alone
LOOKS = []       # (rig, frame, yaw deg or 'camera' / 'other' / 'glance', pitch deg (+ = down), hold s): an acted head turn
SLOWMO = []      # (f0, f1, rate): idle motion and reactions slow down with the picture
EPOSE_LOG = []   # (frame, pose): the enemy is aiming from an aim pose until its next other pose
AIM_POSES = {'aim', 'aim_smg', 'aim_sniper', 'mini_aim'}


def react(R, f, k=1.0, kind='hit'):
    """A round lands on R at frame f (k: 0.1 a minigun round, 0.35 an SMG round, 1-2 a shotgun or sniper hit), or
    with kind='recoil', R fires. Each one becomes a stagger that lasts seconds (life_layer)."""
    HITS.append((R, int(f), float(k), kind))


def hush(R, f0, f1=None):
    HUSH.append((R, int(f0), int(END + 1 if f1 is None else f1)))


def look(R, f, yaw, pitch=0.0, hold=0.8):
    LOOKS.append((R, int(f), yaw, float(pitch), float(hold)))


def slowmo(f0, f1, rate=0.25):
    SLOWMO.append((int(f0), int(f1), float(rate)))


SHAKES = []        # (frame, amplitude in degrees, seconds): baked onto the camera's rotation at the end


def shake(f, amp=0.8, dur=0.25):
    """Camera jolt: a decaying random wobble of the camera's aim, starting at frame f. Every shot, impact and
    blow-up calls it; bake_shakes() adds overlapping ones together."""
    SHAKES.append((int(f), float(amp), float(dur)))


def bake_shakes():
    if not SHAKES:
        return
    base = (D(90), 0.0, 0.0)
    live = {}
    noise = random.Random(SPEC.get('seed', 7) * 31 + 5)
    for f0, amp, dur in SHAKES:
        n = max(2, F(dur))
        for i in range(n + 1):
            k = (1.0 - i / n) ** 2 * amp
            d = live.setdefault(f0 + i, [0.0, 0.0, 0.0])
            d[0] += D(k * noise.uniform(-1, 1))
            d[1] += D(0.5 * k * noise.uniform(-1, 1))
            d[2] += D(k * noise.uniform(-1, 1))
    frames = sorted(live)
    key(CAM, 'rotation_euler', 0, base, 'CONSTANT')
    for f in frames:
        if f - 1 not in live and f - 1 >= 0:
            key(CAM, 'rotation_euler', f - 1, base, 'LINEAR')
        d = live[f]
        key(CAM, 'rotation_euler', f, (base[0] + d[0], d[1], d[2]), 'LINEAR')
        if f + 1 not in live:
            key(CAM, 'rotation_euler', f + 1, base, 'CONSTANT')


def recoil(f, pose, kick=0.05, climb=8.0, back_dur=0.25):
    shake(f, 18.0 * kick, 0.28)
    pose_enemy(f, pose, 'EXPO', 'EASE_OUT')
    pose_enemy(f + max(1, F(0.04)), pose, 'SINE', 'EASE_IN_OUT', kick=(kick, climb))
    pose_enemy(f + max(2, F(0.04 + back_dur)), pose)

# ============================================================== shared beats


def helmet_drop(A, r, h0=0.42, t_land=0.15, hover=0.0):
    hp = A['helmet']
    t = 0.0
    if hover:
        key(hp, 'location', r(0), (0, 0, h0 + 0.05), 'SINE', 'EASE_IN_OUT')
        key(hp, 'rotation_euler', r(0), eul((0, -6, 8)), 'SINE', 'EASE_IN_OUT')
        key(hp, 'location', r(hover * 0.5), (0, 0, h0 + 0.025), 'SINE', 'EASE_IN_OUT')
        key(hp, 'rotation_euler', r(hover * 0.5), eul((0, 5, -5)), 'SINE', 'EASE_IN_OUT')
        t = hover
    key(hp, 'location', r(t), (0, 0, h0), 'QUAD', 'EASE_IN')
    key(hp, 'rotation_euler', r(t), eul((0, 9, -6)) if not hover else eul((0, 0, 0)), 'QUAD', 'EASE_IN')
    key(hp, 'location', r(t + t_land), (0, 0, 0), 'QUAD', 'EASE_OUT')
    key(hp, 'rotation_euler', r(t + t_land), (0, 0, 0), 'CONSTANT')
    key(hp, 'location', r(t + t_land + 0.06), (0, 0, 0.02), 'QUAD', 'EASE_IN')
    key(hp, 'location', r(t + t_land + 0.13), (0, 0, 0), 'CONSTANT')


def visor_close(A, f0, f1):
    if A['visor']:
        tween(A['visor'], 'rotation_euler', f0, eul((100, 0, 0)), f1, (0, 0, 0), 'QUAD', 'EASE_IN')


def fall_path(ob, f_start, v, w, floor_z, max_t=1.4, restitution=0.32):
    """Ballistic fall in the parent's space (Z up) with one bounce, baked per frame."""
    p, r = ob.location.copy(), Vector(ob.rotation_euler[:])
    dt, g = 1.0 / FPS, 9.81
    frames, locs, rots = [f_start], [p.copy()], [r.copy()]
    bounces = 0
    for k in range(1, int(max_t * FPS)):
        v.z -= g * dt
        p += v * dt
        r += w * dt
        if p.z < floor_z:
            p.z = floor_z
            if bounces == 0:
                v = Vector((v.x * 0.5, v.y * 0.5, -v.z * restitution))
                w *= 0.4
            else:
                v = Vector((v.x * 0.55, v.y * 0.55, 0.0))
                w *= 0.4
            bounces += 1
        frames.append(f_start + k)
        locs.append(p.copy())
        rots.append(r.copy())
        if bounces >= 2 and v.length < 0.03:
            break
    bake(ob, 'location', frames, locs)
    bake(ob, 'rotation_euler', frames, rots)


def ballistic(ob, f_start, p0, v, life, g=9.81, floor_z=0.01):
    dt = 1.0 / FPS
    p, v = p0.copy(), v.copy()
    frames, locs = [], []
    for k in range(max(2, int(life * FPS) + 1)):
        frames.append(f_start + k)
        locs.append(p.copy())
        v.z -= g * dt
        p += v * dt
        if p.z < floor_z:
            p.z, v.z = floor_z, -v.z * 0.3
    bake(ob, 'location', frames, locs)
    return frames[-1]


FX = {}


def fx_mats():
    FX['frag'] = mat_emit('fx_frag', '#FFFFFF', 3.0)[0]
    FX['blood'] = mat_basic('fx_blood', '#B0001C', 0.06, 0.0, 1.0)
    FX['brass'] = mat_basic('fx_brass', '#C9A045', 0.25, 1.0)
    FX['copper'] = mat_basic('fx_copper', '#D0806A', 0.3, 1.0)
    FX['speck'] = mat_basic('fx_speck', '#121214', 0.6)

# ============================================================== effects library (house style, from the 2026-12-08 audit)
# Every gun effect is built from these, so all routines share one look (see LESSONS.md, "Effects"):
#   sprite()        a camera-facing plane with a soft procedural texture: smoke, fire, flash, glow, streak.
#                   One shared material per kind; a sprite's tint and opacity are its object colour
#                   (Object Info Color / Alpha), so one material serves hundreds of sprites.
#   muzzle_flash()  a warm light that swells over ~3 frames (never a one-frame white-out), a star flash and a
#                   forward tongue at the barrel, and a thin white streak to the target.
#   fireball()      an orange burst inside the hit that cools to red; smoke takes over.
#   shard_burst()   a spray of small armour shards that glitter as they tumble (a facet facing the camera flashes).
#   ricochet()      a red-orange flash and a white star at the impact, long white streaks flying off across the
#                   frame for 3-5 frames, short spark streaks and dark specks.
#   smoke_trail()   a stream of soft see-through puffs that rise, curl, grow and thin out.
# Targets measured on the references: a flash lifts the frame ~0.04-0.06 mean luminance and peaks after ~100 ms;
# hit debris flies ~0.3 s; ricochet streaks cross much of the frame; smoke lives 1-2 s and fades as it spreads.

SPRITE_ME, SPRITE_MAT = {}, {}
SPRITE_CLOCK = {'smoke': 0.45, 'fire': 2.5, 'flash': 0.0, 'glow': 0.0, 'streak': 0.0}   # noise drift per second


def sprite_mat(kind):
    """The shared material for one sprite kind. Emission (unlit, so it reads the same in every studio) mixed
    with transparency by alpha = texture mask x object colour alpha."""
    if kind in SPRITE_MAT:
        return SPRITE_MAT[kind]
    m = bpy.data.materials.new('fx_sprite_' + kind)
    m.use_nodes = True
    m.use_backface_culling = False
    nt = m.node_tree
    nt.nodes.clear()
    blended(m)
    tc, oi = N(nt, 'ShaderNodeTexCoord'), N(nt, 'ShaderNodeObjectInfo')
    sp = N(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sp.inputs[0])
    x, y = sp.outputs['X'], sp.outputs['Y']
    d = mth(nt, 'MULTIPLY', mth(nt, 'SQRT', mth(nt, 'ADD', mth(nt, 'MULTIPLY', x, x), mth(nt, 'MULTIPLY', y, y))), 2.0)
    clock = N(nt, 'ShaderNodeValue')
    clock.outputs[0].default_value = 0.0
    clock.outputs[0].keyframe_insert('default_value', frame=0)
    clock.outputs[0].default_value = END / FPS * SPRITE_CLOCK[kind]
    clock.outputs[0].keyframe_insert('default_value', frame=END)
    for fc in nt.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

    def noise(scale, detail=4.0, rough=0.6):
        nz = N(nt, 'ShaderNodeTexNoise')
        nz.noise_dimensions = '4D'
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = scale, detail
        nz.inputs['Roughness'].default_value = rough
        feed(nt, nz.inputs['W'], mth(nt, 'ADD', clock.outputs[0], mth(nt, 'MULTIPLY', oi.outputs['Random'], 61.0)))
        return mth(nt, 'SUBTRACT', nz.outputs['Fac'], 0.5)          # about -0.3..0.3

    strength = {'smoke': 1.1, 'fire': 4.0, 'flash': 7.0, 'glow': 6.0, 'streak': 10.0}[kind]
    if kind == 'smoke':
        n = noise(2.2)
        mask = maprange(nt, mth(nt, 'ADD', d, mth(nt, 'MULTIPLY', n, 1.1)), 0.4, 0.92, 1.0, 0.0, smooth=True)
        # x1.5 then clamp: a solid core with soft edges. AgX compresses half-transparent darks so much that dark
        # smoke at 50-60 % core opacity barely shows (tested 2026-12-08: alpha 0.5 black darkened the sky ~8 %)
        alpha = mth(nt, 'MINIMUM', mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', mask, maprange(nt, n, -0.22, 0.22, 0.6, 1.0)),
                                       1.5), 1.0)
        shade = maprange(nt, mth(nt, 'ADD', y, mth(nt, 'MULTIPLY', n, 0.6)), -0.45, 0.45, 0.5, 1.0)  # lit from above
        color = mixrgb(nt, 1.0, oi.outputs['Color'], mixrgb(nt, shade, (0, 0, 0, 1), (1, 1, 1, 1)), 'MULTIPLY')
    elif kind == 'fire':
        n = noise(2.6)
        heat = maprange(nt, mth(nt, 'ADD', d, mth(nt, 'MULTIPLY', n, 0.9)), 0.05, 0.9, 1.0, 0.0, smooth=True)
        ramp = N(nt, 'ShaderNodeValToRGB')
        els = ramp.color_ramp.elements
        els[0].position, els[1].position = 0.0, 1.0
        for pos in (0.3, 0.6, 0.85):
            els.new(pos)
        for i, c in enumerate(((0.25, 0.02, 0.0, 1), (0.9, 0.16, 0.01, 1), (1.0, 0.5, 0.06, 1), (1.0, 0.82, 0.4, 1),
                               (1.0, 1.0, 0.9, 1))):
            els[i].color = c
        feed(nt, ramp.inputs['Fac'], heat)
        color = mixrgb(nt, 1.0, ramp.outputs['Color'], oi.outputs['Color'], 'MULTIPLY')
        alpha = maprange(nt, heat, 0.0, 0.3)
    elif kind == 'flash':
        ang = mth(nt, 'ARCTAN2', y, x)
        s1 = mth(nt, 'POWER', mth(nt, 'ABSOLUTE', mth(nt, 'COSINE', mth(nt, 'MULTIPLY', ang, 3.0))), 6.0)
        s2 = mth(nt, 'MULTIPLY', mth(nt, 'POWER', mth(nt, 'ABSOLUTE', mth(nt, 'COSINE',
                 mth(nt, 'ADD', mth(nt, 'MULTIPLY', ang, 5.0), 0.7))), 10.0), 0.6)
        reach = mth(nt, 'ADD', mth(nt, 'MULTIPLY', mth(nt, 'MAXIMUM', s1, s2), 0.72), 0.22)
        alpha = maprange(nt, mth(nt, 'DIVIDE', d, reach), 0.25, 1.0, 1.0, 0.0, smooth=True)
        core = maprange(nt, d, 0.0, 0.38, 1.0, 0.0, smooth=True)
        color = mixrgb(nt, 1.0, mixrgb(nt, core, (1.0, 0.4, 0.05, 1), (1.0, 0.95, 0.8, 1)), oi.outputs['Color'], 'MULTIPLY')
    elif kind == 'glow':
        alpha = mth(nt, 'POWER', maprange(nt, d, 0.0, 1.0, 1.0, 0.0), 2.2)
        color = oi.outputs['Color']
    else:                                   # streak: plane x -1 (tail) .. 0 (head), y -0.5..0.5
        across = mth(nt, 'POWER', maprange(nt, mth(nt, 'ABSOLUTE', y), 0.0, 0.5, 1.0, 0.0, smooth=True), 1.5)
        alpha = mth(nt, 'MULTIPLY', across, mth(nt, 'POWER', maprange(nt, x, -1.0, -0.06), 1.3))
        color = oi.outputs['Color']
    em, tr, mx, out = (N(nt, 'ShaderNodeEmission'), N(nt, 'ShaderNodeBsdfTransparent'), N(nt, 'ShaderNodeMixShader'),
                       N(nt, 'ShaderNodeOutputMaterial'))
    nt.links.new(color, em.inputs['Color'])
    em.inputs['Strength'].default_value = strength
    feed(nt, mx.inputs['Fac'], mth(nt, 'MULTIPLY', alpha, oi.outputs['Alpha']))
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    SPRITE_MAT[kind] = m
    return m


def sprite_mesh(kind):
    if kind not in SPRITE_ME:
        me = bpy.data.meshes.new('fx_sprite_' + kind)
        x0, x1 = (-1.0, 0.0) if kind == 'streak' else (-0.5, 0.5)
        me.from_pydata([(x0, -0.5, 0), (x1, -0.5, 0), (x1, 0.5, 0), (x0, 0.5, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(sprite_mat(kind))
        SPRITE_ME[kind] = me
    return SPRITE_ME[kind]


def sprite(name, kind, loc, size, spin=0.0, rgba=(1.0, 1.0, 1.0, 1.0), stretch=1.0):
    """A camera-facing sprite. It copies the camera's rotation as if the camera were its parent, so its own
    rotation_euler.z spins it in the picture plane (local +x = screen right at spin 0) and it keeps facing the
    lens through camera shake and moves."""
    ob = bpy.data.objects.new(name, sprite_mesh(kind))
    COL.objects.link(ob)
    ob.location, ob.rotation_euler, ob.scale = loc, (0, 0, spin), (size * stretch, size, size)
    ob.color = rgba
    c = ob.constraints.new('COPY_ROTATION')
    c.target, c.mix_mode = CAM, 'BEFORE'
    ob.visible_shadow = False
    return ob


def screen_angle(v):
    """In-picture angle of a world direction (the camera looks along +y: screen x = world x, screen up = world z)."""
    return math.atan2(v.z, v.x)


def fx_muzzle(muz, chest, side=0.24):
    """Where a shot visibly leaves the barrel. Point-blank guns reach into the hero (shotgun) or right past him
    behind his back (the 1.4 m sniper), so the real muzzle is hidden by his body and a flash or smoke there is
    lost. Then use the point where the barrel meets his silhouette (torso side, enemy's side), at his front."""
    if muz.x < chest.x + side:
        return Vector((chest.x + side, chest.y - 0.03, muz.z))
    return muz.copy()


def fade(ob, f0, f_full, f_hold, f_end, a=1.0):
    """Opacity (object colour alpha): 0 at f0, a at f_full, held to f_hold, back to 0 at f_end."""
    key(ob, 'color', f0, 0.0, 'SINE', 'EASE_OUT', index=3)
    key(ob, 'color', max(f_full, f0 + 1), a, 'LINEAR', index=3)
    if f_hold > max(f_full, f0 + 1):
        key(ob, 'color', f_hold, a, 'SINE', 'EASE_IN_OUT', index=3)
    key(ob, 'color', max(f_end, f_hold + 1, f0 + 2), 0.0, 'CONSTANT', index=3)


def smoke_trail(tag, src, f0, f1, every=2, life=1.4, size=(0.06, 0.28), rise=0.7, curl=0.07, drift=(0.0, 0.0),
                rgba=(0.9, 0.9, 0.93, 0.6), kind='smoke', spread=0.02, period=1.1, front=0.22):
    """A stream of soft puffs born at src (a point, or a function frame -> point) every `every` frames from f0 to
    f1. Each fades in fast, rises `rise` m over `life` s on a curling path (a sideways sine whose phase follows
    its birth time, so the column snakes like real smoke), grows size[0] -> size[1] and thins out as it spreads.
    drift (x, z) in m/s leans the column (wind, or the hero turning away). front moves the source that far toward
    the camera: points on a character (chest_pt sits on the armour surface) are hidden by the head and helmet,
    which stick out further, so smoke born there vanishes as it rises."""
    out, L = [], max(4, F(life))
    for k, fb in enumerate(range(f0, f1 + 1, every)):
        p0 = (src(fb) if callable(src) else Vector(src)) + Vector((RND.uniform(-spread, spread), -front,
                                                                   RND.uniform(-spread, spread)))
        spin = RND.uniform(-0.5, 0.5)
        ob = sprite(f'{tag}{k}', kind, p0, size[0], spin, tuple(rgba[:3]) + (0.0,))
        ph = 2 * math.pi * fb / (period * FPS)
        frames, locs, scl = [], [], []
        for j in list(range(0, L, 2)) + [L]:
            u = j / L
            e = 1 - (1 - u) ** 2                      # grows fast at first, slowing as it spreads
            climb = 0.6 * u + 0.4 * e                 # rises gently from the source (a dense plume stays on it)
            side = curl * math.sin(ph + 3.2 * u) * (0.3 + u)
            frames.append(fb + j)
            locs.append(p0 + Vector((side + drift[0] * u * life, -0.02 * u, rise * climb + drift[1] * u * life)))
            s = size[0] + (size[1] - size[0]) * e
            scl.append((s, s, s))
        bake(ob, 'location', frames, locs)
        bake(ob, 'scale', frames, scl)
        tween(ob, 'rotation_euler', fb, (0, 0, spin), fb + L, (0, 0, spin + RND.uniform(-0.9, 0.9)), 'LINEAR')
        fade(ob, fb, fb + max(1, int(L * 0.12)), fb + int(L * 0.3), fb + L, rgba[3])
        window(ob, fb, fb + L + 1)
        out.append(ob)
    return out


def embers(tag, src, f0, f1, n=10, life=(0.6, 1.1), rise=(0.4, 0.9), size=0.04):
    """Glowing orange flecks riding up with a plume, flickering and dimming as they cool."""
    for k in range(n):
        fb = f0 + int((f1 - f0) * k / max(1, n - 1))
        p0 = (src(fb) if callable(src) else Vector(src)) + Vector((RND.uniform(-0.06, 0.06), -0.25, RND.uniform(-0.04, 0.04)))
        ob = sprite(f'{tag}{k}', 'glow', p0, size * RND.uniform(0.7, 1.3), 0.0, (1.0, 0.45, 0.1, 1.0))
        L = F(RND.uniform(*life))
        end = p0 + Vector((RND.uniform(-0.25, 0.1), 0.0, RND.uniform(*rise)))
        tween(ob, 'location', fb, p0, fb + L, end, 'SINE', 'EASE_OUT')
        frames = list(range(fb, fb + L + 1, 2))
        bake(ob, 'color', frames, [(1.0, 0.45 - 0.3 * (j / len(frames)), 0.1, RND.uniform(0.5, 1.0) * (1 - j / len(frames)))
                                   for j in range(len(frames))])
        window(ob, fb, fb + L + 1)


def muzzle_flash(tag, f, muz, aim, size=0.22, power=150.0, streak_to=None, light=True, color=(1.0, 0.66, 0.3)):
    """Gun fire, house style. The light swells over ~3 frames and dies over ~5, warm, so the hero keeps all his
    detail and only turns golden (the old one-frame 600 W flash turned him into a white blob). A star flash and
    a forward tongue sit at the barrel; a thin white streak runs to streak_to for two frames."""
    d = (aim - muz).normalized()
    ang = screen_angle(d)
    st = sprite(tag + '_star', 'flash', muz + d * size * 0.1, size, RND.uniform(0.0, 1.0))
    tg = sprite(tag + '_tongue', 'flash', muz + d * size * 0.6, size * 0.5, ang, stretch=2.6)
    for ob, s, k in ((st, size, (1.0, 1.0)), (tg, size * 0.5, (2.6, 1.0))):
        bake(ob, 'scale', [f, f + 1, f + 2], [(s * k[0] * m, s * m, s * m) for m in (0.75, 1.0, 0.55)])
        bake(ob, 'color', [f, f + 1, f + 2], [(1.0, 1.0, 1.0, 1.0), (1.0, 0.85, 0.6, 1.0), (1.0, 0.55, 0.25, 0.55)])
        window(ob, f, f + 3)
    if light:
        lt = point(tag + '_light', muz + Vector((0.1, -0.7, 0.25)), 0.0, color, 0.3)
        lt.data.use_shadow = False
        power *= 2.5                          # ~0.7 m away: same golden wash, no white hot spot on a close chest
        bake(lt.data, 'energy', [f - 1, f, f + 1, f + 2, f + 3, f + 4, f + 6, f + 8],
             [0.0, 0.35 * power, 0.75 * power, power, 0.7 * power, 0.42 * power, 0.12 * power, 0.0])
    if streak_to is not None:
        v = streak_to - muz
        s = sprite(tag + '_streak', 'streak', streak_to, 0.016, screen_angle(v), (1.0, 0.97, 0.9, 1.0))
        s.scale = (math.hypot(v.x, v.z), 0.016, 0.016)
        key(s, 'color', f, 1.0, 'LINEAR', index=3)
        key(s, 'color', f + 1, 0.45, 'CONSTANT', index=3)
        window(s, f, f + 2)


def flicker(light_ob, hits, power, decay=0.45):
    """One light for rapid fire: on each frame in hits it jumps to ~power, then decays by `decay` per frame."""
    hits = sorted(set(hits))
    if not hits:
        return
    hs, e, frames, vals = set(hits), 0.0, [], []
    for f in range(hits[0] - 1, hits[-1] + 8):
        e = max(e * decay, power * RND.uniform(0.75, 1.0)) if f in hs else e * decay
        frames.append(f)
        vals.append(e if e > power * 0.01 else 0.0)
    bake(light_ob.data, 'energy', frames, vals)


def fireball(tag, f, p, size=0.22, life=0.4, power=80.0, n=3):
    """An orange burst inside the hit: white-hot for a frame, then yellow, orange and dark red as it swells,
    rises a little and fades. Lights the chest from inside."""
    L = max(4, F(life))
    lt = point(tag + '_light', p + Vector((0.0, -0.15, 0.0)), 0.0, (1.0, 0.5, 0.16), 0.1)
    lt.data.use_shadow = False
    bake(lt.data, 'energy', [f - 1, f, f + 1, f + 2, f + L // 2, f + L],
         [0.0, 0.5 * power, power, 0.8 * power, 0.25 * power, 0.0])
    for k in range(n):
        fk = f + (k % 2)
        off = Vector((RND.uniform(-0.3, 0.3) * size, -0.04 - 0.02 * k, RND.uniform(-0.25, 0.3) * size))
        s = size * RND.uniform(0.75, 1.1)
        ob = sprite(f'{tag}_{k}', 'fire', p + off, s * 0.3, RND.uniform(0, 6.28))
        tween(ob, 'scale', fk, (s * 0.3,) * 3, fk + 2, (s,) * 3, 'EXPO', 'EASE_OUT')
        tween(ob, 'scale', fk + 2, (s,) * 3, fk + L, (s * 1.35,) * 3, 'SINE', 'EASE_OUT')
        tween(ob, 'location', fk, p + off, fk + L, p + off + Vector((0.0, 0.0, size * 0.6)), 'SINE', 'EASE_OUT')
        key(ob, 'color', fk, (1.0, 0.85, 0.6, 1.0), 'LINEAR')
        key(ob, 'color', fk + max(2, int(L * 0.35)), (1.0, 0.7, 0.45, 1.0), 'SINE', 'EASE_IN')
        key(ob, 'color', fk + L, (0.5, 0.2, 0.1, 0.0), 'CONSTANT')
        window(ob, fk, fk + L + 1)


def shard_mat(name, hexcol, metal):
    """Armour shard: the armour's colour and metal, plus a glint, so a face that turns to the camera flashes
    white as the shard tumbles (the glitter of the reference's chain burst)."""
    m, nt, b = new_mat(name)
    b.inputs['Base Color'].default_value = col(hexcol)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = 0.2
    lw = N(nt, 'ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.5
    b.inputs['Emission Color'].default_value = (1.0, 0.95, 0.85, 1.0)
    feed(nt, b.inputs['Emission Strength'], mth(nt, 'MULTIPLY', maprange(nt, lw.outputs['Facing'], 0.0, 0.25, 1.0, 0.0,
                                                                          smooth=True), 9.0))
    return m


def shard_burst(tag, f, p, n, hexcol, metal=0.9, dirv=(-1.0, -0.5, 0.4), cone=0.85, speed=(1.8, 4.6),
                life=(0.3, 0.6), size=(0.01, 0.026)):
    """A spray of small armour shards out of a hit, mostly along dirv, tumbling fast (so they glitter) and
    shrinking away after about a third of a second. One shared mesh for the whole burst."""
    me = bpy.data.meshes.new(tag + '_me')
    bm = bm_box(-1.0, 1.0, -0.35, 0.35, -0.7, 0.7)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(shard_mat(tag + '_m', hexcol, metal))
    base = Vector(dirv).normalized()
    for k in range(n):
        s = RND.uniform(*size)
        ob = bpy.data.objects.new(f'{tag}{k}', me)
        COL.objects.link(ob)
        ob.visible_shadow = False
        ob.rotation_euler = (RND.uniform(0, 6.3), RND.uniform(0, 6.3), RND.uniform(0, 6.3))
        v = (base + Vector((RND.uniform(-1, 1), RND.uniform(-1, 1), RND.uniform(-1, 1))) * cone).normalized()
        v *= RND.uniform(*speed)
        p0 = p + Vector((RND.uniform(-0.04, 0.04), RND.uniform(-0.02, 0.02), RND.uniform(-0.05, 0.05)))
        last = ballistic(ob, f, p0, v, RND.uniform(*life))
        r0 = Vector(ob.rotation_euler[:])
        w = Vector((RND.uniform(-25, 25), RND.uniform(-25, 25), RND.uniform(-25, 25)))
        tween(ob, 'rotation_euler', f, r0, last, r0 + w * ((last - f) / FPS), 'LINEAR')
        tween(ob, 'scale', f + int((last - f) * 0.6), (s, s, s), last, (0.0, 0.0, 0.0), 'QUAD', 'EASE_IN')
        key(ob, 'scale', f, (s, s, s), 'CONSTANT')
        window(ob, f, last + 1)


def flying_streak(name, f, p0, v, life, width=0.01, k=1.4, rgba=(1.0, 1.0, 1.0, 1.0), g=9.81, min_len=0.03):
    """A glowing streak (spark or ricochet) flying from p0: its head follows the path, it points along its
    screen velocity and its length is the distance covered in ~k frames, like motion blur."""
    ob = sprite(name, 'streak', p0, width, 0.0, rgba)
    dt, p, v = 1.0 / FPS, Vector(p0), Vector(v)
    frames, locs, rots, scl, prev = [], [], [], [], None
    for j in range(max(2, int(life * FPS) + 1)):
        a = screen_angle(v)
        if prev is not None:                       # unwrap, so the keys never spin the long way round
            a = prev + (a - prev + math.pi) % (2 * math.pi) - math.pi
        prev = a
        frames.append(f + j)
        locs.append(p.copy())
        rots.append((0.0, 0.0, a))
        scl.append((max(min_len, math.hypot(v.x, v.z) * dt * k), width, width))
        v.z -= g * dt
        p += v * dt
        if p.z < 0.01:
            p.z, v.z, v.x = 0.01, -v.z * 0.35, v.x * 0.6
    bake(ob, 'location', frames, locs)
    bake(ob, 'rotation_euler', frames, rots)
    bake(ob, 'scale', frames, scl)
    n = len(frames)
    key(ob, 'color', f + int(n * 0.55), rgba[3], 'SINE', 'EASE_IN', index=3)
    key(ob, 'color', f + n - 1, 0.0, 'CONSTANT', index=3)
    window(ob, f, f + n)
    return ob


SPECK_ME = []


def specks(tag, f, p, n, speed=(1.5, 3.5)):
    """Dark flecks knocked off by a hit (the reference ricochets throw black bits with the sparks)."""
    if not SPECK_ME:
        me = bpy.data.meshes.new('fx_speck')
        bm = bm_box(-1, 1, -0.5, 0.5, -0.8, 0.8)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(FX['speck'])
        SPECK_ME.append(me)
    for k in range(n):
        ob = bpy.data.objects.new(f'{tag}{k}', SPECK_ME[0])
        COL.objects.link(ob)
        ob.visible_shadow = False
        s = RND.uniform(0.009, 0.018)
        ob.scale = (s, s, s)
        ob.rotation_euler = (RND.uniform(0, 6.3), RND.uniform(0, 6.3), 0)
        v = Vector((RND.uniform(-1, 1), RND.uniform(-1.0, -0.2), RND.uniform(0.2, 1.2))).normalized() * RND.uniform(*speed)
        last = ballistic(ob, f, p, v, RND.uniform(0.35, 0.6))
        window(ob, f, last + 1)


def ricochet(tag, f, p, streaks=1, sparks=10, n_specks=4, flash=0.12, side=0.0):
    """A bullet bouncing off armour. A red-orange flash and a one-frame white star at the impact, long white
    streaks that fly off across the frame (3-5 frames each), short spark streaks and a few dark specks.
    side > 0 sends the streaks mostly screen-right, < 0 left, 0 either way."""
    q = p + Vector((0.0, -0.04, 0.0))
    gl = sprite(tag + '_glow', 'glow', q, flash, 0.0, (1.0, 0.36, 0.1, 1.0))
    bake(gl, 'scale', [f, f + 1, f + 2], [(flash,) * 3, (flash * 1.3,) * 3, (flash * 0.6,) * 3])
    bake(gl, 'color', [f, f + 1, f + 2], [(1.0, 0.5, 0.2, 1.0), (1.0, 0.36, 0.1, 0.8), (0.9, 0.25, 0.08, 0.35)])
    window(gl, f, f + 3)
    window(sprite(tag + '_star', 'flash', q + Vector((0.0, -0.01, 0.0)), flash * 0.9, RND.uniform(0, 1)), f, f + 1)
    for i in range(streaks):
        sx = side if side else RND.choice((-1.0, 1.0))
        dirn = Vector((sx * RND.uniform(0.5, 1.0), RND.uniform(-0.6, 0.1), RND.uniform(-0.15, 0.9))).normalized()
        flying_streak(f'{tag}_rs{i}', f, q, dirn * RND.uniform(14.0, 24.0), RND.uniform(0.1, 0.17), 0.015, 1.3,
                      (1.0, 0.96, 0.88, 1.0), g=0.0)
    for i in range(sparks):
        v = Vector((RND.uniform(-3.0, 3.0), RND.uniform(-2.5, 0.0), RND.uniform(0.5, 4.0)))
        flying_streak(f'{tag}_sp{i}', f, q, v, RND.uniform(0.12, 0.3), 0.007, 1.6, (1.0, 0.75, 0.35, 1.0))
    if n_specks:
        specks(tag + '_dk', f, q, n_specks)

# ============================================================== routines


def routine_fail_shotgun(t0, T):
    r = lambda x: F(t0 + x)   # noqa: E731
    H, E, A, G = HERO, ENEMY, T['armor_set'], T['gun_set']
    helmet_drop(A, r, 0.42, 0.15)
    set_face(H, r(0), 'angry')
    set_face(H, r(0.95), 'nervous')                # the gun levels at him
    set_face(H, F(t0 + 1.70) + 1, 'wide')
    set_face(E, r(0), 'angry')
    tween(H.head, 'rotation_euler', r(0.85), (0, 0, 0), r(1.05), eul((0, 0, 10)), 'SINE', 'EASE_IN_OUT')
    pose_enemy(r(0), 'port')
    move_enemy(r(0.75), r(1.05), 'port', 'aim', 'BACK', 'EASE_OUT', back=1.0)
    ff = 1.70
    recoil(r(ff), 'aim', 0.05, 10, 0.25)
    react(E, r(ff), 1.4, 'recoil')
    react(H, r(ff) + 1, 2.0)                  # the stagger lasts seconds; he looks down at the hole, then at us
    look(H, r(2.55), -6, 22, 0.9)
    look(H, r(3.9), 'camera', 4, 0.9)
    chest, muz = wp(H.chest_pt, r(ff)), wp(G['muzzle'], r(ff))
    tag = f"t{T['index']}_shot"
    # the shot (effects library): warm swelling flash at the barrel and a white streak to his chest, an orange
    # burst inside the chest, glittering armour shards, then smoke from the wound and a wisp from the barrel
    front = Vector((0.0, -0.07, 0.0))
    mz = fx_muzzle(muz, chest)
    muzzle_flash(tag + '_mf', r(ff), mz, chest, 0.24, 170.0, streak_to=chest + front)
    fireball(tag + '_fb', r(ff) + 1, chest + front, 0.24, 0.42)
    shard_burst(tag + '_sh', r(ff) + 1, chest + front, 70, A['hex'], 0.0 if A['kind'] == 'leather' else 0.9)
    if A['glow'] is not None:                 # leather smoulders a little round the hit (it used to glow white)
        key(A['glow'], 'default_value', r(ff), 0.0, 'SINE', 'EASE_OUT')
        key(A['glow'], 'default_value', r(ff + 0.1), 0.6, 'SINE', 'EASE_IN_OUT')
        key(A['glow'], 'default_value', r(ff + 0.6), 0.0, 'CONSTANT')
    if A['tint'] is not None:
        burnt = tuple(c * 0.45 for c in col(A['tint_base'])[:3]) + (1.0,)
        tween(A['tint'], 'default_value', r(1.80), col(A['tint_base']), r(2.0), burnt, 'SINE', 'EASE_IN_OUT')
    # the chest piece tears apart and flies off to screen-left; two strips stay as a sash
    keep = {2: ((0, -2.9 * PX, 6.5 * PX), eul((0, -38, 0)), (1.25, 0.8, 0.55)),
            3: ((-4.2 * PX, -0.6 * PX, 11.0 * PX), eul((15, 60, -10)), (0.6, 1.1, 0.7))}
    parts = A['chest_parts']
    for i, s in enumerate(parts):
        l0, r0, s0 = s.location.copy(), s.rotation_euler.copy(), s.scale.copy()
        f0, f1 = r(1.85 + 0.012 * i), r(1.97 + 0.015 * i)
        l1 = l0 + Vector((-(0.20 + 0.05 * i), -0.06 - 0.02 * i, 0.06 * (i % 3) - 0.04))
        r1 = Euler((r0.x + RND.uniform(-0.8, 0.8), r0.y + RND.uniform(0.6, 1.6), r0.z + RND.uniform(-0.7, 0.7)))
        tween(s, 'location', f0, l0, f1, l1, 'EXPO', 'EASE_OUT')
        tween(s, 'rotation_euler', f0, r0, f1, r1, 'EXPO', 'EASE_OUT')
        key(s, 'scale', f0, s0, 'CONSTANT')
        if len(parts) > 1 and i in keep:
            lk, rk, sk = keep[i]
            tween(s, 'location', f1, l1, r(2.5), Vector(lk), 'SINE', 'EASE_IN_OUT')
            tween(s, 'rotation_euler', f1, r1, r(2.5), rk, 'SINE', 'EASE_IN_OUT')
            tween(s, 'scale', f1, s0, r(2.5), sk, 'SINE', 'EASE_IN_OUT')
        else:
            tween(s, 'location', f1, l1, r(2.35), l1 + Vector((-0.5, -0.3, -0.25)), 'QUAD', 'EASE_IN')
            tween(s, 'scale', f1, s0, r(2.35), (0, 0, 0), 'QUAD', 'EASE_IN')
    # he is knocked round and his arm jolts
    tween(H.body, 'rotation_euler', r(1.84), (0, 0, 0), r(1.93), eul((0, 0, 17)), 'EXPO', 'EASE_OUT')
    tween(H.body, 'rotation_euler', r(1.93), eul((0, 0, 17)), r(2.5), eul((0, 0, 12)), 'SINE', 'EASE_IN_OUT')
    tween(H.armR, 'rotation_euler', r(1.85), H.rest['armR'], r(1.93), eul((-35, 3, -10)), 'EXPO', 'EASE_OUT')
    tween(H.armR, 'rotation_euler', r(1.93), eul((-35, 3, -10)), r(2.45), eul((-5, 3, 0)), 'SINE', 'EASE_IN_OUT')
    # soft white smoke curls up from the wound (it follows his chest as he turns) and a wisp from the barrel
    smoke_trail(tag + '_wound', lambda f: wp(H.chest_pt, f) + Vector((0.0, -0.1, 0.02)), r(ff + 0.15), r(ff + 1.9),
                every=2, life=1.5, size=(0.05, 0.24), rise=0.8, curl=0.08, drift=(-0.12, 0.0), rgba=(0.9, 0.9, 0.93, 0.28))   # thin wisps; 0.4 x1.5 hid his face
    smoke_trail(tag + '_barrel', lambda f: fx_muzzle(wp(G['muzzle'], f), chest), r(ff) + 3, r(ff + 1.1), every=3, life=1.1,
                size=(0.025, 0.12), rise=0.45, curl=0.04, rgba=(0.86, 0.86, 0.9, 0.4))
    if not GORE:                              # cartoon cut: dazed, stars round his head, no blood
        dizzy_stars(tag + '_dizzy', H, r(2.3), r(4.75))
        set_face(H, r(2.3), 'googly')
        set_face(H, r(3.85), 'wide')
        return
    # a glossy red stream down his side into a spreading pool (metaballs merge like liquid)
    hip = wp(H.hip_pt, r(2.4))
    mb = bpy.data.metaballs.new('fx_blood')
    mb.resolution, mb.render_resolution, mb.threshold = 0.04, 0.016, 0.6
    blood = bpy.data.objects.new('fx_blood', mb)
    COL.objects.link(blood)
    blood.location = (hip.x, hip.y, 0.0)
    mb.materials.append(FX['blood'])
    window(blood, r(2.38), F(T['end']))
    for k in range(8):
        el = mb.elements.new()
        el.type, el.radius = 'BALL', 0.0
        ts = 2.40 + 0.07 * k
        key(el, 'radius', r(ts) - 1, 0.0, 'CONSTANT')
        key(el, 'co', r(ts), (0, 0, hip.z), 'QUAD', 'EASE_IN')
        key(el, 'radius', r(ts), 0.075, 'CONSTANT')
        key(el, 'co', r(ts + 0.28), (-0.02 * k, -0.03, 0.04), 'CONSTANT')
    col_el = mb.elements.new()
    col_el.type = 'CAPSULE'
    col_el.rotation = (0.7071, 0.0, 0.7071, 0.0)       # capsule along Z
    key(col_el, 'radius', r(2.40), 0.0, 'QUAD', 'EASE_OUT')
    key(col_el, 'size_x', r(2.40), 0.0, 'QUAD', 'EASE_OUT')
    key(col_el, 'co', r(2.40), (0, 0, hip.z), 'QUAD', 'EASE_OUT')
    key(col_el, 'radius', r(2.75), 0.06, 'CONSTANT')
    key(col_el, 'size_x', r(2.75), hip.z / 2.0, 'CONSTANT')
    key(col_el, 'co', r(2.75), (0, -0.01, hip.z / 2.0), 'CONSTANT')
    for k in range(7):
        el = mb.elements.new()
        el.type, el.radius = 'ELLIPSOID', 0.0
        el.co = (-0.04 - 0.065 * k, RND.uniform(-0.12, 0.06), 0.0)
        el.size_x, el.size_y, el.size_z = 1.0, 0.8, 0.34
        ts = 2.6 + 0.3 * k
        tween(el, 'radius', r(ts), 0.0, r(ts + 1.2), RND.uniform(0.22, 0.32), 'SINE', 'EASE_OUT')


def routine_pass_smg(t0, T):
    r = lambda x: F(t0 + x)   # noqa: E731
    H, E, A, G = HERO, ENEMY, T['armor_set'], T['gun_set']
    helmet_drop(A, r, 0.38, 0.15)
    visor_close(A, r(0.183), r(0.283))
    set_face(H, r(0), 'angry')
    set_face(E, r(0), 'angry')
    set_face(E, r(3.25), 'worried')
    set_face(H, r(1.6), 'nervous')                  # the SMG comes up: he braces
    look(H, r(1.5), 'glance', 0, 0.3)
    set_face(H, r(3.2), 'smug')                     # not a scratch
    pose_enemy(r(0), 'low')
    move_enemy(r(1.583), r(1.763), 'low', 'aim_smg', 'BACK', 'EASE_OUT', back=1.2)
    b = BT.ROUTINES['pass_smg']['burst']
    tag = f"t{T['index']}_smg"
    muz, chest = wp(G['muzzle'], r(1.79)), wp(H.chest_pt, r(1.79))
    # rapid fire shares two lights: one at the barrel, one on his chest, flickering with every round
    gun_lt = point(tag + '_gunlight', muz + Vector((0.0, -0.2, 0.05)), 0.0, (1.0, 0.66, 0.3), 0.15)
    hit_lt = point(tag + '_hitlight', chest + Vector((0.0, -0.3, 0.0)), 0.0, (1.0, 0.45, 0.15), 0.1)
    for lt in (gun_lt, hit_lt):
        lt.data.use_shadow = False
    shots, hits = [], []
    for i in range(b['rounds']):
        ts = b['start'] + i * b['gap']
        fs = r(ts)
        fh = fs + 1
        tgt = chest + Vector((RND.uniform(-0.07, 0.07), -0.06, RND.uniform(-0.10, 0.10)))
        shake(fs, 0.3, 0.1)
        muzzle_flash(f'{tag}_mf{i}', fs, muz, tgt, 0.16, streak_to=tgt, light=False)
        # every round bounces off: flash, a long white ricochet across the frame, sparks, dark specks
        ricochet(f'{tag}_rc{i}', fh, tgt, streaks=1 + (i % 3 == 0))
        shots.append(fs)
        hits.append(fh)
        react(H, fh, 0.35)                    # every round twists him its own way; they add up to a push back
        react(E, fs, 0.3, 'recoil')
        jit = Euler((H.rest['armR'].x + RND.uniform(-0.08, 0.08), H.rest['armR'].y, H.rest['armR'].z + RND.uniform(-0.06, 0.06)))
        key(H.armR, 'rotation_euler', fh, jit, 'CONSTANT')
        key(H.armR, 'rotation_euler', fh + 2, H.rest['armR'], 'CONSTANT')
        jl = Euler((H.rest['armL'].x + RND.uniform(-0.06, 0.06), H.rest['armL'].y, H.rest['armL'].z))
        key(H.armL, 'rotation_euler', fh, jl, 'CONSTANT')
        key(H.armL, 'rotation_euler', fh + 2, H.rest['armL'], 'CONSTANT')
        pose_enemy(fs, 'aim_smg', kick=(0.012, 3.0))
        pose_enemy(fs + 1, 'aim_smg')
    flicker(gun_lt, shots, 45.0)
    flicker(hit_lt, hits, 30.0)
    move_enemy(r(3.433), r(3.733), 'aim_smg', 'lowered', 'SINE', 'EASE_IN_OUT')
    look(H, r(3.3), 'camera', 2, 0.8)          # the pass: a look at us
    look(E, r(3.8), 10, 16, 0.6)               # he stares at his gun
    last_shot = shots[-1] if shots else r(3.0)
    smoke_trail(tag + '_barrel', lambda f: wp(G['muzzle'], f), last_shot + 2, last_shot + F(1.2), every=3, life=1.1,
                size=(0.02, 0.1), rise=0.4, curl=0.04, rgba=(0.86, 0.86, 0.9, 0.4))


def routine_twist_sniper(t0, T):
    r = lambda x: F(t0 + x)   # noqa: E731
    H, E, A, G = HERO, ENEMY, T['armor_set'], T['gun_set']
    helmet_drop(A, r, 0.50, 0.20, hover=0.25)
    visor_close(A, r(0.50), r(0.57))
    set_face(H, r(0), 'angry')
    set_face(H, r(1.2), 'nervous')
    look(H, r(1.15), 'glance', 0, 1.0)               # watches the rifle swing level
    set_face(H, r(4.55), 'googly')
    set_face(H, r(6.75), 'confused')                # looks down at the pieces
    set_face(E, r(0), 'angry')
    set_face(E, r(5.05), 'blush')
    pose_enemy(r(0), 'carry')
    move_enemy(r(1.05), r(1.35), 'carry', 'aim_sniper', 'BACK', 'EASE_OUT', back=1.0)
    tween(E.head, 'rotation_euler', r(1.8), (0, 0, 0), r(2.4), eul((-6, 0, -8)), 'SINE', 'EASE_IN_OUT')
    fire = 2.75
    recoil(r(fire), 'aim_sniper', 0.08, 10, 0.5)
    react(E, r(fire), 1.6, 'recoil')
    slowmo(r(2.90), r(3.35), 0.2)
    muz, chest = wp(G['muzzle'], r(fire - 0.01)), wp(H.chest_pt, r(fire - 0.01))
    hit = chest + Vector((0.10, -0.03, 0.03))
    tag = f"t{T['index']}_snp"
    # the shot (effects library): a big warm flash at the barrel; no streak, the slow-motion bullet is the streak
    muz = fx_muzzle(muz, chest)           # the 1.4 m barrel ends behind his back: flash where it meets his side
    muzzle_flash(tag + '_mf', r(fire), muz, hit, 0.3, 110.0)   # 190 turned his pale helmet pure white for a frame
    # slow motion: grey puffs left along the bullet's path as it creeps in, and a dark plume off the barrel
    t_b0, t_b1 = r(2.90), r(3.35)
    smoke_trail(tag + '_path', lambda f: muz.lerp(hit, min(1.0, (f - t_b0) / max(1, t_b1 - t_b0))), t_b0, t_b1 - 1,
                every=1, life=1.5, size=(0.08, 0.3), rise=0.18, curl=0.03, rgba=(0.22, 0.22, 0.24, 0.7))
    smoke_trail(tag + '_barrel', lambda f: fx_muzzle(wp(G['muzzle'], f), chest), r(fire), r(fire + 0.6), every=2, life=1.6,
                size=(0.08, 0.34), rise=0.55, curl=0.06, rgba=(0.26, 0.26, 0.28, 0.75))
    # the bullet creeps in (slow motion), then sticks glowing in the armour
    d = (hit - muz).normalized()
    bul = empty('fx_bullet', None, muz, d.to_track_quat('-Y', 'Z').to_euler())
    b1 = make('fx_bullet_case', bm_cyl_y(0.011, -0.02, 0.03), FX['brass'], bul, smooth=True)
    b2 = make('fx_bullet_tip', bm_cyl_y(0.011, -0.05, -0.02), FX['copper'], bul, smooth=True)
    for ob in (b1, b2):
        window(ob, r(2.88), r(4.15))
    tween(bul, 'location', r(2.90), muz, r(3.35), hit - d * 0.03, 'LINEAR')
    glow = sprite(tag + '_glow', 'glow', hit - d * 0.02 + Vector((0.0, -0.04, 0.0)), 0.14, 0.0, (1.0, 0.6, 0.25, 1.0))
    window(glow, r(3.35), r(4.15))
    glt = point('fx_glowlight', hit - d * 0.08 + Vector((0, -0.1, 0)), 0.0, (1.0, 0.6, 0.3), 0.05)
    glt.data.use_shadow = False
    frames = list(range(r(3.35), r(4.15) + 1, 2))
    bake(glow, 'scale', frames, [(s, s, s) for s in (RND.uniform(0.1, 0.19) for _ in frames)])
    bake(glt.data, 'energy', frames + [r(4.15) + 1], [RND.uniform(80, 200) for _ in frames] + [0.0])
    key(glt.data, 'energy', r(3.35) - 1, 0.0, 'CONSTANT')
    for k in range(26):                      # sparks spit out of the hole as streaks
        v = Vector((RND.uniform(0.3, 2.2), RND.uniform(-1.0, -0.1), RND.uniform(0.2, 2.0))) * 1.5
        flying_streak(f'{tag}_sp{k}', r(3.40 + 0.028 * k), hit, v, 0.3, 0.007, 1.6, (1.0, 0.75, 0.35, 1.0))
    # a dense black plume with glowing embers streams up and away from the hole, then breaks up
    # reference: the plume is head-wide at once and climbs past the top of his head; two streams, big from birth
    src = hit + Vector((0.14, -0.06, 0.02))   # on the gun side of his chest, so it rises against the wall, not his armour
    smoke_trail(tag + '_plume', src, r(3.36), r(4.6), every=1, life=1.6, size=(0.24, 0.75), rise=1.1, curl=0.1,
                drift=(0.1, 0.0), rgba=(0.06, 0.06, 0.07, 1.0), spread=0.05)
    smoke_trail(tag + '_plume2', src + Vector((0.08, 0.0, 0.12)), r(3.40), r(4.4), every=2, life=1.4, size=(0.2, 0.6),
                rise=1.3, curl=0.12, drift=(0.16, 0.0), rgba=(0.1, 0.1, 0.11, 0.95), spread=0.06)
    embers(tag + '_em', src, r(3.40), r(4.2), n=12)
    shake(r(3.35), 1.1, 0.3)
    react(H, r(3.35), 1.3)
    look(H, r(3.6), -4, 22, 0.55)              # down at the glowing bullet in his chest
    tween(H.body, 'rotation_euler', r(3.35), (0, 0, 0), r(3.42), eul((0, 0, -4)), 'EXPO', 'EASE_OUT')
    tween(H.body, 'rotation_euler', r(3.42), eul((0, 0, -4)), r(3.8), (0, 0, 0), 'SINE', 'EASE_IN_OUT')
    # it comes back out of his mouth, swelling like a bubble, then flies at the camera
    mouth = wp(H.mouth_pt, r(4.55))
    bub = make('fx_bubble', bm_sphere(0.055, 20, 12), FX['copper'], loc=mouth + Vector((0, -0.03, 0)), smooth=True)
    window(bub, r(4.55), r(5.0))
    tween(bub, 'scale', r(4.55), (0.15,) * 3, r(4.95), (1, 1, 1), 'SINE', 'EASE_IN')
    start = mouth + Vector((0, -0.06, 0))
    end = CAM_LOC + Vector((0.62, 1.05, 0.85))
    gd = (end - start).normalized()
    gb = empty('fx_giant', None, start, gd.to_track_quat('-Y', 'Z').to_euler())
    gb.scale = (4.0, 4.0, 4.0)
    g1 = make('fx_giant_case', bm_cyl_y(0.011, -0.02, 0.05), FX['brass'], gb, smooth=True)
    g2 = make('fx_giant_tip', bm_cyl_y(0.011, -0.05, -0.02), FX['copper'], gb, smooth=True)
    g3 = make('fx_giant_nose', bm_sphere(0.011, 16, 8), FX['copper'], gb, loc=(0, -0.05, 0), smooth=True)
    for ob in (g1, g2, g3):
        window(ob, r(5.0), r(5.25))
    tween(gb, 'location', r(5.0), start, r(5.22), end, 'LINEAR')
    # he drops the rifle, blushes and turns away
    move_enemy(r(4.80), r(5.15), 'aim_sniper', 'hold_down', 'QUAD', 'EASE_IN_OUT')
    tween(E.root, 'rotation_euler', r(5.05), (0, 0, E.yaw), r(5.6), (0, 0, E.yaw - D(27)), 'SINE', 'EASE_IN_OUT')
    tween(E.head, 'rotation_euler', r(5.05), eul((-6, 0, -8)), r(5.5), eul((4, 0, 10)), 'SINE', 'EASE_IN_OUT')
    # his helmet tips over his eyes, then springs back
    hp = A['helmet']
    tween(hp, 'location', r(5.20), (0, 0, 0), r(5.42), (0, -0.01, -0.035), 'QUAD', 'EASE_OUT')
    tween(hp, 'rotation_euler', r(5.20), (0, 0, 0), r(5.42), eul((22, 0, -4)), 'QUAD', 'EASE_OUT')
    tween(hp, 'location', r(6.35), (0, -0.01, -0.035), r(6.45), (0, 0, 0), 'BACK', 'EASE_OUT', back=2.0)
    tween(hp, 'rotation_euler', r(6.35), eul((22, 0, -4)), r(6.45), (0, 0, 0), 'BACK', 'EASE_OUT', back=2.0)
    # late failure: the chest armour shatters top-down and the pieces pour to the floor
    parts = A['chest_parts']
    ztop = max(p.location.z for p in parts)
    floor_local = -12 * PX + 0.012
    for p in parts:
        delay = (ztop - p.location.z) * 0.45
        f0 = r(6.45 + delay)
        key(p, 'location', r(6.45) - 1, p.location.copy(), 'CONSTANT')
        key(p, 'rotation_euler', r(6.45) - 1, p.rotation_euler.copy(), 'CONSTANT')
        v = Vector((RND.uniform(-0.35, 0.35), RND.uniform(-0.55, -0.05), RND.uniform(0.0, 0.6)))
        w = Vector((RND.uniform(-9, 9), RND.uniform(-9, 9), RND.uniform(-6, 6)))
        fall_path(p, f0, v, w, floor_local)
    # a little green cloud behind him
    back = wp(H.back_pt, r(8.05))
    # behind him; he stands near the left edge by now, so the cloud swells round him and up instead of drifting off
    # he stands at the left edge by now and his body covers the whole cloud (probe: every puff was behind his
    # silhouette), so it leaves from behind his hip on the enemy's side and billows out into the gap between them
    src = Vector((back.x + 0.2, back.y, back.z - 0.1))
    react(H, r(6.47), 0.7)                     # the shatter: a jolt, a look down at the pieces, a look at us
    look(H, r(6.75), -5, 24, 0.7)
    react(H, r(8.0), 0.5)
    look(H, r(8.3), 'camera', 3, 0.8)
    smoke_trail(tag + '_gas', src, r(8.0), r(8.4), every=1, life=1.4, size=(0.28, 0.75), rise=0.45, curl=0.06,
                drift=(0.75, 0.0), rgba=(0.4, 0.85, 0.2, 1.0), spread=0.08, front=-0.02)


# ============================================================== reference 02: shred fail, minigun pass


def hole_image(name, seed, shirt_hex, n=96):
    """A torn shotgun hole: deep wound, torn shirt ring, ragged blood rim and spatter. Linear RGBA."""
    rng = np.random.default_rng(seed)
    yy, xx = (np.mgrid[0:n, 0:n] + 0.5) / n * 2 - 1
    th, rr = np.arctan2(yy, xx), np.hypot(xx, yy)
    edge = (0.74 + 0.09 * np.sin(5 * th + rng.uniform(0, 6)) + 0.06 * np.sin(9 * th + rng.uniform(0, 6))
            + 0.05 * np.sin(17 * th + rng.uniform(0, 6)))
    u = rr / edge
    img = np.zeros((n, n, 4), np.float32)

    def put(mask, hexc):
        img[mask, :3] = col(hexc)[:3]
        img[mask, 3] = 1.0
    rim, inner = ('#6E0410', '#3C0207') if GORE else ('#2B211C', '#17110E')    # cartoon cut: a scorched hole
    put(u < 1.0, rim)
    put(u < 0.86 + 0.08 * np.sin(13 * th), shirt_hex)
    put(u < 0.66 + 0.06 * np.sin(7 * th), inner)
    put(u < 0.44, '#080102')
    for _ in range(16):
        a, d = rng.uniform(0, 2 * np.pi), rng.uniform(0.82, 0.98)
        cx, cy = np.cos(a) * d, np.sin(a) * d
        put((xx - cx) ** 2 + (yy - cy) ** 2 < rng.uniform(0.002, 0.007), rim)
    return np_image(name, img, non_color=False)


def mat_decal(name, img, h):
    """Image decal on a plane spanning local x, z in -h..h; its alpha cuts the shape out."""
    m, nt, b = new_mat(name)
    ti = tex_xz(nt, img, -h, h, -h, h)
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(ti.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 0.55          # glossy decals mirror the pink studio and go pale
    b.inputs['Specular IOR Level'].default_value = 0.25
    return m


def blood_stream(mb, base, pts, t_on, r, radius=0.045, step=0.05):
    """A wobbly run of blood: metaball capsules joining world points pts (top first), flowing down from t_on."""
    caps = []
    for k in range(len(pts) - 1):
        a, b = pts[k] - base, pts[k + 1] - base
        d = b - a
        el = mb.elements.new()
        el.type = 'CAPSULE'
        el.co = (a + b) / 2
        el.size_x = d.length / 2
        el.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
        el.radius = 0.0
        key(el, 'radius', r(t_on + step * k) - 1, 0.0, 'CONSTANT')
        key(el, 'radius', r(t_on + step * k), radius * RND.uniform(0.85, 1.1), 'CONSTANT')
        caps.append(el)
    return caps


def wpos(ob, f, local):
    """World position of a point given in an object's local space, at frame f."""
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    return ob.evaluated_get(dg).matrix_world @ Vector(local)


def fleck_burst(tag, f0, p0, n, hexcol, metal=0.8, dirx=-1.0, speed=1.0, life=(0.7, 1.3), size=(0.012, 0.03)):
    """Small torn pieces thrown out of a hit, mostly toward dirx, bouncing on the floor."""
    m = mat_basic(tag + 'm', hexcol, 0.3, metal)
    for k in range(n):
        s = RND.uniform(*size)
        ob = make(f'{tag}{k}', bm_box(-s, s, -s * 0.3, s * 0.3, -s * 0.7, s * 0.7), m,
                  rot=(RND.uniform(0, 3), RND.uniform(0, 3), RND.uniform(0, 3)))
        v = Vector((dirx * RND.uniform(1.0, 3.2), RND.uniform(-1.2, 0.8), RND.uniform(0.2, 2.6))) * speed
        p = p0 + Vector((RND.uniform(-0.05, 0.05), RND.uniform(-0.03, 0.03), RND.uniform(-0.07, 0.07)))
        last = ballistic(ob, f0, p, v, RND.uniform(*life))
        r0 = Vector(ob.rotation_euler[:])
        w = Vector((RND.uniform(-20, 20), RND.uniform(-20, 20), RND.uniform(-20, 20)))
        tween(ob, 'rotation_euler', f0, r0, last, r0 + w * ((last - f0) / FPS), 'LINEAR')
        window(ob, f0, last + F(0.7))


def blood_mb(name, base):
    mb = bpy.data.metaballs.new(name)
    mb.resolution, mb.render_resolution, mb.threshold = 0.04, 0.018, 0.6
    ob = bpy.data.objects.new(name, mb)
    COL.objects.link(ob)
    ob.location = base
    mb.materials.append(FX['blood'])
    return mb, ob


def routine_fail_shred(t0, T):
    """Reference 02 round 1: three blasts open bigger and bigger holes, blood pools, the third blows him apart."""
    r = lambda x: F(t0 + x)   # noqa: E731
    H, E, A, G = HERO, ENEMY, T['armor_set'], T['gun_set']
    RT = BT.ROUTINES['fail_shred']
    tag, fend = f"t{T['index']}_shred", F(T['end'])
    shots = RT['shots']
    helmet_drop(A, r, 0.42, 0.15, hover=0.1)
    visor_close(A, r(0.30), r(0.40))
    set_face(H, r(0), 'angry')
    set_face(H, r(1.3), 'nervous')
    look(H, r(1.25), 'glance', 0, 1.0)
    set_face(H, r(shots[0] + 0.08), 'wide')
    set_face(E, r(0), 'angry')
    pose_enemy(r(0), 'port')
    move_enemy(r(1.20), r(1.50), 'port', 'aim', 'BACK', 'EASE_OUT', back=1.0)
    for tp in (1.95, 3.85, 5.75):                       # pump between shots: a small shove of the gun
        pose_enemy(r(tp), 'aim', 'SINE', 'EASE_IN_OUT')
        pose_enemy(r(tp + 0.08), 'aim', 'SINE', 'EASE_IN_OUT', kick=(-0.04, -3))
        pose_enemy(r(tp + 0.2), 'aim')
    # holes: decals on the chest that open at shot 1 and grow at shot 2
    fy = A['front_y'] * PX - 0.004
    holes = [((-0.9, 7.4), 4.3), ((1.8, 3.4), 3.6)]     # (x, z) px on the chest, half-size px
    dec = []
    for k, ((hx, hz), hs) in enumerate(holes):
        img = hole_image(f'{tag}_hole{k}', SPEC.get('seed', 7) + 13 * k, SPEC['hero']['shirt'])
        ob = make(f'{tag}_hole{k}', bm_plane_xz(-hs * PX, hs * PX, -hs * PX, hs * PX, 0.0),
                  mat_decal(f'{tag}_holem{k}', img, hs * PX), H.body, loc=(hx * PX, fy, hz * PX), scale=(0, 0, 0))
        window(ob, r(shots[0]), fend)
        key(ob, 'scale', r(0), (0, 0, 0), 'CONSTANT')
        dec.append(ob)
        # torn armour curling out round the rim, so the hole has an edge and not just a sticker
        curl_m = mat_basic(f'{tag}_curlm{k}', A['hex'], 0.35, 0.0 if A['kind'] == 'leather' else 0.8)
        for c in range(9):
            a = 2 * math.pi * c / 9 + RND.uniform(-0.25, 0.25)
            rr = hs * RND.uniform(0.72, 0.9)
            cu = make(f'{tag}_curl{k}_{c}', pbox(-0.55, 0.55, -0.12, 0.12, 0.0, RND.uniform(0.7, 1.3)), curl_m, ob,
                      loc=(math.cos(a) * rr * PX, -0.002, math.sin(a) * rr * PX),
                      rot=(D(40), math.pi / 2 - a, 0))     # X tilts it out of the chest, Y turns it to point outward
            window(cu, r(shots[k]), fend)
    tween(dec[0], 'scale', r(shots[0]) + 1, (0.25,) * 3, r(shots[0] + 0.12), (0.65,) * 3, 'EXPO', 'EASE_OUT')
    tween(dec[0], 'scale', r(shots[1]) + 1, (0.65,) * 3, r(shots[1] + 0.12), (1.0,) * 3, 'EXPO', 'EASE_OUT')
    tween(dec[1], 'scale', r(shots[1]) + 1, (0.3,) * 3, r(shots[1] + 0.12), (1.0,) * 3, 'EXPO', 'EASE_OUT')
    deep = mat_basic(tag + '_blood', '#7A000F', 0.07, 0.0, 1.0)      # deeper red than FX blood, like reference 02
    metal = 0.0 if A['kind'] == 'leather' else 0.8
    body_rot = [eul((0, 0, 0)), eul((0, 1, 6)), eul((0, 5, 13))]      # where he settles after each shot
    jolt = [eul((0, 3, 11)), eul((0, 8, 19))]
    for k, ts in enumerate(shots):
        recoil(r(ts), 'aim', 0.06, 12, 0.3)
        react(E, r(ts), 1.4, 'recoil')
        chest, muz = wp(H.chest_pt, r(ts)), wp(G['muzzle'], r(ts))
        # effects library: warm flash and streak, a burst inside the chest, a glittering spray of armour bits
        # (reference 02's chain bursts into hundreds of them), then smoke from the hole and the barrel
        front = Vector((0.0, -0.07, 0.0))
        muzzle_flash(f'{tag}_mf{k}', r(ts), fx_muzzle(muz, chest), chest, 0.24, 160.0, streak_to=chest + front)
        fireball(f'{tag}_fb{k}', r(ts) + 1, chest + front, 0.2 if k < 2 else 0.3, 0.35)
        shard_burst(f'{tag}_sh{k}_', r(ts) + 1, chest + front, 110 if k < 2 else 160, A['hex'], metal)
        fleck_burst(f'{tag}_bl{k}_', r(ts) + 1, chest + Vector((-0.10, 0.04, -0.03)), 8 if k < 2 else 26,
                    '#B0001C' if GORE else '#2B2522', 0.0, speed=0.8, size=(0.015, 0.035))
        if k < 2:
            smoke_trail(f'{tag}_wound{k}_', lambda f: wp(H.chest_pt, f) + Vector((0.0, -0.1, 0.02)), r(ts + 0.12),
                        r(ts + 1.1), every=2, life=1.3, size=(0.06, 0.28), rise=0.7, curl=0.07, drift=(-0.1, 0.0),
                        rgba=(0.93, 0.93, 0.95, 0.45))
        smoke_trail(f'{tag}_barrel{k}_', lambda f, c=chest: fx_muzzle(wp(G['muzzle'], f), c), r(ts) + 3, r(ts + 0.9),
                    every=3, life=1.0,
                    size=(0.025, 0.11), rise=0.4, curl=0.04, rgba=(0.86, 0.86, 0.9, 0.4))
        if k == 2:
            break
        react(H, r(ts) + 1, 1.8)
        look(H, r(ts + 0.75), -6, 20, 0.5)          # down at the hole
        tween(H.body, 'rotation_euler', r(ts), body_rot[k], r(ts + 0.08), jolt[k], 'EXPO', 'EASE_OUT')
        tween(H.body, 'rotation_euler', r(ts + 0.08), jolt[k], r(ts + 0.7), body_rot[k + 1], 'SINE', 'EASE_IN_OUT')
        tween(H.head, 'rotation_euler', r(ts), (0, 0, 0), r(ts + 0.07), eul((-10, 0, 6)), 'EXPO', 'EASE_OUT')
        tween(H.head, 'rotation_euler', r(ts + 0.07), eul((-10, 0, 6)), r(ts + 0.6), eul((0, 0, 4)), 'SINE', 'EASE_IN_OUT')
        for side in ('L', 'R'):
            a0 = H.rest['arm' + side]
            kick = Euler((a0.x - D(25), a0.y, a0.z + D(15 if side == 'L' else -15)))
            tween(H.arms[side], 'rotation_euler', r(ts), a0, r(ts + 0.07), kick, 'EXPO', 'EASE_OUT')
            tween(H.arms[side], 'rotation_euler', r(ts + 0.07), kick, r(ts + 0.5), a0, 'SINE', 'EASE_IN_OUT')
        # armour made of many pieces loses the ones round the hole
        if len(A['chest_parts']) > 1:
            (hx, hz), hs = holes[k]
            rad = hs * (1.25 if k == 0 else 1.6) * PX
            for p in A['chest_parts']:
                if p.get('shred_gone') or math.hypot(p.location.x - hx * PX, p.location.z - hz * PX) > rad:
                    continue
                p['shred_gone'] = 1
                key(p, 'location', r(ts), p.location.copy(), 'CONSTANT')
                key(p, 'rotation_euler', r(ts), p.rotation_euler.copy(), 'CONSTANT')
                v = Vector((RND.uniform(-2.2, -1.0), RND.uniform(0.0, 1.0), RND.uniform(0.3, 1.6)))
                w = Vector((RND.uniform(-12, 12), RND.uniform(-12, 12), RND.uniform(-8, 8)))
                fall_path(p, r(ts) + 1, v, w, -12 * PX + 0.012)
    tween(H.body, 'rotation_euler', r(5.2), body_rot[2], r(5.7), eul((0, 3, 10)), 'SINE', 'EASE_IN_OUT')   # wobble
    tween(H.body, 'rotation_euler', r(5.7), eul((0, 3, 10)), r(6.2), body_rot[2], 'SINE', 'EASE_IN_OUT')
    m3 = wp(G['muzzle'], r(6.45))
    muzzle_flash(f'{tag}_mf3', r(6.45), fx_muzzle(m3, wp(H.chest_pt, r(6.45))), m3 + Vector((-1.0, 0.0, 0.0)), 0.2, 90.0)
    recoil(r(6.45), 'aim', 0.05, 10, 0.3)
    react(E, r(6.45), 0.8, 'recoil')
    if not GORE:
        dizzy_stars(tag + '_dizzy', H, r(shots[1] + 0.25), r(shots[2]))
    # blood: wobbly streams from each hole down the front of a leg, and a thick pool that spreads round him
    if GORE:
        base = wp(H.root, r(shots[0]))
        mb, bob = blood_mb(f'{tag}_blood', (base.x, base.y, 0.0))
        mb.materials[0] = deep
        window(bob, r(3.05), fend)
        fy_l = A['front_y'] * PX - 0.012
        streams = []
        for k, ((hx, hz), hs), leg, t_on in ((0, holes[0], 'L', 3.05), (1, holes[1], 'R', shots[1] + 0.12)):
            top = wpos(H.body, r(t_on), (hx * PX, fy_l, (hz - 0.5 * hs) * PX))
            foot = wpos(H.legs[leg], r(t_on), (0.0, A['leg_front_y'] * PX, -11.6 * PX))   # boot front with leg armour
            pts = []
            for j in range(8):
                u = j / 7
                p = top.lerp(foot, u)
                pts.append(p + Vector((0.014 * math.sin(u * 9 + k), -0.004 * j, 0.0)))
            streams.append(blood_stream(mb, bob.location, pts, t_on, r, 0.045 if k == 0 else 0.04))
        for el in streams[0]:
            tween(el, 'radius', r(shots[1]), el.radius, r(shots[1] + 0.15), el.radius * 1.4, 'QUAD', 'EASE_OUT')
        for caps in streams:
            for el in caps:
                tween(el, 'radius', r(shots[2]), el.radius, r(shots[2] + 0.08), 0.0, 'EXPO', 'EASE_OUT')
        for k in range(5):                                       # first pool round his feet
            el = mb.elements.new()
            el.type, el.radius = 'ELLIPSOID', 0.0
            el.co = (RND.uniform(-0.10, 0.12), RND.uniform(-0.18, 0.04), 0.015)
            el.size_x, el.size_y, el.size_z = 1.0, 0.8, 0.6
            tween(el, 'radius', r(3.40 + 0.1 * k), 0.0, r(4.20 + 0.1 * k), RND.uniform(0.16, 0.21), 'SINE', 'EASE_OUT')
        # the second blast floods it out: a thick pool about 1.2 m across, centred under him and toward the camera
        # (a metaball's visible size is only ~60 % of its radius, so the radii look big)
        for k in range(14):
            el = mb.elements.new()
            el.type, el.radius = 'ELLIPSOID', 0.0
            el.co = (0.38 - 0.06 * k + RND.uniform(-0.04, 0.04), RND.uniform(-0.48, 0.06), 0.02)
            el.size_x, el.size_y, el.size_z = 1.0, 0.8, 0.75
            tween(el, 'radius', r(4.45 + 0.05 * k), 0.0, r(5.30 + 0.05 * k), RND.uniform(0.30, 0.40), 'SINE', 'EASE_OUT')
        for k in range(9):                                       # lumps on top: the reference pool is a wobbly jelly
            el = mb.elements.new()
            el.type, el.radius = 'BALL', 0.0
            el.co = (RND.uniform(-0.45, 0.30), RND.uniform(-0.40, 0.02), 0.07)
            tween(el, 'radius', r(4.7 + 0.08 * k), 0.0, r(5.5 + 0.08 * k), RND.uniform(0.11, 0.16), 'SINE', 'EASE_OUT')
    f0 = r(shots[2]) + 1
    shake(f0, 1.3, 0.4)
    hush(H, f0, fend)                                       # thrown or blown apart: no idle motion
    if BT.choice(T, 'ending') == 'launch':
        # third blast: he is launched whole, cartwheeling up and out of frame, limbs flailing; the helmet pops off
        ballistic(H.root, f0, H.rest_xf[0][1].copy(), Vector((-3.4, -0.5, 5.8)), 1.3, floor_z=-10.0)
        tween(H.root, 'rotation_euler', f0, (0, 0, H.yaw), f0 + F(1.3), (D(-40), D(-620), H.yaw + D(60)), 'LINEAR')
        for side, sx in (('L', 1), ('R', -1)):
            arm, leg, k = H.arms[side], H.legs[side], 0
            for f in range(f0, f0 + F(1.3), F(0.12)):
                key(arm, 'rotation_euler', f, eul((RND.uniform(-160, -40) if k % 2 else RND.uniform(-20, 40), 0,
                                                   sx * RND.uniform(30, 110))), 'SINE', 'EASE_IN_OUT')
                key(leg, 'rotation_euler', f, eul((RND.uniform(-50, 50), 0, sx * RND.uniform(5, 35))), 'SINE', 'EASE_IN_OUT')
                k += 1
        tween(A['helmet'], 'location', f0, (0, 0, 0), f0 + F(0.7), (0.15, -0.1, 1.1), 'QUAD', 'EASE_OUT')
        tween(A['helmet'], 'rotation_euler', f0, (0, 0, 0), f0 + F(0.7), eul((260, 40, 30)), 'LINEAR')
        set_face(H, f0, 'googly')
        set_face(E, r(6.9), 'blush')
        return
    # third blast: he comes apart and the pieces fly off to the left, tumbling
    ballistic(H.root, f0, H.rest_xf[0][1].copy(), Vector((-5.2, -0.9, 2.4)), 0.85, floor_z=-10.0)
    tween(H.root, 'rotation_euler', f0, (0, 0, H.yaw), f0 + F(0.85), (D(-160), D(70), H.yaw + D(150)), 'LINEAR')
    tween(H.body, 'location', f0, (0, 0, 0), f0 + F(0.3), (0.0, 0.0, 0.22), 'EXPO', 'EASE_OUT')
    tween(H.body, 'rotation_euler', f0, body_rot[2], f0 + F(0.5), eul((50, -70, 40)), 'QUAD', 'EASE_OUT')
    tween(H.head, 'location', f0, (0, 0, 12 * PX), f0 + F(0.3), (0.10, -0.05, 12 * PX + 0.38), 'EXPO', 'EASE_OUT')
    tween(H.head, 'rotation_euler', f0, eul((0, 0, 4)), f0 + F(0.6), eul((200, 60, -40)), 'QUAD', 'EASE_OUT')
    tween(A['helmet'], 'location', f0, (0, 0, 0), f0 + F(0.3), (0.0, 0.05, 0.3), 'EXPO', 'EASE_OUT')
    for side, sx in (('L', 1), ('R', -1)):
        arm, leg = H.arms[side], H.legs[side]
        tween(arm, 'location', f0, (5 * PX * sx, 0, 10 * PX), f0 + F(0.3),
              (5 * PX * sx + 0.32 * sx, RND.uniform(-0.15, 0.15), 10 * PX + RND.uniform(-0.1, 0.2)), 'EXPO', 'EASE_OUT')
        tween(arm, 'rotation_euler', f0, H.rest['arm' + side], f0 + F(0.6),
              eul((RND.uniform(-200, 200), RND.uniform(-90, 90), RND.uniform(-90, 90))), 'QUAD', 'EASE_OUT')
        tween(leg, 'location', f0, (2 * PX * sx, 0, 0), f0 + F(0.3),
              (2 * PX * sx + 0.22 * sx, RND.uniform(-0.1, 0.1), -0.30), 'EXPO', 'EASE_OUT')
        tween(leg, 'rotation_euler', f0, (0, 0, 0), f0 + F(0.6),
              eul((RND.uniform(-150, 150), RND.uniform(-60, 60), 0)), 'QUAD', 'EASE_OUT')
    set_face(E, r(6.9), 'blush')


def build_crown(tag, parent, z0):
    """A blocky gold crown: ten band blocks, alternating tall and short spikes, red gems. Base at z0 px."""
    m = mat_metal(tag + '_m', '#F2C63A', 0.12, env=0.5)
    gem = mat_basic(tag + '_gem', '#C8102E', 0.15, 0.0, 1.0)
    obs = []
    for k in range(10):
        a = 2 * math.pi * k / 10
        loc, rot = (math.cos(a) * 3.9 * PX, math.sin(a) * 3.9 * PX, z0 * PX), (0, 0, a + math.pi / 2)
        top = 2.5 if k % 2 == 0 else 1.5
        obs.append(make(f'{tag}_seg{k}', pbox(-1.3, 1.3, -0.35, 0.35, 0, 1.2), m, parent, loc=loc, rot=rot, bevel=0.004))
        obs.append(make(f'{tag}_spike{k}', pbox(-0.5, 0.5, -0.3, 0.3, 1.2, 1.2 + top), m, parent, loc=loc, rot=rot,
                        bevel=0.003))
        if k % 2 == 0:
            obs.append(make(f'{tag}_gem{k}', pbox(-0.35, 0.35, -0.48, -0.3, 0.25, 0.75), gem, parent, loc=loc, rot=rot))
    return obs


def build_party_hat(tag, parent, z0):
    """A stacked-block party cone, striped, with a pom-pom. Base at z0 px, tilted a little for fun."""
    stripes = ('#FF4F9A', '#FFE15A', '#4FC4FF')
    obs, piv = [], empty(tag + '_tilt', parent, (0.6 * PX, 0, z0 * PX), (D(-6), D(12), 0))
    for k in range(6):
        w = 3.4 - 0.55 * k
        m = mat_basic(f'{tag}_m{k}', stripes[k % 3], 0.45)
        obs.append(make(f'{tag}_ring{k}', pbox(-w, w, -w, w, 1.3 * k, 1.3 * (k + 1)), m, piv, bevel=0.003))
    obs.append(make(tag + '_pom', pbox(-0.8, 0.8, -0.8, 0.8, 7.8, 9.4), mat_basic(tag + '_pomm', '#FFFFFF', 0.6), piv))
    return obs


def build_halo(tag, parent, z0):
    """A glowing gold ring floating above the head (it bobs: see flair_idle)."""
    m, _ = mat_emit(tag + '_m', '#FFD84A', 6.0)
    ring = make(tag + '_ring', bm_torus(3.6 * PX, 0.55 * PX, 24, 6), m, parent, loc=(0, 0, (z0 + 3.0) * PX))
    return [ring]


FLAIR_FN = {'crown': lambda tag, parent, z0: build_crown(tag, parent, z0),
            'party_hat': build_party_hat, 'halo': build_halo}


def build_shades(tag, parent):
    """Black pixel shades on the hero's face plane: two lenses over the eye rows and a bridge."""
    m = mat_basic(tag + '_m', '#0E0E12', 0.15, 0.0, 1.0)
    y = -(4 * PX + 0.006)
    obs = [make(tag + '_lensL', pbox(0.5, 3.7, -0.15, 0.15, 2.9, 5.2), m, parent, loc=(0, y, 0)),
           make(tag + '_lensR', pbox(-3.7, -0.5, -0.15, 0.15, 2.9, 5.2), m, parent, loc=(0, y, 0)),
           make(tag + '_bridge', pbox(-0.5, 0.5, -0.1, 0.1, 4.4, 4.9), m, parent, loc=(0, y, 0)),
           make(tag + '_glint', pbox(1.0, 1.6, -0.2, -0.16, 4.3, 4.9), mat_basic(tag + '_g', '#FFFFFF', 0.2), parent,
                loc=(0, y, 0))]
    return obs


def build_accessory(R, kind, pal):
    """Our enemy cast (style.ENEMIES): one rig, an accessory each. Parented to the head so it follows every gag."""
    tag, hd = R.tag + '_acc', R.head
    if kind == 'horns':
        bone, tip = mat_pixel(tag + '_bone', '#EDE3C8', 0.06), mat_pixel(tag + '_tip', '#5A4A3A', 0.05)
        for s_ in (1, -1):             # tilt out, then each segment curls back up
            h = empty(f'{tag}_horn{s_}', hd, (2.6 * s_ * PX, 0, 8 * PX), (0, D(28 * s_), 0))
            make(f'{tag}_h{s_}a', pbox(-1.0, 1.0, -1.0, 1.0, 0, 2.2), bone, h)
            make(f'{tag}_h{s_}b', pbox(-0.7, 0.7, -0.7, 0.7, 2.0, 3.8), bone, h, rot=(0, D(-12 * s_), 0))
            make(f'{tag}_h{s_}c', pbox(-0.4, 0.4, -0.4, 0.4, 3.6, 4.9), tip, h, rot=(0, D(-26 * s_), 0))
    elif kind == 'antenna':
        rod = mat_basic(tag + '_rod', '#3A3F48', 0.3, 0.8)
        glow, _ = mat_emit(tag + '_glow', pal.get('eyes', '#3AF2FF'), 5.0)
        make(tag + '_base', pbox(-1.2, 1.2, -1.2, 1.2, 8, 8.8), rod, hd)
        make(tag + '_rod', pbox(-0.3, 0.3, -0.3, 0.3, 8.8, 13.5), rod, hd)
        make(tag + '_ball', pbox(-0.9, 0.9, -0.9, 0.9, 13.2, 15.0), glow, hd)
    elif kind == 'ears':
        skin = mat_pixel(tag + '_skin', pal['skin'], 0.12)
        inner = mat_pixel(tag + '_in', pal.get('skin_dark', pal['skin']), 0.1)
        for s_ in (1, -1):             # built pointing +x, mirrored by a -1 x scale for the left ear
            xf = dict(parent=hd, loc=(4 * s_ * PX, 0, 4.5 * PX), rot=(0, D(-35 * s_), 0), scale=(s_, 1, 1))
            make(f'{tag}_e{s_}', pbox(0, 3.0, -0.6, 0.6, -1.5, 1.5), skin, **xf)
            make(f'{tag}_e{s_}t', pbox(3.0, 5.2, -0.6, 0.6, -0.6, 0.9), skin, **xf)
            make(f'{tag}_e{s_}i', pbox(0.5, 2.6, -0.75, -0.6, -0.9, 0.9), inner, **xf)
    elif kind == 'tophat':
        felt, band = mat_pixel(tag + '_felt', '#1A1A22', 0.05), mat_pixel(tag + '_band', pal.get('robe', '#C8102E'), 0.05)
        make(tag + '_brim', pbox(-5.4, 5.4, -5.4, 5.4, 8, 8.7), felt, hd)
        make(tag + '_crown', pbox(-3.4, 3.4, -3.4, 3.4, 8.7, 14.5), felt, hd)
        make(tag + '_band', pbox(-3.5, 3.5, -3.5, 3.5, 8.7, 10.0), band, hd)
    elif kind == 'stem':
        stem, leaf = mat_pixel(tag + '_stem', '#5A4020', 0.08), mat_pixel(tag + '_leaf', '#4CA03A', 0.1)
        make(tag + '_stem', pbox(-0.9, 0.9, -0.9, 0.9, 8, 11.0), stem, hd, rot=(0, D(10), 0))
        make(tag + '_leaf', pbox(0.6, 4.2, -0.3, 0.3, 9.6, 11.4), leaf, hd, rot=(0, D(-18), D(20)))


def mini_round(tag, f, muz, tgt, chips=3, spark=True, spray=1.0, i=0):
    """One minigun round in one frame (effects library): star flash and bullet streak, then a ricochet off
    the target (a long white streak every third round, sparks and specks) and a few white chips."""
    muzzle_flash(tag + '_mf', f, muz, tgt, 0.13, streak_to=tgt, light=False)
    if spark:
        ricochet(tag + '_rc', f, tgt, streaks=1 if i % 3 == 0 else 0, sparks=4, n_specks=2, flash=0.1)
    for c in range(chips):
        s = RND.uniform(0.010, 0.022)
        ch = make(f'{tag}_ch{c}', bm_box(-s, s, -s * 0.35, s * 0.35, -s, s), FX['frag'],
                  rot=(RND.uniform(0, 3), RND.uniform(0, 3), RND.uniform(0, 3)))
        v = Vector((RND.uniform(-1.6, 2.4), RND.uniform(-2.6, -0.2), RND.uniform(0.3, 3.4))) * spray
        last = ballistic(ch, f, tgt, v, RND.uniform(0.6, 1.1))
        window(ch, f, last + 1)


def bm_star5(r_out, r_in, depth):
    """A flat five-point star in the x-z plane, depth thick along y."""
    bm = bmesh.new()
    pts = [((r_out if i % 2 == 0 else r_in) * math.sin(math.pi * i / 5),
            (r_out if i % 2 == 0 else r_in) * math.cos(math.pi * i / 5)) for i in range(10)]
    front = [bm.verts.new((x, -depth / 2, z)) for x, z in pts]
    back = [bm.verts.new((x, depth / 2, z)) for x, z in pts]
    cf, cb = bm.verts.new((0, -depth / 2, 0)), bm.verts.new((0, depth / 2, 0))
    for i in range(10):
        j = (i + 1) % 10
        bm.faces.new((cf, front[j], front[i]))
        bm.faces.new((cb, back[i], back[j]))
        bm.faces.new((front[i], front[j], back[j], back[i]))
    return bm


def dizzy_stars(tag, R, f0, f1, n=5, radius=0.28, height=11.6, turn=1.1, hexcol='#FFB800'):
    """Cartoon daze: n yellow five-point stars circling above the head (they follow it), popping in and out.
    After armor-test-studio's fx.dizzy_stars (MIT); rebuilt here with this rig's head and a tilted ring."""
    m, _ = mat_emit(tag + '_m', hexcol, 1.8)     # low strength keeps it gold: AgX bleaches bright emission to cream
    piv = empty(tag, R.head, (0, 0, height * PX), (D(12), D(-8), 0))
    for k in range(n):
        a = 2 * math.pi * k / n
        st = make(f'{tag}_{k}', bm_star5(0.08, 0.034, 0.02), m, piv, loc=(radius * math.cos(a), radius * math.sin(a), 0))
        window(st, f0, f1 + 1)
        key(st, 'rotation_euler', f0, (0, 0, -a), 'LINEAR')                       # face out of the ring...
        key(st, 'rotation_euler', f1, (0, D(360 * (f1 - f0) / FPS), -a), 'LINEAR')   # ...and spin on the way round
    key(piv, 'scale', f0, (0, 0, 0), 'BACK', 'EASE_OUT', back=2.0)
    key(piv, 'scale', f0 + F(0.25), (1, 1, 1), 'CONSTANT')
    key(piv, 'scale', f1 - F(0.3), (1, 1, 1), 'QUAD', 'EASE_IN')
    key(piv, 'scale', f1, (0, 0, 0), 'CONSTANT')
    key(piv, 'rotation_euler', f0, (D(12), D(-8), 0), 'LINEAR')
    key(piv, 'rotation_euler', f1, (D(12), D(-8), 2 * math.pi * turn * (f1 - f0) / FPS), 'LINEAR')
    return piv


def star(tag, f, p, size, life=0.3, hexcol='#FFFFFF'):
    """A four-point sparkle that pops open and shrinks away: two thin crossed emissive bars, facing camera."""
    m, _ = mat_emit(tag + '_m', hexcol, 8.0)
    piv = empty(tag, None, p, (0, 0, D(RND.uniform(-15, 15))))
    for k, (sx, sz) in enumerate(((1.0, 0.16), (0.16, 1.0))):
        window(make(f'{tag}_{k}', bm_box(-sx / 2, sx / 2, -0.01, 0.01, -sz / 2, sz / 2), m, piv), f, f + F(life) + 1)
    key(piv, 'scale', f, (0.0, 0.0, 0.0), 'BACK', 'EASE_OUT', back=2.2)
    key(piv, 'scale', f + F(life * 0.35), (size,) * 3, 'SINE', 'EASE_IN')
    key(piv, 'scale', f + F(life), (0.0, 0.0, 0.0), 'CONSTANT')
    key(piv, 'rotation_euler', f, (0, 0, 0), 'LINEAR')
    key(piv, 'rotation_euler', f + F(life), (0, D(40), 0), 'CONSTANT')
    return piv


def routine_pass_minigun(t0, T):
    """Reference 02 round 2: crown, spin-up, a wall of chips, the recoil throws the enemy away, soot-face gag."""
    r = lambda x: F(t0 + x)   # noqa: E731
    H, E, A, G = HERO, ENEMY, T['armor_set'], T['gun_set']
    RT = BT.ROUTINES['pass_minigun']
    tag, fs, fend = f"t{T['index']}_mini", F(T['start']), F(T['end'])
    # the helmet would hide the soot gag: this round wears a crown instead
    def under(ob, anc):
        p = ob.parent
        while p is not None:
            if p == anc:
                return True
            p = p.parent
        return False
    for ob in A['meshes']:
        if under(ob, A['helmet']):
            vis(ob, fs, False)
    flair = T.get('flair', 'crown')
    cr = empty(tag + '_flair', H.head)
    for ob in FLAIR_FN.get(flair, FLAIR_FN['crown'])(tag + '_' + flair, cr, 8.0):
        window(ob, fs, fend if T['index'] < len(TIERS) - 1 else END + 1)
    helmet_drop({'helmet': cr}, r, 0.42, 0.15, hover=0.12)
    set_face(H, r(0), 'angry')
    set_face(H, r(2.75), 'nervous')                 # the barrels start to spin
    look(H, r(2.6), 'glance', -2, 1.0)
    set_face(E, r(0), 'angry')
    pose_enemy(r(0), 'mini_low')
    move_enemy(r(1.30), r(1.75), 'mini_low', 'mini_aim', 'BACK', 'EASE_OUT', back=1.1)
    # barrels: spin up, full speed through the firing, wind down after he lands
    (s0, s1), (b0, b1) = RT['spin'], RT['blowback']
    wmax, ang, frames, vals = 2 * math.pi * 7.0, 0.0, [], []
    for f in range(r(s0), r(b1 + 0.9) + 1):
        t = (f - F(t0)) / FPS
        w = wmax * min(1.0, max(0.0, (t - s0) / (s1 - s0))) ** 1.5 if t < s1 else (
            wmax if t < b1 else wmax * max(0.0, 1 - (t - b1) / 0.9) ** 2)
        ang += w / FPS
        frames.append(f)
        vals.append((0.0, ang, 0.0))
    if 'spin' in G:                          # another gun named in the spec has no barrels to spin
        bake(G['spin'], 'rotation_euler', frames, vals)
    # fire at his chest: a round every frame, chips everywhere, brass out of the right side
    f_on, f_off = r(RT['fire'][0]), r(RT['fire'][1])
    chest, muz = wp(H.chest_pt, f_on), wp(G['muzzle'], f_on)
    gun_c = wp(G['root'], f_on)
    brass = mat_basic(tag + '_brass', '#C9A045', 0.25, 1.0)
    gun_lt = point(tag + '_gunlight', muz + Vector((0.0, -0.2, 0.05)), 0.0, (1.0, 0.66, 0.3), 0.15)
    hit_lt = point(tag + '_hitlight', chest + Vector((0.0, -0.3, 0.0)), 0.0, (1.0, 0.45, 0.15), 0.1)
    for lt in (gun_lt, hit_lt):
        lt.data.use_shadow = False
    for i, f in enumerate(range(f_on, f_off)):
        tgt = chest + Vector((RND.uniform(-0.08, 0.08), -0.07, RND.uniform(-0.14, 0.12)))
        mini_round(f'{tag}_r{i}', f, muz, tgt, chips=2, i=i)
        if i % 3 == 0:
            shake(f, 0.28, 0.12)
        react(H, f, 0.1)
        react(E, f, 0.08, 'recoil')
        pose_enemy(f, 'mini_aim', kick=(0.012, 1.2) if i % 2 else None)
        if i % 2 == 0:
            cs = make(f'{tag}_case{i}', bm_cyl_y(0.006, -0.016, 0.016, seg=8), brass, rot=(0, 0, RND.uniform(0, 3)))
            last = ballistic(cs, f, gun_c + Vector((0.08, 0.0, 0.03)),
                             Vector((RND.uniform(0.8, 1.6), RND.uniform(-0.6, 0.2), RND.uniform(1.2, 2.2))), 0.9)
            window(cs, f, min(last + F(0.8), fend))
            jit = lambda a, k: Euler((a.x + RND.uniform(-k, k), a.y, a.z + RND.uniform(-k, k)))   # noqa: E731
            key(H.armR, 'rotation_euler', f, jit(H.rest['armR'], 0.08), 'CONSTANT')
            key(H.armL, 'rotation_euler', f, jit(H.rest['armL'], 0.06), 'CONSTANT')
            key(H.body, 'rotation_euler', f, eul((RND.uniform(-1.5, 1.5), 0, RND.uniform(-2, 2))), 'CONSTANT')
    key(H.armR, 'rotation_euler', f_off, H.rest['armR'], 'CONSTANT')
    key(H.armL, 'rotation_euler', f_off, H.rest['armL'], 'CONSTANT')
    key(H.body, 'rotation_euler', f_off, (0, 0, 0), 'CONSTANT')
    # the camera slides over and in so the hero is centre-left and the enemy is pushed to the edge
    c1 = Vector((-0.42, -5.25, 1.34))
    tween(CAM, 'location', r(4.25), CAM_LOC, r(5.25), c1, 'SINE', 'EASE_IN_OUT')
    tween(CAM.data.dof, 'focus_distance', r(4.25), -CAM_LOC.y, r(5.25), -c1.y, 'SINE', 'EASE_IN_OUT')
    # recoil throws him back off his feet, still firing; the stream sweeps up his chest, face, then the sky
    fb0, fb1 = r(b0), r(b1)
    ballistic(E.root, fb0, E.rest_xf[0][1].copy(), Vector((0.2, 5.4, 3.3)), b1 - b0 + 0.7, g=6.0, floor_z=0.0)
    shake(fb0, 0.7, 0.3)
    hush(E, fb0, fend)
    tween(E.root, 'rotation_euler', fb0, (0, 0, E.yaw), fb0 + F(1.2), (D(-75), 0, E.yaw + D(40)), 'QUAD', 'EASE_OUT')
    set_face(E, fb0, 'worried')
    face = wp(H.mouth_pt, fb0) + Vector((0.0, -0.04, 0.10))
    sky = face + Vector((0.5, 0.6, 2.2))
    fa, fz = r(5.75), r(6.05)
    for j, f in enumerate(range(fb0, fb1)):
        m_w = wp(G['muzzle'], f)
        if f < fa:
            tgt, hit = chest.lerp(face, (f - fb0) / max(1, fa - fb0)), True
        elif f < fz:
            tgt, hit = face + Vector((RND.uniform(-0.06, 0.06), 0, RND.uniform(-0.06, 0.06))), True
        else:
            tgt, hit = face.lerp(sky, (f - fz) / max(1, fb1 - fz)), False
        mini_round(f'{tag}_b{j}', f, m_w, tgt, chips=2 if hit else 0, spark=hit, spray=0.8, i=j)
        if hit:
            react(H, f, 0.1)
    flicker(gun_lt, list(range(f_on, f_off)) + list(range(fb0, fb1)), 30.0, 0.55)
    flicker(hit_lt, list(range(f_on, f_off)) + list(range(fb0, fz)), 22.0, 0.55)
    # the hot barrels smoke as they wind down
    smoke_trail(tag + '_barrel', lambda f: wp(G['muzzle'], f), fb1 + 1, fb1 + F(1.2), every=3, life=1.2,
                size=(0.03, 0.15), rise=0.5, curl=0.05, rgba=(0.82, 0.82, 0.86, 0.45))
    # the gag (tier "gag"): soot face and crumble, cool shades slide on, or a sparkle polish
    t_s, t_c = RT['soot']
    gag = BT.choice(T, 'gag')
    if t_c + 0.45 < T['length'] - 0.6:
        look(H, r(t_c + 0.45), 'camera', 2, 0.5)
    tween(H.head, 'rotation_euler', r(t_s), (0, 0, 0), r(t_s + 0.08), eul((-12, 0, 5)), 'EXPO', 'EASE_OUT')
    tween(H.head, 'rotation_euler', r(t_s + 0.08), eul((-12, 0, 5)), r(t_s + 0.6), (0, 0, 0), 'SINE', 'EASE_IN_OUT')
    if gag == 'shades':
        sh = empty(tag + '_shades', H.head)
        for ob in build_shades(tag + '_sh', sh):
            window(ob, r(t_s + 0.05), fend if T['index'] < len(TIERS) - 1 else END + 1)
        key(sh, 'location', r(t_s + 0.05), (0, 0, 0.30), 'QUAD', 'EASE_IN')
        key(sh, 'location', r(t_s + 0.40), (0, 0, 0.0), 'BACK', 'EASE_OUT', back=2.0)
        key(sh, 'location', r(t_s + 0.55), (0, 0, 0.0), 'CONSTANT')
        set_face(H, r(t_s + 0.40), 'angry')
        tween(H.head, 'rotation_euler', r(t_s + 0.62), (0, 0, 0), r(t_s + 0.8), eul((6, 0, -8)), 'BACK', 'EASE_OUT')
        star(tag + '_glint', r(t_s + 0.7), wp(H.head, r(t_s + 0.7)) + Vector((0.05, -0.27, 0.27)), 0.09, life=0.35)
    elif gag == 'sparkle':
        set_face(H, r(t_s), 'wide')
        ch = wp(H.chest_pt, r(t_s))
        y_off = min(-0.12, (A['front_y'] + 3.3) * PX - 0.08)   # sit proud of sculpted pecs/scales, never inside them
        for k in range(9):
            ta = t_s + 0.1 + 0.11 * k
            p = ch + Vector((RND.uniform(-0.26, 0.26), y_off, RND.uniform(-0.32, 0.48)))
            star(f'{tag}_spk{k}', r(ta), p, RND.uniform(0.15, 0.25), life=0.34)
        set_face(H, r(t_c), 'angry')
    else:
        set_face(H, r(t_s), 'soot')
        set_face(H, r(t_s + 0.85), 'soot_blink')
        set_face(H, r(t_s + 0.95), 'soot')
        set_face(H, r(t_c), 'annoyed')
        head = wp(H.head, r(t_s)) + Vector((0, -0.12, 4 * PX))
        smoke_trail(tag + '_puff', head, r(t_s), r(t_s + 0.35), every=1, life=1.1, size=(0.1, 0.32), rise=0.55,
                    curl=0.06, rgba=(0.16, 0.15, 0.15, 0.85), spread=0.1)
        fleck_burst(f'{tag}_crumb', r(t_c), wp(H.mouth_pt, r(t_c)) + Vector((0, -0.04, 0.08)), 16, '#161412', 0.0,
                    dirx=0.2, speed=0.35, life=(0.5, 0.9), size=(0.01, 0.022))


# ============================================================== upgrade ladder ("until he survives")
# Market scan 2026-12-09 (references/market-scan.md): "upgrading his armour until he survives" pulls 5-30M on
# several channels. Quick rounds, ONE gun all short; each fail is a little less bad than the last (thrown off
# screen, knocked down dazed, the armour shatters but he stands), then the top armour holds. No blood in any of them.
RUNG_POSES = {'shotgun': ('low', 'aim'), 'sniper': ('carry', 'aim_sniper'), 'anvil': ('remote', 'remote_up')}


def _rung_start(t0, T):
    """The shared first 1.2 s of a ladder round: armour on, the gun (or F2 anvil) triggers, he braces, the hit."""
    r = lambda x: F(t0 + x)   # noqa: E731
    H, E, A, G = HERO, ENEMY, T['armor_set'], T['gun_set']
    gun = T['gun'] if T['gun'] in RUNG_POSES else 'shotgun'
    rest, aim = RUNG_POSES[gun]
    fire = BT.ROUTINES[T['routine']]['fire']
    helmet_drop(A, r, 0.36, 0.13)
    visor_close(A, r(0.30), r(0.38))
    set_face(H, r(0), 'angry')
    set_face(H, r(0.50 if gun == 'anvil' else 0.55), 'nervous')
    set_face(E, r(0), 'angry')
    chest = wp(H.chest_pt, r(fire))
    front = Vector((0.0, -0.07, 0.0))
    tag = f"t{T['index']}_rung"
    if gun == 'anvil':
        # F2 falling anvil hazard: enemy clicks red remote, hovering anvil lifts slightly then slams onto helmet
        look(H, r(0.46), 0, -32, 0.65)
        pose_enemy(r(0), 'remote')
        move_enemy(r(0.18), r(0.36), 'remote', 'remote_up', 'BACK', 'EASE_OUT', back=1.2)
        move_enemy(r(0.36), r(0.44), 'remote_up', 'remote_press', 'QUAD', 'EASE_IN')
        move_enemy(r(0.45), r(0.58), 'remote_press', 'remote_up', 'BACK', 'EASE_OUT', back=1.4)
        move_enemy(r(0.95), r(1.25), 'remote_up', 'remote', 'SINE', 'EASE_IN_OUT')
        key(G['btn_glow'], 'default_value', r(0.36), 0.0, 'CONSTANT')
        key(G['btn_glow'], 'default_value', r(0.44), 7.0, 'SINE', 'EASE_OUT')
        key(G['btn_glow'], 'default_value', r(0.75), 0.0, 'CONSTANT')
        react(E, r(0.44), 0.3, 'recoil')
        look(E, r(0.55), 'other', 4, 0.6)
        sc_av = float(T.get('scale', 0.80 + 0.14 * T['index']))
        av = build_anvil(tag, sc_av)
        fend = F(T['end']) if T['index'] < len(TIERS) - 1 else END + 1
        for ob in av['meshes']:
            window(ob, F(T['start']), fend)
        hx = H.rest_xf[0][1].x
        # visible in Frame 1 above hero (clear of HUD), subtle hover tremble, anticipation lift, then fast fall
        hover = Vector((hx - 0.04, -0.02, 2.18))
        key(av['root'], 'location', r(0), hover, 'SINE', 'EASE_IN_OUT')
        key(av['root'], 'location', r(0.20), hover + Vector((0.0, 0.0, 0.04)), 'SINE', 'EASE_IN_OUT')
        key(av['root'], 'location', r(0.40), hover, 'QUAD', 'EASE_OUT')
        key(av['root'], 'location', r(0.54), hover + Vector((0.02, 0.0, 0.16)), 'QUAD', 'EASE_IN')
        key(av['root'], 'location', r(fire), Vector((hx, 0.0, 1.76)), 'CONSTANT')
        key(av['root'], 'rotation_euler', r(0), (0, D(4), 0), 'SINE', 'EASE_IN_OUT')
        key(av['root'], 'rotation_euler', r(0.22), (0, D(-4), 0), 'SINE', 'EASE_IN_OUT')
        key(av['root'], 'rotation_euler', r(0.44), (0, 0, 0), 'QUAD', 'EASE_OUT')
        key(av['root'], 'rotation_euler', r(fire), (0, 0, 0), 'CONSTANT')
        T['anvil_obj'] = av
        return r, H, E, A, G, aim, fire, chest, front, tag
    look(H, r(0.5), 'glance', 0, 0.45)
    pose_enemy(r(0), rest)
    move_enemy(r(0.40), r(0.62), rest, aim, 'BACK', 'EASE_OUT', back=1.1)
    recoil(r(fire), aim, 0.07, 11, 0.3)
    react(E, r(fire), 1.4, 'recoil')
    muz = wp(G['muzzle'], r(fire))
    muzzle_flash(tag + '_mf', r(fire), fx_muzzle(muz, chest), chest, 0.24, 170.0, streak_to=chest + front)
    smoke_trail(tag + '_barrel', lambda f: fx_muzzle(wp(G['muzzle'], f), chest), r(fire) + 3, r(fire + 1.0), every=3,
                life=1.0, size=(0.025, 0.11), rise=0.4, curl=0.04, rgba=(0.86, 0.86, 0.9, 0.4))
    return r, H, E, A, G, aim, fire, chest, front, tag


def _armour_off(A, f0, keep_helmet=True):
    """Every chest piece flies off to screen-left, tumbling and shrinking away (debris stays in world space as
    the shard burst, so this works while the body is thrown or knocked down)."""
    for i, s in enumerate(A['chest_parts']):
        l0, r0, s0 = s.location.copy(), s.rotation_euler.copy(), s.scale.copy()
        f1 = f0 + F(0.10 + 0.01 * i)
        l1 = l0 + Vector((-(0.22 + 0.05 * i), -0.08 - 0.02 * i, 0.07 * (i % 3) - 0.03))
        r1 = Euler((r0.x + RND.uniform(-0.9, 0.9), r0.y + RND.uniform(0.6, 1.8), r0.z + RND.uniform(-0.8, 0.8)))
        tween(s, 'location', f0, l0, f1, l1, 'EXPO', 'EASE_OUT')
        tween(s, 'rotation_euler', f0, r0, f1, r1, 'EXPO', 'EASE_OUT')
        key(s, 'scale', f0, s0, 'CONSTANT')
        tween(s, 'location', f1, l1, f1 + F(0.4), l1 + Vector((-0.5, -0.3, -0.3)), 'QUAD', 'EASE_IN')
        tween(s, 'scale', f1, s0, f1 + F(0.4), (0, 0, 0), 'QUAD', 'EASE_IN')
    if not keep_helmet:                      # helmet, shoulders, everything but the leg armour goes
        for ob in A['meshes']:
            if ob in A['chest_parts']:
                continue
            p, on_leg = ob.parent, False
            while p is not None:                 # the hips are an ancestor of the body too: stop at the body
                if p is HERO.body:
                    break
                if p is HERO.legs['L'] or p is HERO.legs['R'] or p is HERO.hips:
                    on_leg = True
                    break
                p = p.parent
            if not on_leg:
                vis(ob, f0, False)


def routine_rung_fail(t0, T):
    """A ladder round he loses. Endings, worst first: launch (cartwheels up and off screen), knockdown (slammed onto
    his backside, dazed, stars), shatter (the armour bursts off and he is left standing in his shirt)."""
    r, H, E, A, G, aim, fire, chest, front, tag = _rung_start(t0, T)
    fend = F(T['end'])
    ending = BT.choice(T, 'ending')
    f0 = r(fire) + 1
    metal = 0.0 if A['kind'] == 'leather' else 0.9
    set_face(H, f0, 'wide')
    if T.get('gun') == 'anvil':
        head_pt = wp(H.head, r(fire)) + Vector((0.0, -0.04, 6 * PX))
        if metal > 0.2:
            ricochet(tag + '_avrc', f0, head_pt, streaks=2, sparks=16, n_specks=4, flash=0.15)
        star(tag + '_avhit', f0, head_pt, 0.55, 0.32, '#FFE082')
        av = T['anvil_obj']['root']
        hx = H.rest_xf[0][1].x
        if ending == 'launch':
            tween(av, 'location', f0, (hx, 0.0, 1.76), f0 + F(0.28), (hx, 0.05, 0.0), 'QUAD', 'EASE_IN')
            tween(av, 'location', f0 + F(0.28), (hx, 0.05, 0.0), f0 + F(0.40), (hx - 0.06, 0.06, 0.09), 'QUAD', 'EASE_OUT')
            tween(av, 'location', f0 + F(0.40), (hx - 0.06, 0.06, 0.09), f0 + F(0.52), (hx - 0.08, 0.06, 0.0), 'QUAD', 'EASE_IN')
            tween(av, 'rotation_euler', f0, (0, 0, 0), f0 + F(0.40), eul((6, -12, 8)), 'SINE', 'EASE_OUT')
        else:
            # rebounds slightly to screen-left behind/beside him so his dazed/shattered reaction reads cleanly
            tween(av, 'location', f0, (hx, 0.0, 1.76), f0 + F(0.18), (hx - 0.22, 0.14, 1.98), 'QUAD', 'EASE_OUT')
            tween(av, 'location', f0 + F(0.18), (hx - 0.22, 0.14, 1.98), f0 + F(0.46), (hx - 0.42, 0.28, 0.0), 'QUAD', 'EASE_IN')
            tween(av, 'location', f0 + F(0.46), (hx - 0.42, 0.28, 0.0), f0 + F(0.58), (hx - 0.46, 0.30, 0.07), 'QUAD', 'EASE_OUT')
            tween(av, 'location', f0 + F(0.58), (hx - 0.46, 0.30, 0.07), f0 + F(0.70), (hx - 0.48, 0.30, 0.0), 'QUAD', 'EASE_IN')
            tween(av, 'rotation_euler', f0, (0, 0, 0), f0 + F(0.46), eul((-8, 22, 10)), 'LINEAR')
    else:
        fireball(tag + '_fb', f0, chest + front, 0.26, 0.4)
    shard_burst(tag + '_sh', f0, chest + front, 170 if ending == 'shatter' else 90, A['hex'], metal)
    shake(f0, 1.2 if T.get('gun') == 'anvil' else (1.1 if ending == 'launch' else 0.7), 0.35)
    if A['tint'] is not None:
        burnt = tuple(c * 0.45 for c in col(A['tint_base'])[:3]) + (1.0,)
        tween(A['tint'], 'default_value', f0, col(A['tint_base']), f0 + F(0.2), burnt, 'SINE', 'EASE_IN_OUT')
    _armour_off(A, f0, keep_helmet=ending != 'shatter')
    set_face(E, r(fire + 0.75), 'blush')                    # he likes that
    if T.get('gun') != 'anvil':
        move_enemy(r(fire + 1.05), r(fire + 1.35), aim, 'lowered', 'SINE', 'EASE_IN_OUT')
    if ending == 'launch':
        hush(H, f0, fend)
        # up more than across, so he is visible for ~0.5 s on the way out
        ballistic(H.root, f0, H.rest_xf[0][1].copy(), Vector((-1.0, -0.4, 6.6)), 1.3, floor_z=-10.0)
        tween(H.root, 'rotation_euler', f0, (0, 0, H.yaw), f0 + F(1.3), (D(-40), D(-620), H.yaw + D(60)), 'LINEAR')
        for side, sx in (('L', 1), ('R', -1)):
            arm, leg, k = H.arms[side], H.legs[side], 0
            for f in range(f0, f0 + F(1.3), F(0.12)):
                key(arm, 'rotation_euler', f, eul((RND.uniform(-160, -40) if k % 2 else RND.uniform(-20, 40), 0,
                                                   sx * RND.uniform(30, 110))), 'SINE', 'EASE_IN_OUT')
                key(leg, 'rotation_euler', f, eul((RND.uniform(-50, 50), 0, sx * RND.uniform(5, 35))), 'SINE', 'EASE_IN_OUT')
                k += 1
        tween(A['helmet'], 'location', f0, (0, 0, 0), f0 + F(0.7), (0.15, -0.1, 1.1), 'QUAD', 'EASE_OUT')
        tween(A['helmet'], 'rotation_euler', f0, (0, 0, 0), f0 + F(0.7), eul((260, 40, 30)), 'LINEAR')
        set_face(H, f0 + F(0.15), 'googly')
        look(E, r(fire + 0.5), 'camera', 4, 0.8)
    elif ending == 'knockdown':
        # slammed down onto his backside, legs out, dazed with stars round his head. (A full fall flat read as a
        # foreshortened lump at the frame edge: lying down needs ~1.8 m of side room, he has ~0.6 m.)
        hush(H, f0, fend)
        p0 = H.rest_xf[0][1].copy()
        fa, fl = f0 + F(0.05), f0 + F(0.34)
        down = p0 + Vector((-0.12, 0.28, -10 * PX))           # hips end 2 px above the floor
        tween(H.body, 'rotation_euler', f0, (0, 0, 0), fa + F(0.05), eul((0, 0, 16)), 'EXPO', 'EASE_OUT')
        key(H.root, 'location', fa, p0, 'QUAD', 'EASE_IN')
        key(H.root, 'location', fl, down, 'QUAD', 'EASE_OUT')
        key(H.root, 'location', fl + F(0.07), down + Vector((0, 0, 0.05)), 'QUAD', 'EASE_IN')
        key(H.root, 'location', fl + F(0.14), down, 'CONSTANT')
        for side, sx in (('L', 1), ('R', -1)):
            leg, arm, a0 = H.legs[side], H.arms[side], H.rest['arm' + side]
            tween(leg, 'rotation_euler', fa, (0, 0, 0), fl, eul((-85, 0, sx * 8)), 'QUAD', 'EASE_IN')
            tween(leg, 'rotation_euler', fl, eul((-85, 0, sx * 8)), fl + F(0.06), eul((-100, 0, sx * 10)), 'QUAD', 'EASE_OUT')
            tween(leg, 'rotation_euler', fl + F(0.06), eul((-100, 0, sx * 10)), fl + F(0.18), eul((-86, 0, sx * 9)),
                  'SINE', 'EASE_IN_OUT')
            out = eul((-20, 0, sx * 70))
            tween(arm, 'rotation_euler', fa, a0, fl, out, 'QUAD', 'EASE_OUT')
            tween(arm, 'rotation_euler', fl, out, fl + F(0.3), eul((32, 0, sx * 22)), 'SINE', 'EASE_IN_OUT')
        tween(H.body, 'rotation_euler', fa + F(0.05), eul((0, 0, 16)), fl, eul((-18, 0, 6)), 'QUAD', 'EASE_IN')
        tween(H.body, 'rotation_euler', fl, eul((-18, 0, 6)), fl + F(0.35), eul((-8, 0, 4)), 'SINE', 'EASE_IN_OUT')
        for k, f in enumerate(range(fl, fend, F(0.33))):        # a slow dazed head wobble
            key(H.head, 'rotation_euler', f, eul((4, 0, 9 if k % 2 else -9)), 'SINE', 'EASE_IN_OUT')
        shake(fl, 0.6, 0.22)
        set_face(H, fl, 'googly')
        dizzy_stars(tag + '_dizzy', H, fl + F(0.05), fend)
        look(E, r(fire + 0.9), 'camera', 4, 0.8)
    else:
        # the armour bursts off, helmet and all; he is left standing in his shirt, looks down, then at us
        head = wp(H.head, f0) + Vector((0.0, -0.05, 4 * PX))
        shard_burst(tag + '_shh', f0, head, 70, A['hex'], metal, dirv=(-0.6, -0.6, 0.8))
        react(H, f0, 1.7)
        look(H, r(fire + 0.65), -4, 24, 0.7)                 # down at himself
        set_face(H, r(fire + 0.65), 'confused')
        look(H, r(fire + 1.55), 'camera', 3, 0.7)
        set_face(H, r(fire + 1.55), 'annoyed')


def routine_rung_pass(t0, T):
    """The ladder's last round: the shot bounces off, sparks fly, he looks smug, the enemy stares at his gun."""
    r, H, E, A, G, aim, fire, chest, front, tag = _rung_start(t0, T)
    f0 = r(fire) + 1
    is_anvil = T.get('gun') == 'anvil'
    hit_pt = (wp(H.head, r(fire)) + Vector((0.0, -0.04, 6 * PX))) if is_anvil else (chest + front)
    ricochet(tag + '_rc', f0, hit_pt, streaks=4 if is_anvil else 3, sparks=30 if is_anvil else 26,
             n_specks=8, flash=0.22 if is_anvil else 0.18)
    star(tag + '_ping', f0, hit_pt + Vector((0.0, -0.05, 0.0)), 0.62 if is_anvil else 0.55, 0.35,
         '#FFE082' if is_anvil else '#FFFFFF')
    react(H, f0, 0.7)
    shake(f0, 0.8 if is_anvil else 0.6, 0.3)
    if A['glow'] is not None:
        key(A['glow'], 'default_value', f0, 0.0, 'SINE', 'EASE_OUT')
        key(A['glow'], 'default_value', f0 + F(0.08), 0.8, 'SINE', 'EASE_IN_OUT')
        key(A['glow'], 'default_value', f0 + F(0.5), 0.0, 'CONSTANT')
    set_face(H, f0, 'wide')
    set_face(H, r(fire + 0.45), 'smug')
    if is_anvil:
        # Karma rebound: giant anvil bounces off the top armor in an arc onto the enemy's head!
        av = T['anvil_obj']['root']
        hx, ex, ey = H.rest_xf[0][1].x, E.rest_xf[0][1].x, E.rest_xf[0][1].y
        f_peak, f_hit = r(1.52), r(1.88)
        tween(av, 'location', f0, (hx, 0.0, 1.78), f_peak, ((hx + ex) * 0.5, 0.05, 2.95), 'QUAD', 'EASE_OUT')
        tween(av, 'location', f_peak, ((hx + ex) * 0.5, 0.05, 2.95), f_hit, (ex, ey, 1.98), 'QUAD', 'EASE_IN')
        tween(av, 'location', f_hit, (ex, ey, 1.98), r(2.25), (ex + 0.30, ey + 0.22, 0.0), 'QUAD', 'EASE_IN')
        tween(av, 'location', r(2.25), (ex + 0.30, ey + 0.22, 0.0), r(2.38), (ex + 0.33, ey + 0.23, 0.07), 'QUAD', 'EASE_OUT')
        tween(av, 'location', r(2.38), (ex + 0.33, ey + 0.23, 0.07), r(2.50), (ex + 0.35, ey + 0.23, 0.0), 'QUAD', 'EASE_IN')
        tween(av, 'rotation_euler', f0, (0, 0, 0), f_hit, eul((0, -360, 0)), 'LINEAR')
        tween(av, 'rotation_euler', f_hit, eul((0, -360, 0)), r(2.30), eul((8, -378, -10)), 'SINE', 'EASE_OUT')
        look(E, r(1.42), 0, -28, 0.45)
        set_face(E, r(1.42), 'worried')
        fend = F(T['end'])
        hush(E, f_hit, fend)
        e0 = E.rest_xf[0][1].copy()
        edown = e0 + Vector((0.06, 0.14, -9 * PX))
        tween(E.root, 'location', f_hit, e0, f_hit + F(0.24), edown, 'QUAD', 'EASE_OUT')
        for side, sx in (('L', 1), ('R', -1)):
            leg, arm = E.legs[side], E.arms[side]
            tween(leg, 'rotation_euler', f_hit, (0, 0, 0), f_hit + F(0.24), eul((-82, 0, sx * 8)), 'QUAD', 'EASE_OUT')
            tween(arm, 'rotation_euler', f_hit, arm.rotation_euler.copy(), f_hit + F(0.20), eul((-30, 0, sx * 62)),
                  'QUAD', 'EASE_OUT')
        tween(E.body, 'rotation_euler', f_hit, (0, 0, 0), f_hit + F(0.24), eul((-14, 0, -6)), 'QUAD', 'EASE_OUT')
        for k, f in enumerate(range(f_hit + F(0.24), fend, F(0.32))):
            key(E.head, 'rotation_euler', f, eul((5, 0, 9 if k % 2 else -9)), 'SINE', 'EASE_IN_OUT')
        shake(f_hit, 0.85, 0.3)
        h_star = 13.4 if SPEC['enemy'].get('accessory') == 'tophat' else 11.6
        star(tag + '_kbonk', f_hit, Vector((ex, ey - 0.08, 2.38 if h_star > 12 else 2.22)), 0.65, 0.35, '#FFE082')
        dizzy_stars(tag + '_edizzy', E, f_hit + F(0.05), fend, height=h_star)
        look(H, r(1.50), 'glance', -6, 0.6)
        look(H, r(2.35), 'camera', 2, 1.0)
    else:
        look(H, r(fire + 0.75), 'camera', 2, 0.9)
        set_face(E, r(fire + 0.4), 'worried')
        move_enemy(r(fire + 0.9), r(fire + 1.2), aim, 'lowered', 'SINE', 'EASE_IN_OUT')
        look(E, r(fire + 1.0), 10, 16, 0.7)                  # he stares at his gun
    # victory: a fist pump with the far arm, and the armour sparkles
    a0 = H.rest['armR']
    pump = eul((-160, 0, -18))
    tween(H.armR, 'rotation_euler', r(2.8), a0, r(3.0), pump, 'BACK', 'EASE_OUT', back=1.6)
    tween(H.armR, 'rotation_euler', r(3.0), pump, r(3.12), eul((-145, 0, -18)), 'SINE', 'EASE_IN_OUT')
    tween(H.armR, 'rotation_euler', r(3.12), eul((-145, 0, -18)), r(3.24), pump, 'SINE', 'EASE_IN_OUT')
    tween(H.armR, 'rotation_euler', r(3.7), pump, r(4.0), a0, 'SINE', 'EASE_IN_OUT')
    for k, (dx, dz) in enumerate(((-0.10, 0.10), (0.08, -0.04), (-0.02, 0.28))):
        star(f'{tag}_sp{k}', r(3.0 + 0.12 * k), chest + Vector((dx, -0.12, dz)), 0.32, 0.4)


# ============================================================== physics drop (slate #1: "1 vs 1,000 blocks")
# Real rigid bodies, baked once in the build (bake_drops) and saved in the .blend, so every render frame matches.
# Measured on this laptop: 1,000 blocks bake in about 6 s. Rules (Finn G10 + LESSONS "Borrowed"): mesh scale is
# 1 (geometry is built at size), every block waits as a kinematic body until its release frame, each round has its
# own collision layer (so a hidden old pile never touches the next round), and the count is printed.

DROPS = []          # one entry per drop round, filled by routine_drop, built and baked by bake_drops
DROP_POST = []      # callbacks run after the bake (they read where the blocks really ended up)
# block colours come from palette.scene_props: candy colours that stand off this floor and skip the hero's shirt hue
# (the first fixed set looked pastel on the pink floor and had his blue in it; see shared/palette.py)
COVER = {'L': (-165, 0, 28), 'R': (-165, 0, -28)}     # hands over the head


def routine_drop(t0, T):
    """The enemy shows a remote and presses its big red button; the tier's count of blocks falls on the hero.
    1: bonk on the head, dizzy. 10: he covers his head. 100: he is buried to the waist. 1,000 (last round): buried
    whole, then his head pops out of the top of the pile, googly-eyed."""
    r = lambda x: F(t0 + x)   # noqa: E731
    H, E, G = HERO, ENEMY, T['gun_set']
    p = BT.drop_plan(T)
    n, rel = p['n'], p['release']
    tag = f"t{T['index']}_drop"
    final = T['index'] == len(TIERS) - 1
    fend = F(T['end'])
    # ---- the enemy: smug, shows us the remote, presses, watches
    set_face(E, r(0), 'angry')
    pose_enemy(r(0), 'remote')
    move_enemy(r(0.15), r(0.38), 'remote', 'remote_up', 'BACK', 'EASE_OUT', back=1.3)
    look(E, r(0.2), 'camera', 4, 0.45)
    set_face(E, r(0.3), 'blush')
    move_enemy(r(rel - 0.2), r(rel - 0.1), 'remote_up', 'remote_press', 'QUAD', 'EASE_IN')
    move_enemy(r(rel - 0.04), r(rel + 0.12), 'remote_press', 'remote_up', 'BACK', 'EASE_OUT', back=1.5)
    move_enemy(r(rel + 0.5), r(rel + 0.8), 'remote_up', 'remote', 'SINE', 'EASE_IN_OUT')
    key(G['btn_glow'], 'default_value', r(rel - 0.12), 0.0, 'CONSTANT')
    key(G['btn_glow'], 'default_value', r(rel - 0.1), 7.0, 'SINE', 'EASE_OUT')
    key(G['btn_glow'], 'default_value', r(rel + 0.35), 0.0, 'CONSTANT')
    react(E, r(rel - 0.1), 0.3, 'recoil')
    look(E, r(rel + 0.25), 'other', 10, 1.4)
    set_face(E, r(p['first'] + 0.25), 'blush')
    # ---- the hero: eyes the remote, looks up, then the blocks
    set_face(H, r(0), 'nervous')
    look(H, r(0.2), 'glance', 0, 0.5)
    look(H, r(rel + 0.05), 0, -30, p['first'] - rel)
    set_face(H, r(rel + 0.05), 'wide')
    c = H.rest_xf[0][1]
    d = dict(tier=T, n=n, layer=T['index'] % 20, f_rel=r(rel), f_on=F(T['start']), f_off=fend,
             center=(c.x, c.y), spread=p['spread'], column=p['column'], block=p['block'], final=final, tag=tag)
    DROPS.append(d)
    if n <= 1:
        fh = r(p['first'])
        react(H, fh, 1.6)
        shake(fh, 0.5, 0.25)
        set_face(H, fh, 'googly')
        star(tag + '_bonk', fh, wp(H.head, fh) + Vector((0.0, -0.08, 0.5)), 0.5, 0.3)
        dizzy_stars(tag + '_dizzy', H, fh + F(0.05), fend)
        look(H, fh + F(0.9), 'camera', 4, 0.9)
        set_face(H, fh + F(1.1), 'annoyed')
        return
    # cover the head as they start to land
    fa, fb = r(p['first'] - 0.3), r(p['settled'] + (0.0 if n <= 30 else 0.4))
    for side in ('L', 'R'):
        arm, a0 = H.arms[side], H.rest['arm' + side]
        tween(arm, 'rotation_euler', fa, a0, fa + F(0.18), eul(COVER[side]), 'BACK', 'EASE_OUT', back=1.2)
        if n <= 300 or not final:
            tween(arm, 'rotation_euler', fb, eul(COVER[side]), fb + F(0.3), a0, 'SINE', 'EASE_IN_OUT')
    set_face(H, fa, 'nervous')
    k = 0.45 if n <= 30 else 0.25
    for j in range(min(n, 6)):
        react(H, r(p['first'] + (p['last'] - p['first'] + 0.2) * j / max(1, min(n, 6) - 1)), k)
    shake(r(p['first']), 0.35 if n <= 30 else 0.6, 0.3)
    if n >= 300:
        shake(r(p['last']), 0.8, 0.4)
    if n <= 30:
        look(H, fb + F(0.2), 'camera', 3, 0.9)
        set_face(H, fb + F(0.2), 'annoyed')
        return
    if not final:                                      # buried to the waist: looks down at it, then at us
        look(H, fb + F(0.1), -6, 26, 0.7)
        set_face(H, fb + F(0.1), 'confused')
        look(H, fb + F(1.0), 'camera', 3, 0.8)
        set_face(H, fb + F(1.0), 'annoyed')
        return
    # the last round: the camera pulls back as the pile grows; he is stuck in it, hands still up. Then the twist:
    # one big gold block drops on the enemy's head (karma), and the hero looks smug. (A head popping out of the pile
    # did not read: 1,000 blocks heap to his chest, not over his head.)
    pull = Vector((0.0, -1.4, 0.35))
    tween(CAM, 'location', r(p['first'] - 0.2), CAM_LOC, r(p['last'] + 0.3), CAM_LOC + pull, 'SINE', 'EASE_IN_OUT')
    tween(CAM.data.dof, 'focus_distance', r(p['first'] - 0.2), -CAM_LOC.y, r(p['last'] + 0.3), -(CAM_LOC + pull).y,
          'SINE', 'EASE_IN_OUT')
    look(H, r(p['settled'] - 0.1), 'camera', 4, 0.7)
    set_face(H, r(p['settled'] - 0.1), 'annoyed')
    kr, kl = BT.karma_times(T)
    ek = E.rest_xf[0][1]
    DROPS.append(dict(tier=T, n=1, layer=19, also=d['layer'], f_rel=r(kr), f_on=F(T['start']), f_off=END + 1,
                      center=(ek.x, ek.y), spread=0.0, column=0.0, block=BT.KARMA_BLOCK, final=True,
                      tag=tag + '_karma', gold=True))
    fk = r(kl)
    look(E, r(kr + 0.1), 0, -28, kl - kr)                  # he hears it and looks up, too late
    set_face(E, r(kr + 0.1), 'worried')
    react(E, fk, 1.8)
    shake(fk, 0.6, 0.3)
    set_face(E, fk, 'worried')                            # the enemy rig has angry, blush and worried
    star(tag + '_kbonk', fk, ek + Vector((0.0, -0.1, 2.35)), 0.6, 0.3)
    dizzy_stars(tag + '_edizzy', E, fk + F(0.05), fend)
    look(H, fk + F(0.15), 'other', 0, 0.7)
    set_face(H, fk + F(0.2), 'smug')
    look(H, fk + F(1.0), 'camera', 3, 1.0)


def _rb_add(ob, kind='ACTIVE'):
    with bpy.context.temp_override(scene=sc, object=ob, active_object=ob, selected_objects=[ob],
                                   selected_editable_objects=[ob]):
        bpy.ops.rigidbody.object_add(type=kind)
    rb = ob.rigid_body
    rb.collision_shape = 'BOX'
    return rb


def _render_window(ob, f_on, f_off):
    """Like window() but keys hide_render only: a block hidden in the viewport would drop out of the simulation."""
    for f, on in ((0, False), (max(f_on, 0), True)) + (((f_off, False),) if f_off <= END else ()):
        ob.hide_render = not on
        ob.keyframe_insert('hide_render', frame=f)


def bake_drops():
    if not DROPS:
        return
    with bpy.context.temp_override(scene=sc):
        bpy.ops.rigidbody.world_add()
    rbw = sc.rigidbody_world
    rbw.point_cache.frame_start, rbw.point_cache.frame_end = 0, END
    rbw.substeps_per_frame, rbw.solver_iterations = 10, 12
    every = [True] * 20

    def collider(name, dims, loc, yaw=0.0):
        hx, hy, hz = dims[0] / 2, dims[1] / 2, dims[2] / 2
        ob = make(name, bm_box(-hx, hx, -hy, hy, -hz, hz), None, None, loc, (0, 0, yaw))
        ob.hide_render = True
        ob.display_type = 'WIRE'
        rb = _rb_add(ob, 'PASSIVE')
        rb.collision_collections = every
        rb.friction, rb.restitution = 1.0, 0.1
    collider('rb_floor', (60, 60, 2.0), (0, 0, -1.0))
    collider('rb_wall', (30, 1.0, 14), (0, 6.6, 7))
    for R in (HERO, ENEMY):                    # the characters stand still in these rounds: a box each is enough
        loc = R.rest_xf[0][1]
        collider('rb_' + R.tag, (0.62, 0.34, 1.82), (loc.x, loc.y, 0.91), R.yaw)
    mats = [mat_basic(f'block_{i}', h, 0.42) for i, h in enumerate(PAL.scene_props(SPEC))]
    rnd = random.Random(SPEC.get('seed', 7) + 77)
    gold = mat_basic('block_gold', '#F2B705', 0.25, 0.85)
    for d in DROPS:
        s, n, h = d['block'], d['n'], d['block'] / 2
        layers = [i in (d['layer'], d.get('also')) for i in range(20)]
        protos, obs = [], []
        for ci, m in enumerate([gold] if d.get('gold') else mats[:min(len(mats), n)]):
            ob = make(f"{d['tag']}_blk{ci}", bm_box(-h, h, -h, h, -h, h), m, None, (0, 0, -50 - ci), bevel=0.018, seg=2)
            rb = _rb_add(ob)
            rb.collision_collections = layers
            # grippy and dull so 1,000 of them heap up round him (bouncy ones scattered over the floor and never
            # buried him); the drag (BT.DROP_DAMP) is in drop_plan's fall times too, so sound and counter agree
            rb.mass, rb.friction, rb.restitution = 1.0, 0.95, 0.08
            rb.collision_margin = 0.002
            rb.linear_damping, rb.angular_damping = BT.DROP_DAMP, 0.4
            key(rb, 'kinematic', d['f_rel'] - 1, True, 'CONSTANT')
            key(rb, 'kinematic', d['f_rel'], False, 'CONSTANT')
            protos.append(ob)
        cx, cy = d['center']
        p = BT.drop_plan(dict(d['tier'], count=n))
        cells = [(ix, iy) for iy in range(p['ny']) for ix in range(p['nx'])]
        for i in range(n):
            ob = protos[i % len(protos)] if i < len(protos) else protos[i % len(protos)].copy()
            if i >= len(protos):
                COL.objects.link(ob)
                if ob.name not in rbw.collection.objects:
                    rbw.collection.objects.link(ob)
            if n == 1:
                ob.location = (cx, cy - 0.02, BT.DROP_SPAWN_Z)
                ob.rotation_euler = (0, 0, D(rnd.uniform(-20, 20)))
            else:                                       # a jittered grid, layer by layer: nothing overlaps
                # odd layers sit half a cell over, like bricks: a straight column stacked into a tower on his head
                g, layer = p['gap'], i // len(cells)
                ix, iy = cells[(i + 3 * layer) % len(cells)]
                off = 0.5 * g if layer % 2 else 0.0
                jx, jy = rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05)
                ob.location = (cx + (ix - (p['nx'] - 1) / 2) * g + jx + off, cy + (iy - (p['ny'] - 1) / 2) * g + jy + off,
                               BT.DROP_SPAWN_Z + layer * g + rnd.uniform(0, 0.02))
                ob.rotation_euler = (D(rnd.uniform(-20, 20)), D(rnd.uniform(-20, 20)), D(rnd.uniform(-20, 20)))
            _render_window(ob, d['f_on'], d['f_off'] if not d['final'] else END + 1)
            obs.append(ob)
        d['objects'] = obs
    t = time.time()
    with bpy.context.temp_override(scene=sc, point_cache=rbw.point_cache):
        bpy.ops.ptcache.bake(bake=True)
    print(f'DROP bake {sum(d["n"] for d in DROPS)} blocks in {time.time() - t:.1f}s', flush=True)
    for d in DROPS:                            # where they really ended up (count in code, Finn G10)
        sc.frame_set(min(END, d['f_off'] - 1))
        cx, cy = d['center']
        zs = [o.matrix_world.translation.z for o in d['objects']]
        near = [o.matrix_world.translation.z + d['block'] / 2 for o in d['objects']
                if (o.matrix_world.translation.x - cx) ** 2 + (o.matrix_world.translation.y - cy) ** 2 < 0.35 ** 2]
        d['top'] = max(near) if near else 0.0
        in_frame = sum(1 for o in d['objects'] if abs(o.matrix_world.translation.x) < 1.6 and -1.5 < o.matrix_world.translation.y < 3)
        print(f"DROP round {d['tier']['index'] + 1}: {d['n']} blocks, {in_frame} near the set, top over the hero "
              f"{d['top']:.2f} m, lowest {min(zs):.2f} m", flush=True)
    sc.frame_set(0)
    for fn in DROP_POST:
        fn()


ROUTINE_FN = {'fail_shotgun': routine_fail_shotgun, 'pass_smg': routine_pass_smg, 'twist_sniper': routine_twist_sniper,
              'fail_shred': routine_fail_shred, 'pass_minigun': routine_pass_minigun,
              'rung_fail': routine_rung_fail, 'rung_pass': routine_rung_pass, 'drop': routine_drop}


def reset_tier(T):
    f = F(T['start'])
    H, E = HERO, ENEMY
    for R in (H, E):                        # a routine may blow a rig apart or throw it away
        for ob, loc, rot in R.rest_xf:
            key(ob, 'location', f, loc, 'CONSTANT')
            key(ob, 'rotation_euler', f, rot, 'CONSTANT')
    key(CAM, 'location', f, CAM_LOC, 'CONSTANT')
    key(CAM.data.dof, 'focus_distance', f, -CAM_LOC.y, 'CONSTANT')
    for ob, val in ((H.body, (0, 0, 0)), (H.head, (0, 0, 0)), (H.armL, H.rest['armL']), (H.armR, H.rest['armR']),
                    (E.head, (0, 0, 0)), (E.root, (0, 0, E.yaw))):
        key(ob, 'rotation_euler', f, val, 'CONSTANT')


BLINKABLE = {'hero': {'angry', 'wide', 'annoyed', 'nervous', 'smug', 'confused'}, 'enemy': {'angry', 'worried'}}


def face_at(R, f):
    cur = None
    for rig, ff, name in FACE_LOG:          # the log is in build order; the latest key at or before f wins
        if rig is R and ff <= f and (cur is None or ff >= cur[0]):
            cur = (ff, name)
    return cur[1] if cur else None


def _resp_fast(tau, hz=1.8, decay=0.25):
    """A snap that rings out: peaks about 0.1 s after the hit at 1.0 and dies in about 0.8 s."""
    t = np.clip(tau, 0.0, None)
    return np.where(tau >= 0, np.exp(-t / decay) * np.sin(2 * np.pi * hz * t), 0.0) / 0.61


def _resp_slow(tau, rise=0.25, fall=2.2, delay=0.0):
    """What stays: builds over a quarter second, still at half after 2 s (slump, turn-away, droop)."""
    t = np.clip(tau - delay, 0.0, None)
    peak = (1 - math.exp(-math.log(1 + fall / rise))) * math.exp(-rise * math.log(1 + fall / rise) / fall)
    return np.where(tau >= delay, (1 - np.exp(-t / rise)) * np.exp(-t / fall), 0.0) / peak


def _resp_bump(tau, t0=0.04, t1=0.34):
    t = (tau - t0) / (t1 - t0)
    return np.where((t > 0) & (t < 1), np.sin(np.pi * np.clip(t, 0, 1)), 0.0)


def _spring(target, hz=1.6, zeta=0.6):
    """Animator easing for step targets: a damped spring follows them (zeta < 1 overshoots a little)."""
    w, x, v, sub = 2 * math.pi * hz, 0.0, 0.0, 4
    dt = 1.0 / FPS / sub
    out = np.empty(len(target))
    for i, g in enumerate(target):
        for _ in range(sub):
            v += (w * w * (g - x) - 2 * zeta * w * v) * dt
            x += v * dt
        out[i] = x
    return out


# per unit of hit strength, degrees: (fast snap, what stays). s = a random side per bullet, so every round
# twists the body its own way; the slow part always turns him away from the shot and droops the head.
HIT_RESPONSE = {
    'hit': {('body', 0): (-4.5, -2.5), ('body', 2): ('s5.5', 3.0), ('body', 1): ('s2.0', 1.5),
            ('head', 0): (-9.0, 0.0), ('head', 2): ('s6.0', 's3.0'), ('head', 1): ('s-4.0', 0.0),
            ('armL', 0): (-14.0, 5.0), ('armR', 0): (-14.0, 5.0), ('armL', 1): (-10.0, 0.0), ('armR', 1): (10.0, 0.0),
            ('hips', 1): ('s1.5', 's2.0')},
    'recoil': {('body', 0): (-3.0, -0.8), ('body', 2): ('s1.5', 0.0), ('head', 0): (-4.0, 0.0)},
}
DROOP = {('head', 0): 7.0}          # the head sags forward a moment after a hard hit and stays down for seconds


def _channels(R):
    parts = {'body': R.body, 'head': R.head, 'hips': R.hips, 'armL': R.armL, 'armR': R.armR,
             'legL': R.legs['L'], 'legR': R.legs['R']}
    return parts


def _sample(ob, path, idx, N):
    """The keyed value at every frame, and which frames start a jump (a CONSTANT cut) that must stay a cut."""
    ad = ob.animation_data
    fc = ad.action.fcurves.find(path, index=idx) if ad and ad.action else None
    if fc is None:
        return np.full(N, getattr(ob, path)[idx]), np.zeros(N, bool), None
    base = np.array([fc.evaluate(f) for f in range(N)])
    before = np.array([fc.evaluate(f - 0.002) for f in range(1, N)])
    cut = np.zeros(N, bool)
    cut[:-1] = np.abs(base[1:] - before) > 1e-4
    return base, cut, fc


def _write(ob, path, idx, values, cut, fc):
    """Replace the curve with one key per frame: keyed value + life offset. Cuts stay CONSTANT, the rest LINEAR."""
    ad = ob.animation_data or ob.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(ob.name + 'Action')
    group = fc.group.name if fc is not None and fc.group else 'Object Transforms'
    if fc is not None:
        ad.action.fcurves.remove(fc)
    fc = ad.action.fcurves.new(path, index=idx, action_group=group)
    n = len(values)
    fc.keyframe_points.add(n)
    co = np.empty(2 * n)
    co[0::2] = np.arange(n)
    co[1::2] = values
    fc.keyframe_points.foreach_set('co', co)
    ip = np.where(cut, 0, 1).astype(np.int32)        # 0 CONSTANT, 1 LINEAR
    fc.keyframe_points.foreach_set('interpolation', ip)
    fc.update()


def _yaw_to(R, target_xy):
    """Head turn (degrees about the rig's z) that points the face at a world point, from the rig's rest stance."""
    p = R.rest_xf[0][1]
    fx, fy = math.sin(R.yaw), -math.cos(R.yaw)
    dx, dy = target_xy[0] - p.x, target_xy[1] - p.y
    n = math.hypot(dx, dy) or 1.0
    dx, dy = dx / n, dy / n
    return math.degrees(math.atan2(fx * dy - fy * dx, fx * dx + fy * dy))


def life_layer():
    """Nobody is ever a statue. Added on top of whatever the routines keyed, per frame:
    - every round that lands staggers the rig: a snap that rings out, then a slump and a head droop that last
      seconds; every bullet twists the body its own way, hard hits lift a leg in a stumble;
    - firing kicks the shooter's body and head back;
    - weight shifts (hips one way, shoulders the other), and the enemy changes posture between shots
      (leans in, leans back, crouches; smaller settles while aiming);
    - head turns of up to ~40 degrees to the camera or the other rig between beats, plus the acted looks the
      routines ask for (down at the wound, at the camera after a pass);
    - an always-on sway and fidget, breathing and blinks.
    Thrown or blown-apart rigs are left alone (hush), and slow motion slows the idle motion with the picture.
    Check it with `python tools/make.py motion NAME` (statue % per tier)."""
    N = END + 1
    rnd = random.Random(SPEC.get('seed', 7) + 101)
    # breathing (body scale) and blinks on calm faces, keyed as before
    for R, period, amp in ((HERO, 2.6, 0.022), (ENEMY, 2.2, 0.026)):
        f, up = 0, False
        while f <= END:
            s = 1.0 + (amp if up else 0.0)
            key(R.body, 'scale', f, (1.0 + (amp * 0.4 if up else 0.0), 1.0 + (amp * 0.4 if up else 0.0), s),
                'SINE', 'EASE_IN_OUT')
            f += F(period / 2)
            up = not up
        t = rnd.uniform(0.6, 1.6)
        while t < TOTAL - 0.3:
            f = F(t)
            if face_at(R, f) in BLINKABLE[R.kind]:
                for ob in R.lids:
                    vis(ob, f, True)
                    vis(ob, f + 3, False)
            t += rnd.uniform(2.2, 4.0)
    # life time: runs slow inside slow motion, so idle motion and reactions slow with the picture
    rate = np.ones(N)
    for f0, f1, rr in SLOWMO:
        rate[max(0, f0):min(N, f1)] = rr
    lt = np.concatenate([[0.0], np.cumsum(rate[:-1])]) / FPS
    slow_mask = rate < 0.99
    # which frames the enemy is aiming (from the pose log)
    aiming = np.zeros(N, bool)
    log = sorted(EPOSE_LOG, key=lambda e: e[0])
    for i, (f, name) in enumerate(log):
        f_next = log[i + 1][0] if i + 1 < len(log) else N
        if name in AIM_POSES:
            aiming[max(0, f):min(N, f_next)] = True
    cam_xy = (CAM_LOC.x, CAM_LOC.y)
    for R, other in ((HERO, ENEMY), (ENEMY, HERO)):
        parts = _channels(R)
        base, cuts, curves = {}, {}, {}
        for name, ob in parts.items():
            for idx in range(3):
                base[(name, idx)], cuts[(name, idx)], curves[(name, idx)] = _sample(ob, 'rotation_euler', idx, N)
        off = {k: np.zeros(N) for k in base}            # degrees
        # alive: 0 where the rig is thrown away or blown apart (fade over 4 frames), 1 elsewhere
        alive = np.ones(N)
        for rig, f0, f1 in HUSH:
            if rig is R:
                f0, f1 = max(0, f0), min(N, f1)
                alive[f0:f1] = 0.0
                for k in range(4):
                    if f0 + k < f1:
                        alive[f0 + k] = 1 - (k + 1) / 5
        is_enemy = R is ENEMY
        aim = aiming if is_enemy else np.zeros(N, bool)
        # ---- reactions to hits and recoil
        my_hits = [h for h in HITS if h[0] is R]
        hit_frames = np.array([h[1] for h in my_hits if h[3] == 'hit'], dtype=float)
        rec_frames = np.array([h[1] for h in my_hits if h[3] == 'recoil'], dtype=float)
        acc = {k: np.zeros(N) for k in base}
        caps = {}
        step_side = 0
        for _, fh, k, kind in my_hits:
            if not (0 <= fh < N):
                continue
            tau = lt - lt[fh]
            fast, slow, droop = _resp_fast(tau), _resp_slow(tau), _resp_slow(tau, rise=0.4, fall=3.0, delay=0.35)
            sides = [rnd.choice((-1, 1)) for _ in range(3)]
            for ch, (cf, cs) in HIT_RESPONSE[kind].items():
                if ch not in acc:
                    continue
                vals = []
                for c in (cf, cs):
                    if isinstance(c, str):
                        vals.append(sides[len(vals) % 3] * float(c[1:]))
                    else:
                        vals.append(c)
                acc[ch] += k * (vals[0] * fast + vals[1] * slow)
                caps[ch] = max(caps.get(ch, 0.0), (abs(vals[0]) + abs(vals[1])) * 1.6)
            if kind == 'hit':
                for ch, c in DROOP.items():
                    acc[ch] += k * c * droop
                    caps[ch] = max(caps.get(ch, 0.0), (9.0 + c) * 1.6)
                if k >= 0.9:                              # a hard hit: he stumbles, one leg lifts back and down
                    leg = ('legL', 'legR')[step_side % 2]
                    step_side += 1
                    acc[(leg, 0)] += 16.0 * min(k, 1.6) * _resp_bump(tau)
                    caps[(leg, 0)] = 30.0
        for ch, arr in acc.items():
            if ch in caps:
                off[ch] += caps[ch] * np.tanh(arr / caps[ch])
        # ---- frames where a routine is acting on the head, or a hit just landed: no idle looks there
        head_move = np.zeros(N)
        for idx in range(3):
            d = np.abs(np.diff(base[('head', idx)], prepend=base[('head', idx)][0]))
            head_move += np.degrees(d)
        busy = np.convolve(head_move, np.ones(9), 'same') > 0.6
        near = np.zeros(N, bool)
        for fh in hit_frames:
            near[max(0, int(fh) - F(0.35)):min(N, int(fh) + F(0.25))] = True
        near_rec = np.zeros(N, bool)
        for fh in rec_frames:
            near_rec[max(0, int(fh) - F(0.3)):min(N, int(fh) + F(0.5))] = True
        # ---- looks: acted ones from the routines, then idle ones in the free time
        yaw_cam, yaw_other = _yaw_to(R, cam_xy), _yaw_to(R, other.rest_xf[0][1])
        yaw_t, pitch_t, tilt_t = np.zeros(N), np.zeros(N), np.zeros(N)
        taken = np.zeros(N, bool)

        def put_look(f, yaw, pitch, hold):
            f1 = min(N, f + F(hold) + F(0.2))
            if yaw == 'camera':
                yaw = yaw_cam
            elif yaw == 'other':
                yaw = yaw_other
            elif yaw == 'glance':                    # half a turn toward the other one: the eyes do the rest and
                yaw = 0.45 * yaw_other               # the face stays readable (a full turn hid the nervous face)
            yaw = max(-42.0, min(42.0, float(yaw)))
            yaw_t[f:f1], pitch_t[f:f1] = yaw, pitch
            tilt_t[f:f1] = rnd.uniform(-6, 6)
            taken[max(0, f - F(0.5)):min(N, f1 + F(0.4))] = True

        for rig, f, yaw, pitch, hold in sorted(LOOKS, key=lambda e: e[1]):
            if rig is R and 0 <= f < N:
                put_look(f, yaw, pitch, hold)
        # the enemy may glance at us while aiming (a smirk before the shot), never in the half second round one
        free = (alive > 0.99) & ~busy & ~near & ~taken & ~slow_mask & ~(aim & near_rec)
        if is_enemy:
            menu = [('camera', 4), ('other', -4), (12, 16), ('camera', -6), (-10, 8)]
        else:
            menu = [('camera', 3), ('other', -5), ('camera', 8), (-12, 14), ('other', 4)]
        t, last = rnd.uniform(0.25, 0.6), None
        while t < TOTAL - 0.6:
            f, hold = F(t), rnd.uniform(0.45, 1.0)
            span = F(hold + 0.45)
            if f + span < N and free[f:f + span].all():
                choice = rnd.choice([m for m in menu if m != last])
                last = choice
                put_look(f, choice[0], choice[1] + rnd.uniform(-3, 3), hold)
                free[max(0, f - F(0.3)):f + span + F(0.3)] = False
                t += hold + rnd.uniform(0.55, 1.3)
            else:
                t += 0.15
        off[('head', 2)] += _spring(yaw_t, 1.7, 0.62)
        off[('head', 0)] += _spring(pitch_t, 1.7, 0.62)
        off[('head', 1)] += _spring(tilt_t, 1.4, 0.7)
        # ---- weight shifts and posture
        post = {ch: np.zeros(N) for ch in (('hips', 1), ('body', 1), ('body', 0), ('head', 0), ('head', 1))}
        t = rnd.uniform(0.4, 1.0)
        while t < TOTAL - 0.4:
            f = F(t)
            if alive[f] < 0.99:
                t += 0.2
                continue
            if is_enemy and aim[f]:
                hold = rnd.uniform(0.8, 1.5)
                f1 = min(N, f + F(hold))
                if near_rec[f:f1].any():                  # never mid-shot: the muzzle flashes are placed already
                    t += 0.15
                    continue
                pick = rnd.choice(['lean', 'settleL', 'settleR'])
                target = {'lean': {('body', 0): 3.5, ('head', 0): -3.0},
                          'settleL': {('hips', 1): 1.6, ('body', 1): -2.2},
                          'settleR': {('hips', 1): -1.6, ('body', 1): 2.2}}[pick]
            elif is_enemy:
                hold = rnd.uniform(1.1, 2.2)
                f1 = min(N, f + F(hold))
                pick = rnd.choice(['in', 'back', 'wL', 'wR', 'crouch', 'in'])
                target = {'in': {('body', 0): 7.0, ('head', 0): -5.0},
                          'back': {('body', 0): -4.0, ('head', 0): 3.0},
                          'wL': {('hips', 1): 2.5, ('body', 1): -4.0, ('head', 1): 2.0},
                          'wR': {('hips', 1): -2.5, ('body', 1): 4.0, ('head', 1): -2.0},
                          'crouch': {('body', 0): 11.0, ('head', 0): -9.0}}[pick]
            else:
                hold = rnd.uniform(1.3, 2.4)
                f1 = min(N, f + F(hold))
                pick = rnd.choice(['wL', 'wR', 'mid', 'wL', 'wR'])
                target = {'wL': {('hips', 1): 2.2, ('body', 1): -3.0, ('head', 1): 1.5},
                          'wR': {('hips', 1): -2.2, ('body', 1): 3.0, ('head', 1): -1.5},
                          'mid': {}}[pick]
            for ch, v in target.items():
                post[ch][f:f1] = v
            t += hold
        for ch, arr in post.items():
            arr *= alive
            if is_enemy:                                  # back to neutral before every shot (aim windows start)
                arr[aim & near_rec] = 0.0
            off[ch] += _spring(arr, 1.2, 0.8)
        # ---- always-on sway and fidget (never two frames alike)
        # (slow sines alone moved a corner under 1 px a frame: the faster fidget terms are what reads as alive)
        amps = ({('body', 2): 2.8, ('body', 1): 2.2, ('body', 0): 1.8, ('hips', 1): 1.4,
                 ('head', 0): 2.6, ('head', 2): 3.2, ('head', 1): 2.0} if is_enemy else
                {('body', 2): 3.2, ('body', 1): 2.0, ('body', 0): 1.6, ('hips', 1): 1.3, ('head', 0): 2.6,
                 ('head', 2): 3.8, ('head', 1): 2.0, ('armL', 0): 4.5, ('armR', 0): 4.5, ('armL', 1): 2.0,
                 ('armR', 1): 2.0})
        body_calm = np.where(aim, 0.7, 1.0) * alive        # the gun rides on the body: steadier while aiming
        for ch, A in amps.items():
            wave = np.zeros(N)
            for per, w in ((rnd.uniform(1.6, 2.2), 0.5), (rnd.uniform(2.8, 3.8), 0.3), (rnd.uniform(4.5, 6.0), 0.2),
                           (rnd.uniform(1.05, 1.35), 0.3), (rnd.uniform(0.65, 0.9), 0.4)):
                wave += w * np.sin(2 * np.pi * lt / per + rnd.uniform(0, 2 * math.pi))
            off[ch] += A * wave * (alive if ch[0] == 'head' else body_calm)
        # ---- write: keyed value + offset, one key per frame
        for (name, idx), arr in off.items():
            if not np.any(np.abs(arr) > 1e-4):
                continue
            arr = arr * np.maximum(alive, 0.0)
            _write(parts[name], 'rotation_euler', idx, base[(name, idx)] + np.radians(arr), cuts[(name, idx)],
                   curves[(name, idx)])

# ============================================================== main


def main():
    global HERO, ENEMY
    setup_render()
    build_world()
    build_cyc()
    build_camera()
    build_lights()
    fx_mats()
    HERO = build_char('hero', SPEC['hero'], 'hero', (-0.65, 0.0, 0.0), D(25))
    ENEMY = build_char('enemy', SPEC['enemy'], 'enemy', (0.69, 0.10, 0.0), D(-35))
    build_accessory(ENEMY, SPEC['enemy'].get('accessory', 'none'), SPEC['enemy'])
    for T in TIERS:
        i = T['index']
        T['armor_set'] = (build_armor(T['armor'], f't{i}_{T["armor"]}', HERO) if T['armor'] != 'none'
                          else {'meshes': [], 'chest_parts': [], 'kind': 'none'})
        T['gun_set'] = build_gun(T['gun'], f't{i}_{T["gun"]}', ENEMY.gun)
        fa, fb = F(T['start']), F(T['end'])
        for ob in T['armor_set']['meshes'] + T['gun_set']['meshes']:
            window(ob, fa, fb if T['index'] < len(TIERS) - 1 else END + 1)
    tier_backdrops()
    for T in TIERS:
        reset_tier(T)
        ROUTINE_FN[T['routine']](T['start'], T)
    bake_drops()
    bake_faces()
    life_layer()
    bake_shakes()
    if len(TIERS) > 1:
        sc['cut_frames'] = [F(T['start']) for T in TIERS[1:]]
    sc.frame_set(0)
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print(f'BUILT {BLEND}  frames 0-{END} at {FPS} fps  objects {len(bpy.data.objects)}', flush=True)


main()
