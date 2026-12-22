"""The underground room. Each surface carries its own baked light, so the browser only shows pictures on shapes."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
F, C, DZ = -11., -3.65, -19.; X, ZF, ZB = 7.2, .85, -38.                             # floor, ceiling, and how far back the workstation moved
def wood(name, a, b, axis=0, s=1.):
    m = Mat(name); st = [7, 7, 7]; st[axis] = .7; p = m.n('ShaderNodeVectorMath', {'operation': 'MULTIPLY'}, _0=m.pos(), _1=tuple(st)).outputs[0]; g = m.noise(1.6 * s, 8, .62, p, 1.2); f = m.noise(12, 5); c = m.ramp(m.math('ADD', m.math('MULTIPLY', g, .8), m.math('MULTIPLY', f, .2)), [(.3, a), (.7, b)]); return m.pbr(c, .5, Normal=m.bump(g, .35, .02))
def flat(name, c, rough=.5, **k): return Mat(name).pbr(lin(c), rough, **k)
def glow(name, c, s): m = Mat(name); return m.end(m.n('ShaderNodeEmission', Color=lin(c), Strength=s))
def box(w, h, d, x, y, z, mat, bev=.03, ry=0., rx=0., rz=0.):
    bpy.ops.mesh.primitive_cube_add(size=1, location=P((x, y, z))); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.rotation_euler = (rx, rz, ry); b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(w, h, d) * .45); b.segments = 3; bpy.ops.object.modifier_apply(modifier='b'); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); w_ = o.modifiers.new('n', 'WEIGHTED_NORMAL'); bpy.ops.object.modifier_apply(modifier='n'); o.data.materials.append(mat); return o
def cyl(r, h, x, y, z, mat, r2=None, rx=0., ry=0., n=28):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h, location=P((x, y, z)), rotation=(rx, ry, 0)); o = bpy.context.object; b = o.modifiers.new('b', 'BEVEL'); b.width = min(.02, r * .3); b.segments = 2; b.limit_method = 'ANGLE'; bpy.ops.object.modifier_apply(modifier='b'); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.materials.append(mat); return o
def panels(name, col, seam, size, rough, axis=None, noise=.10):
    """Flat, precise surface: big panels, thin dark joints, each panel a hair lighter or darker than the next."""
    m = Mat(name); g = m.n('ShaderNodeNewGeometry'); px, py, pz = m.n('ShaderNodeSeparateXYZ', _0=g.outputs['Position']).outputs; n = m.n('ShaderNodeSeparateXYZ', _0=g.outputs['True Normal']).outputs
    if axis == 'wall': u = m.math('ADD', m.math('MULTIPLY', px, m.math('ABSOLUTE', n[1])), m.math('MULTIPLY', py, m.math('ABSOLUTE', n[0]))); v = m.math('ADD', pz, 11.)
    else: u, v = m.math('ADD', px, size[0] * 10.5), py
    a, b = m.math('DIVIDE', u, size[0]), m.math('DIVIDE', v, size[1]); near = lambda q, w: m.math('LESS_THAN', m.math('PINGPONG', q, .5), w)
    joint = m.math('MAXIMUM', near(a, .012 / size[0]), near(b, .012 / size[1])); cell = m.n('ShaderNodeTexWhiteNoise', {'noise_dimensions': '2D'}, Vector=m.n('ShaderNodeCombineXYZ', _0=m.math('FLOOR', m.math('ADD', a, .0)), _1=m.math('FLOOR', b), _2=0.).outputs[0]).outputs['Value']
    c = m.mix(lin(col), lin(seam), m.math('MULTIPLY', cell, .45)); c = m.mix(c, lin('#050408'), joint); r = m.n('ShaderNodeMapRange', Value=m.noise(1.6, 5, .6), From_Min=.3, From_Max=.7, To_Min=max(.03, rough - noise), To_Max=rough + noise).outputs[0]
    return m.pbr(c, r, Normal=m.bump(m.math('SUBTRACT', 1., joint), .6, .02), Coat_Weight=.3 if rough < .4 else 0., Coat_Roughness=.12)
def shell():
    L = ZF - ZB; tot = 2 * L + 2 * X; s = np.unique(np.concatenate([np.linspace(0, tot, 120), [L, L + 2 * X]])); xs = np.where(s <= L, -X, np.where(s >= L + 2 * X, X, s - L - X)); zs = np.where(s <= L, ZF - s, np.where(s >= L + 2 * X, ZB + (s - L - 2 * X), ZB)); ys = np.linspace(F, C, 6)[:, None]
    uv = np.stack(np.broadcast_arrays((s / tot)[None, :], (ys - F) / (C - F)), -1); wall = face(grid('wall', np.stack(np.broadcast_arrays(xs[None, :], ys, zs[None, :]), -1), panels('wallm', '#4a4658', '#35323f', (1.6, 3.7), .55, 'wall'), uv), lambda c: (-c[0], 0, -10 - c[2]) if abs(c[0]) > X - .1 else (0, 0, 1))
    x, z_ = np.meshgrid(np.linspace(-X, X, 10), np.linspace(ZB, ZF, 24)); fl = face(grid('floor', np.stack([x, x * 0 + F, z_], -1), panels('fl', '#34323e', '#292733', (2.4, 2.4), .20)), lambda c: (0, 1, 0))
    t = np.linspace(0, 2 * math.pi, 361)[None, :]; q = np.linspace(0, 1, 14)[:, None]; cs, sn = np.cos(t), np.sin(t); ix, iz = 2.0 * cs, 1.4 * sn; far = np.minimum(X / np.maximum(np.abs(cs), 1e-3), np.where(sn > 0, ZF + 7, -7 - ZB) / np.maximum(np.abs(sn), 1e-3)); x = ix + (far * cs - ix) * q; z_ = -7 + iz + (far * sn - iz) * q
    ce = face(grid('ceil', np.stack([x, x * 0 + C, z_], -1), panels('ce', '#45414f', '#36333f', (2.4, 1.2), .45), np.stack([(x + X) / (2 * X), (z_ - ZB) / L], -1)), lambda c: (0, -1, 0))
    h = np.linspace(0, 1, 8)[:, None]; sh = face(grid('shaft', np.stack(np.broadcast_arrays(2.0 * cs, C + 3.4 * h, -7 + 1.4 * sn), -1), flat('sh', '#4a4654', .35, Metallic=.4)), lambda c: (-c[0], 0, -7 - c[2]))
    for o in (wall, fl, ce): o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
    return wall, fl, ce, sh
def props():
    oak = wood('oak', '#a4581f', '#e8a04e'); leg = wood('leg', '#8a4418', '#c87c36', 2); dark = wood('dark', '#5a3022', '#93583a', 2); beam = wood('beam', '#6a3a26', '#a86a40'); steel = flat('steel', '#4a4470', .35, Metallic=.6); brass = flat('brass', '#f0b040', .3, Metallic=.9); T = F + 1.5; o = []
    for i in range(4): o.append(box(4.6, .13, .43, 0, T, -15.66 + i * .445, oak, .03))                       # plank top
    for x in (-1.9, 1.9):
        for z in (-15.6, -14.4): o.append(box(.17, 1.5, .17, x, F + .72, z, leg, .03, rz=-.06 * x / 1.9))
        o.append(box(.12, .14, 1.2, x * .985, F + .42, -15, leg, .03)); o.append(box(.12, .16, 1.3, x, T - .16, -15, leg, .03))
    o.append(box(3.7, .16, .1, 0, T - .17, -14.32, oak, .03)); o.append(box(.95, .30, .5, 1.0, T - .24, -14.55, oak, .03)); o.append(cyl(.045, .08, 1.0, T - .24, -14.28, brass, rx=math.pi / 2))
    L = T + .075; al = flat('al', '#b9bfe0', .3, Metallic=.7); o.append(box(1.35, .045, .92, -.15, L + .02, -14.78, al, .02)); o.append(box(1.22, .012, .42, -.15, L + .047, -14.92, flat('keys', '#2a2648', .5), .005)); o.append(box(1.35, .86, .04, -.15, L + .47, -15.29, al, .02, rx=-.16)); o.append(box(1.25, .76, .012, -.15, L + .475, -15.262, glow('scr', '#cfe6ff', 2.2), .003, rx=-.16))
    o += [cyl(.12, .24, -1.25, L + .12, -14.5, flat('mug', '#fff0d8', .35)), cyl(.12, .30, -2.0, L + .15, -14.6, flat('pot', '#2f7bff', .4), .14)] + [cyl(.016, .5, -2.0 + R(-.06, .06), L + .38, -14.6 + R(-.05, .05), flat('pen%d' % i, c, .5), rx=R(-.2, .2), ry=R(-.2, .2), n=10) for i, c in enumerate(['#ffc531', '#e040c8', '#ff5a2c', '#38c8a0'])]
    o += [cyl(.46, .12, -.15, F + .98, -13.5, flat('seat', '#e8582a', .6))] + [cyl(.045, .95, -.15 + .28 * math.cos(a), F + .47, -13.5 + .28 * math.sin(a), leg, rx=-.14 * math.sin(a), ry=.14 * math.cos(a), n=14) for a in (.7, 2.3, 3.9, 5.4)]      # stool
    o.append(cyl(2.5, .05, 0, F + .10, -14.4, rugm(), n=64))
    for x0, y0, w in ((-3.2, F + 3.9, 3.0), (3.1, F + 3.5, 3.2)):                                                # shelves on the back wall, held by the posts
        o.append(box(w, .12, .55, x0, y0, -18.7, oak, .03)); o.append(box(w - .2, .03, .05, x0, y0 - .08, -18.5, glow('led' + str(x0), '#c4d4ff', 3.), .005)); o += [box(.1, .42, .4, x0 + d * w * .38, y0 - .24, -18.8, leg, .03) for d in (-1, 1)]; x = x0 - w / 2 + .15
        while x < x0 + w / 2 - .5:
            if R(0, 1) < .22: x += R(.15, .4); continue
            t, h = R(.09, .2), R(.5, .85); o.append(box(t, h, .42, x + t / 2, y0 + .06 + h / 2, -18.7, flat('b', random.choice(['#e040c8', '#ffc531', '#2f7bff', '#ff5a2c', '#fff0d8', '#38c8a0', '#6a4ad0']), .55), .012, rz=0 if R(0, 1) < .85 else .12)); x += t + .012
    o += [cyl(.07, 1.2, -3.4 + R(-.15, .15), F + .85, -16.4 + R(-.12, .12), flat('roll%d' % i, '#fff0d8', .7), rx=R(-.12, .12), ry=R(-.12, .12), n=16) for i in range(4)] + [cyl(.30, .62, -3.4, F + .35, -16.4, flat('bin', '#6a4ad0', .5), .36)]
    return o
def rugm():
    m = Mat('rug'); p = m.pos(); d = m.n('ShaderNodeVectorMath', {'operation': 'DISTANCE'}, _0=p, _1=P((0, F + .1, -14.4 + DZ))).outputs['Value']; return m.pbr(m.ramp(m.math('DIVIDE', d, 2.5), [(0, '#ffc531'), (.24, '#e8582a'), (.42, '#fff0d0'), (.48, '#c02f8a'), (.80, '#fff0d0'), (.86, '#4a3ac0')], 'CONSTANT'), .95, Normal=m.bump(m.noise(40, 2), .5, .01))
def smart(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
    o.data.uv_layers.new(name='bake'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.002, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT'); return o
s = reset(); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = lin('#4a3ab8'); w.node_tree.nodes['Background'].inputs[1].default_value = .022
camera((0, F + 3, float(ARGS.get('z', -6.2 if 'nolad' in ARGS else 1.5))), (0, F + 2.9 if 'z' in ARGS else F + 2.3, -20 if 'z' not in ARGS else -36), lens=26)
wall, fl, ce, sh = shell(); pr = props()
for o in pr: o.location.y -= DZ                                   # whole workstation moves back as one
def frames():
    """Slim dark portals with a thin line of light, light lines in the ceiling that lead to the desk, and a clean ring round the hole."""
    d = flat('metal', '#3c3a48', .32, Metallic=.75); cool = glow('line', '#6f8fe0', .30); o = []
    for z in (-12., -19., -26.):
        for x in (-6.85, 6.85): o += [box(.34, C - F, .5, x, (C + F) / 2, z, d, .025), box(.03, C - F - .5, .03, x - math.copysign(.19, x), (C + F) / 2, z + .2, cool, .004)]
        o += [box(13.4, .30, .5, 0, C - .15, z, d, .025), box(13., .03, .03, 0, C - .32, z + .2, cool, .004)]
    for x in (-3.6, 3.6): o.append(box(.05, .02, 36, x, C - .012, -19.2, cool, .003))
    for x in (-7.12, 7.12): o.append(box(.06, .16, 38, x, F + .08, -18.6, d, .01)); o.append(box(.02, .025, 38, x * .994, F + .18, -18.6, cool, .003))
    bpy.ops.mesh.primitive_torus_add(major_segments=96, minor_segments=8, major_radius=1, minor_radius=.055, location=P((0, C - .01, -7))); q = bpy.context.object; q.scale = (2.02, 1.42, 1.); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); q.data.materials.append(d); o.append(q); return o
fr = frames()
lad = ladder(F - .15, C + 2.3, False, [y for y in (3.26 - .9 * i for i in range(18)) if F + .3 < y < C + 1.8])
light('SPOT', (0, 1.4, -7.2), 900, '#e8a088', .5, look=(0, F, -7.6), spot_size=.62, spot_blend=.7); light('AREA', (0, 1.0, -7), 50, '#ff9a50', 2.4, look=(0, F, -7))
def reach(o, e, soft=1.5):                                       # falls off gently with distance, so the desk light still draws long shadows across the room
    o.data.use_nodes = True; t = o.data.node_tree; f = t.nodes.new('ShaderNodeLightFalloff'); f.inputs[0].default_value = e; f.inputs[1].default_value = soft; em = [n for n in t.nodes if n.type == 'EMISSION'][0]; em.inputs[0].default_value = (*o.data.color, 1); t.links.new(f.outputs['Linear'], em.inputs[1]); o.data.color = (1, 1, 1); o.data.energy = 1; return o
SCREEN, SHELF = float(ARGS.get('screen', 115)), float(ARGS.get('shelf', 100))      # no lamp: a laptop lights its own desk. The screen does the work, thin cool strips under the shelves pick the wall out of the dark
reach(light('AREA', (-.15, F + 2.05, -15.0 + DZ), 1, '#a8ccff', .95, look=(-.15, F + 1.75, -11 + DZ)), SCREEN)
for x0, y0 in ((-3.2, F + 3.9), (3.1, F + 3.5)): reach(light('AREA', (x0, y0 - .14, -18.45 + DZ), 1, '#c4d4ff', .5, look=(x0 * .8, F + 1.2, -19 + DZ)), SHELF)
if ONLY == ['ladder_low']: light('AREA', (-1.5, F + 2.6, -13), 150, '#a8ccff', 1.2, look=(0, F + 4, -7)); light('AREA', (-4, F + 7, 1), 60, '#8a86ff', 2, look=(0, F + 4, -7))   # it is far from the desk: carry the glow to its back edges, and a cool breath of light on its face
if want('view'):
    lad.hide_render = 'nolad' in ARGS; render('room_view', 1600, 900)
objs = {'wall': (wall, 8192, 656), 'floor': (fl, 1536, 4096), 'ceil': (ce, 1024, 2560), 'shaft': (sh, 1024, 512), 'ladder_low': (lad, 1536, 4096)}
if want('props'): objs['props'] = (smart(join(pr, 'props')), 2048, 2048)
if want('frames'): objs['frames'] = (smart(join(fr, 'frames')), 2048, 2048)
LOOK = {'wall': dict(edge=0, ao=.6, aod=.8), 'floor': dict(edge=0, ao=.6, aod=.6, gloss=.6, soft=.12), 'ceil': dict(edge=0, ao=.6, aod=.6), 'shaft': dict(edge=0, ao=.6), 'ladder_low': dict(edge=.8, bevel=.035, ao=.85, gloss=1.5), 'props': dict(edge=.8, bevel=.02, ao=.8, aod=.35, gloss=1.3), 'frames': dict(edge=.9, bevel=.05, ao=.8, aod=.6), 'stones': dict(edge=.6, bevel=.04, ao=.8, aod=.3)}
for n, (o, a, b) in objs.items():
    if want(n): bake_sharp(o, n, a, b, **{'pivot': .5, 'punch': 1.2, **LOOK[n]}); export([o], n)
