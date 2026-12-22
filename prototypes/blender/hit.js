// Test helper for descent-blender: do any two folders touch while they fly in? import it from the page, then hit(step)
import * as T from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
const V = T.Vector3, C0 = new V(0, .05, -.03);
const box = (f) => { const s = f.scale.x; return { c: C0.clone().applyMatrix4(f.matrixWorld), ax: [new V(1,0,0), new V(0,1,0), new V(0,0,1)].map(a => a.applyQuaternion(f.quaternion)), h: [1.2*s, .85*s, .05*s], r: 1.48*s }; };
const sep = (a, b) => { const d = b.c.clone().sub(a.c), far = d.length() - a.r - b.r; if (far > .15) return far; const L = [...a.ax, ...b.ax];
  for (const u of a.ax) for (const v of b.ax) { const w = u.clone().cross(v); if (w.length() > 1e-3) L.push(w.normalize()); }
  let best = -9; for (const l of L) { let r = 0; for (let i = 0; i < 3; i++) r += Math.abs(a.ax[i].dot(l))*a.h[i] + Math.abs(b.ax[i].dot(l))*b.h[i]; best = Math.max(best, Math.abs(d.dot(l)) - r); } return best; };
// walk the scroll from a to b and report the smallest gap between any two visible folders (below 0 = they touch)
export const walk = (a, b, st = .0004) => { let m = [9]; for (let p = a; p <= b; p += st) { __test.placeCamera(p); __test.cards.updateMatrixWorld(true); const f = __test.cards.children, v = f.map((x, i) => x.visible ? [i, box(x)] : 0).filter(Boolean);
  for (let i = 0; i < v.length; i++) for (let j = i + 1; j < v.length; j++) { const s = sep(v[i][1], v[j][1]); if (s < m[0]) m = [+s.toFixed(3), v[i][0] + '-' + v[j][0], +p.toFixed(4)]; } } return m; };
