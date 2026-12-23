"""Teksturalar: rang 3D fazoda chiziladi, shuning uchun UV chokida uzilish yo'q (usul tuyadagi bilan bir xil).
Natija: ot_jiyron.png, ot_qora.png, ot_oq.png, ot_saman.png va cho'qqi normallari (tor2.npz)."""
import sys, os, time
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0)
import numpy as np, shakl
from sdf import noise, Shape
from shakl import head_local
from scipy.ndimage import map_coordinates, distance_transform_edt, gaussian_filter
from PIL import Image
W = '/tmp/ot_ish/'; OUT = os.path.dirname(D0) + '/'
RES = 1024; SS = int(sys.argv[1]) if len(sys.argv) > 1 else 2; N = RES * SS; ONLY = sys.argv[2:]
T = dict(np.load(W + 'tor.npz')); S = shakl.build(); t0 = time.time()
def sd(P, skip=('yer',)): q = P.astype(np.float32).copy(); q[:, 1] = np.abs(q[:, 1]); return S(q, skip=skip)
def grad(P, e=.006):
    G = np.zeros_like(P, np.float32)
    for i in range(3): a = P.copy(); b = P.copy(); a[:, i] += e; b[:, i] -= e; G[:, i] = sd(a) - sd(b)
    return G / np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None]
for k in ('', 'mid_', 'far_'):
    P, F = T[k + 'v'], T[k + 'f']; G = grad(P, .006 if k == '' else .012)
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); vn = np.zeros_like(P); [np.add.at(vn, F[:, i], fn * (fn[:, 2:] > -.8 * np.linalg.norm(fn, axis=1)[:, None])) for i in range(3)]
    vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]
    bad = (G * vn).sum(1) < .3; G[bad] = vn[bad]; mix = .75 if k == '' else .5; G = G * mix + vn * (1 - mix)
    G[P[:, 1] < 1e-5, 1] = 0; G /= np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None]; T[k + 'n'] = G.astype(np.float32); print(k, 'yomon normal', bad.sum())
np.savez(W + 'tor2.npz', **T)
# ---------- rasterlash ----------
P, F, U, UR, Nn, lab = T['v'], T['f'], T['uv'], T['uvr'], T['n'], T['lab']; r8 = np.nonzero(lab == 8)[0]; M_ = np.array([1, -1, 1], np.float32)
FA = np.concatenate([F, F[r8] + len(P)]); UA = np.concatenate([U, UR[r8]]); P = np.concatenate([P, P * M_]); Nn = np.concatenate([Nn, Nn * M_])
pos = np.zeros((N, N, 3), np.float32); nor = np.zeros((N, N, 3), np.float32); own = np.zeros((N, N), bool)
def raster(grow):
    for t, uv in zip(FA, UA):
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
iy, ix = np.nonzero(own); p = pos[iy, ix]; n = nor[iy, ix]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]; ong = p[:, 1] < -1e-4; n[ong, 1] *= -1; p[:, 1] = np.abs(p[:, 1])
print('teksel', len(p), time.time() - t0)
# ---------- soya (AO) ----------
h = .013; gf = np.arange(-1.05, 1.50, h, np.float32); gs = np.arange(0, .40, h, np.float32); gu = np.arange(-.08, 2.36, h, np.float32)
G = np.stack(np.meshgrid(gf, gs, gu, indexing='ij'), -1).reshape(-1, 3); d = S(G).reshape(len(gf), len(gs), len(gu))
d = np.concatenate([d[:, :0:-1], d], 1); s0 = gs[-1]; occ = d < 0
e = distance_transform_edt(~occ) * h - h * .5; e = np.where(np.abs(d) < h * 1.5, d, np.where(occ, -h, e)).astype(np.float32)
e = np.minimum(e, gu[None, None, :] + .30)
def smp(q): return map_coordinates(e, [(q[:, 0] - gf[0]) / h, (q[:, 1] + s0) / h, (q[:, 2] - gu[0]) / h], order=1, mode='nearest')
K = 20; i_ = np.arange(K) + .5; ph = np.arccos(1 - 2 * i_ / K); th = np.pi * (1 + 5 ** .5) * i_; dirs = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1).astype(np.float32)
sub = np.arange(len(p)) if SS == 1 else np.nonzero((iy % SS == 0) & (ix % SS == 0))[0]
pa, na = p[sub], n[sub]; ao = np.zeros(len(pa), np.float32); wt = np.zeros(len(pa), np.float32)
for dv in dirs:
    dd = na + dv * .98; dd /= np.maximum(np.linalg.norm(dd, axis=1), 1e-3)[:, None]; vis = np.ones(len(pa), np.float32)
    for tt in (.022, .045, .085, .15, .25, .40): vis = np.minimum(vis, np.clip(smp(pa + na * .006 + dd * tt) / (tt * .55) + .12, 0, 1))
    w = (.65 + .35 * dd[:, 2]); ao += vis * w; wt += w
ao /= wt
# egrilik: ariqcha (cav) va qirra (rid), ikki xil kattalikda
g0 = grad(pa, .004); base = sd(pa)
cv = [np.clip((sd(pa + g0 * r) - base) / r, -1, 1.2) for r in (.012, .035)]; rv = [np.clip((sd(pa - g0 * r) - base) / r, -1.2, 1) for r in (.012, .035)]
cav = np.clip(1 - cv[0], 0, 1) * .6 + np.clip(1 - cv[1], 0, 1) * .9; rid = np.clip(1 + rv[0], 0, 1) * .5 + np.clip(1 + rv[1], 0, 1) * .5
def up(a):
    im = np.full((RES, RES), np.nan, np.float32); im[iy[sub] // SS, ix[sub] // SS] = a; m = np.isnan(im); idx = distance_transform_edt(m, return_distances=False, return_indices=True); im = im[tuple(idx)]
    return map_coordinates(im, [(iy + .5) / SS - .5, (ix + .5) / SS - .5], order=1, mode='nearest')
ao, cav, rid = up(ao), np.clip(up(cav), 0, 1), np.clip(up(rid), 0, 1); print('ao', ao.min(), ao.mean(), 'cav', cav.mean(), 'rid', rid.mean(), time.time() - t0)
def tagd(*tg):
    q = Shape(); q.ops = [o for o in S.ops if o[5] in tg]; q.ops = [(lo - .10, hi + .10, a, b, c_, d_) for lo, hi, a, b, c_, d_ in q.ops]; return q(p)
dyol, dkok, ddum, dtuy = (tagd(t) for t in ('yol', 'kokil', 'dum', 'tuyoq')); print('teglar', time.time() - t0)
# ---------- jun yo'nalishi ----------
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1))
f, s, u = p.T; hl = head_local(p); hx, hs, hv = hl.T; hm = (f > .84) & (u > 1.45) & (hx > -.06)
face = st(-.02, .06, (hx + .045) * .89 + (hv - .11) * .45) * (f > .84) * (u > 1.4) * st(-.235, -.170, hl[:, 2])
flow = np.stack([-.85 + .75 * st(.9, .6, u), 0 * f, -.45 - .55 * st(.9, .6, u)], 1); nk = st(.50, .80, f + .35 * (u - 1.35)) * (u > 1.1)
flow = flow * (1 - nk[:, None]) + np.array([-.55, 0, -.85]) * nk[:, None]; hc = np.array([np.cos(shakl.HEAD_PITCH), 0, np.sin(shakl.HEAD_PITCH)]); flow = flow * (1 - face[:, None]) + hc * face[:, None]
tq = np.asarray(shakl.TAIL); tc_ = [np.interp(-u, -tq[:, 2], tq[:, i]) for i in (0, 3, 4)]
dumm = np.maximum(np.clip(1 - (ddum + .002) / .012, 0, 1) * (f < -.70), st(1.75, 1.40, np.hypot((f - tc_[0]) / (tc_[1] + .012), s / (tc_[2] + .012))) * st(1.32, 1.24, u) * (f < -.775)); flow = np.where((dumm > .5)[:, None], np.array([.0, 0, -1.]), flow)
flow = flow + np.stack([noise(p, 5, 11), noise(p, 5, 12), noise(p, 5, 13)], 1) * .16
flow -= n * (flow * n).sum(1)[:, None]; ln = np.linalg.norm(flow, axis=1); flow = np.where(ln[:, None] < .15, np.array([-.7, .2, -.2]), flow); flow = (flow / np.linalg.norm(flow, axis=1)[:, None]).astype(np.float32)
def lic(freq, L, k, seed):
    a = 0
    for j in range(-k, k + 1): a = a + noise(p + flow * (j * L / k / 2), freq, seed) * (1 - abs(j) / (k + 1.5))
    return a / a.std()
fine = lic(190, .035, 5, 21); med = lic(80, .085, 6, 22); big = lic(24, .24, 7, 23); tone = noise(p, 2.6, 31) * .6 + noise(p, 6.3, 32) * .4; tone /= tone.std()
print('chiziq', time.time() - t0)
ip = lic(60, .12, 7, 24)
ta_ = np.arctan2(s, f - tc_[0]); tola = np.stack([np.cos(ta_) * .055, np.sin(ta_) * .055, u * .02], 1).astype(np.float32)      # dum tolalari: o'q atrofidagi burchak bo'yicha
# ---------- niqoblar ----------
yq = np.asarray(shakl.NECK); jt = np.linspace(0, 1, 120); qn, dn, rn = shakl.neck_at(jt)
kk = np.concatenate([((f[i:i + 200000, None] - qn[:, 0]) ** 2 + (u[i:i + 200000, None] - qn[:, 1]) ** 2).argmin(1) for i in range(0, len(f), 200000)])
crest = ((f - qn[kk, 0]) * -dn[kk, 1] + (u - qn[kk, 1]) * dn[kk, 0]) - rn[kk, 0]                     # >0: bo'yin tepasidan yuqori
mane = np.maximum(np.clip(1 - (dyol + .001) / .008, 0, 1), st(-.052, -.012, crest + med * .010 + fine * .006) * (s < .055)) * (kk > 10) * (f > .40) * (hx < .06)
kokil = np.clip(1 - (dkok + .001 + med * .002) / .006, 0, 1) * hm; mane = np.maximum(mane, kokil)
ko_dum = np.maximum(dumm, st(.030, .010, s + med * .004) * (f < -.70) * (f > -.80) * (u > 1.36) * .8)
hoofm = st(.004, -.002, dtuy) * st(.094, .078, u + .32 * np.where(f > 0, f - .455, f + .672)) * (u < .10); tuk = 1 - hoofm
# ---------- yuz belgilari ----------
def seg(q, pts):
    b = np.full(len(q), 9., np.float32)
    for a, c in zip(np.asarray(pts[:-1], np.float32), np.asarray(pts[1:], np.float32)):
        ab = c - a; t = np.clip(((q - a) @ ab) / (ab @ ab), 0, 1); b = np.minimum(b, np.linalg.norm(q - a - t[:, None] * ab, axis=1))
    return b
xv = np.stack([hx, hv], 1); lx, lv = hx - .188, hv - .0335; eyeside = hm & (hs > .045)
ex = lx / .0265; upl = .0175 * np.clip(1 - np.abs(ex + .10) ** 2.2, 0, 1); dnl = -.0125 * np.clip(1 - np.abs(ex) ** 2.0, 0, 1)
ed = np.minimum(upl - lv, lv - dnl); ed = np.where(np.abs(ex) < 1, ed, -.0265 * (np.abs(ex) - 1) - np.abs(lv) * .6)
eye = np.where(eyeside, st(-.0010, .0012, ed), 0); lash = np.where(eyeside, st(-.0080, -.0025, ed) * (lv > -.004), 0) * (1 - eye); rim = np.where(eyeside, st(-.0075, -.0012, ed), 0) * (1 - eye); halo = np.where(eyeside, st(-.030, -.004, ed), 0) * (1 - eye)
nos = np.where(hm & (hs > .018), 1 - st(.0060, .0115, seg(xv, [(.490, .017), (.509, .014), (.524, .002)])), 0); nosr = np.where(hm & (hs > .018), 1 - st(.012, .026, seg(xv, [(.485, .020), (.512, .016), (.530, .0)])), 0) * (1 - nos)
mouth = np.where(hm, 1 - st(.0018, .0058, seg(xv, [(.438, -.046), (.47, -.050), (.51, -.0525), (.55, -.052), (.585, -.050)])), 0)
muz = np.where(hm, st(.36, .53, hx + tone * .008), 0); earz = hm & (hv > .092) & (hs > .034) & (hx < .06); earin = earz * st(.05, .75, n[:, 0] * .75 + n[:, 1] * .45 + n[:, 2] * .1); eart = earz * st(.15, .20, hv)
def srgb(c): c = np.asarray(c, np.float32) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def enc(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
# tana, tepa, qorin (och joylar), oyoq pasti, yol, yuz, tumshuq, soya, yaltirash
PAL = {
 'jiyron': dict(body=(118, 63, 37), top=(82, 42, 27), low=(154, 94, 57), leg=(38, 25, 21), mane=(32, 23, 21), face=(104, 55, 33), muz=(58, 38, 32), sh=(40, 16, 10), gl=(212, 138, 82), hoof=(84, 70, 58), legk=1., ol=(.74, .30)),
 'qora': dict(body=(56, 41, 35), top=(42, 31, 28), low=(92, 62, 44), leg=(32, 25, 23), mane=(26, 21, 21), face=(52, 37, 31), muz=(84, 58, 44), sh=(16, 9, 8), gl=(128, 104, 90), hoof=(66, 58, 52), legk=.9, ol=(.74, .30)),
 'oq': dict(body=(202, 196, 187), top=(192, 187, 180), low=(212, 204, 193), leg=(158, 153, 149), mane=(178, 171, 162), face=(206, 199, 189), muz=(120, 110, 106), sh=(112, 100, 98), gl=(238, 232, 222), hoof=(104, 92, 80), legk=.75, ol=(.62, .38)),
 'saman': dict(body=(202, 158, 98), top=(180, 134, 78), low=(224, 190, 136), leg=(74, 52, 40), mane=(56, 39, 31), face=(196, 152, 96), muz=(96, 72, 58), sh=(92, 52, 26), gl=(248, 214, 150), hoof=(88, 74, 60), legk=.95, ol=(.62, .26))}
def paint(name):
    q = PAL[name]; C = {k: srgb(v) for k, v in q.items() if isinstance(v, tuple) and len(v) == 3}; M = lambda a, b, w: a + (b - a) * np.asarray(w)[:, None]; z = u + tone * .02
    c = np.tile(C['body'], (len(p), 1)).astype(np.float32); trunk = 1 - face
    c = M(c, C['top'], st(1.22, 1.52, z) * (1 - nk) * .75); c = M(c, C['top'], st(-.10, .0, crest) * nk * .6)
    c = M(c, C['low'], np.clip(st(1.06, .88, z) * st(.62, .84, u) + .8 * st(.0, .7, -n[:, 2]) * st(.70, .84, u), 0, 1) * trunk * .65)
    c = M(c, C['low'], np.exp(-(((f + .36) / .14) ** 2 + ((u - 1.02) / .13) ** 2)) * .55); c = M(c, C['low'], np.exp(-(((f - .30) / .10) ** 2 + ((u - .93) / .09) ** 2)) * .45)
    c = M(c, C['face'], face * .9)
    a, b = q['ol']; ll = st(a, b, u + tone * .025 + med * .006) * q['legk']; c = M(c, C['leg'], ll * (u < .95))
    if name == 'oq':                                                     # kulrang olmalar: sag'ri, yelka, yonbosh
        v0, v1, v2 = noise(p, (15, 15, 15), 41), noise(p + .5, (15, 15, 15), 42), noise(p, 34, 43); dp = np.clip(1.05 - np.abs(v0 * .9 + .10 * v2) * 2.2, 0, 1) + np.clip(1.0 - np.abs(v1 * .9) * 2.4, 0, 1)
        wz = np.clip(st(-.05, -.40, f) * st(.85, 1.15, u) * 1.0 + np.exp(-(((f - .50) / .22) ** 2 + ((u - 1.12) / .25) ** 2)) * .7 + st(.95, .70, u) * .35, 0, 1) * trunk * (1 - dumm); c = M(c, srgb((158, 154, 154)), np.clip(dp, 0, 1) * wz * .55)
        c = M(c, srgb((176, 170, 166)), st(.05, .0, crest + .03) * 0 + st(.0, .8, -n[:, 2]) * trunk * .35)
    c = c * (1 + (.045 * tone))[:, None]
    c = M(c, C['muz'], muz * (.92 if name != 'qora' else .7)); c = M(c, C['muz'] * .8, halo * (.55 if name in ('oq', 'saman', 'jiyron') else .2)); c = M(c, C['mane'] * 1.1, eart * (.85 if name in ('jiyron', 'saman', 'qora') else .25))
    if name in ('jiyron', 'saman'): c = M(c, C['mane'] * 1.2, st(.022, .006, s + med * .003) * st(1.36, 1.42, u) * (f < .42) * (f > -.72) * (.75 if name == 'saman' else .35))     # bel bo'ylab to'q chiziq
    # oq belgilar: jiyronda peshona yulduzi va o'ng orqa oyoqda paypoq; samanda ingichka qashqa
    ed_ = fine * .0035 + med * .004
    white = srgb((236, 226, 210)); wm = np.zeros(len(p), np.float32)
    if name == 'jiyron': wm = np.where(hm, st(.0, .008, .021 - np.hypot((hx - .150) * .62, hs) + ed_ * .8), 0) * (hv > .04); sock = ong * st(.0, .03, .335 + tone * .012 + med * .008 - u) * (f < 0) * (1 - hoofm); wm = np.maximum(wm, sock)
    if name == 'saman': wm = np.where(hm, st(.0, .006, np.interp(hx, [.09, .14, .22, .40, .50, .53], [-.01, .024, .013, .012, .016, -.01]) - hs + ed_ * .6), 0) * (hv > .0)
    # yolda, dumda: tola-tola
    hw = np.clip(np.maximum(mane, ko_dum), 0, 1); hc_ = np.tile(C['mane'], (len(p), 1)); str_ = np.where(ko_dum > .4, np.tanh(noise(tola, 95, 61) * .7 + noise(tola, 230, 62) * .7) * .60, np.tanh(ip * .9) * .45 + fine * .18)
    hc_ = np.where((str_ > 0)[:, None], M(hc_, C['mane'] * 1.7 + C['gl'] * .05, np.clip(str_, 0, 1) * .75), M(hc_, C['sh'] * .7, np.clip(-str_ * 1.1, 0, 1)))
    if name == 'oq': hc_ = M(hc_, srgb((150, 142, 136)), ddum * 0 + st(.75, .5, u) * (f < -.7) * .35)
    c = M(c, white, wm * .95); c = M(c, hc_, hw)
    # kalta jun chiziqlari (kuchsiz) va soya-yorug'lik
    short = 1 - hw; c = c * (1 + short * (fine * .034 + med * .040 + np.tanh(big) * .030))[:, None]
    gl = np.exp(-((n[:, 2] - .55) / .26) ** 2) * short * (u > .55) * (1 - muz) * np.clip(.62 + .30 * np.tanh(big) + .15 * med, 0, 1); c = M(c, C['gl'], np.clip(gl * .30 + rid * .22 * short * (1 - .5 * face), 0, 1))
    c = c * (1 + .11 * n[:, 2] - .02)[:, None]; c = M(c, C['sh'], np.clip(cav * 1.15, 0, 1) * (.62 if name != 'oq' else .42) * (1 - eye)); k = np.clip(1.08 * ao, 0, 1) ** 1.15; c = M(C['sh'] * .55 + c * .22, c, .12 + .88 * k)
    # tuyog': yotiq halqalar
    hf = C['hoof'] * 1.; hfc = np.tile(hf, (len(p), 1)); hfc = np.where((ong & (f < 0))[:, None] if name == 'jiyron' else False, srgb((172, 146, 112)), hfc); zz = u + .32 * np.where(f > 0, f - .455, f + .672)
    hfc = hfc * (1 + .10 * np.sin(zz * 420) + .10 * noise(p * [1, 1, .15], 120, 51) * .6 + .25 * n[:, 2] - .30 * st(.022, .0, u))[:, None]; c = M(c, hfc * (.35 + .65 * k)[:, None], hoofm); c = M(c, C['sh'], st(.012, .0, np.abs(zz - .088)) * (u < .11) * .35)
    # yuz
    skin = C['muz'] * .55 if name != 'oq' else srgb((62, 54, 52)); c = M(c, srgb((74, 44, 38)) if name != 'qora' else C['sh'] * 1.5, earin * .55); c = M(c, C['low'], earin * st(.4, .9, med) * .5); c = M(c, skin, np.maximum(rim * .85, 0)); c = M(c, C['sh'] * .5, lash * .9)
    c = M(c, skin * 1.3, nosr * .5); c = M(c, C['sh'] * .35, nos * .96); c = M(c, C['sh'] * .5, mouth * .80)
    iris = np.exp(-((lx / .017) ** 2 + ((lv + .001) / .0110) ** 2)); eyec = srgb((24, 14, 10)) + (srgb((74, 43, 24)) - srgb((24, 14, 10))) * (st(.2, .8, iris) * (1 - np.exp(-((lx / .0090) ** 2 + (lv / .0045) ** 2))))[:, None]
    glint = np.exp(-(((lx + .0065) / .0036) ** 2 + ((lv - .0072) / .0028) ** 2)); eyec = eyec + (glint * .85 + .10 * np.exp(-(((lx - .008) / .006) ** 2 + ((lv + .0065) / .002) ** 2)))[:, None]
    c = M(c, eyec, eye)
    img = np.zeros((N, N, 3), np.float32); img[iy, ix] = c; w = own.astype(np.float32)
    img = img.reshape(RES, SS, RES, SS, 3).sum((1, 3)); w = w.reshape(RES, SS, RES, SS).sum((1, 3)); ok = w > 0; img[ok] /= w[ok][:, None]
    idx = distance_transform_edt(~ok, return_distances=False, return_indices=True); img = img[tuple(idx)]
    e_ = enc(img); e_ = np.clip(e_ + .55 * (e_ - gaussian_filter(e_, (1.3, 1.3, 0))), 0, 1)
    Image.fromarray((e_ * 255 + .5).astype(np.uint8)).save(OUT + f'ot_{name}.png', optimize=True); print(name, time.time() - t0)
for k in PAL:
    if not ONLY or k in ONLY: paint(k)
