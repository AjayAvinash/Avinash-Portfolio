"""A painted city. Every building has its own shape, colour and window pattern; light is painted per plane (warm towards the sun, violet away), so edges stay razor sharp."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
W, H, TX, TY0, TY1 = 4608, 936, 1.28, -.02, .50; random.seed(23)
s = reset(); s.cycles.max_bounces = 0; s.cycles.use_denoising = False
camera((0, .79, 2.6), (0, .79, -10), sensor_width=2 * TX * 10, lens=10, shift_y=(TY0 + TY1) / 2 / (2 * TX), clip_start=.5)
rgb = lambda h: np.array(lin(h)[:3]); V, F_, C = [], [], []
def quad(ps, col):
    n = len(V); V.extend(ps); F_.append(tuple(range(n, n + len(ps)))); C.append(col)
# palette: (sunny side, shaded side, glass in sun, glass in shade)
PAL = {'cream': ('#ffd9b0', '#9a86d8', '#ff9a78', '#6f63c4'), 'brick': ('#f0784a', '#8e3c6a', '#5a3a78', '#3c2a68'), 'lilac': ('#d8b4f8', '#6f62d0', '#8fb8ff', '#4a48b4'), 'blue': ('#a8d0ff', '#4a68d8', '#ffd8b0', '#2f48b8'),
       'rose': ('#ffb0a8', '#a45cb0', '#b45a90', '#6a3e98'), 'ochre': ('#ffc460', '#b8607a', '#8a4a6a', '#6a3a78'), 'plum': ('#b880d8', '#4c3c9c', '#ffb488', '#34307c'), 'teal': ('#8fd8dc', '#3468b0', '#9fdcf0', '#244a94')}
class B:
    def __init__(b, tx, D, w, yaw, pal, dep=.85): b.D, b.x, b.z, b.w, b.d = D, tx * D, 2.6 - D, w * D, w * D * dep; b.c, b.s = math.cos(yaw), math.sin(yaw); b.sun = -math.copysign(1, tx); b.pal = [rgb(h) for h in PAL[pal]]; b.far = min(1, max(0, (D - 95) / 150)); b.k = D / 1000
    def p(b, x, y, z): return (b.x + x * b.c + z * b.s, y, b.z - x * b.s + z * b.c)
    def tone(b, nx, nz, sun, shade):                       # which way a wall looks decides its colour
        wx = nx * b.c + nz * b.s; k = min(1, max(0, .5 + wx * b.sun * 1.5)); return shade * .46 * (1 - k) + sun * 1.10 * k
    def walls(b, y0, y1, w, d, cx=0, cz=0, y0b=None, win=None, taper=0.):
        for nx, nz, a in ((0, 1, w), (1, 0, d), (-1, 0, d), (0, -1, w)):
            o = (d if nz else w) / 2; tx, tz = nz, -nx
            at = lambda u, y, e=0., q=taper: b.p(cx + tx * u * (1 - q * (y - y0) / (y1 - y0)) + nx * (o * (1 - q * (y - y0) / (y1 - y0)) + e), y, cz + tz * u * (1 - q * (y - y0) / (y1 - y0)) + nz * (o * (1 - q * (y - y0) / (y1 - y0)) + e))
            base = b.tone(nx, nz, b.pal[0], b.pal[1]); g = b.tone(nx, nz, b.pal[2], b.pal[3]); n = 5
            for i in range(n): f = (i + .5) / n; quad([at(-a / 2, y0 + (y1 - y0) * i / n), at(a / 2, y0 + (y1 - y0) * i / n), at(a / 2, y0 + (y1 - y0) * (i + 1) / n), at(-a / 2, y0 + (y1 - y0) * (i + 1) / n)], base ** 1.12 * (.78 + .30 * f))
            if win and nz >= 0: win(at, a, y0, y1, base, g, 3 * b.k)
            if nz >= 0 and y1 - y0 > 9 * b.k:                      # the ledge above throws a shadow, and the foot sinks into dusk
                q = min((y1 - y0) * .10, 9 * b.k); quad([at(-a / 2, y1 - q * .7, 3.5 * b.k), at(a / 2, y1 - q * 1.25, 3.5 * b.k), at(a / 2, y1, 3.5 * b.k), at(-a / 2, y1, 3.5 * b.k)], base * np.array([.36, .30, .52]))
            for sg in (-1, 1): u = sg * a / 2; quad([at(u - sg * .0, y0, 2 * b.k), at(u - sg * 1.6 * b.k, y0, 2 * b.k), at(u - sg * 1.6 * b.k, y1, 2 * b.k), at(u, y1, 2 * b.k)], base * 1.28)   # thin light corner
        quad([b.p(cx - w / 2 * (1 - taper), y1, cz - d / 2 * (1 - taper)), b.p(cx + w / 2 * (1 - taper), y1, cz - d / 2 * (1 - taper)), b.p(cx + w / 2 * (1 - taper), y1, cz + d / 2 * (1 - taper)), b.p(cx - w / 2 * (1 - taper), y1, cz + d / 2 * (1 - taper))], b.pal[0])
    def cap(b, y, w, d, h, over=1.06, cx=0, cz=0, col=None):   # cornice or slab, with a magenta line on the sunny lip
        k0 = b.pal; b.pal = [col[0], col[1], k0[2], k0[3]] if col else [k0[0] * 1.18, k0[1] * 1.2, k0[2], k0[3]]; b.walls(y, y + h, w * over, d * over, cx, cz); b.pal = k0
        for nx, nz, a in ((0, 1, w), (1, 0, d), (-1, 0, d)):
            if (nx * b.c + nz * b.s) * b.sun < .1: continue
            o = (d if nz else w) * over / 2; tx, tz = nz, -nx; e = 3 * b.k; a = a * over / 2; quad([b.p(cx + tx * u + nx * (o + e), v, cz + tz * u + nz * (o + e)) for u, v in ((-a, y + h - 1.0 * b.k), (a, y + h - 1.0 * b.k), (a, y + h + 1.4 * b.k), (-a, y + h + 1.4 * b.k))], rgb('#ff58c8') * 1.1)
    def cone(b, y, w, d, h, cx=0, cz=0):
        q = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
        for i in range(4): (x0, z0), (x1, z1) = q[i], q[(i + 1) % 4]; nx, nz = (x0 + x1) / 2, (z0 + z1) / 2; quad([b.p(cx + x0 * w / 2, y, cz + z0 * d / 2), b.p(cx + x1 * w / 2, y, cz + z1 * d / 2), b.p(cx, y + h, cz)], b.tone(nx, nz, b.pal[0] * 1.15, b.pal[1] * .9))
# ---- window patterns: each paints flat shapes on a wall ----
def rect(at, u0, u1, v0, v1, e, col): quad([at(u0, v0, e), at(u1, v0, e), at(u1, v1, e), at(u0, v1, e)], col); du, dv = (u1 - u0) * .22, (v1 - v0) * .2; quad([at(u0, v1 - dv, e * 1.1), at(u1, v1 - dv, e * 1.1), at(u1, v1, e * 1.1), at(u0, v1, e * 1.1)], col * .45); quad([at(u0, v0, e * 1.1), at(u0 + du, v0, e * 1.1), at(u0 + du, v1, e * 1.1), at(u0, v1, e * 1.1)], col * .58)
def grid_w(nx, ny, fx=.56, fy=.56, lit=.07):
    def f(at, a, y0, y1, base, g, e):
        px, py = a * .9 / nx, (y1 - y0) * .94 / ny
        for i in range(nx):
            for j in range(ny): u, v = -a * .45 + (i + .5) * px, y0 + (y1 - y0) * .02 + (j + .5) * py; r = R(0, 1); rect(at, u - px * fx / 2, u + px * fx / 2, v - py * fy / 2, v + py * fy / 2, e, rgb('#ffd870') if r < lit else g * R(.82, 1.25))
    return f
def bands(ny, th=.5):                                          # long horizontal strips of glass, broken by reflections
    def f(at, a, y0, y1, base, g, e):
        py = (y1 - y0) / ny
        for j in range(ny):
            v = y0 + (j + .5) * py; u = -a * .47
            while u < a * .46: L = a * R(.12, .45); u1 = min(a * .47, u + L); rect(at, u, u1, v - py * th / 2, v + py * th / 2, e, g * R(.8, 1.35)); u = u1
    return f
def fins(nx, cut=0.):                                          # tall vertical slots
    def f(at, a, y0, y1, base, g, e):
        px = a * .92 / nx
        for i in range(nx):
            u = -a * .46 + (i + .5) * px; v = y0 + (y1 - y0) * .03; top = y1 - (y1 - y0) * (.05 + cut * abs(i - (nx - 1) / 2) / nx)
            while v < top: v1 = min(top, v + (y1 - y0) * R(.12, .34)); rect(at, u - px * .27, u + px * .27, v, v1 - (y1 - y0) * .008, e, g * R(.8, 1.3)); v = v1
    return f
def arches(nx, ny):
    def f(at, a, y0, y1, base, g, e):
        px, py = a * .9 / nx, (y1 - y0) * .94 / ny
        for i in range(nx):
            for j in range(ny):
                u, v, w, h = -a * .45 + (i + .5) * px, y0 + (y1 - y0) * .03 + (j + .45) * py, px * .29, py * .30; c = rgb('#ffd870') if R(0, 1) < .10 else g * R(.85, 1.2); rect(at, u - w, u + w, v - h, v + h * .4, e, c)
                quad([at(u + w * math.cos(t), v + h * .4 + w * .9 * math.sin(t), e) for t in np.linspace(0, math.pi, 9)], c)
    return f
def curtain(nx, ny):                                           # glass wall with big diagonal reflections
    def f(at, a, y0, y1, base, g, e):
        for i in range(nx):
            for j in range(ny): u, v = -a * .485 + a * .97 * i / nx, y0 + (y1 - y0) * j / ny; k = (i / nx * .8 + j / ny * 2.2) % 1.; rect(at, u + a * .006, u + a * .97 / nx - a * .006, v + (y1 - y0) * .003, v + (y1 - y0) * (1 / ny - .003), e, g * (1.55 if k < .28 else 1.18 if k < .42 else .86) * R(.94, 1.06))
    return f
# ---- the cast ----
def up(D, t): return D * (t * 1.04 + (.042 if D < 210 else .022)) + .79          # clear of the hedges in front
def slab(tx, D, w, t, yaw, pal): b = B(tx, D, w, yaw, pal, .7); h = up(D, t); b.walls(0, h, b.w, b.d, win=bands(max(9, int(t * 60)))); b.cap(h, b.w, b.d, .010 * D, 1.05); b.walls(h, h + .022 * D, b.w * .4, b.d * .5, b.w * .12); 
def deco(tx, D, w, t, yaw, pal):                              # stepped tower with a mast
    b = B(tx, D, w, yaw, pal, .9); h = up(D, t); z = 0
    for k, q in ((.56, 1.), (.80, .76), (.94, .52), (1., .30)): b.walls(z, h * k, b.w * q, b.d * q, win=fins(max(3, int(7 * q)), .5)); b.cap(h * k, b.w * q, b.d * q, .006 * D, 1.05); z = h * k
    b.walls(h, h + .055 * D, .0032 * D, .0032 * D)
def brick(tx, D, w, t, yaw, pal='brick'):                     # stout warehouse block with arches, deep cornice and a water tank
    b = B(tx, D, w, yaw, pal, .85); h = up(D, t); b.walls(0, h, b.w, b.d, win=arches(5, max(3, int(t * 36)))); b.cap(h, b.w, b.d, .013 * D, 1.10); b.cap(h * .24, b.w, b.d, .004 * D, 1.03); q = .016 * D; x = b.w * .2
    for sx in (-1, 1): b.walls(h, h + q * 1.3, q * .12, q * .12, x + sx * q * .4)
    b.pal = [rgb('#d89058'), rgb('#7a4468')] * 2; b.walls(h + q * 1.3, h + q * 2.7, q * 1.3, q * 1.3, x); b.cone(h + q * 2.7, q * 1.5, q * 1.5, q * .8, x)
def spire(tx, D, w, t, yaw, pal): b = B(tx, D, w, yaw, pal, 1.); h = up(D, t); b.walls(0, h * .70, b.w, b.d, win=grid_w(6, 16, .5, .62)); b.cap(h * .70, b.w, b.d, .007 * D, 1.06); b.walls(h * .72, h * .80, b.w * .8, b.d * .8, win=arches(3, 1)); b.cap(h * .80, b.w * .8, b.d * .8, .004 * D); b.cone(h * .805, b.w * .8, b.d * .8, h * .26)
def glass(tx, D, w, t, yaw, pal):                              # glass tower with a slanted roof
    b = B(tx, D, w, yaw, pal, .8); h = up(D, t); b.walls(0, h * .9, b.w, b.d, win=curtain(6, max(12, int(t * 62)))); w2, d2, y, sg = b.w / 2, b.d / 2, h * .9, b.sun; hi = lambda x: y + (h * .14 if x * sg < 0 else h * .01)
    quad([b.p(-w2, y, d2), b.p(w2, y, d2), b.p(w2, hi(1), d2), b.p(-w2, hi(-1), d2)], b.tone(0, 1, b.pal[2], b.pal[3]) * 1.2); quad([b.p(-w2, hi(-1), d2), b.p(w2, hi(1), d2), b.p(w2, hi(1), -d2), b.p(-w2, hi(-1), -d2)], b.pal[0] * 1.25)
    for x, nx in ((-w2, -1), (w2, 1)): quad([b.p(x, y, d2), b.p(x, y, -d2), b.p(x, hi(nx), -d2), b.p(x, hi(nx), d2)], b.tone(nx, 0, b.pal[2], b.pal[3]))
    e = 2 * b.k; quad([b.p(-w2, hi(-1) - 2.6 * b.k, d2 + e), b.p(w2, hi(1) - 2.6 * b.k, d2 + e), b.p(w2, hi(1) + 1.2 * b.k, d2 + e), b.p(-w2, hi(-1) + 1.2 * b.k, d2 + e)], rgb('#ff58c8') * 1.1)
def drum(tx, D, w, t, pal):                                    # round tower with ringed balconies and a dome
    b = B(tx, D, w, 0, pal); h = up(D, t); r = b.w / 2; N = 40; ny = max(8, int(t * 44))
    def ring(y0, y1, r0, r1, kind):
        for i in range(N):
            a0, a1 = [2 * math.pi * q / N for q in (i, i + 1)]; nx, nz = math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)
            if nz < -.2: continue
            col = b.tone(nx, nz * .3, b.pal[0], b.pal[1]) if kind == 0 else b.tone(nx, nz * .3, b.pal[2], b.pal[3]) * (1.3 if (i // 2) % 5 == 0 else 1.); quad([b.p(r0 * math.cos(a0), y0, r0 * math.sin(a0)), b.p(r0 * math.cos(a1), y0, r0 * math.sin(a1)), b.p(r1 * math.cos(a1), y1, r1 * math.sin(a1)), b.p(r1 * math.cos(a0), y1, r1 * math.sin(a0))], col)
    for j in range(ny): y = h * j / ny; q = h / ny; ring(y, y + q * .62, r * .95, r * .95, 1); ring(y + q * .62, y + q, r, r, 0)
    for j in range(6): a0, a1 = [q / 6 * 1.5708 for q in (j, j + 1)]; ring(h + r * .8 * math.sin(a0), h + r * .8 * math.sin(a1), r * .9 * math.cos(a0), r * .9 * math.cos(a1), 0)
    b.walls(h + r * .8, h + r * 1.7, .0026 * D, .0026 * D)
def house(tx, D, w, t, yaw, pal): b = B(tx, D, w, yaw, pal, .8); h = up(D, t); b.walls(0, h, b.w, b.d, win=grid_w(max(3, int(w * 90)), max(2, int(t * 46)), .5, .6, .14)); (b.cone(h, b.w * 1.08, b.d * 1.08, .022 * D) if R(0, 1) < .3 else b.cap(h, b.w, b.d, .007 * D, 1.07))
# far: pale, simple silhouettes; middle: mixed; near: the characters
for i in range(46): tx = R(-1.3, 1.3); house(tx, R(215, 250), R(.018, .036), R(.022, .05) + .05 * abs(tx) ** 1.4, R(.4, .8) * (1 if tx > 0 else -1), random.choice(['lilac', 'rose', 'plum', 'blue']))
Y = lambda tx, a=.62: math.copysign(a, tx)
for f, tx, D, w, t, pal in [(slab, -.60, 180, .062, .172, 'blue'), (deco, -.455, 185, .055, .165, 'rose'), (house, -.38, 170, .046, .085, 'ochre'), (drum, -.325, 180, .036, .098, 'lilac'), (glass, -.265, 190, .034, .083, 'blue'), (house, -.21, 190, .036, .052, 'rose'), (slab, -.75, 175, .06, .235, 'plum'), (spire, -1.0, 170, .075, .29, 'rose'), (glass, -1.18, 175, .08, .34, 'blue'),
                            (house, .22, 190, .036, .050, 'plum'), (spire, .275, 185, .036, .098, 'lilac'), (house, .335, 175, .046, .076, 'rose'), (glass, .40, 185, .046, .135, 'teal'), (brick, .47, 165, .054, .088, 'brick'), (drum, .56, 180, .050, .165, 'cream'), (slab, .69, 185, .062, .225, 'lilac'), (deco, .92, 175, .075, .29, 'plum'), (slab, 1.12, 175, .08, .30, 'rose')]:
    f(tx, D, w, t, pal) if f is drum else f(tx, D, w, t, Y(tx, R(.5, .72)), pal)
for f, tx, D, w, t, pal in [(deco, -.665, 125, .098, .305, 'cream'), (brick, -.535, 112, .092, .108, 'brick'), (glass, -.83, 118, .10, .235, 'teal'), (house, -.425, 122, .055, .062, 'plum'), (slab, -1.05, 120, .12, .33, 'lilac'),
                            (glass, .625, 125, .088, .285, 'blue'), (spire, .765, 120, .090, .262, 'rose'), (brick, .525, 114, .082, .082, 'ochre'), (brick, .87, 108, .11, .135, 'brick'), (deco, 1.05, 120, .12, .34, 'cream')]:
    f(tx, D, w, t, pal) if f is drum else f(tx, D, w, t, Y(tx, R(.55, .70)), pal)
o = mesh('city', V, F_, smooth=False); a = o.data.attributes.new('col', 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', np.concatenate([np.array(C), np.ones((len(C), 1))], 1).ravel())
m = Mat('paint'); c = m.n('ShaderNodeAttribute', {'attribute_name': 'col'}).outputs['Color']; pos = m.pos(); st = m.n('ShaderNodeVectorMath', {'operation': 'MULTIPLY'}, _0=pos, _1=(.9, .9, .28)).outputs[0]
br = m.ramp(m.noise(.42, 5, .62, st, .6), [(.36, '#9c88c4'), (.44, '#ccbce0'), (.50, '#f2ecf6'), (.56, '#ffffff')], 'CONSTANT'); c = m.mix(c, br, .55, 'MULTIPLY')                    # dry-brush patches with hard edges
z = m.n('ShaderNodeSeparateXYZ', _0=pos).outputs[2]; dist = m.n('ShaderNodeCameraData').outputs['View Distance']; air = m.ramp(m.math('DIVIDE', z, 48.), [(0, '#ff9c84'), (.4, '#e08cc8'), (1, '#8c84ec')])
f = m.math('ADD', m.math('MULTIPLY', m.n('ShaderNodeMapRange', Value=dist, From_Min=125., From_Max=260.).outputs[0], .34), m.math('MULTIPLY', m.n('ShaderNodeMapRange', Value=z, From_Min=13., From_Max=1.).outputs[0], .45)); c = m.mix(c, air, m.n('ShaderNodeClamp', _0=f, _2=.85).outputs[0])
m.end(m.n('ShaderNodeEmission', Color=c, Strength=1.)); o.data.materials.append(m.m); print('instances', len(F_), flush=True); render('city', W, H)
