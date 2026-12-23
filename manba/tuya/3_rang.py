"""Teksturalar: rang 3D fazoda chiziladi, shuning uchun UV chokida uzilish yo'q.
Natija: tuya_oddiy.png, tuya_oqbosh.png, tuya_toq.png va cho'qqi normallari (tor2.npz)."""
import sys, os, time
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0)
import numpy as np, shakl
from shakl import noise, head_local
from scipy.ndimage import map_coordinates, distance_transform_edt, gaussian_filter
from PIL import Image
W = '/tmp/tuya_ish/'; OUT = os.path.dirname(D0) + '/'
RES = 1024; SS = int(sys.argv[1]) if len(sys.argv) > 1 else 2; N = RES * SS
T = dict(np.load(W + 'tor.npz')); S = shakl.build(); t0 = time.time()
def grad(P, e=.006):
    P = P.astype(np.float32).copy(); G = np.zeros_like(P)
    for i in range(3):
        a = P.copy(); b = P.copy(); a[:, i] += e; b[:, i] -= e; a[:, 1] = np.abs(a[:, 1]); b[:, 1] = np.abs(b[:, 1]); G[:, i] = S(a, skip=('yer',)) - S(b, skip=('yer',))
    return G / np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None]
for k in ('', 'mid_', 'far_'):
    P, F = T[k + 'v'], T[k + 'f']; G = grad(P, .006 if k == '' else .012)
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); vn = np.zeros_like(P); [np.add.at(vn, F[:, i], fn) for i in range(3)]
    vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]
    bad = (G * vn).sum(1) < .3; G[bad] = vn[bad]; mix = .75 if k == '' else .5; G = G * mix + vn * (1 - mix)
    G[P[:, 1] < 1e-5, 1] = 0; G /= np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None]; T[k + 'n'] = G.astype(np.float32); print(k, 'yomon normal', bad.sum())
np.savez(W + 'tor2.npz', **T)
# ---------- rasterlash ----------
P, F, U, Nn = T['v'], T['f'], T['uv'], T['n']
pos = np.zeros((N, N, 3), np.float32); nor = np.zeros((N, N, 3), np.float32); own = np.zeros((N, N), bool)
def raster(grow):
    for t, uv in zip(F, U):
        q = np.stack([uv[:, 0] * N - .5, (1 - uv[:, 1]) * N - .5], 1)
        x0, y0 = np.floor(q.min(0) - 1).astype(int); x1, y1 = np.ceil(q.max(0) + 1).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, N - 1), min(y1, N - 1)
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        a, b, c = q; den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-9: continue
        w0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / den; w1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / den; w2 = 1 - w0 - w1
        tol = 1.2 / max(np.sqrt(abs(den)), 1.) if grow else 1e-4
        m = (w0 >= -tol) & (w1 >= -tol) & (w2 >= -tol)
        if grow: m &= ~own[y0:y1 + 1, x0:x1 + 1]
        w = np.stack([w0[m], w1[m], w2[m]], 1).astype(np.float32)
        pos[Y[m], X[m]] = w @ P[t]; nor[Y[m], X[m]] = w @ Nn[t]; own[Y[m], X[m]] = True
raster(False); raster(True)
iy, ix = np.nonzero(own); p = pos[iy, ix]; n = nor[iy, ix]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]; p[:, 1] = np.abs(p[:, 1])
print('teksel', len(p), time.time() - t0)
# ---------- soya (AO): butun tana to'ri ichida ----------
h = .014; gf = np.arange(-1.15, 1.95, h, np.float32); gs = np.arange(0, .62, h, np.float32); gu = np.arange(-.08, 2.45, h, np.float32)
G = np.stack(np.meshgrid(gf, gs, gu, indexing='ij'), -1).reshape(-1, 3); d = S(G).reshape(len(gf), len(gs), len(gu))
d = np.concatenate([d[:, :0:-1], d], 1); s0 = gs[-1]; occ = d < 0
e = distance_transform_edt(~occ) * h - h * .5; e = np.where(np.abs(d) < h * 1.5, d, np.where(occ, -h, e)).astype(np.float32)
e = np.minimum(e, gu[None, None, :] + .30)                  # yer ham ozgina soya beradi (oyoq harakat qiladi, shuning uchun kuchsiz)
def smp(q): return map_coordinates(e, [(q[:, 0] - gf[0]) / h, (q[:, 1] + s0) / h, (q[:, 2] - gu[0]) / h], order=1, mode='nearest')
rs = np.random.default_rng(1); K = 20; i_ = np.arange(K) + .5; ph = np.arccos(1 - 2 * i_ / K); th = np.pi * (1 + 5 ** .5) * i_; dirs = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1).astype(np.float32)
sub = np.arange(len(p)) if SS == 1 else np.nonzero((iy % SS == 0) & (ix % SS == 0))[0]
pa, na = p[sub], n[sub]; ao = np.zeros(len(pa), np.float32); wt = np.zeros(len(pa), np.float32)
for dv in dirs:
    dd = na + dv * .98; dd /= np.maximum(np.linalg.norm(dd, axis=1), 1e-3)[:, None]; vis = np.ones(len(pa), np.float32)
    for tt in (.022, .045, .085, .15, .25, .40): vis = np.minimum(vis, np.clip(smp(pa + na * .006 + dd * tt) / (tt * .55) + .12, 0, 1))
    w = (.65 + .35 * dd[:, 2]); ao += vis * w; wt += w
ao /= wt; aoi = np.full((RES, RES), np.nan, np.float32); aoi[iy[sub] // SS, ix[sub] // SS] = ao
# chekkalarni to'ldirib, silliq o'qish
m = np.isnan(aoi); idx = distance_transform_edt(m, return_distances=False, return_indices=True); aoi = aoi[tuple(idx)]
ao = map_coordinates(aoi, [(iy + .5) / SS - .5, (ix + .5) / SS - .5], order=1, mode='nearest'); print('ao', ao.min(), ao.mean(), time.time() - t0)
# jun bo'laklarigacha masofa (rang chegaralari tutam shakliga ergashadi)
def tagd(*tg):
    q = shakl.Shape(); q.ops = [o for o in S.ops if o[5] in tg]; q.ops = [(lo - .10, hi + .10, a, b, c_, d_) for lo, hi, a, b, c_, d_ in q.ops]; return q(p)
dkok, dshim, dsoq, dyol, dork, ddum = (tagd(t) for t in ('kokil', 'shim', 'soqol', 'yol', 'orkach', 'dum')); print('teglar', time.time() - t0)
# ---------- jun yo'nalishi va chiziqlari ----------
wool, R = shakl.wool_amount(p); R['crown'] = np.clip(1 - (dkok - .001) / .007, 0, 1) * (p[:, 0] > 1.1); hl = head_local(p); f, s, u = p.T; st = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
flow = np.tile(np.array([-.22, 0, -1.], np.float32), (len(p), 1)); fc = R['face'][:, None]
hc = np.array([-np.cos(shakl.HEAD_PITCH), 0, -np.sin(shakl.HEAD_PITCH)], np.float32); flow = flow * (1 - fc) + hc * fc
flow += np.stack([noise(p, 6, 11), noise(p, 6, 12), noise(p, 6, 13)], 1) * .16
flow -= n * (flow * n).sum(1)[:, None]; ln = np.linalg.norm(flow, axis=1); flow = np.where(ln[:, None] < .15, np.array([-.7, .2, -.2]), flow); flow /= np.linalg.norm(flow, axis=1)[:, None]; flow = flow.astype(np.float32)
def lic(freq, L, k, seed):
    a = 0
    for j in range(-k, k + 1): a = a + noise(p + flow * (j * L / k / 2), freq, seed) * (1 - abs(j) / (k + 1.5))
    return a / a.std()
fine = lic(150, .055, 6, 21); med = lic(62, .17, 8, 22); big = lic(26, .30, 8, 23); tone = noise(p, 3.1, 31) * .6 + noise(p, 7.3, 32) * .4; tone /= tone.std()
print('chiziq', time.time() - t0)
clump = np.tanh(big * .75 + med * .75)
near_ = lambda d, w, k=1.: np.clip(1 - (d + (tone * .012 + med * .010) * k) / w, 0, 1)
R['shim'] = near_(dshim, .055, 1.6) * st(.12, .2, f) * (1 - st(1.06, 1.24, u + (tone * .035 + med * .02)))
R['beard'] = np.clip(np.maximum(R['beard'] * .8, near_(dsoq, .05, 1.2)), 0, 1)
R['face'] = st(-.015, .075, hl[:, 0] + med * .006) * st(-.150, -.112, hl[:, 2] + med * .005) * (f > 1.2)
wool = np.clip(np.maximum.reduce([wool, R['shim'], R['beard'] * (1 - R['face']), R['crown']]), 0, 1)
short = 1 - wool
# ---------- yuz belgilari ----------
hx, hs, hv = hl.T; lx, lv = hx - .173, hv - .0345
def seg(q, pts):
    b = np.full(len(q), 9., np.float32)
    for a, c in zip(np.asarray(pts[:-1], np.float32), np.asarray(pts[1:], np.float32)):
        ab = c - a; t = np.clip(((q - a) @ ab) / (ab @ ab), 0, 1); b = np.minimum(b, np.linalg.norm(q - a - t[:, None] * ab, axis=1))
    return b
xv = np.stack([hx, hv], 1); hm = (f > 1.2) & (hv > -.2) & (hx > -.05)
eyeside = hm & (hs > .045)
ex = lx / .0265; up = .0165 * np.clip(1 - np.abs(ex) ** 2.2, 0, 1) - .10 * lx * 0; dn = -.0125 * np.clip(1 - np.abs(ex) ** 2.0, 0, 1)
ed = np.minimum(up - lv, lv - dn); ed = np.where(np.abs(ex) < 1, ed, -.0265 * (np.abs(ex) - 1) - np.abs(lv) * .6)     # >0 ichkarida
eye = np.where(eyeside, st(-.0010, .0012, ed), 0); lash = np.where(eyeside, st(-.0085, -.0025, ed) * (lv > -.004), 0) * (1 - eye); rim = np.where(eyeside, st(-.0060, -.0012, ed), 0) * (1 - eye)
nos = np.where(hm & (hs > .012), 1 - st(.0045, .0100, seg(xv, [(.404, .011), (.428, .009), (.452, -.004)])), 0)
mouth = np.where(hm & (hx > .2), 1 - st(.0016, .0062, seg(xv, [(.222, -.047), (.27, -.060), (.33, -.070), (.40, -.076), (.50, -.079)])), 0) * (.18 + .82 * st(.26, .40, hx))
split = np.where(hm & (hx > .455) & (hv > -.075) & (hv < .012), 1 - st(.002, .009, hs), 0)
muz = np.where(hm, st(.30, .43, hx), 0); earin = np.where((hx < .03) & (hx > -.10) & (hv > .075) & (hs > .085) & (n[:, 1] > .25) & (n[:, 0] > -.75), 1, 0) * st(.075, .10, hv)
ear = ((hx < .02) & (hx > -.11) & (hv > .075) & (hs > .062)).astype(np.float32)
def srgb(c): c = np.asarray(c, np.float32) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def enc(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
PAL = {   # tana, orqa/o'rkach, soqol, shim, boldir, yuz, tumshuq, soya rangi, uch
 'oddiy': dict(body=(176, 128, 82), back=(142, 96, 58), beard=(112, 71, 41), shim=(120, 77, 45), leg=(196, 156, 112), face=(186, 142, 98), muz=(206, 172, 134), sh=(58, 32, 20), tip=(216, 172, 118), neck=(164, 114, 70)),
 'oqbosh': dict(body=(212, 180, 138), back=(190, 150, 104), beard=(196, 160, 116), shim=(188, 148, 102), leg=(224, 200, 164), face=(217, 208, 191), muz=(214, 194, 174), sh=(122, 84, 54), tip=(230, 207, 169), neck=(218, 190, 150)),
 'toq': dict(body=(112, 74, 48), back=(86, 55, 36), beard=(64, 40, 27), shim=(70, 44, 29), leg=(134, 97, 66), face=(118, 81, 54), muz=(146, 112, 84), sh=(30, 17, 12), tip=(158, 112, 74), neck=(100, 65, 42)),
}
def paint(name):
    C = {k: srgb(v) for k, v in PAL[name].items()}; M = lambda a, b, w: a + (b - a) * np.asarray(w)[:, None]
    c = np.tile(C['body'], (len(p), 1)); nk = st(.55, .85, f); c = M(c, C['neck'], nk)
    c = M(c, C['back'], st(1.45, 1.80, u + tone * .03) * (f < .75) * .75); c = M(c, C['back'], R['hump'] * .45); c = M(c, C['beard'], st(2.0, 2.14, u + (med + tone) * .012) * (f < .9) * .6)
    c = M(c, C['beard'], np.clip(R['beard'] * 1.1, 0, 1) * st(.42, .66, f + tone * .02)); c = M(c, C['beard'], np.maximum(R['mane'] * .5, near_(dyol, .03) * (f > .6)) * .8)
    c = M(c, C['leg'], st(.80, .56, u) if False else 1 - st(.55, .80, u + tone * .015)); c = M(c, C['shim'], R['shim'])
    c = M(c, C['body'] * 1.10, st(.0, .6, -n[:, 2]) * (u > .8) * (u < 1.2) * (f < .5) * .5)                   # qorin osti ochroq
    fw = R['face'] * (1 - R['crown']); c = M(c, C['face'], fw)
    if name == 'oqbosh':                                                                                      # oq bosh bo'yinga silliq o'tadi
        k = st(.74, .93, R['tn'] + tone * .025) * (f > 1.0) * (1 - R['beard'] * .45); c = M(c, C['face'], k); c = M(c, C['face'] * .94, R['crown'] * .85)
    else: c = M(c, C['beard'] * 1.1, R['crown'] * .9)
    c = M(c, C['muz'], muz * .85)
    c = M(c, C['beard'] * .9, (f < -.86) * (1 - st(.90, 1.06, u)) * .85)                                     # dum popugi
    c = M(c, srgb((84, 66, 52)), st(.0, 1., 1 - st(.0, .016, np.abs(p[:, 2] - .026) - .016)) * ((np.abs(f - .562) < .016) | (np.abs(f + .471) < .016)) * .9)   # tirnoq
    c = c * (1 + .055 * tone)[:, None]
    # jun chiziqlari: chuqurda to'q, uchida och
    a = wool[:, None]; v = clump * .27 + fine * .115; c = np.where((v > 0)[:, None], M(c, C['tip'], np.clip(v, 0, 1) * wool * .85), M(c, C['sh'], np.clip(-v * 1.25, 0, 1) * wool))
    c = c * (1 + (short * (fine * .050 + med * .035)))[:, None]
    # bosma yorug'lik: tepadan och, pastdan to'q + AO
    c = c * (1 + .10 * n[:, 2] - .03)[:, None]; k = np.clip(1.08 * ao, 0, 1) ** 1.15; c = M(C['sh'] * .55 + c * .22, c, .10 + .90 * k)
    # yuz
    c = M(c, C['sh'] * 1.3, earin * .55); c = M(c, C['sh'], np.maximum(rim * .75, lash * .92)); c = M(c, C['sh'] * .55, nos * .95); c = M(c, C['sh'] * .9, mouth * .85); c = M(c, C['sh'] * 1.1, split * .7)
    iris = np.exp(-((lx / .016) ** 2 + ((lv + .002) / .0095) ** 2) * 1.0); eyec = srgb((26, 15, 10)) + (srgb((92, 54, 28)) - srgb((26, 15, 10))) * (st(.2, .8, iris) * (1 - np.exp(-((lx / .0085) ** 2 + (lv / .0045) ** 2))))[:, None]
    glint = np.exp(-(((lx - .0075) / .0034) ** 2 + ((lv - .0068) / .0026) ** 2)); eyec = eyec * (1 - .6 * st(.002, .011, lv) * 0)[:, None] + (glint * .85 + .10 * np.exp(-(((lx + .008) / .006) ** 2 + ((lv + .0065) / .002) ** 2)))[:, None]
    c = M(c, eyec, eye)
    img = np.zeros((N, N, 3), np.float32); img[iy, ix] = c; w = own.astype(np.float32)
    img = img.reshape(RES, SS, RES, SS, 3).sum((1, 3)); w = w.reshape(RES, SS, RES, SS).sum((1, 3)); ok = w > 0; img[ok] /= w[ok][:, None]
    idx = distance_transform_edt(~ok, return_distances=False, return_indices=True); img = img[tuple(idx)]
    e_ = enc(img); e_ = np.clip(e_ + .55 * (e_ - gaussian_filter(e_, (1.3, 1.3, 0))), 0, 1)      # chiziqlarni biroz o'tkirlash
    Image.fromarray((e_ * 255 + .5).astype(np.uint8)).save(OUT + f'tuya_{name}.png', optimize=True); print(name, time.time() - t0)
for k in PAL: paint(k)
