"""The lawn as the camera sees it: real blades, lit through from behind by the low sun."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
s = reset(); sky([(0, '#ffb040'), (.10, '#ff8f58'), (.22, '#e27aa8'), (.36, '#7f64e0'), (.55, '#2f5ce0'), (1, '#1238b0')], .36); s.cycles.max_bounces = 5
TX, TY = 1.28, .31; camera((0, .79, 2.6), (0, .79, -10), sensor_width=2 * TX * 10, lens=10, shift_y=-TY / 2 / (2 * TX), clip_start=.3)
light('SUN', (-42, 28, -90), 8, '#ffd468', .06, look=(0, 0, 0)); light('SUN', (-70, 60, 30), 2.0, '#fff0b0', .05, look=(0, 0, -20))
m = Mat('blade'); rnd = m.n('ShaderNodeAttribute', {'attribute_name': 'rnd'}).outputs['Fac']; tip = m.n('ShaderNodeAttribute', {'attribute_name': 'tip'}).outputs['Fac']; big = m.noise(.55, 4)
c = m.ramp(m.math('ADD', m.math('MULTIPLY', tip, .55), m.math('ADD', m.math('MULTIPLY', rnd, .22), m.math('MULTIPLY', big, .35))), [(.12, '#0f4418'), (.52, '#2f7e1c'), (.84, '#7eb022'), (1, '#e0d040')])
d = m.n('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=.38); t = m.n('ShaderNodeBsdfTranslucent', Color=lin('#a4d41c')); mt = m.end(m.n('ShaderNodeMixShader', _0=.45, _1=d.outputs[0], _2=t.outputs[0]))
def patch(n, size, h, w):
    rng = np.random.default_rng(len(bpy.data.meshes) + 3); x, y = rng.uniform(-size / 2, size / 2, (2, n)); H = h * rng.uniform(.55, 1.25, n); a = rng.uniform(0, 6.283, n); b = rng.uniform(.1, .75, n) * H; f = rng.uniform(0, 6.283, n); W = w * rng.uniform(.7, 1.3, n); v = []; k = [0, .45, .8, 1]; T = []
    for q in k:
        for sg in ((-1, 1) if q < 1 else (0,)): v.append(np.stack([x + np.cos(a) * b * q * q + np.cos(f) * W * sg * (1 - q ** 2), y + np.sin(a) * b * q * q + np.sin(f) * W * sg * (1 - q ** 2), H * (q - .18 * q * q)], -1)); T.append(np.full(n, q))
    v = np.stack(v, 1).reshape(-1, 3); i = np.arange(n) * 7; F = np.concatenate([np.stack([i, i + 1, i + 3, i + 2], -1), np.stack([i + 2, i + 3, i + 5, i + 4], -1)]).tolist() + np.stack([i + 4, i + 5, i + 6], -1).tolist(); me = bpy.data.meshes.new('patch'); me.from_pydata(v.tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(mt)
    me.attributes.new('tip', 'FLOAT', 'POINT').data.foreach_set('value', np.stack(T, 1).ravel()); me.attributes.new('rnd', 'FLOAT', 'POINT').data.foreach_set('value', np.repeat(rng.uniform(0, 1, n), 7)); return me
col = s.collection; tiers = [(0, 9, .6, 2600, .10, .0032), (9, 26, 1.5, 4200, .15, .008), (26, 70, 4., 5200, .22, .022)]; cnt = 0
for z0, z1, sz, n, h, w in tiers:
    ps = [patch(n, sz * 1.15, h, w) for _ in range(3)]; z = z0
    while z < z1:
        half = (z + 2.6 + sz) * 1.34; x = -half
        while x < half: o = bpy.data.objects.new('p', random.choice(ps)); o.location = P((x + R(-.1, .1) * sz, 0, -z - sz / 2 + R(-.1, .1) * sz)); o.rotation_euler = (0, 0, random.randrange(4) * math.pi / 2); o.scale = (1, 1, R(.85, 1.2)); col.objects.link(o); cnt += 1; x += sz
        z += sz
mesh('soil', [(-400, 0, 3), (400, 0, 3), (400, 0, -500), (-400, 0, -500)], [(0, 1, 2, 3)], Mat('g').pbr(lin('#4a7a14'), 1.)); print('instances', cnt, flush=True); render('lawn', 4096, 496)
