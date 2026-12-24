"""Karvon: ot shakli, qorabayir turi (SDF, ya'ni masofa funksiyasi).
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

