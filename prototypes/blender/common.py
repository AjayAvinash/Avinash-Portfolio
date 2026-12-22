"""Shared helpers. Everything is written in the web scene's coordinates (y up, -z away) and converted here."""
import bpy, math, os, sys, random
import numpy as np
from mathutils import noise, Vector
OUT = os.environ.get('OUTDIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
ARGS = dict(a.split('=') for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []))
Q = float(ARGS.get('q', .25)); SPP = int(ARGS.get('spp', 24)); ONLY = ARGS.get('only', '').split(',') if ARGS.get('only') else None
random.seed(7); R = random.uniform
def want(n): return ONLY is None or n in ONLY
def P(v): return (v[0], -v[2], v[1])
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = SPP
    s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 4
    s.render.threads_mode = 'FIXED'; s.render.threads = int(ARGS.get('t', 10)); s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; return s
class Mat:
    """Small node-graph helper: m.n('ShaderNodeX', input=value or socket)"""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True; self.t = self.m.node_tree; self.t.nodes.clear(); self.out = self.t.nodes.new('ShaderNodeOutputMaterial')
    def n(self, kind, props=None, **inp):
        d = self.t.nodes.new(kind)
        for k, v in (props or {}).items(): setattr(d, k, v)
        for k, v in inp.items(): self.set(d, k, v)
        return d
    def set(self, d, k, v):
        i = d.inputs[int(k[1:])] if k[0] == '_' and k[1:].isdigit() else d.inputs[k.replace('_', ' ')]
        if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, i)
        else: i.default_value = v
    def ramp(self, fac, stops, mode='LINEAR'):
        d = self.n('ShaderNodeValToRGB', _0=fac); e = d.color_ramp.elements; d.color_ramp.interpolation = mode
        while len(e) > 1: e.remove(e[0])
        e[0].position = stops[0][0]; e[0].color = lin(stops[0][1])
        for p, c in stops[1:]: e.new(p).color = lin(c)
        return d.outputs[0]
    def mix(self, a, b, f, mode='MIX'):
        d = self.n('ShaderNodeMix', {'data_type': 'RGBA', 'blend_type': mode}); s = [i for i in d.inputs if i.type == 'RGBA']; f0 = [i for i in d.inputs if i.type == 'VALUE'][0]
        for i, v in ((f0, f), (s[0], a), (s[1], b)):
            if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, i)
            else: i.default_value = v
        return [o for o in d.outputs if o.type == 'RGBA'][0]
    def math(self, op, a, b=0.): return self.n('ShaderNodeMath', {'operation': op}, _0=a, _1=b).outputs[0]
    def noise(self, scale, detail=6, rough=.55, vec=None, distort=0.):
        d = self.n('ShaderNodeTexNoise', Scale=scale, Detail=detail, Roughness=rough, Distortion=distort); self.t.links.new(vec or self.pos(), d.inputs['Vector']); return d.outputs[0]
    def pos(self): return self.n('ShaderNodeNewGeometry').outputs['Position']
    def bump(self, h, strength=.5, dist=.05): return self.n('ShaderNodeBump', Height=h, Strength=strength, Distance=dist).outputs[0]
    def end(self, sh): self.t.links.new(sh.outputs[0] if hasattr(sh, 'outputs') else sh, self.out.inputs[0]); return self.m
    def pbr(self, color, rough=.7, **k): return self.end(self.n('ShaderNodeBsdfPrincipled', Base_Color=color, Roughness=rough, **k))
def mesh(name, v, f, mat=None, uv=None, smooth=True, conv=True):
    me = bpy.data.meshes.new(name); me.from_pydata([P(p) for p in v] if conv else [tuple(p) for p in v], [], f)
    if uv is not None:
        l = me.uv_layers.new(name='bake'); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(uv, float)[idx].ravel())
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def light(kind, loc, energy, color, size=1, look=None, **k):
    d = bpy.data.lights.new(kind, kind); d.energy = energy; d.color = lin(color)[:3]
    if kind == 'AREA': d.size = size
    elif kind == 'SUN': d.angle = size
    else: d.shadow_soft_size = size
    for a, b in k.items(): setattr(d, a, b)
    o = bpy.data.objects.new(kind, d); o.location = P(loc); bpy.context.scene.collection.objects.link(o)
    if look: o.rotation_euler = (Vector(P(look)) - Vector(P(loc))).to_track_quat('-Z', 'Y').to_euler()
    return o
def camera(loc, look, **k):
    d = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', d); o.location = P(loc); o.rotation_euler = (Vector(P(look)) - Vector(P(loc))).to_track_quat('-Z', 'Y').to_euler(); d.clip_end = 2000
    for a, b in k.items(): setattr(d, a, b)
    bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; return o
def sky(stops, strength=1.):
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); m = Mat.__new__(Mat); m.m = w; m.t = t; m.out = t.nodes.new('ShaderNodeOutputWorld')
    z = m.n('ShaderNodeSeparateXYZ', _0=m.n('ShaderNodeTexCoord').outputs['Generated']).outputs[2]; m.end(m.n('ShaderNodeBackground', Color=m.ramp(m.math('MAXIMUM', z, 0.), stops), Strength=strength)); return w
def render(name, w, h):
    s = bpy.context.scene; s.render.resolution_x = int(w * Q); s.render.resolution_y = int(h * Q); s.render.resolution_percentage = 100; s.render.filepath = os.path.join(OUT, name + '.png'); import time; t = time.time(); bpy.ops.render.render(write_still=True); print('DONE', name, round(time.time() - t), 's', flush=True)
# ---- the web scene's own noise, so layers line up with the ink strokes drawn there ----
def _h(x, y): s = np.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - np.floor(s)
def jn(x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); i, j = np.floor(x), np.floor(y); u, v = x - i, y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v)
    return (_h(i, j) * (1 - u) + _h(i + 1, j) * u) * (1 - v) + (_h(i, j + 1) * (1 - u) + _h(i + 1, j + 1) * u) * v
def fbm(x, y, o=5, ridge=False):
    s, a, t = 0, .5, 0
    for k in range(o): q = jn(x * 2 ** k + k * 17.3, y * 2 ** k + k * 9.1); s = s + a * ((1 - np.abs(q * 2 - 1)) if ridge else q); t += a; a *= .5
    return s / t
def wave(x, k): return (jn(x * .45 + k * 9, k) - .5) * .7 + (jn(x * 1.6 + k * 5, k + 3) - .5) * .18
def grid(name, pts, mat, uv=None):
    """pts: (rows, cols, 3). uv defaults to the grid itself, so nothing needs unwrapping."""
    n, m, _ = pts.shape; i = np.arange(n * m).reshape(n, m); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    if uv is None: a, b = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n)); uv = np.stack([a, b], -1)
    return mesh(name, pts.reshape(-1, 3).tolist(), f.tolist(), mat, uv.reshape(-1, 2))
def face(o, fn):
    """Turn the surface so its normals agree with fn(centre) -> wanted direction (web axes)."""
    me = o.data; p = me.polygons[len(me.polygons) // 3]; w = Vector(P(fn((p.center.x, p.center.z, -p.center.y))))
    if p.normal.dot(w) < 0: me.flip_normals()
    return o
def rock(c, s, mat, sub=4, flat=.86):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object; me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); k = R(0, 100)
    v *= (.9 + .24 * jn(v[:, 0] * 1.6 + k, v[:, 1] * 1.6 + v[:, 2] * 1.3 + k))[:, None]
    for _ in range(10): n = np.array(Vector((R(-1, 1), R(-1, 1), R(-1, 1))).normalized()); d = v @ n - R(.6, .88); v -= n * (np.maximum(d, 0) * flat)[:, None]
    v *= (1 + .07 * (fbm(v[:, 0] * 4 + k, v[:, 1] * 4 + v[:, 2] * 3, 4) - .5))[:, None]; me.vertices.foreach_set('co', v.ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update()
    o.location = P(c); o.scale = (s * R(.95, 1.5), s * R(.75, 1), s * R(.7, 1)); o.rotation_euler = (R(-.4, .4), R(-.5, .5), R(0, 6)); me.materials.append(mat); return o
def rocky(name, cols, scale=1., bump=.6, rough=.85):
    m = Mat(name); a = m.noise(scale, 8, .62); b = m.noise(scale * 5, 6, .6); c = m.ramp(m.math('ADD', m.math('MULTIPLY', a, .7), m.math('MULTIPLY', b, .3)), [(.32, cols[0]), (.5, cols[1]), (.68, cols[2])])
    return m.pbr(c, rough, Normal=m.bump(m.math('ADD', a, m.math('MULTIPLY', b, .35)), bump, .12 / scale))
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
def bake(o, name, w, h, view=True):
    """Bake full lighting (and gloss as the scene camera sees it), then clean the noise with Blender's own denoiser."""
    import time; t0 = time.time(); s = bpy.context.scene; w, h = int(w * Q), int(h * Q); img = bpy.data.images.new(name, w, h, float_buffer=True)
    for sl in o.material_slots: t = sl.material.node_tree; d = t.nodes.new('ShaderNodeTexImage'); d.image = img; t.nodes.active = d
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.uv_layers.active = o.data.uv_layers['bake']
    s.render.bake.margin = max(2, int(10 * Q)); s.render.bake.view_from = 'ACTIVE_CAMERA' if view and s.camera else 'ABOVE_SURFACE'; bpy.ops.object.bake(type='COMBINED', use_clear=True)
    sc = bpy.data.scenes.new('dn'); sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = True; sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; sc.cycles.filter_width = .01; sc.view_settings.view_transform = 'Standard'
    me = bpy.data.meshes.new('q'); a = w / h; me.from_pydata([(-a / 2, -.5, 0), (a / 2, -.5, 0), (a / 2, .5, 0), (-a / 2, .5, 0)], [], [(0, 1, 2, 3)]); l = me.uv_layers.new(); l.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); q = bpy.data.objects.new('q', me); sc.collection.objects.link(q)
    m = Mat('dn'); m.end(m.n('ShaderNodeEmission', Color=m.n('ShaderNodeTexImage', {'image': img, 'interpolation': 'Closest'}).outputs[0])); me.materials.append(m.m); c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(a, 1); co = bpy.data.objects.new('c', c); co.location = (0, 0, 1); sc.collection.objects.link(co); sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True, scene='dn'); bpy.data.scenes.remove(sc); print('DONE', name, round(time.time() - t0), 's', flush=True)
def pixels(img): a = np.empty(len(img.pixels), 'f4'); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)[..., :3]
def clean(img, name):
    """Run Blender's denoiser over a baked picture and hand back the numbers."""
    w, h = img.size; sc = bpy.data.scenes.new('dn'); sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = True; sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; sc.cycles.filter_width = .01; sc.view_settings.view_transform = 'Raw'
    a = w / h; me = bpy.data.meshes.new('q'); me.from_pydata([(-a / 2, -.5, 0), (a / 2, -.5, 0), (a / 2, .5, 0), (-a / 2, .5, 0)], [], [(0, 1, 2, 3)]); l = me.uv_layers.new(); l.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); q = bpy.data.objects.new('q', me); sc.collection.objects.link(q)
    m = Mat('dn'); m.end(m.n('ShaderNodeEmission', Color=m.n('ShaderNodeTexImage', {'image': img, 'interpolation': 'Closest'}).outputs[0])); me.materials.append(m.m); c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(a, 1); co = bpy.data.objects.new('c', c); co.location = (0, 0, 1); sc.collection.objects.link(co); sc.camera = co
    f = os.path.join(OUT, name + '_l.exr'); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(ARGS.get('t', 10)); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = f; bpy.ops.render.render(write_still=True, scene='dn'); bpy.data.scenes.remove(sc)
    li = bpy.data.images.load(f); li.colorspace_settings.name = 'Non-Color'; r = pixels(li).copy(); bpy.data.images.remove(li); os.remove(f); return r
def roll(g, k):
    """Soft limit for reflections: bright ones keep their colour and falloff instead of hitting one flat level."""
    l = np.maximum(g @ np.array([.3, .59, .11], 'f4'), 1e-6)[..., None]; return g * (k * np.log1p(l / k) / l)
def bake_sharp(o, name, w, h, edge=.5, bevel=.03, ao=.7, aod=.5, punch=1.3, pivot=.8, tint=(.66, .56, 1.25), rim='#ffe2a0', gloss=1., expo=1., soft=0.):
    """Light, gloss, colour, contact shadow and edge wear are baked apart, then painted together: deep cool shadows, warm lights, lit edges.
    Only the light is denoised, so grain and brush marks stay crisp."""
    import time; t0 = time.time(); s = bpy.context.scene; w, h = int(w * Q), int(h * Q); spp = s.cycles.samples; got = {}
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.uv_layers.active = o.data.uv_layers['bake']; s.render.bake.margin = max(2, int(10 * Q)); own = [sl.material for sl in o.material_slots]
    mm = Mat('mask'); g = mm.n('ShaderNodeNewGeometry'); bv = mm.n('ShaderNodeBevel', {'samples': 4}, Radius=bevel).outputs[0]; dt = mm.n('ShaderNodeVectorMath', {'operation': 'DOT_PRODUCT'}, _0=bv, _1=g.outputs['Normal']).outputs['Value']
    e_ = mm.n('ShaderNodeMapRange', Value=dt, From_Min=.985, From_Max=.86).outputs[0]; oc = mm.n('ShaderNodeAmbientOcclusion', {'samples': 8}, Distance=aod).outputs['AO']; mm.end(mm.n('ShaderNodeEmission', Color=mm.n('ShaderNodeCombineColor', _0=e_, _1=oc, _2=0.).outputs[0]))
    for k, kind, flt, n in (('L', 'DIFFUSE', {'DIRECT', 'INDIRECT'}, spp), ('G', 'GLOSSY', {'DIRECT', 'INDIRECT', 'COLOR'}, spp), ('C', 'DIFFUSE', {'COLOR'}, 6), ('E', 'EMIT', None, 4), ('M', 'EMIT', None, 10)):
        img = bpy.data.images.new(name + k, w, h, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; s.cycles.samples = n
        if k == 'M':
            for sl in o.material_slots: sl.material = mm.m
        for sl in o.material_slots:
            t = sl.material.node_tree; d = t.nodes.get('bk') or t.nodes.new('ShaderNodeTexImage'); d.name = 'bk'; d.image = img; t.nodes.active = d
        s.render.bake.view_from = 'ACTIVE_CAMERA' if k == 'G' and s.camera else 'ABOVE_SURFACE'; bpy.ops.object.bake(type=kind, use_clear=True, **({'pass_filter': flt} if flt else {})); got[k] = img
    for sl, m in zip(o.material_slots, own): sl.material = m
    s.cycles.samples = spp; L, G, M = (clean(got[k], name) for k in 'LGM'); Ck, E = pixels(got['C']), pixels(got['E']); W = np.array([.3, .59, .11], 'f4'); lum = (L @ W)[..., None] * expo
    np.savez(os.path.join(OUT, name + '_raw.npz'), L=L.astype('f2'), G=np.minimum(G, 6e4).astype('f2'), M=M.astype('f2'), C=Ck.astype('f2'), E=E.astype('f2'))      # so the look can be tuned without baking again
    occ = 1 - ao * (1 - np.clip(M[..., 1:2], 0, 1)) ** .8; L = L * expo * np.clip((lum / pivot + 1e-5) ** (punch - 1), .12, 1.5) * occ; k = np.exp(-lum / (pivot * .45)); L = L * (1 - k + k * np.array(tint, 'f4'))
    ed_ = np.clip(M[..., :1], 0, 1) * occ ** 2 * np.clip(L @ W, 0, 1.4)[..., None] * edge * np.array(lin(rim)[:3], 'f4'); c = L * Ck + ed_ + (roll(G * expo * gloss * occ, soft) if soft else np.minimum(G * expo * gloss * occ, .9)) + E
    c = np.clip(np.where(c > .7, .7 + .3 * (1 - np.exp(-(np.maximum(c, .7) - .7) / .3)), c), 0, 1); c = np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
    out = bpy.data.images.new(name + 'o', w, h); out.colorspace_settings.name = 'Non-Color'; out.pixels.foreach_set(np.concatenate([c, np.ones((h, w, 1))], -1).astype('f4').ravel()); out.filepath_raw = os.path.join(OUT, name + '.png'); out.file_format = 'PNG'; out.save(); print('DONE', name, round(time.time() - t0), 's', 'light', np.percentile(lum, [5, 50, 95]).round(3), flush=True)
def export(objs, name):
    """Geometry only, as glTF binary; the baked picture is applied in the browser."""
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), use_selection=True, export_materials='NONE', export_normals=False, export_yup=True, export_apply=True); print('DONE glb', name, os.path.getsize(os.path.join(OUT, name + '.glb')) // 1024, 'KB', flush=True)
def strip(name, rows, wts, u0, u1, v0, v1, mat, along, out):
    """A timber: rows of cross-section corners, flat faces with their own share of the picture (wts), so visible faces get the pixels."""
    c = np.concatenate([[0], np.cumsum(wts)]) / sum(wts); pts = np.asarray(rows); t = np.asarray(along)[:, None] * np.ones((1, len(c))); k = c[None, :] * np.ones((len(rows), 1))
    uv = np.stack([u0 + (u1 - u0) * k, v0 + (v1 - v0) * t], -1) if name == 'rail' else np.stack([u0 + (u1 - u0) * t, v0 + (v1 - v0) * k], -1); o = face(grid(name, pts, mat, uv), out); o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons)); return o
def rail(x, y0, y1, dome, u0, u1, mat):
    """Square post, corners cut by hand (the cut wanders a little), slightly wider at the foot, chiselled top."""
    ys = list(np.linspace(y0, y1 - (.11 if dome else 0), max(8, int((y1 - y0) * 4)))); rows, al = [], []
    def ring(y, h, c): return [(-h, -h * .9), (-h, h - c), (-h + c, h), (h - c * .62, h), (h, h - c * .62), (h, -h * .9), (-h, -h * .9)]
    for y in ys: h = .305 - .055 * min(1, max(0, y / 4.1)); c = .040 + .030 * float(jn(y * 1.9 + x * 7, 3.)); rows.append([(x + a, y, -7 + b) for a, b in ring(y, h, c)]); al.append((y - y0) / (y1 - y0) * .985)
    if dome: rows.append([(x + a, y1, -7 + b) for a, b in ring(y1, .175, .045)]); al.append(.99); rows.append([(x + a, y1 + .004, -7 + b) for a, b in ring(y1, .004, .001)]); al.append(1.)
    return strip('rail', rows, [1.9, .9, 5, .9, 1.9, .1], u0, u1, .003, .997, mat, al, lambda c: (c[0] - x, 0, c[2] + 7))
def rung(y, v0, v1, mat):
    xs = np.linspace(-.82, .82, 14); rows = []
    for x in xs: j = .012 * (float(jn(x * 4 + y * 9, 5.)) - .5); rows.append([(x, y - .135, -7.13), (x, y - .150, -6.90), (x, y - .125, -6.865), (x, y + .035 + j, -6.80), (x, y + .055 + j, -6.805), (x, y + .150, -6.90), (x, y + .150, -7.13), (x, y - .135, -7.13)])
    return strip('rung', rows, [2, .5, 3.4, .5, 2.8, 1.2, .1], .614, .996, v0 + (v1 - v0) * .02, v0 + (v1 - v0) * .98, mat, (xs + .82) / 1.64, lambda c: (0, c[1] - y, c[2] + 7))
def paint(name, stretch):
    """Golden painted timber: clear brush marks along the wood, clean bright cut edges, magenta on the edges away from the light."""
    m = Mat(name); g = m.n('ShaderNodeNewGeometry'); s = m.n('ShaderNodeVectorMath', {'operation': 'MULTIPLY'}, _0=g.outputs['Position'], _1=stretch).outputs[0]; brush = m.noise(1., 5, .62, s); big = m.noise(1.3, 4); n = m.n('ShaderNodeSeparateXYZ', _0=g.outputs['True Normal'])
    f = m.math('ADD', m.math('MULTIPLY', brush, .72), m.math('MULTIPLY', big, .28)); c = m.ramp(f, [(.0, '#c88410'), (.40, '#d8980f'), (.415, '#eab018'), (.495, '#f0ba1c'), (.505, '#fac828'), (.585, '#fdd038'), (.60, '#ffe468')])
    hair = m.n('ShaderNodeMapRange', Value=m.noise(2.6, 7, .7, s), From_Min=.625, From_Max=.65).outputs[0]; c = m.mix(c, lin('#a8520e'), m.math('MULTIPLY', hair, .55))
    nx, ny, nz = n.outputs[0], n.outputs[1], n.outputs[2]; diag = m.math('MULTIPLY', m.math('MULTIPLY', nx, ny), -2.)                                    # +1 on the right-hand cut, -1 on the left-hand cut
    R_ = m.n('ShaderNodeMapRange', Value=diag, From_Min=.6, From_Max=.8).outputs[0]; L_ = m.n('ShaderNodeMapRange', Value=diag, From_Min=-.6, From_Max=-.8).outputs[0]; T_ = m.n('ShaderNodeMapRange', Value=nz, From_Min=.35, From_Max=.5).outputs[0]
    chip = m.n('ShaderNodeMapRange', Value=m.noise(3.2, 6, .7), From_Min=.36, From_Max=.44).outputs[0]; c = m.mix(c, lin('#fff0b8'), m.math('MULTIPLY', L_, chip))
    if name == 'step': up = m.n('ShaderNodeMapRange', Value=nz, From_Min=.3, From_Max=.6).outputs[0]; dn = m.n('ShaderNodeMapRange', Value=nz, From_Min=-.1, From_Max=-.3).outputs[0]; c = m.mix(m.mix(c, lin('#ffe27a'), m.math('MULTIPLY', up, .75)), lin('#b0521c'), m.math('MULTIPLY', dn, .55))
    high = m.n('ShaderNodeMapRange', Value=m.n('ShaderNodeSeparateXYZ', _0=g.outputs['Position']).outputs[2], From_Min=.2, From_Max=3.8, To_Min=.12, To_Max=1.).outputs[0]; c = m.mix(c, lin('#7a2a5c'), m.math('MULTIPLY', R_, .85)); em = m.mix(m.mix(lin('#000000'), lin('#c81c98'), m.math('MULTIPLY', m.math('MULTIPLY', R_, chip), high)), lin('#a03c58'), T_ if name == 'post' else 0.)
    low = m.n('ShaderNodeMapRange', Value=m.n('ShaderNodeSeparateXYZ', _0=g.outputs['Position']).outputs[2], From_Min=-.1, From_Max=2.5).outputs[0]; c = m.mix(c, m.ramp(low, [(0, '#b87868'), (.45, '#ecc49c'), (1, '#ffffff')]), 1., 'MULTIPLY') if name == 'post' else c      # sinks into cool shade towards the ground
    return m.pbr(c, m.ramp(brush, [(.35, '#8a8a8a'), (.6, '#5a5a5a')]), Normal=m.bump(brush, .5, .02), Coat_Weight=.25, Coat_Roughness=.22, Emission_Color=em, Emission_Strength=1.)
def ladder(y0, y1, dome, ys):
    a, b = paint('post', (7, 7, .55)), paint('step', (.7, 8, 8)); n = len(ys); return join([rail(-1.02, y0, y1, dome, .003, .302, a), rail(1.02, y0, y1, dome, .308, .607, a)] + [rung(y, i / n, (i + 1) / n, b) for i, y in enumerate(ys)], 'ladder')
