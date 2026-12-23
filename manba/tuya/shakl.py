"""Karvon: ikki o'rkachli tuya shakli (SDF, ya'ni masofa funksiyasi).
O'qlar: f oldinga, s yonga (chap +), u tepaga. Metr. Model simmetrik: s >= 0 tomoni hisoblanadi."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter, map_coordinates

# ---------- shovqin (takrorlanadigan 3D) ----------
def _vol(seed, n=48, sm=0.8):
    v = np.random.default_rng(seed).standard_normal((n, n, n)).astype(np.float32)
    v = gaussian_filter(v, sm, mode='wrap')
    return v / v.std()
_V = {}
def noise(p, freq, seed=0):
    """p (N,3), freq skalyar yoki 3 ta: 1 metrga nechta katak"""
    if seed not in _V: _V[seed] = _vol(seed)
    v = _V[seed]
    q = (p * np.asarray(freq, np.float32)).T + 100.0
    return map_coordinates(v, np.mod(q, v.shape[0]), order=1, mode='grid-wrap')

# ---------- amallar ----------
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)

class Shape:
    """Bo'laklar ketma-ketligi. Har bo'lak: chegara qutisi, masofa funksiyasi, qo'shish/ayirish, yumshoqlik."""
    def __init__(self): self.ops = []
    def add(self, fn, lo, hi, k=0.03, mode='u', tag=''):
        m = k + 0.05
        self.ops.append((np.asarray(lo, float) - m, np.asarray(hi, float) + m, fn, k, mode, tag))
    def __call__(self, p, skip=()):
        d = np.full(len(p), 0.25, np.float32)
        for lo, hi, fn, k, mode, tag in self.ops:
            if tag in skip: continue
            m = np.all((p > lo) & (p < hi), axis=1)
            idx = np.nonzero(m)[0]
            if len(idx) == 0: continue
            q = p[idx]
            e = fn(q).astype(np.float32)
            if mode == 'u': d[idx] = smin(d[idx], e, k)
            elif mode == 's': d[idx] = smax(d[idx], -e, k)
            elif mode == 'disp': d[idx] = d[idx] - e
        return d

def ell(c, r, rot=0.0):
    """ellipsoid; rot: f-u tekisligida burish (radian)"""
    c = np.asarray(c, np.float32); r = np.asarray(r, np.float32); ca, sa = np.cos(rot), np.sin(rot)
    def fn(p):
        q = p - c
        f = q[:, 0] * ca + q[:, 2] * sa; u = -q[:, 0] * sa + q[:, 2] * ca
        q = np.stack([f, q[:, 1], u], 1)
        k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
    R = r.max(); return fn, c - R, c + R

def tube(pts, n=28, smooth=True):
    """pts: (f, s, u, r_tekislikda, r_yonga) ro'yxati bo'ylab silliq quvur"""
    P = np.asarray(pts, float)
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1))]); t /= t[-1]
    tt = np.linspace(0, 1, n)
    if smooth and len(P) > 2:
        Q = np.concatenate([CubicSpline(t, P[:, :3])(tt), PchipInterpolator(t, P[:, 3:])(tt)], 1)
    else:
        Q = np.stack([np.interp(tt, t, P[:, i]) for i in range(5)], 1)
    Q = Q.astype(np.float32)
    def fn(p):
        best = np.full(len(p), 9.0, np.float32)
        for a, b in zip(Q[:-1], Q[1:]):
            ab = b[:3] - a[:3]
            h = np.clip(((p - a[:3]) @ ab) / (ab @ ab), 0, 1)
            c = a[:3] + h[:, None] * ab
            rv = a[3] + h * (b[3] - a[3]); rl = a[4] + h * (b[4] - a[4])
            dv = np.hypot(p[:, 0] - c[:, 0], p[:, 2] - c[:, 2]); ds = p[:, 1] - c[:, 1]
            k0 = np.sqrt((dv / rv) ** 2 + (ds / rl) ** 2)
            k1 = np.sqrt((dv / rv ** 2) ** 2 + (ds / rl ** 2) ** 2)
            d = np.where(k0 > 1e-4, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -np.minimum(rv, rl))
            best = np.minimum(best, d)
        return best
    r = Q[:, 3:].max(1)[:, None]
    return fn, (Q[:, :3] - r).min(0), (Q[:, :3] + r).max(0)

def loft_f(st, ex=2.0, low=0.0):
    """f bo'ylab kesimlar: (f, past, tepa, yarim_en). low: pastga torayish"""
    S = np.asarray(st, float); g = [PchipInterpolator(S[:, 0], S[:, i]) for i in (1, 2, 3)]
    f0, f1 = S[0, 0], S[-1, 0]
    def fn(p):
        f = np.clip(p[:, 0], f0, f1)
        b, t, w = (h(f).astype(np.float32) for h in g)
        c = (b + t) / 2; h = np.maximum((t - b) / 2, 1e-3); w = np.maximum(w, 1e-3)
        v = (p[:, 2] - c) / h
        w = w * (1 + low * np.clip(v, -1, 1))
        a = np.abs(p[:, 1]) / w; vv = np.abs(v)
        k0 = (a ** ex + vv ** ex) ** (1 / ex)
        g_ = np.sqrt((a / np.maximum(k0, 1e-4) / w) ** 2 + (vv / np.maximum(k0, 1e-4) / h) ** 2)
        d = (k0 - 1) / np.maximum(g_, 1e-3)
        d = np.where(k0 < 0.05, -np.minimum(w, h), d)
        return np.hypot(np.maximum(d, 0), np.abs(p[:, 0] - f)) + np.minimum(d, 0)
    lo = (f0, -S[:, 3].max(), S[:, 1].min()); hi = (f1, S[:, 3].max(), S[:, 2].max())
    return fn, np.array(lo), np.array(hi)

def loft_u(st):
    """o'rkach: u bo'ylab kesimlar: (u, f_markaz, f_yarim, s_yarim)"""
    S = np.asarray(st, float); g = [PchipInterpolator(S[:, 0], S[:, i]) for i in (1, 2, 3)]
    u0, u1 = S[0, 0], S[-1, 0]
    def fn(p):
        u = np.clip(p[:, 2], u0, u1)
        c, a, b = (h(u).astype(np.float32) for h in g)
        a = np.maximum(a, 2e-3); b = np.maximum(b, 2e-3)
        x = (p[:, 0] - c) / a; y = p[:, 1] / b
        k0 = np.sqrt(x * x + y * y); k1 = np.sqrt((x / a) ** 2 + (y / b) ** 2)
        d = np.where(k0 > 0.05, k0 * (k0 - 1) / np.maximum(k1, 1e-5), -np.minimum(a, b))
        return np.hypot(np.maximum(d, 0), np.abs(p[:, 2] - u)) + np.minimum(d, 0)
    m = (S[:, 1] - S[:, 2]).min(), (S[:, 1] + S[:, 2]).max()
    return fn, np.array([m[0], -S[:, 3].max(), u0]), np.array([m[1], S[:, 3].max(), u1])

# ---------- bosh koordinatasi ----------
HEAD_O = np.array([1.275, 1.975]); HEAD_PITCH = np.radians(-13.0); HEAD_S = 1.12; MUZ = .91   # MUZ: tumshuq uzunligi
def H(x, v, s=0.0):
    c, n = np.cos(HEAD_PITCH), np.sin(HEAD_PITCH); x = np.where(x > .2, .2 + (x - .2) * MUZ, x) * HEAD_S; v, s = v * HEAD_S, s * HEAD_S
    return np.array([HEAD_O[0] + x * c - v * n, s, HEAD_O[1] + x * n + v * c])
def head_local(p):
    c, n = np.cos(HEAD_PITCH), np.sin(HEAD_PITCH); f = p[:, 0] - HEAD_O[0]; u = p[:, 2] - HEAD_O[1]
    q = np.stack([f * c + u * n, p[:, 1], -f * n + u * c], 1) / HEAD_S
    q[:, 0] = np.where(q[:, 0] > .2, .2 + (q[:, 0] - .2) / MUZ, q[:, 0]); return q
def in_head(tr):
    fn, lo, hi = tr
    def g(p): return fn(head_local(p)) * HEAD_S
    cs = np.array([H(x, v) for x in (lo[0], hi[0]) for v in (lo[2], hi[2])])
    return g, np.array([cs[:, 0].min(), lo[1] * HEAD_S, cs[:, 2].min()]), np.array([cs[:, 0].max(), hi[1] * HEAD_S, cs[:, 2].max()])

NECK = [(.40, 1.43, .27, .215), (.60, 1.30, .245, .185), (.80, 1.225, .198, .142), (.985, 1.27, .162, .116),
        (1.115, 1.42, .138, .100), (1.185, 1.61, .120, .090), (1.225, 1.79, .099, .080), (1.27, 1.93, .088, .074)]
FORE = [(.40, .205, 1.34, .175, .100), (.352, .212, 1.06, .125, .088), (.372, .196, .86, .086, .070), (.394, .180, .67, .066, .060),
        (.410, .172, .565, .076, .068), (.403, .169, .485, .064, .058), (.402, .166, .37, .050, .046), (.404, .164, .24, .048, .045),
        (.412, .163, .145, .058, .055), (.430, .163, .075, .064, .062)]
HIND = [(-.56, .150, 1.44, .215, .105), (-.475, .188, 1.21, .185, .098), (-.425, .200, 1.05, .130, .086), (-.505, .188, .885, .100, .074),
        (-.605, .174, .735, .068, .057), (-.668, .167, .635, .064, .054), (-.660, .164, .52, .053, .047), (-.638, .162, .38, .046, .042),
        (-.622, .160, .24, .045, .042), (-.612, .160, .145, .055, .052), (-.592, .160, .075, .059, .058)]
TAIL = [(-.80, 0, 1.45, .040, .040), (-.875, 0, 1.36, .034, .032), (-.915, 0, 1.20, .027, .025), (-.915, 0, 1.03, .024, .022), (-.905, 0, .93, .028, .026)]

rng = np.random.default_rng(7)
def lock(S, a, tip, r0, bend=(0, 0, 0), k=0.02, r1=0.0075, flat=1.0, tag='tola'):
    a = np.asarray(a, float); b = np.asarray(tip, float); m = (a + b) / 2 + np.asarray(bend, float)
    S.add(*tube([(*a, r0, r0 * flat), (*(a * .55 + m * .45), r0 * 1.02, r0 * flat), (*(m * .6 + b * .4), r0 * .72, r0 * .72 * flat), (*b, r1, r1)], n=7), k=k, tag=tag)

def build():
    S = Shape()
    # gavda
    S.add(*loft_f([(-.835, 1.31, 1.35, .01), (-.82, 1.24, 1.42, .075), (-.77, 1.16, 1.51, .155), (-.68, 1.10, 1.60, .215), (-.55, 1.075, 1.67, .255),
                   (-.35, 1.015, 1.695, .30), (-.10, .930, 1.675, .342), (.15, .868, 1.675, .355), (.35, .850, 1.69, .330), (.50, .895, 1.66, .275),
                   (.62, 1.01, 1.58, .20), (.70, 1.12, 1.48, .12), (.74, 1.24, 1.38, .02)], ex=2.15, low=.06))
    S.add(*loft_u([(1.42, .325, .33, .235), (1.60, .325, .310, .220), (1.76, .325, .272, .188), (1.90, .322, .228, .152), (2.01, .315, .180, .118), (2.09, .303, .136, .088), (2.145, .292, .088, .057), (2.178, .283, .044, .030), (2.192, .279, .004, .004)]), k=.09)
    S.add(*loft_u([(1.38, -.450, .33, .240), (1.57, -.450, .315, .226), (1.73, -.450, .280, .192), (1.87, -.457, .235, .154), (1.98, -.467, .182, .118), (2.055, -.482, .134, .086), (2.108, -.494, .086, .056), (2.140, -.504, .043, .030), (2.153, -.508, .004, .004)]), k=.09)
    S.add(*ell((.39, 0, .872), (.13, .095, .045)), k=.03)                       # ko'krak qadog'i
    S.add(*ell((.47, .155, 1.33), (.155, .125, .27), -.12), k=.07)              # kurak
    S.add(*ell((-.60, .115, 1.40), (.20, .135, .22), .3), k=.08)                # sag'ri
    # bo'yin
    S.add(*tube([(f, 0, u, a, b) for f, u, a, b in NECK], n=36), k=.07)
    # oyoqlar
    S.add(*tube(FORE, n=40), k=.045); S.add(*tube(HIND, n=40), k=.05)
    S.add(*ell((.405, .172, .555), (.060, .058, .075)), k=.03)                  # tizza qadog'i
    S.add(*tube([(-.60, .172, .80, .020, .018), (-.690, .168, .685, .026, .022), (-.695, .167, .64, .030, .030)], n=8), k=.03)   # to'piq payi
    S.add(*ell((-.36, .195, 1.075), (.075, .070, .085)), k=.05)                 # tizza qopqog'i
    for (cf, cs, rf, rs, zz) in ((.448, .163, .112, .098, .066), (-.575, .160, .102, .088, .060)):                 # tovon: ikki barmoqli yumshoq oyoq
        S.add(*ell((cf - .015, cs, .030), (rf, rs, zz)), k=.03)
        for sg in (-1, 1):
            S.add(*ell((cf + rf * .56, cs + sg * rs * .45, .030), (rf * .52, rs * .50, zz * .84)), k=.025)
            S.add(*ell((cf + rf * 1.02, cs + sg * rs * .47, .026), (.020, .022, .022)), k=.006)      # tirnoq
        S.add(*ell((cf + rf * 1.0, cs, .045), (rf * .48, .0065, .055)), k=.012, mode='s')
    # dum
    S.add(*tube(TAIL, n=18), k=.03)
    head(S); wool(S)
    S.add(lambda p: p[:, 2] + 0.0, (-2, -1, -.2), (2, 1, .02), k=.012, mode='s') if False else None
    S.ops.append((np.array([-2, -1, -1.]), np.array([3, 1, .12]), lambda p: p[:, 2], .010, 's', 'yer'))
    return S

def head(S):
    A = lambda tr, **k: S.add(*in_head(tr), **k)
    A(loft_f([(-.075, -.045, .030, .01), (-.055, -.075, .058, .050), (0, -.098, .083, .076), (.06, -.112, .095, .085), (.12, -.116, .093, .086), (.18, -.110, .078, .078),
              (.25, -.096, .058, .063), (.32, -.084, .046, .053), (.38, -.076, .042, .051), (.43, -.067, .037, .051), (.462, -.058, .027, .046), (.482, -.046, .012, .035), (.494, -.032, -.004, .016), (.497, -.022, -.012, .004)], ex=2.2, low=.16), k=.05, tag='bosh')
    A(ell((.070, .040, -.070), (.080, .045, .058)), k=.035, tag='bosh')          # yonoq
    A(ell((.135, .058, .078), (.055, .030, .021), -.18), k=.025, tag='bosh')     # qosh suyagi
    A(ell((.245, .020, .044), (.10, .026, .018), -.16), k=.03, tag='bosh')       # burun suyagi
    A(ell((.450, .021, -.030), (.044, .030, .040), -.40), k=.014, tag='bosh')    # yuqori lab, ikkiga bo'lingan
    A(ell((.503, 0, -.034), (.034, .0050, .044)), k=.010, mode='s', tag='bosh')
    A(tube([(.10, 0, -.080, .040, .056), (.20, 0, -.086, .034, .050), (.30, 0, -.090, .026, .042), (.38, 0, -.095, .022, .036), (.435, 0, -.097, .021, .032)], n=12), k=.016, tag='bosh')        # pastki lab
    A(ell((.440, 0, -.095), (.028, .032, .022), .25), k=.012, tag='bosh')
    # og'iz chizig'i
    A(tube([(.225, .072, -.046, .0025, .018), (.27, .064, -.060, .0045, .024), (.33, .055, -.070, .0055, .026), (.40, .050, -.075, .0065, .030), (.48, .040, -.078, .009, .045)], n=8), k=.007, mode='s', tag='bosh')
    # burun teshigi (qiya yoriq)
    A(tube([(.402, .046, .010, .005, .010), (.425, .044, .008, .0085, .012), (.452, .032, -.006, .006, .010)], n=6), k=.006, mode='s', tag='bosh')
    A(tube([(.395, .040, .022, .008, .009), (.428, .038, .022, .011, .011), (.458, .028, .006, .009, .010)], n=6), k=.010, tag='bosh')
    # ko'z: chuqurcha, soqqa, og'ir ustki qovoq, pastki qovoq
    A(ell((.176, .092, .030), (.040, .024, .028), -.15), k=.020, mode='s', tag='bosh')
    A(ell((.172, .062, .034), (.0265, .0245, .0250)), k=.003, tag='koz')
    A(tube([(.140, .074, .030, .0075, .010), (.152, .080, .050, .0095, .013), (.172, .082, .0600, .0105, .015), (.193, .076, .052, .0085, .012), (.207, .066, .034, .006, .009)], n=12), k=.010, tag='qovoq')
    A(tube([(.140, .074, .028, .0065, .009), (.155, .079, .0125, .0065, .009), (.176, .078, .0085, .0065, .009), (.194, .073, .018, .006, .008), (.207, .066, .032, .0055, .008)], n=10), k=.010, tag='qovoq')
    # quloq
    E = lambda x, v, s: (x, s, v)
    A(tube([(-.012, .058, .062, .020, .018), (-.030, .080, .092, .026, .017), (-.046, .097, .124, .026, .014), (-.056, .106, .150, .014, .009), (-.060, .110, .162, .004, .004)], n=12), k=.012, tag='quloq')
    A(tube([(-.012, .090, .092, .010, .010), (-.026, .108, .122, .013, .012), (-.040, .115, .146, .006, .006)], n=8), k=.006, mode='s', tag='quloq')

def neck_at(t):
    P = np.asarray(NECK); x = np.linspace(0, 1, len(P))
    c = CubicSpline(x, P[:, :2]); q = c(t); d = c(t, 1); d = d / np.linalg.norm(d)
    r = PchipInterpolator(x, P[:, 2:])(t)
    return q, d, r

def wool(S):
    r_ = rng.uniform
    # soqol: yaxlit parda va undan osilgan har xil kattalikdagi tutamlar
    cur = []
    for t in np.linspace(.16, .985, 12):
        q, d, r = neck_at(t); nrm = np.array([d[1], -d[0]]); dn = np.interp(t, [.16, .4, .7, 1], [.075, .105, .070, .015])
        c = q + nrm * r[0] * .72 + np.array([-.02, -dn * .55]); cur.append((c[0], 0, c[1], np.interp(t, [.16, .4, .7, 1], [.085, .105, .070, .040]), np.interp(t, [.16, .5, 1], [.085, .060, .042])))
    S.add(*tube(cur, n=26), k=.05, tag='soqol')
    n = 17
    for row, (s0, s1, kk, off) in enumerate(((.045, .040, .72, .5), (.0, .0, 1.0, 0.))):
        for i in range(n):
            t = .17 + .80 * (i + off) / n + r_(-.012, .012)
            q, d, r = neck_at(t); nrm = np.array([d[1], -d[0]]); root = q + nrm * r[0] * .80 + np.array([-.01, -.03])
            big = 1.0 if i % 3 == 0 else r_(.62, .85)
            L = np.interp(t, [.17, .35, .55, .75, .9, 1.0], [.20, .31, .32, .27, .19, .10]) * big * kk
            w = np.interp(t, [.2, .5, 1], [.070, .062, .040]) * (.75 + .3 * big)
            dirv = np.array([nrm[0] * .30 - .22, nrm[1] * .30 - .9]); dirv /= np.linalg.norm(dirv)
            tip = root + nrm * r[0] * .15 + dirv * L
            lock(S, (root[0], s0 * r[1] / .11, root[1]), (tip[0] + r_(-.015, .015), s1 + r_(-.012, .012), tip[1]), w, bend=(nrm[0] * .045, .004, nrm[1] * .03), k=.032, flat=.62, tag='soqol')
    for i in range(11):
        t = .52 + .45 * i / 10; q, d, r = neck_at(t); nrm = np.array([d[1], -d[0]]); s0 = (.0, .045, .022)[i % 3]
        root = q + nrm * r[0] * .85; L = (.20 - .11 * i / 10) * r_(.85, 1.2)
        lock(S, (root[0], s0, root[1]), (root[0] + .050 * r_(.6, 1.2), s0 * .8, root[1] - L), .040, bend=(.030, 0, 0), k=.022, flat=.7, tag='soqol')
    # yol: bo'yin ustidagi qirra
    for i in range(15):
        t = .22 + .66 * i / 14; q, d, r = neck_at(t); nrm = -np.array([d[1], -d[0]])
        a = q + nrm * r[0] * .80; tip = a + nrm * .055 * r_(.8, 1.2) - d * .085
        lock(S, (a[0], .0, a[1]), (tip[0], r_(0, .02), tip[1]), .040, k=.025, tag='yol')
    S.add(*ell((1.195, 0, 2.005), (.060, .045, .060)), k=.03, tag='yol')      # ensa: tutamlar orasidagi yoriqni to'ldiradi
    # tepa sochi (kokil)
    for (x, v, s, tx, tv, ts, r0) in ((-.01, .085, .0, .050, .150, .0, .034), (.025, .088, .020, .110, .128, .022, .030), (.03, .090, .0, .135, .120, .0, .028), (-.03, .075, .025, -.055, .150, .030, .032),
                                      (-.03, .070, .0, -.085, .125, .0, .036), (.0, .085, .035, .035, .130, .055, .026), (-.05, .035, .030, -.115, .055, .035, .034)):
        a, b = H(x, v, s), H(tx, tv, ts); lock(S, a, b, r0, bend=(0, 0, .018), k=.018, tag='kokil')
    # yonoq/tomoq ostidagi jun
    for x, L in ((.0, .10), (.04, .115), (.08, .10), (.115, .07)):
        a = H(x, -.095, .018); lock(S, a, (a[0] - .02, .010, a[2] - L * r_(.9, 1.1)), .030, k=.018, tag='soqol')
    # old oyoq "shim"i: bilakdagi qalin jun
    S.add(*tube([(.355, .212, 1.10, .135, .100), (.362, .208, .97, .128, .100), (.375, .200, .86, .112, .092), (.385, .192, .775, .088, .078)], n=14), k=.04, tag='shim')
    for ring, (zc, n, rr, L, rad) in enumerate(((.86, 9, .80, .19, .040), (.95, 9, .95, .17, .044), (1.05, 8, .98, .16, .046))):
        for i in range(n):
            a = 2 * np.pi * (i + .5 * (ring % 2)) / n
            c = np.array([np.interp(zc, [.77, .97, 1.1], [.384, .362, .355]), np.interp(zc, [.77, 1.1], [.192, .212])])
            rf, rs = np.interp(zc, [.77, .86, .97, 1.1], [.088, .112, .128, .135]) * rr, np.interp(zc, [.77, .86, .97, 1.1], [.078, .092, .100, .100]) * rr
            p0 = np.array([c[0] + np.cos(a) * rf * .82, c[1] + np.sin(a) * rs * .82, zc])
            if p0[1] < .045: continue
            ll = L * r_(.8, 1.2); taper = .80 if ring == 0 else .98
            p1 = np.array([c[0] + np.cos(a) * rf * taper + .012, c[1] + np.sin(a) * rs * taper, zc - ll])
            lock(S, p0, p1, rad, bend=(np.cos(a) * .018, np.sin(a) * .018, 0), k=.018, tag='shim')
    # o'rkach uchidagi tutam: orqaga va yonga yotgan jun
    for cf, top in ((.300, 2.125), (-.488, 2.088)):
        for df, ds, tf, ts, tu, r0 in ((.03, .0, -.055, .010, .045, .048), (.06, .02, .005, .050, .015, .042), (-.02, .015, -.120, .030, .000, .046), (-.05, .03, -.120, .070, -.085, .042),
                                       (.03, .035, .040, .092, -.075, .042), (.09, .015, .140, .040, -.070, .042), (-.02, .04, -.030, .095, -.095, .042)):
            lock(S, (cf + df, ds, top - .055 - abs(df) * .5), (cf + tf, ts, top + tu), r0, bend=((tf - df) * .10, .012, .030), k=.030, tag='orkach')
    # o'rkach yonlariga tushgan jun bo'laklari
    for cf, top in ((.335, 2.02), (-.46, 1.98)):
        for lev, (dz, fl, sl) in enumerate(((0, .13, .085), (-.13, .19, .13), (-.27, .24, .172))):
            m = 6 + lev * 2
            for i in range(m):
                a = np.pi * (i + .5 * (lev % 2)) / (m - 1) if lev % 2 == 0 else np.pi * (i + .5) / m
                p0 = np.array([cf + np.cos(a) * fl * .93, max(np.sin(a), .0) * sl * .90, top + dz])
                out = np.array([np.cos(a), max(np.sin(a), 0)])
                p1 = p0 + np.array([out[0] * .055, out[1] * .050, -.15 * r_(.85, 1.2)])
                lock(S, p0, p1, .036, bend=(out[0] * .012, out[1] * .012, 0), k=.03, tag='orkach')
    # dum popugi
    for i in range(6):
        a = 2 * np.pi * i / 6; c, s = np.cos(a), np.sin(a)
        if s < -.1: continue
        z0 = 1.0 - .035 * (i % 3)
        lock(S, (-.912 + c * .010, max(s, 0) * .012, z0), (-.90 + c * .026, max(s, 0) * .022, .80 + r_(-.03, .05)), .026, bend=(c * .010, max(s, 0) * .010, 0), k=.012, tag='dum')
    lock(S, (-.91, 0, .98), (-.895, 0, .755), .026, k=.012, tag='dum')
    # qorin osti va son yunglari: mayda
    for f, z, s, L in ((.60, 1.06, .05, .13), (.54, 1.0, .09, .13), (.66, 1.14, .03, .14), (.56, 1.0, .0, .14), (.64, 1.08, .0, .15), (.70, 1.18, 0, .14)):
        lock(S, (f, s, z), (f - .01, s * .8, z - L * r_(.9, 1.1)), .055, k=.03, tag='soqol')

def wool_amount(p):
    """0..1: joyda uzun jun qanchalik ko'p (rang va relyef uchun)"""
    f, s, u = p[:, 0], np.abs(p[:, 1]), p[:, 2]
    st = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1)
    body = st(.98, 1.25, u) * .75
    hump = st(1.72, 1.95, u) * (f < .9)
    P = np.asarray(NECK); x = np.linspace(0, 1, 160); C = CubicSpline(np.linspace(0, 1, len(P)), P[:, :2]); q = C(x); d = C(x, 1); d /= np.linalg.norm(d, axis=1)[:, None]
    # bo'yin old tomoni (soqol)
    j = np.concatenate([((f[i:i + 100000, None] - q[:, 0]) ** 2 + (u[i:i + 100000, None] - q[:, 1]) ** 2).argmin(1) for i in range(0, len(f), 100000)])
    side = (f - q[j, 0]) * d[j, 1] - (u - q[j, 1]) * d[j, 0]
    rr = np.interp(x[j], np.linspace(0, 1, len(P)), P[:, 2])
    beard = st(.25, 1.0, side / rr) * (f > .55) * (j > 24)
    mane = st(.55, 1.05, -side / rr) * (f > .62) * (j > 32)
    shim = st(.60, .72, u) * (1 - st(1.05, 1.25, u)) * (f > .15) * (f < .58)
    hl = head_local(p); h = st(-.06, .03, hl[:, 0]) * (hl[:, 2] > -.35) * (f > 1.15)
    crown = (hl[:, 2] > .085) * (hl[:, 0] < .10) * (hl[:, 0] > -.12) * (s < .06) * 1.0
    face = st(.02, .10, hl[:, 0]) * (hl[:, 2] > -.13) * (f > 1.25)
    legs = 1 - st(.55, .80, u)
    w = np.maximum.reduce([body, hump, beard, mane, shim, crown])
    w = w * (1 - np.clip(face - crown, 0, 1))
    w = np.where((u < .60) & (f > -.8), 0, w)
    hind = (f < -.28) & (u < 1.1) & (f > -.82); w = np.where(hind, np.minimum(w, .25 * st(.75, 1.0, u)), w)
    return w, dict(hump=hump, beard=beard, mane=mane, shim=shim, crown=crown, face=face, side=side / rr, tn=x[j])

def relief(p, w=None):
    """jun relyefi: pastga cho'zilgan tutamlar"""
    if w is None: w = wool_amount(p)[0]
    q = p.copy(); q[:, 1] = np.abs(q[:, 1])
    wob = noise(q, 5, 3) * .02
    q2 = q + np.stack([wob, wob, 0 * wob], 1)
    big = noise(q2 + [0, 0, 0], (17, 17, 4.5), 1); med = noise(q2, (38, 38, 9), 2)
    return w * (.0075 * np.tanh(big) + .0035 * med)
