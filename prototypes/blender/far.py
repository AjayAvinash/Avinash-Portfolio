"""Everything beyond the lawn: the city and the hedges as two transparent plates, and the leaves by the lens."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
SKY = [(0, '#ffb040'), (.10, '#ff8f58'), (.22, '#e27aa8'), (.36, '#7f64e0'), (.55, '#2f5ce0'), (1, '#1238b0')]
W, H, TX, TY0, TY1 = 4096, 832, 1.28, -.02, .50            # plate covers tan(angle) -1.28..1.28 across, -.02...50 up
def plate_cam():                                             # looks level; lens shift puts the horizon near the bottom
    camera((0, .79, 2.6), (0, .79, -10), sensor_width=2 * TX * 10, lens=10, shift_y=(TY0 + TY1) / 2 / (2 * TX), clip_start=.5)
def city():
    s = reset(); sky([(0, '#ffb63c'), (.09, '#ff9a4a'), (.14, '#d890a8'), (.21, '#6f94f6'), (.36, '#3f7cf4'), (1, '#1a48c8')], 1.1); plate_cam()
    light('SUN', (0, 34, -100), 13, '#ffb84e', .06, look=(0, 0, 0)); light('SUN', (-40, 40, 60), .9, '#ffb0a0', .3, look=(0, 0, -100)).visible_glossy = False
    L = [[60,445,76],[150,363,100],[212,520,72],[270,474,80],[323,575,54],[381,517,66],[449,588,48],[508,575,48],[545,635,25],[574,620,36],[601,658,18],[627,648,30],[655,662,20],[676,670,20],[990,666,24],[1016,672,20],[1047,644,32],[1078,656,20],[1110,612,40],[1142,630,22],[1174,562,54],[1230,576,48],[1296,494,82],[1342,575,50],[1366,548,32],[1420,484,68],[1475,512,84],[1540,375,104],[1604,522,30],[1650,460,70],[-40,500,90],[-130,420,100],[-230,520,90],[1740,505,90],[1830,430,100],[1930,530,90]]
    L += [[random.randint(-260, 640) if i % 2 else random.randint(1030, 1940), random.randint(610, 672), random.randint(26, 46)] for i in range(26)]   # low, distant blocks
    walls = [[[], []] for _ in range(4)]; trim = [[], []]; panes, pf, prnd = [], [], []
    def box(dst, o, ax, cx, cy, cz, w, h, d):                  # box in a building's own axes
        n = len(dst[0]); (c, s_) = ax
        for dx in (-.5, .5):
            for dy in (-.5, .5):
                for dz in (-.5, .5): x, z = cx + dx * w, cz + dz * d; dst[0].append((o[0] + x * c + z * s_, cy + dy * h, o[2] - x * s_ + z * c))
        dst[1] += [tuple(n + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    for i, (px, top, w) in enumerate(L):
        far = i >= 36; D = 235 + R(-15, 15) if far else 190 - min(110, (750 - top) * .26) - (i % 3) * 7; k = D * .933 / 941; x = (px - 836) * k; h = (750 - top) * k * 1.06; b = w * k * .74
        a = -math.copysign(R(.5, .72), x); ax = (math.cos(a), math.sin(a)); o = (x, 0, 2.6 - D); W_ = walls[random.randrange(3) if not far else 3]
        spire = px == 1420; tiers = [(0, h, b)] if spire or R(0, 1) < .55 else [(0, h * R(.72, .86), b), (0, h, b * R(.66, .8))]
        for y0, h1, b1 in tiers:
            box(W_, o, ax, 0, h1 / 2, 0, b1 * .955, h1, b1 * .955); nx = max(3, round(b1 / 1.35)); ny = max(4, round(h1 / 1.75)); px_, py_ = b1 / nx, h1 / ny
            for j in range(ny + 1): box(W_, o, ax, 0, min(h1 - .05, j * py_), 0, b1 * 1.0, py_ * (.34 if j < ny else .5), b1 * 1.0)
            for f in range(4):
                fc, fs = [(1, 0), (0, 1), (-1, 0), (0, -1)][f]
                for q in range(nx + 1): u = (q / nx - .5) * b1 * .965; box(W_, o, ax, u * fc + b1 / 2 * fs * .985, h1 / 2, -u * fs + b1 / 2 * fc * .985, px_ * .26, h1, px_ * .26)
                for q in range(nx):
                    for j in range(ny):
                        u0, u1 = ((q + .12) / nx - .5) * b1, ((q + .88) / nx - .5) * b1; v0, v1 = (j + .15) * py_, (j + .86) * py_; n = len(panes); t = R(-.02, .02) * px_; t2 = R(-.02, .02) * px_
                        for u, v, e in ((u0, v0, t), (u1, v0, t2), (u1, v1, -t), (u0, v1, -t2)):
                            r = b1 * .482 + e; lx, lz = u * fc + r * fs, -u * fs + r * fc; panes.append((o[0] + lx * ax[0] + lz * ax[1], v, o[2] - lx * ax[1] + lz * ax[0]))
                        pf.append((n, n + 1, n + 2, n + 3)); prnd.append(R(0, 1))
            box(trim, o, ax, 0, h1 + .12, 0, b1 * 1.07, .5, b1 * 1.07); box(trim, o, ax, 0, h1 - py_ * .55, 0, b1 * 1.03, .22, b1 * 1.03)
        bt = tiers[-1][2]
        if spire:
            n = len(trim[0]); trim[0] += [(o[0] + (sx * ax[0] + sz * ax[1]) * bt * .46, h + .3, o[2] + (-sx * ax[1] + sz * ax[0]) * bt * .46) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(o[0], h + bt * 1.15, o[2])]; trim[1] += [(n, n + 1, n + 4), (n + 1, n + 2, n + 4), (n + 2, n + 3, n + 4), (n + 3, n, n + 4)]
        elif not far:
            box(W_, o, ax, bt * R(-.15, .15), h + bt * .1, 0, bt * R(.35, .55), bt * .26, bt * .45); box(trim, o, ax, bt * R(-.3, .3), h + bt * .22, 0, .12, bt * R(.4, .7), .12)
    def hazed(m, sh):                                          # evening air: distance melts towards the sky colour
        d = m.n('ShaderNodeCameraData').outputs['View Distance']; f = m.math('MULTIPLY', m.n('ShaderNodeClamp', _0=m.math('DIVIDE', m.math('SUBTRACT', d, 70.), 330.)).outputs[0], .42)
        z = m.n('ShaderNodeSeparateXYZ', _0=m.pos()).outputs[2]; c = m.ramp(m.math('DIVIDE', z, 45.), [(0, '#ffa088'), (.35, '#d48cc4'), (1, '#8a80e4')]); return m.end(m.n('ShaderNodeMixShader', _0=f, _1=sh.outputs[0], _2=m.n('ShaderNodeEmission', Color=c, Strength=.8).outputs[0]))
    for (v, f), (a, b) in zip(walls, [('#a04f3c', '#c46f46'), ('#7d5f98', '#9a7cb0'), ('#c08552', '#dca468'), ('#a07aa8', '#b58cb0')]):
        m = Mat('wall'); c = m.ramp(m.noise(.35, 5), [(.35, a), (.65, b)]); mesh('wall', v, f, hazed(m, m.n('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=.75, Normal=m.bump(m.noise(3.), .25, .1))), smooth=False)
    m = Mat('trim'); mesh('trim', *trim, hazed(m, m.n('ShaderNodeBsdfPrincipled', Base_Color=lin('#e8b48c'), Roughness=.6)), smooth=False)
    o = mesh('panes', panes, pf, smooth=False); a = o.data.attributes.new('rnd', 'FLOAT', 'FACE'); a.data.foreach_set('value', prnd)
    m = Mat('glass'); r = m.n('ShaderNodeAttribute', {'attribute_name': 'rnd'}).outputs['Fac']; g = m.n('ShaderNodeBsdfPrincipled', Base_Color=m.ramp(r, [(0, '#8fb0ff'), (.5, '#dfe6ff'), (1, '#ffffff')]), Metallic=.92, Roughness=.12)
    lit = m.n('ShaderNodeEmission', Color=lin('#ffc860'), Strength=1.5); g = m.n('ShaderNodeMixShader', _0=m.math('GREATER_THAN', r, .965), _1=g.outputs[0], _2=lit.outputs[0]); o.data.materials.append(hazed(m, g)); render('city', W, H)
def leaf_mesh(n, spread, size, mat):
    v, f = [], []
    for i in range(n):
        d = Vector((R(-1, 1), R(-1, 1), R(-.35, 1))).normalized(); c = d * spread * R(.35, 1); t = (d + Vector((R(-.7, .7), R(-.7, .7), R(-.5, .5)))).normalized(); s = t.cross(Vector((R(-.3, .3), R(-.3, .3), 1))).normalized(); u = s.cross(t); L = size * R(.75, 1.2); w = L * .30; k = len(v)
        for a, b in ((0, 0), (.22, .8), (.5, 1), (.78, .62), (1, 0)):
            p = c + t * (a * L) - u * (a * a * L * .28)
            v += [p - s * w * b + u * w * b * .35, p, p + s * w * b + u * w * b * .35]
        for a in range(4): f += [(k + a * 3, k + a * 3 + 1, k + a * 3 + 4, k + a * 3 + 3), (k + a * 3 + 1, k + a * 3 + 2, k + a * 3 + 5, k + a * 3 + 4)]
    me = bpy.data.meshes.new('sprig'); me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(mat); return me
def leafmat(a, b, back):
    m = Mat('leaf'); r = m.n('ShaderNodeObjectInfo').outputs['Random']; c = m.ramp(m.math('ADD', m.math('MULTIPLY', r, .6), m.math('MULTIPLY', m.noise(1.2, 3), .4)), [(0, a), (1, b)])
    d = m.n('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=.42); t = m.n('ShaderNodeBsdfTranslucent', Color=lin(back)); return m.end(m.n('ShaderNodeMixShader', _0=.42, _1=d.outputs[0], _2=t.outputs[0]))
def hedge():
    s = reset(); sky([(0, '#7a90d0'), (.3, '#3f6cd0'), (1, '#1a48b0')], .26); plate_cam(); s.cycles.transparent_max_bounces = 4
    light('SUN', (-70, 62, -58), 13, '#ffd45a', .04, look=(0, 0, 0)); light('SUN', (-90, 60, 34), 1.5, '#ffe08a', .04, look=(0, 0, -60))
    lm = leafmat('#1f5c2c', '#7f9c22', '#d8c81c'); sprigs = [leaf_mesh(30, .75, .62, lm) for _ in range(5)]; col = bpy.data.collections.new('leaves'); s.collection.children.link(col); core_v = []
    def at(u): t = abs(u); return math.copysign(62 * t ** 1.1, u), 2.6 - 104 + 58 * t, 3.1 + 8.2 * t
    def puff(x, y, z, rx, ry, dens):
        far = (2.6 - z) / 70; sz = max(.55, min(1.1, far)) * .95; n = int(dens * 2 * math.pi * rx * ry / (sz * sz))
        for _ in range(n):
            a = R(0, 6.283); v = R(-.75, 1); c = math.sqrt(1 - v * v); nz = abs(math.sin(a)) * (1 if R(0, 1) < .8 else -1)
            y1 = y + v * ry
            if y1 < .1: continue
            o = bpy.data.objects.new('l', random.choice(sprigs)); d = Vector(P((math.cos(a) * c, v + .25, nz * c))); o.location = P((x + math.cos(a) * c * rx, y1, z + nz * c * rx)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); q = sz * R(.75, 1.25); o.scale = (q, q, q); col.objects.link(o)
    dark = Mat('core'); dark = dark.pbr(lin('#0a2024'), .9)
    for i in range(92):
        u = (i + R(-.4, .4)) / 91 * 2 - 1; x, z, h = at(u); r = h * R(.36, .5); x += R(-1, 1); y = h * R(.36, .54); z += R(-2.5, 2.5)
        puff(x, y, z, r * 1.25, r, .55)
        for k in range(6): a = R(-.2, 3.34); v = R(.05, .95); c = math.sqrt(1 - v * v); q = r * R(.26, .44); puff(x + math.cos(a) * c * r * 1.1, y + v * r * .95, z + math.sin(a) * c * r * 1.1, q * 1.15, q, .6)
        for (yy, k) in ((y, .9), (0, 1.0)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, location=P((x, yy, z))); o = bpy.context.object; o.scale = (r * 1.25 * k, r * 1.25 * k, r * k); o.data.materials.append(dark)
    mesh('lawn', [(-400, 0, 3), (400, 0, 3), (400, 0, -400), (-400, 0, -400)], [(0, 1, 2, 3)], Mat('lawn').pbr(lin('#6fa81c'), .9)).visible_camera = False
    print('instances', len(col.objects), flush=True); render('hedge', W, H)
def leaves():
    """Corner leaves: near-black at the root, one clean lit half per blade, sharp folded crease and pointed tips."""
    s = reset(); sky(SKY, .55); camera((0, .5, 5), (0, .5, 0), type='ORTHO', ortho_scale=1.4)
    light('SUN', (-3, 3.4, -4), 3.6, '#ffe070', .02, look=(0, 0, 0)); light('AREA', (-2, 2, 3), 34, '#fff0c0', 2, look=(0, .5, 0))
    def mat(dark):
        m = Mat('blade'); uv = m.n('ShaderNodeSeparateXYZ', _0=m.n('ShaderNodeUVMap', {'uv_map': 'bake'}).outputs[0]); br = m.math('MULTIPLY', m.math('SUBTRACT', m.noise(9., 5, .6), .5), .22); k = m.math('ADD', uv.outputs[1], br)
        lit = m.ramp(k, [(0, '#07241a'), (.30, '#14501c'), (.52, '#4f9a18'), (.72, '#a8cc1c'), (.92, '#ecec5a')]) if not dark else m.ramp(k, [(0, '#041a18'), (.5, '#0c3a22'), (1, '#2a6a24')]); sh = m.ramp(k, [(0, '#051c18'), (.45, '#0d3c1e'), (.8, '#2c7018'), (1, '#6a9c1c')]) if not dark else m.ramp(k, [(0, '#04141a'), (1, '#0f3c2a')])
        half = m.n('ShaderNodeMapRange', Value=uv.outputs[0], From_Min=.49, From_Max=.51).outputs[0]; c = m.mix(lit, sh, half); edge = m.math('MULTIPLY', m.n('ShaderNodeMapRange', Value=uv.outputs[0], From_Min=.10, From_Max=.05).outputs[0], m.n('ShaderNodeMapRange', Value=k, From_Min=.35, From_Max=.6).outputs[0]); c = m.mix(c, lin('#fff6a0'), m.math('MULTIPLY', edge, 0. if dark else .9))
        d = m.n('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=.5); e = m.n('ShaderNodeEmission', Color=c, Strength=.42); return m.end(m.n('ShaderNodeAddShader', _0=d.outputs[0], _1=e.outputs[0]))
    A, B = mat(True), mat(False)
    L = [(-.62, .55, .10, -.4, .040, A), (-.46, .60, -.12, -.4, .036, A), (-.30, .58, .20, -.4, .038, A), (-.14, .40, .22, -.4, .034, A), (.02, .30, .16, -.4, .028, A), (.14, .20, .20, -.4, .022, A), (-.54, .42, .30, -.35, .034, A), (-.20, .34, -.14, -.35, .03, A),
         (-.58, .98, .10, 0, .046, B), (-.44, .80, .34, .05, .042, B), (-.34, .56, .50, .1, .036, B), (-.52, .52, -.12, .1, .036, B), (-.22, .44, .10, .1, .028, B), (-.16, .34, .48, .15, .028, B), (-.40, .36, .24, .2, .030, B), (.04, .24, .26, .2, .020, B), (-.62, .34, .22, .22, .03, B), (-.06, .20, -.12, .22, .018, B), (.18, .14, .16, .22, .014, B)]
    for x, h, bx, bz, w, mt in L:
        v, f, u = [], [], []; N = 48
        for i in range(N + 1):
            k = i / N; p = Vector((x + bx * k * k, -.05 + h * (k - .22 * k ** 3) - abs(bx) * .28 * k ** 4, bz + .1 * k * k)); tg = Vector((2 * bx * k, h * (1 - .66 * k * k) - abs(bx) * 1.1 * k ** 3, .2 * k)).normalized(); sd = tg.cross(Vector((.25, 0, 1))).normalized(); up = sd.cross(tg); ww = w * math.sin(min(1, k * 1.5 + .34) * math.pi / 2) * (1 - k ** 1.9)
            for j in range(5): e = j / 2 - 1; v.append(tuple(p + sd * ww * e + up * ww * .5 * abs(e))); u.append((j / 4, k))
        for i in range(N):
            for j in range(4): a = i * 5 + j; f.append((a, a + 1, a + 6, a + 5))
        mesh('blade', v, f, mt, u)
    render('leaves', 1800, 1414)
for n in ('city', 'hedge', 'leaves'):
    if want(n): globals()[n]()
