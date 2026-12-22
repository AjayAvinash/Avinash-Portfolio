"""The things you pass close to on the surface: ladder, hole, and the soil wall."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
SKY = [(0, '#ffc070'), (.10, '#e0a0a8'), (.22, '#7f9cf0'), (.45, '#3a78e0'), (1, '#1a48b0')]
def day(fill=.8, key=700):
    s = reset(); sky(SKY, fill); camera((0, .79, 2.6), (0, 2, -7), lens=30); light('SUN', (-19, 22, -60), 9, '#ffcf60', .05, look=(0, 0, -7)); light('AREA', (-5, 5, 5), key, '#fff0d8', 5, look=(0, 1.5, -7)); light('AREA', (7, 3, 0), 190, '#6a48ff', 3, look=(0, 1.5, -7)); return s
def grass_plane(y=0): return mesh('g', [(-60, y, 3), (60, y, 3), (60, y, -8.9), (-60, y, -8.9), (-60, y, -80), (60, y, -80)], [(0, 1, 2, 3), (3, 2, 5, 4)], Mat('g').pbr(lin('#7fb020'), .9))
def poster(kind):
    """Poster paint: every plane has its own flat colour, hard-edged brush patches and a few scratches. Most of the light is painted in; Blender only adds the shadows."""
    m = Mat('poster_' + kind); g = m.n('ShaderNodeNewGeometry'); n = m.n('ShaderNodeSeparateXYZ', _0=g.outputs['True Normal']).outputs; p = g.outputs['Position']; x, y, z = m.n('ShaderNodeSeparateXYZ', _0=p).outputs
    at = lambda v, a, b: m.n('ShaderNodeMapRange', Value=v, From_Min=a, From_Max=b).outputs[0]; both = lambda a, b: m.math('MULTIPLY', a, b); flip = lambda a: m.math('SUBTRACT', 1., a)
    diag = lambda s: m.n('ShaderNodeVectorMath', {'operation': 'MULTIPLY'}, _0=m.n('ShaderNodeVectorRotate', {'rotation_type': 'Y_AXIS'}, Vector=p, Angle=.42).outputs[0], _1=s).outputs[0]
    patch = m.noise(1., 3, .5, diag((3.4, 3.4, .8)), .8); hatch = m.noise(1., 4, .6, diag((34, 34, 1.7))); t = m.math('DIVIDE', z, 3.)
    if kind == 'post':
        f = m.math('ADD', t, m.math('MULTIPLY', m.math('SUBTRACT', patch, .5), .75)); front = m.ramp(f, [(0, '#e07a12'), (.20, '#ee9414'), (.40, '#f8ac18'), (.62, '#ffc226'), (.86, '#ffd642')], 'CONSTANT'); front = m.mix(front, m.ramp(t, [(0, '#e8801a'), (.5, '#fbb01c'), (1, '#ffd23c')]), .42)
        c = front; c = m.mix(c, lin('#ffdf70'), at(n[0], -.75, -.9)); c = m.mix(c, m.ramp(m.math('ADD', t, m.math('MULTIPLY', m.math('SUBTRACT', patch, .5), .5)), [(0, '#7a3a30'), (.45, '#96503a'), (.7, '#8a4a6a'), (1, '#a85a8a')]), at(n[0], .75, .9))
        L = both(both(at(n[0], -.2, -.35), at(n[1], -.2, -.35)), flip(at(n[2], .3, .5))); c = m.mix(c, lin('#fff2bc'), both(L, at(m.noise(2.4, 5, .7), .34, .37)))
        R_ = both(both(at(n[0], .2, .35), at(n[1], -.2, -.35)), flip(at(n[2], .3, .5))); c = m.mix(c, m.ramp(t, [(0, '#8a2ce0'), (.35, '#b02ee0'), (.75, '#ff3cc4'), (1, '#ff62b8')]), R_); c = m.mix(c, lin('#ffe9c4'), at(n[2], .35, .5))
    else:
        top = m.mix(m.ramp(patch, [(0, '#f0a01c'), (.46, '#ffc232'), (.56, '#ffe27c')], 'CONSTANT'), lin('#fff0b4'), at(n[2], .985, .995)); front = m.ramp(patch, [(0, '#a85518'), (.44, '#c26a1c'), (.57, '#d8801f')], 'CONSTANT')
        c = m.mix(front, top, at(n[2], .35, .55)); c = m.mix(c, lin('#c02a8a'), at(n[2], -.35, -.6)); c = m.mix(c, lin('#fff6d0'), both(at(n[2], .05, .12), flip(at(n[2], .34, .36))))
    c = m.mix(c, lin('#fff0a8'), both(at(hatch, .655, .665), .55)); c = m.mix(c, lin('#b8560e'), both(at(hatch, .335, .325), .45)); half = m.mix(lin('#000000'), c, .56); base = m.mix(lin('#000000'), c, .50)
    return m.pbr(base, .55, Emission_Color=half, Emission_Strength=1.)
def ladder_top():
    """Wide feet, slimmer top, bold cut edges."""
    day(.34, 45); light('SUN', (-8, 5.0, 2.6), 4.2, '#fff0c8', .015, look=(0, 1, -7)); a, b = poster('post'), poster('step'); y0, y1 = -1.6, 3.0; objs = []
    lean = lambda y: 1.10 - .055 * y
    for k, x in enumerate((-1.02, 1.02)):
        def ring(y, h, c): return [(-h, -h * .9), (-h, h - c), (-h + c, h), (h - c * .8, h), (h, h - c * .8), (h, -h * .9), (-h, -h * .9)]
        rows, al = [], []
        for y in np.linspace(y0, y1 - .10, 26): h = .335 - .034 * max(0, y); c = .062 + .022 * float(jn(y * 1.3 + x * 7, 3.)); rows.append([(x * lean(y) + p, y, -7 + q) for p, q in ring(y, h, c)]); al.append((y - y0) / (y1 - y0) * .985)
        rows.append([(x * lean(y1) + p, y1, -7 + q) for p, q in ring(y1, .160, .05)]); al.append(.99); rows.append([(x * lean(y1) + p, y1 + .004, -7 + q) for p, q in ring(y1, .004, .001)]); al.append(1.)
        objs.append(strip('rail', rows, [1.9, .9, 5, .9, 1.9, .1], (.003, .308)[k], (.302, .607)[k], .003, .997, a, al, lambda c, x=x: (c[0] - x, 0, c[2] + 7)))
    for i, y in enumerate([2.36, 1.46, .56]): o = rung(y, i / 3, (i + 1) / 3, b); o.scale[0] = lean(y) * 1.02; objs.append(o)
    o = join(objs, 'ladder'); light('AREA', (0, -.5, -4), 14, '#c8d840', 6, look=(0, 3, -7)); bake_sharp(o, 'ladder_top', 1536, 2048, edge=.5, bevel=.03, ao=.7, aod=.35, punch=1.15, pivot=.9, gloss=.35); export([o], 'ladder_top')
    if ARGS.get('see'): camera((0, .79, 2.6), (0, 1.3, -7), lens=62); render('ladder_see', 1100, 1000)
def hole():
    day(.35, 260); na, ns = 160, 60; a = np.linspace(0, 2 * math.pi, na)[None, :]; t = np.linspace(0, 1, ns)[:, None]; ca, sa = np.cos(a), np.sin(a)
    deep = np.minimum(1, t / .72); out = np.maximum(0, (t - .72) / .28); y = -3.2 * (1 - deep ** .8) + .10 * np.sin(out * math.pi) - .05 * out; r = .99 - .05 * (1 - deep) + .17 * out
    n = fbm(ca * 3.2 + 9, sa * 3.2 + y * 1.6 + 5, 5) - .5; c = fbm(ca * 9 + 3, sa * 9 + y * 4, 4, True) - .5; r = r + n * .11 + c * .05; y = y + (n * .10 + c * .09) * (t > .6)
    o = grid('hole', np.stack([ca * 2.3 * r, y * np.ones_like(ca), -7 + sa * 1.75 * r], -1), rocky('dirt', ['#5a2c14', '#94541f', '#c88440'], 2.2, .7)); face(o, lambda c: (-c[0], .2, -7 - c[2])); objs = [o]
    bake_sharp(o, 'hole', 2048, 768, edge=.3, ao=.8, aod=.5); export([o], 'hole')
def soil():
    """Dark packed earth in faint bands, a few chiselled stones, two branching root systems. Depth darkness is added live in the page."""
    s = reset(); W, H = 6.4, 3.4; sky([(0, '#7a5a80'), (.4, '#b08070'), (1, '#ffc890')], .13); camera((0, -H / 2, 10), (0, -H / 2, 0), type='ORTHO', ortho_scale=W)
    light('SUN', (-5, 8, 3.0), 6.2, '#ffd0a0', .03, look=(0, 0, 0)); light('SUN', (8, 2, 6), .28, '#8a70ff', .4, look=(0, 0, 0))
    S = [-.32, -1.7, -3.25]; nx, ny = 860, 340; x = np.linspace(-W / 2 - .1, W / 2 + .1, nx)[None, :] * np.ones((ny, 1)); y = np.linspace(-H - .1, .05, ny)[:, None] * np.ones((1, nx))
    z = (fbm(x * .5 + 5, y * .7, 3) - .5) * .50 + (fbm(x * 1.3, y * 1.5 + 7, 4, True) - .5) * .13 + (fbm(x * 5, y * 5, 4) - .5) * .09 + (fbm(x * 16, y * 16, 3) - .5) * .035
    m = Mat('earth'); pos = m.pos(); q = m.n('ShaderNodeSeparateXYZ', _0=pos).outputs[2]; big = m.noise(.7, 6, .6); mid = m.noise(4.5, 8, .68); fine = m.noise(26., 5, .7); wob = m.math('MULTIPLY', m.math('ADD', m.math('SUBTRACT', big, .5), m.math('MULTIPLY', m.math('SUBTRACT', mid, .5), .55)), .95)
    h = m.math('ADD', m.math('DIVIDE', q, -H), m.math('MULTIPLY', wob, .30)); c = m.ramp(h, [(0, '#3a1a12'), (.07, '#4a2214'), (.13, '#8a4420'), (.26, '#a04e22'), (.31, '#4a2318'), (.38, '#5a2a1a'), (.52, '#8c4424'), (.60, '#7a3a20'), (.65, '#3e2020'), (.78, '#5c3024'), (1, '#40242a')])
    c = m.mix(c, m.ramp(mid, [(.34, '#4a3a48'), (.5, '#b8a8a4'), (.66, '#ffffff')]), .85, 'MULTIPLY'); spk = m.n('ShaderNodeMapRange', Value=fine, From_Min=.655, From_Max=.70).outputs[0]; c = m.mix(c, lin('#e8873c'), m.math('MULTIPLY', spk, .75)); pit = m.n('ShaderNodeMapRange', Value=m.noise(9., 6, .75), From_Min=.38, From_Max=.33).outputs[0]; c = m.mix(c, lin('#1a0c12'), m.math('MULTIPLY', pit, .7))
    o = face(grid('wall', np.stack([x, y, z], -1), m.pbr(c, .92, Normal=m.bump(m.math('ADD', m.math('MULTIPLY', mid, .8), m.math('MULTIPLY', fine, .35)), .75, .07))), lambda c: (0, 0, 1))
    zi = lambda px, py: float(z[min(ny - 1, max(0, int((py + H + .1) / (H + .15) * (ny - 1)))), min(nx - 1, max(0, int((px + W / 2 + .1) / (W + .2) * (nx - 1))))])
    ms = [rocky('s%d' % i, c, 2.6, .35, .7) for i, c in enumerate((['#4a4452', '#746a74', '#a0949a'], ['#5a4a4a', '#8a7670', '#b8a498'], ['#403e54', '#66627e', '#9490a8']))]; spots = []
    fixed = [(-3.0, -2.55, .34), (3.15, -2.3, .38), (-1.75, -1.05, .13), (2.0, -.95, .11), (-3.6, -1.35, .15), (.55, -1.75, .10), (-.9, -2.35, .15), (1.35, -2.75, .20), (-1.9, -3.0, .16), (3.9, -1.2, .18), (.1, -1.0, .06), (-2.4, -1.75, .08)] + [(R(-4.2, 4.2), R(-3.2, -.6), R(.025, .06)) for _ in range(26)]
    for px, py, r in [(px * .74, py, r * .9) for px, py, r in fixed]:
        if any(math.hypot(a - px, b - py) < (c + r) * 1.4 for a, b, c, _ in spots): continue
        zz = zi(px, py) + r * .25; spots.append((px, py, r, zz)); k = rock((px, py, zz), r, random.choice(ms), 5, 1.0)                      # flat = 1: clean chiselled planes
        b = k.modifiers.new('b', 'BEVEL') if False else None
    base = [rock((0, -90, 0), 1, m_, 2) for m_ in ms]
    for i in range(260): px, py = R(-4.3, 4.3), R(-3.4, -.2); r = R(.010, .026); o2 = bpy.data.objects.new('p', random.choice(base).data); o2.location = P((px, py, zi(px, py) + r * .3)); o2.scale = (r, r, r); o2.rotation_euler = (R(0, 6), R(0, 6), R(0, 6)); s.collection.objects.link(o2)
    rm = rocky('root', ['#5a2a16', '#a4562a', '#e08a48'], 6., .6)
    def root(px, py, a, L, w, lvl):
        cu = bpy.data.curves.new('r', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 4; sp = cu.splines.new('NURBS'); N = 12; sp.points.add(N - 1); sp.use_endpoint_u = True; sp.order_u = 4; a0 = a
        for k in range(N):
            t = k / (N - 1); ww = w * (1 - t) ** .8 + .0035; sp.points[k].co = (*P((px, py, zi(px, min(0, py)) + ww * .55 + .012)), 1); sp.points[k].radius = ww
            if lvl < 3 and 1 < k < N - 2 and R(0, 1) < (.52, .40, .20)[lvl]: root(px, py, a + random.choice((-1, 1)) * R(.45, .95), L * (1 - t) * R(.45, .8) + .12, ww * .62, lvl + 1)
            a += R(-.32, .32) + (a0 - a) * .25; px += math.sin(a) * L / N; py -= math.cos(a) * L / N
        cu.materials.append(rm); s.collection.objects.link(bpy.data.objects.new('r', cu))
    for px, L, w, a in ((-2.75, 1.75, .062, .12), (-2.65, 1.3, .042, .8), (-2.85, 1.2, .04, -.65), (2.85, 1.6, .058, -.12), (2.75, 1.15, .04, -.8), (2.95, 1.05, .036, .6), (-.95, .75, .028, .2), (.85, .65, .025, -.2), (4.05, .9, .032, .1), (-4.05, .95, .032, 0)): root(px * .74, .06, a, L, w, 0)
    for i in range(18): root(R(-4.2, 4.2), .04, R(-.4, .4), R(.18, .5), .009, 2)
    render('soil', 4608, 2448); dg = bpy.context.evaluated_depsgraph_get(); GX, GY = 400, 212; D = np.full((GY, GX), -.3)
    for j in range(GY):
        for i in range(GX):
            ok, loc, *_ = s.ray_cast(dg, P(((i / (GX - 1) - .5) * W * .9995, -H * j / (GY - 1) * .999 - .002, 4)), Vector(P((0, 0, -1))))
            if ok: D[j, i] = -loc.y
    np.save(os.path.join(OUT, 'soil_d.npy'), np.clip((D + 1) / 2 * 65535, 0, 65535).astype(int)); import json; json.dump([[round(v, 3) for v in q] for q in spots if q[2] > .12], open(os.path.join(OUT, 'spots.json'), 'w')); print('DONE depth', D.min(), D.max(), flush=True)
for n in ('ladder_top', 'hole', 'soil'):
    if want(n): globals()[n]()
