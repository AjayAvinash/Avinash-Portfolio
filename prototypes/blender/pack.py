"""Turn Blender's output into small web files."""
import os, shutil, numpy as np; from PIL import Image, ImageFilter
from concurrent.futures import ThreadPoolExecutor
O, D = os.environ.get('OUTDIR', 'out') + '/', '../descent-blender/b/'; Image.MAX_IMAGE_PIXELS = None
for n in ('city', 'hedge', 'leaves'):
    if not os.path.exists(O + n + '.png'): continue
    i = Image.open(O + n + '.png').convert('RGBA'); a = np.asarray(i).astype(float); al = a[..., 3:] / 255; pm = Image.fromarray((a[..., :3] * al).astype('uint8')); out = a[..., :3] * al; w = al.copy()
    for r in (2, 6, 20):                                            # bleed colour under the transparent edge so no dark outline appears
        b = np.asarray(pm.filter(ImageFilter.GaussianBlur(r))).astype(float); ba = np.asarray(Image.fromarray((al[..., 0] * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)[..., None] / 255; m = w < .02; out = np.where(m & (ba > .004), b / np.maximum(ba, .004), out); w = np.where(m & (ba > .004), 1, w)
    out = np.where(al > .02, a[..., :3], out); Image.fromarray(np.concatenate([np.clip(out, 0, 255), a[..., 3:]], -1).astype('uint8'), 'RGBA').save(D + n + '.webp', quality=86, method=6, exact=True)
M = int(os.environ.get('M', 6))
def one(n):
    if os.path.exists(O + n + '.png'): Image.open(O + n + '.png').convert('RGB').save(D + n + '.webp', quality=86, method=M)
list(ThreadPoolExecutor(4).map(one, ('lawn', 'ladder_top', 'hole', 'soil', 'wall', 'floor', 'ceil', 'shaft', 'ladder_low', 'props', 'frames')))
# all shapes in one JSON: positions and uvs squeezed to 16 bits, as base64
import json, struct, base64; geo = {}
for n in ('ladder_top', 'hole', 'wall', 'floor', 'ceil', 'shaft', 'ladder_low', 'props', 'frames'):
    if not os.path.exists(O + n + '.glb'): continue
    b = open(O + n + '.glb', 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + jl]); bn = b[28 + jl:]; P, U, I, base = [], [], [], 0
    def get(k): a = j['accessors'][k]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; return np.frombuffer(bn, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    for pr in j['meshes'][0]['primitives']: p = get(pr['attributes']['POSITION']); P.append(p); U.append(get(pr['attributes']['TEXCOORD_0'])); I.append(get(pr['indices']).ravel() + base); base += len(p)
    p, u, i = np.concatenate(P), np.concatenate(U), np.concatenate(I); t = np.round(np.concatenate([(p - p.min(0)) / (p.max(0) - p.min(0)), np.clip(u, 0, 1)], 1) * 65535).astype('<u2'); t, inv = np.unique(t, axis=0, return_inverse=True); i = inv.ravel()[i].reshape(-1, 3); i = i[(i[:, 0] != i[:, 1]) & (i[:, 1] != i[:, 2]) & (i[:, 0] != i[:, 2])]
    e = lambda a: base64.b64encode(a.tobytes()).decode(); geo[n] = {'min': p.min(0).round(4).tolist(), 'max': p.max(0).round(4).tolist(), 'v': e(t), 'i': e(i.astype('<u4' if len(t) > 65535 else '<u2')), 'wide': len(t) > 65535}
top = ('ladder_top', 'hole'); json.dump({k: v for k, v in geo.items() if k in top}, open(D + 'shapes-top.json', 'w')); json.dump({k: v for k, v in geo.items() if k not in top}, open(D + 'shapes-room.json', 'w')); shutil.copy(O + 'spots.json', D + 'spots.json')
d = np.load(O + 'soil_d.npy'); Image.fromarray(np.stack([d >> 8, d & 255, d * 0], -1).astype('uint8'), 'RGB').save(D + 'relief.webp', lossless=True, exact=True)
os.makedirs(D + 's', exist_ok=True)
def half(f):
    if f.endswith('.webp') and f != 'relief.webp': i = Image.open(D + f); i.resize((i.width // 2, i.height // 2), Image.LANCZOS).save(D + 's/' + f, quality=82, method=M, exact=True)
list(ThreadPoolExecutor(4).map(half, os.listdir(D)))
print('phone', sum(os.path.getsize(D + 's/' + f) for f in os.listdir(D + 's')) // 1024, 'KB')
print({f: os.path.getsize(D + f) // 1024 for f in os.listdir(D) if '.' in f}, sum(os.path.getsize(D + f) for f in os.listdir(D) if '.' in f) // 1024, 'KB')
