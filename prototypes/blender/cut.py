"""Cut the buildings and clouds out of the reference painting. Outlines are traced by hand, in 2x crop pixels."""
import numpy as np; from PIL import Image, ImageDraw, ImageFilter
A = Image.open('ref/24.webp').convert('RGB'); S = 4; hazeL, hazeR = np.array([120, 118, 214.]), np.array([84, 122, 214.])
LEFT = dict(box=(0, 220, 600, 880), haze=hazeL, b=[
  [(0,309),(42,291),(134,343),(112,560),(104,1320),(0,1320)], [(122,403),(169,386),(206,123),(331,52),(465,149),(429,446),(428,455),(414,640),(410,1320),(96,1320),(96,600)], [(449,561),(494,549),(500,1320),(440,1320)],
  [(506,469),(650,409),(791,501),(764,860),(764,1320),(488,1320),(490,660)], [(265,670),(393,619),(560,707),(541,960),(541,1320),(244,1320),(246,830)], [(598,852),(710,827),(820,882),(794,1140),(790,1320),(592,1320)],
  [(812,754),(900,723),(983,785),(963,1010),(960,1320),(803,1320)], [(882,1032),(1000,1005),(1084,1054),(1078,1220),(1078,1320),(878,1320)]],
  bush=[(0,650),(60,680),(130,692),(180,725),(212,775),(235,812),(270,812),(340,838),(372,885),(385,930),(440,910),(500,902),(560,915),(590,945),(640,985),(690,1045),(720,1075),(750,1112),(830,1105),(900,1125),(960,1185),(1040,1222),(1085,1200),(1200,1200)])
RIGHT = dict(box=(1250, 310, 2000, 860), haze=hazeR, b=[
  [(163,713),(248,663),(354,703),(354,1100),(165,1100)], [(392,528),(503,469),(636,529),(641,1100),(398,1100)], [(688,641),(760,607),(842,641),(842,1100),(688,1100)],
  [(838,469),(862,449),(951,235),(1036,428),(1056,446),(1058,1100),(846,1100)], [(1099,156),(1260,49),(1396,136),(1412,400),(1422,1100),(1112,1100)], [(1414,406),(1430,393),(1500,431),(1500,1100),(1420,1100)],
  [(602,781),(722,726),(870,783),(873,1100),(602,1100)], [(943,573),(1128,476),(1268,549),(1271,590),(1284,601),(1294,1100),(943,1100)], [(1308,686),(1392,653),(1485,689),(1490,1100),(1310,1100)]],
  bush=[(0,985),(110,1005),(180,945),(240,960),(290,915),(330,875),(420,855),(480,875),(530,905),(545,935),(600,920),(660,915),(720,950),(760,915),(830,915),(870,885),(940,865),(1000,885),(1060,900),(1100,855),(1190,805),(1290,835),(1330,835),(1400,785),(1450,745),(1500,725)])
def cut(d, k):
    """k: output pixels per picture pixel"""
    im = A.crop(d['box']); w, h = im.size; W, H = round(w * k), round(h * k); im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 90, 2)); f = k / 2
    m = Image.new('L', (W * S, H * S)); dr = ImageDraw.Draw(m)
    for p in d['b']: dr.polygon([(x * f * S, y * f * S) for x, y in p], fill=255)
    m = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.MinFilter(3)); a = np.asarray(im).astype(float); bx, by = zip(*d['bush']); line = np.interp(np.arange(W), np.array(bx) * f, np.array(by) * f) - 3
    ys = np.arange(H)[:, None]; row = np.clip(line - 4, 0, H - 1).astype(int); last = np.stack([a[np.clip(row - i, 0, H - 1), np.arange(W)] for i in range(10)]).mean(0); last = np.stack([np.convolve(np.pad(last[:, c], 6, 'edge'), np.ones(13) / 13, 'valid') for c in range(3)], -1)
    t = np.clip((ys - line[None]) / (90 * k), 0, 1)[..., None]; fill = last[None] * (1 - t) + d['haze'] * t; a = np.where((ys > line[None])[..., None], fill, a); return Image.fromarray(np.concatenate([a, np.asarray(m)[..., None]], -1).clip(0, 255).astype('uint8'), 'RGBA')
PW, PH = 4608, 936; PX = PW / 2.56; T = .00078; k = T * PX; hor = PH * .50 / .52                         # plate: tan -1.28..1.28 across, -.02...50 up
l, r = cut(LEFT, k), cut(RIGHT, k); P = Image.new('RGBA', (PW, PH)); X = lambda t: round((t + 1.28) * PX); Y = lambda y: round(hor - (905 - y) * k * .96)
P.alpha_composite(r, (X(-.86) - r.width + 60, Y(310) + 40)); P.alpha_composite(l, (X(.86) - 60, Y(220) + 60)); P.alpha_composite(l, (X(-.88), max(0, Y(220)))); P.alpha_composite(r, (X(.88) - r.width, Y(310))); P.save('out/city.png'); print('city', k, Y(220))
# clouds and birds: everything pale in the blue part of the sky
K = 1.5; c = A.crop((0, 0, 2000, 580)); a = np.asarray(c.resize((3000, 870), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 80, 2))).astype(float); al = np.clip((a[..., 0] - 92 - .10 * (a[..., 2] - 150)) / 74, 0, 1); al = al * al * (3 - 2 * al)
keep = Image.new('L', (2000, 580)); dr = ImageDraw.Draw(keep)
for p in ([(0,0),(470,0),(480,270),(250,190),(120,110),(0,60)], [(420,0),(700,0),(840,290),(690,240)], [(445,320),(600,372),(600,400),(500,395)], [(570,415),(675,450),(675,475),(575,440)], [(550,275),(640,330),(600,320)], [(1400,105),(1600,105),(1600,200),(1400,205)], [(1350,285),(1445,285),(1445,345),(1350,345)], [(1470,400),(1640,200),(1660,0),(2000,0),(2000,190),(1800,250)], [(1280,560),(1330,470),(1500,425),(1610,440),(1600,475),(1420,530)]): dr.polygon(p, fill=255)
keep = np.asarray(keep.resize((3000, 870)).filter(ImageFilter.GaussianBlur(5))).astype(float) / 255; ed = np.minimum(1, np.minimum(np.arange(3000), 2999 - np.arange(3000)) / 90)[None]; al = al * keep * ed
pm = Image.fromarray((a * al[..., None]).astype('uint8')); o = a.copy(); w = al > .92
for rr in (2, 5, 14): b = np.asarray(pm.filter(ImageFilter.GaussianBlur(rr))).astype(float); q = np.asarray(Image.fromarray((al * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(rr))).astype(float)[..., None] / 255; n = ~w & (q[..., 0] > .02); o[n] = (b / np.maximum(q, .02))[n]; w = w | n
C = Image.fromarray(np.concatenate([o, al[..., None] * 255], -1).clip(0, 255).astype('uint8'), 'RGBA'); C.save('../descent-blender/hero/clouds.webp', quality=88, method=6)
v = Image.new('RGB', (2304, 468 + 668), (40, 100, 200)); q = P.resize((2304, 468)); v.paste(q, (0, 668), q); q = C.resize((2304, 668)); v.paste(q, (0, 0), q); v.save('tmp/cut.png')
