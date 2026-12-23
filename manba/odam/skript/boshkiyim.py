"""Salla, qalpoq, ro'mol, dubulg'a, yuz ro'moli, soqol, soch o'rimi, sopol/temir buyumlar."""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import ndimage as nd

import skelet as sk
import tor
from raster import uchburchak
from tor import Tor, burma, egri, nuqta_vazn, shovqin, tana_vazn, zich, zina

ZC = 0.026  # bosh o'qi


def yy(sm):
    """Andoza yuzdagi balandlik (sm) -> skelet fazosi."""
    return (sm * 0.01 - 0.72) * 1.075 + 1.570


class BoshShakl:
    """Bosh yuzasigacha masofa (burchak va balandlik bo'yicha)."""

    def __init__(self, B):
        F = uchburchak([B["F"][i] for i in np.concatenate([B["bosh"], B["boyin"]])])
        self.t = BVHTree.FromPolygons([Vector(p) for p in B["P"]], F.tolist())

    def r(self, fi, y, zc=ZC):
        """Tashqaridan ichkariga nur: eng tashqi yuza."""
        fi, y = np.broadcast_arrays(np.asarray(fi, float), np.asarray(y, float))
        o = np.zeros(fi.shape)
        for i in np.ndindex(fi.shape):
            d = Vector((np.sin(np.radians(fi[i])), 0, np.cos(np.radians(fi[i]))))
            q = self.t.ray_cast(Vector((0, y[i], zc)) + d * 0.4, -d)
            o[i] = 0.4 - q[3] if q[0] is not None else np.nan
        m = np.isnan(o)
        if m.any() and not m.all():
            j = nd.distance_transform_edt(m, return_distances=False, return_indices=True)
            o = o[tuple(j)]
        return o


def yonalt(T, C):
    return (T.N0 * (T.S - C)).sum(2).mean() < 0


def yasa(nom, S, h, C, **k):
    T = Tor(nom, S, h, **k)
    if yonalt(T, C):
        T = Tor(nom, S, h, teskari=True, **k)
    return T


def bosh_v(P, uv=None):
    return nuqta_vazn(len(P), Head=1.0)


def bosh_boyin_v(P, uv=None, a=1.44, b=1.575):
    """Boshdan yelkaga tushgan mato."""
    t = zina(a + 0.05, b, P[:, 1])
    W = tana_vazn(P)
    m = zina(a - 0.02, a + 0.07, P[:, 1]) * 0.7
    W *= (1 - m)[:, None]
    W[:, sk.IDX["Neck"]] += m
    W *= (1 - t)[:, None]
    W[:, sk.IDX["Head"]] += t
    return W


@zich
def salla(kattalik=1.0, H=170, W=420, old=81.0, orqa=76.8, soni=8, urug=51, balandlik=1.0, qator=8, ustun=23, burilish=0.020):
    """Salla: boshga ketma-ket o'ralgan mato bo'laklari, old tomonda kesishadi. idx: qaysi qavat ustida."""
    fi = np.linspace(0, 360, W) + 180
    f = np.radians(fi)
    v = np.linspace(0, 1, H)
    k = kattalik
    prof_r = egri(v, (0, -0.006), (0.10, 0.012 * k), (0.32, 0.040 * k), (0.55, 0.040 * k), (0.78, 0.008), (0.92, -0.026), (1, -0.052))
    prof_y = egri(v, (0, 0.004), (0.10, 0.0), (0.32, 0.034), (0.55, 0.074), (0.78, 0.106), (0.92, 0.116), (1, 0.110)) * balandlik * (0.55 + 0.45 * k)
    yr = (yy(old) + yy(orqa)) / 2 + (yy(old) - yy(orqa)) / 2 * np.cos(f)
    ax, az = 0.081 + prof_r[:, None], 0.121 + prof_r[:, None]
    S = np.stack([ax * np.sin(f)[None], yr[None] * np.ones((H, 1)) + prof_y[:, None], ZC + az * np.cos(f)[None]], 2)
    L = np.r_[0, np.cumsum(np.hypot(np.diff(prof_r), np.diff(prof_y)))]
    L = L[:, None] * np.ones((1, W))
    U = L.max()
    h, idx = np.zeros((H, W)), np.zeros((H, W), int)
    ichki = np.zeros((H, W))
    rg = np.random.default_rng(urug)
    for i in range(soni):
        o = U * (0.86 - 0.80 * i / (soni - 1)) if i % 2 == 0 else U * (0.80 - 0.74 * i / (soni - 1))
        en = U * rg.uniform(0.13, 0.17)
        yon = 1 if i % 2 else -1
        c = o + burilish * k * yon * np.sin(f) + 0.007 * k * np.cos(2 * f + rg.uniform(0, 6)) * rg.uniform(0.3, 1)
        d = (L - c[None]) / en
        m = np.abs(d) < 1
        # bo'lak ichidagi mayda taxlamlar bo'lak bo'ylab ketadi
        w = 0.35 * np.sin(3 * f + i) + 0.25 * np.sin(7 * f + 2 * i)
        t = np.abs(np.sin((d * 2.6 + w[None] * 0.7 + i) * np.pi / 1.0)) ** 0.7
        q = 0.0105 * k * np.sqrt(np.clip(1 - d ** 2, 0, 1)) + 0.0028 * t
        h[m], idx[m], ichki[m] = q[m] + 0.0008 * i, i + 1, d[m]
    h = nd.gaussian_filter(h, (0.9 * tor.ZICH ** 1.4, 1.2 * tor.ZICH), mode=("nearest", "wrap"))
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = 1.70, ZC
    T = yasa("salla", S, h, C, davriy=True, qator=np.r_[0, 0.07, np.linspace(0.18, 1, qator - 2)], ustun=np.linspace(0, 1, ustun), vazn=bosh_v)
    T.idx, T.ichki, T.fi, T.v = idx, ichki, np.repeat(fi[None], H, 0), np.repeat(v[:, None], W, 1)
    return T


@zich
def qalpoq(y0=1.745, r=0.074, bal=0.055, H=60, W=160, uchli=0.0, tilim=8, qator=4, ustun=13, z=ZC, old_orqa=1.28):
    """Salla ichidan ko'rinib turgan qalpoq (kuloh) tepasi yoki alohida do'ppi."""
    f = np.linspace(0, 2 * np.pi, W) + np.pi
    v = np.linspace(0, 1, H)
    rr = r * np.sqrt(np.clip(1 - v ** (2 - uchli), 0, 1))
    S = np.stack([rr[:, None] * np.sin(f)[None], (y0 + bal * v)[:, None] * np.ones((1, W)), z + old_orqa * rr[:, None] * np.cos(f)[None]], 2)
    g = np.abs(np.sin(f * tilim / 2))[None] ** 0.5
    h = 0.0030 * g * np.clip(1 - v, 0.15, 1)[:, None]
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = y0 - 0.03, z
    T = yasa("qalpoq", S, h, C, davriy=True, qator=np.linspace(0, 1, qator), ustun=np.linspace(0, 1, ustun), vazn=bosh_v)
    T.f, T.v = np.repeat(np.degrees(f)[None], H, 0), np.repeat(v[:, None], W, 1)
    return T


@zich
def dumcha(fi=205, uzun=0.30, y0=1.66, en=0.06, H=110, W=40, urug=61, qator=6, ustun=3):
    """Sallaning orqaga tashlangan uchi (pesh)."""
    v = np.linspace(0, 1, H)
    y = y0 - v * uzun
    s, c = np.sin(np.radians(fi)), np.cos(np.radians(fi))
    r = egri(y, (1.30, 0.172), (1.38, 0.160), (1.44, 0.135), (1.50, 0.112), (1.56, 0.118), (1.62, 0.140), (1.68, 0.146), (1.75, 0.13))
    w = en * (0.55 + 0.45 * zina(0, 0.4, v))
    u = np.linspace(-0.5, 0.5, W)
    t = np.array([c, 0, -s])
    S = np.stack([r * s, y, ZC * zina(1.45, 1.6, y) + r * c], 1)[:, None] + (w[:, None] * u[None])[..., None] * t
    h = 0.005 * burma(shovqin(H, W, H * 0.4, W * 0.08, urug))
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = S[..., 1], ZC
    T = yasa("salla_uchi", S, h, C, qator=np.linspace(0, 1, qator), ustun=np.linspace(0, 1, ustun), vazn=lambda P, uv: bosh_boyin_v(P))
    T.v = np.repeat(v[:, None], W, 1)
    return T


@zich
def soqol(bs, uzun=0.16, H=150, W=220, urug=71, qalin=0.016, keng=70, qator=9, ustun=13, uchli=1.4, tepa=((0, 68.9), (22, 69.6), (40, 70.2), (58, 73.0), (72, 76.5))):
    """Osilgan soqol: jag' bo'ylab boshlanadi, uchi ingichkalashadi, orqasi tomoqqa qaytadi."""
    fi = np.linspace(-keng, keng, W)
    yt = np.array([yy(x) for x in egri(np.abs(fi), *tepa)])
    r = np.random.default_rng(urug)
    tish = nd.gaussian_filter1d(r.normal(size=W), 2.2) * 2.0
    L = uzun * np.cos(np.radians(fi / keng * 90)) ** uchli
    yj = yy(66.2) + (yt - yy(68.9)) * 0.55  # jag' cheti
    yp = yj - L - 0.012 * tish * (L / uzun)
    zz = ZC + 0.012
    rt, rj = bs.r(fi, yt, zz), bs.r(fi, np.maximum(yj, yy(66.4)), zz)
    rt, rj = (nd.gaussian_filter1d(a, 6) for a in (rt, rj))
    vq = np.array([0, 0.12, 0.34, 0.62, 0.86, 1.0])
    ki = np.cos(np.radians(fi / keng * 90))
    R = np.stack([rt + 0.0005, rt + qalin * 0.55 * (0.15 + 0.85 * ki), rj + qalin * (0.12 + 0.88 * ki), rj * (1 - 0.10 * ki) + qalin * 0.6 * ki, rj * (1 - 0.30 * ki), rj * (0.52 + 0.3 * (1 - ki))])
    Y = np.stack([yt, yt * 0.72 + yj * 0.28, yj, yj * 0.45 + yp * 0.55, yp, yj * 0.75 + yp * 0.25 - 0.004])
    v = np.linspace(0, 1, H)
    from scipy.interpolate import PchipInterpolator
    rr, y = PchipInterpolator(vq, R)(v), PchipInterpolator(vq, Y)(v)
    f = np.radians(fi)[None]
    tor_ = 1 - 0.42 * zina(0.34, 0.9, v)[:, None]  # pastda yig'iladi
    S = np.stack([rr * np.sin(f * 1.0) * tor_, y, zz + rr * np.cos(f)], 2)
    b = burma(shovqin(H, W, H * 0.30, W * 0.010, urug + 1, False, 0.05)) + 0.8 * burma(shovqin(H, W, H * 0.4, W * 0.03, urug + 2))
    h = 0.0036 * b * zina(0.0, 0.2, v)[:, None] * zina(1.0, 0.8, v)[:, None]
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = y, zz - 0.02
    T = yasa("soqol", S, h, C, qator=np.interp(np.linspace(0, 1, qator), np.linspace(0, 1, 9), [0, 0.1, 0.22, 0.36, 0.5, 0.64, 0.78, 0.88, 1]), ustun=np.linspace(0, 1, ustun), vazn=bosh_v)
    T.v, T.fi = np.repeat(v[:, None], W, 1), np.repeat(fi[None], H, 0)
    return T


@zich
def yuz_romol(bs, H=170, W=320, urug=81, qator=9, ustun=19):
    """Qaroqchining yuzini burnigacha yopgan ro'mol."""
    fi = np.linspace(0, 360, W) + 180
    f = np.radians(fi)
    k = (1 + np.cos(f)) / 2
    yt = yy(72.8) + (yy(75.0) - yy(72.8)) * k ** 2.5
    yb = 1.432 + 0.012 * (1 - k) - 0.030 * k ** 4
    v = np.linspace(0, 1, H)[:, None]
    y = yt[None] * (1 - v) + yb[None] * v
    r = bs.r(fi[::4], np.maximum(y[::5, ::4], 1.46))
    r = np.stack([nd.zoom(r[i], W / r.shape[1], order=1)[:W] for i in range(r.shape[0])])
    r = np.stack([np.interp(v[:, 0], v[::5, 0], r[:, j]) for j in range(W)], 1)
    r = nd.gaussian_filter(nd.maximum_filter(r, (9, 13), mode=("nearest", "wrap")), (5, 6), mode=("nearest", "wrap"))
    osil = np.maximum.accumulate(r, 0) * 0.55 + r * 0.45
    r = r * (1 - zina(0.35, 0.6, v)) + osil * zina(0.35, 0.6, v)
    r = r + 0.007 * np.exp(-((fi - 360) / 16) ** 2) * np.exp(-((v - 0.12) / 0.13) ** 2)
    r = r + 0.010 + 0.022 * np.exp(-((v - 0.82) / 0.13) ** 2) - 0.004 * (v < 0.02)
    S = np.stack([r * np.sin(f)[None], y, ZC + r * np.cos(f)[None]], 2)
    S[..., 2] -= zina(0.55, 1, v) * 0.018
    q = shovqin(H, W, H * 0.030, W * 0.10, urug, True, 0.12) + 0.6 * shovqin(H, W, H * 0.05, W * 0.05, urug + 1, True, -0.3)
    h = 0.0050 * burma(q) * zina(0.02, 0.35, v)
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = y, ZC
    T = yasa("yuz_romol", S, h, C, davriy=True, qator=np.linspace(0, 1, qator), ustun=np.linspace(0, 1, ustun), vazn=lambda P, uv: bosh_boyin_v(P, a=1.42, b=1.54))
    T.v = np.repeat(v, W, 1)
    return T


YOY = np.array([  # tepa y, tepa z, yon x, yon y, yon z, past x, past y, past z
    [1.6900, 0.1330, 0.0850, 1.600, 0.0800, 0.050, 1.480, 0.075],
    [1.7080, 0.1240, 0.0930, 1.600, 0.0720, 0.078, 1.460, 0.080],
    [1.7520, 0.0450, 0.1010, 1.600, 0.0220, 0.122, 1.440, 0.082],
    [1.7340, -0.058, 0.0990, 1.590, -0.045, 0.170, 1.432, 0.052],
    [1.6550, -0.112, 0.0900, 1.560, -0.088, 0.196, 1.402, -0.005],
    [1.5500, -0.126, 0.0950, 1.505, -0.112, 0.196, 1.362, -0.070],
    [1.4200, -0.157, 0.1050, 1.402, -0.152, 0.176, 1.290, -0.140],
    [1.2300, -0.170, 0.0950, 1.225, -0.168, 0.145, 1.175, -0.158]])


@zich
def romol(H=260, W=300, urug=91, qator=13, ustun=19, jad=YOY):
    """Ayol ro'moli: yuzni o'rab, orqaga va yelkaga tushadi."""
    k = np.linspace(0, len(jad) - 1, H)
    J = np.stack([egri(k, *zip(range(len(jad)), jad[:, c])) for c in range(8)], 1)
    w = np.linspace(-1, 1, W)
    a = np.clip(np.abs(w) / 0.55, 0, 1) * np.pi / 2
    d = np.clip((np.abs(w) - 0.55) / 0.45, 0, 1)
    d = d * (1 + 0.0 * d)
    sg = np.sign(w)
    ty, tz, sx, sy, sz, px, py, pz = (J[:, c][:, None] for c in range(8))
    X = sg[None] * (sx * np.sin(a)[None] ** 0.9 * (1 - d[None]) + d[None] * px + 0.0)
    Y = np.where(d[None] > 0, sy + (py - sy) * d[None], sy + (ty - sy) * np.cos(a)[None] ** 0.9)
    e = np.sin(a)[None] ** 2
    Z = np.where(d[None] > 0, sz + (pz - sz) * d[None], tz + (sz - tz) * e)
    S = np.stack([X, Y, Z], 2)
    for c in range(3):
        S[..., c] = nd.gaussian_filter(S[..., c], (3, 6), mode="nearest")
    v = np.linspace(0, 1, H)[:, None]
    # burmalar yoy bo'ylab (yuz atrofida) va orqada pastga
    q1 = burma(shovqin(H, W, H * 0.020, W * 0.22, urug, False, 0.10))
    q2 = burma(shovqin(H, W, H * 0.35, W * 0.022, urug + 1))
    o = zina(0.45, 0.75, v)
    h = 0.0042 * q1 * (1 - o) * (0.4 + 0.6 * np.abs(w)[None]) + 0.0075 * q2 * o
    h = h + 0.004 * np.exp(-((v - 0.03) / 0.03) ** 2)
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = np.minimum(S[..., 1], 1.62) - 0.05, ZC - 0.02
    T = yasa("romol", S, h, C, qator=np.r_[0, 0.05, 0.13, np.linspace(0.22, 1, qator - 3)], ustun=np.linspace(0, 1, ustun), vazn=lambda P, uv: bosh_boyin_v(P))
    T.v, T.w = np.repeat(v, W, 1), np.repeat(w[None], H, 0)
    return T


@zich
def romol_oldi(H=90, W=220, urug=95, qator=6, ustun=13):
    """Ro'molning iyak ostidan aylanib o'tgan bo'lagi."""
    u = np.linspace(-1, 1, W)[None]
    v = np.linspace(0, 1, H)[:, None]
    k = 1 - u ** 2
    x = u * (0.092 + 0.050 * v)
    y = 1.505 - 0.036 * k - v * (0.055 + 0.075 * k)
    z = -0.004 + 0.082 * np.sqrt(np.clip(k, 0, 1)) + v * 0.052 * k ** 0.6 + 0.020 * np.sin(np.pi * v) * k
    S = np.stack([x * np.ones_like(v), y, z], 2)
    q = shovqin(H, W, H * 0.055, W * 0.5, urug)
    h = 0.0065 * burma(q) * (0.4 + 0.6 * k)
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = y, -0.05
    T = yasa("romol_oldi", S, h, C, qator=np.linspace(0, 1, qator), ustun=np.linspace(0, 1, ustun), vazn=lambda P, uv: bosh_boyin_v(P, a=1.40, b=1.56))
    T.v = np.repeat(v, W, 1)
    return T


def naycha(nom, yol, r, H=160, W=64, qator=10, ustun=7, h=None, vazn=None, tekis=(1, 1), yon=(1, 0, 0), zichla=True):
    """Yo'l bo'ylab naycha (o'rim, dasta, qin, qilich...). r: radius (n,) yoki son."""
    if zichla:
        H, W = H * tor.ZICH, W * tor.ZICH
    if np.ndim(r):
        r = np.interp(np.linspace(0, 1, H), np.linspace(0, 1, len(r)), r)
    yol = np.array(yol, float)
    k = np.linspace(0, len(yol) - 1, H)
    Y = np.stack([egri(k, *zip(range(len(yol)), yol[:, c])) for c in range(3)], 1)
    t = np.gradient(Y, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    e1 = np.array(yon, float) - (t @ np.array(yon, float))[:, None] * t
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    e2 = np.cross(t, e1)
    a = np.linspace(0, 2 * np.pi, W)
    rr = np.broadcast_to(np.asarray(r, float), (H,))[:, None, None]
    S = Y[:, None] + rr * (np.cos(a)[None, :, None] * e1[:, None] * tekis[0] + np.sin(a)[None, :, None] * e2[:, None] * tekis[1])
    T = yasa(nom, S, np.zeros((H, W)) if h is None else h, Y[:, None] * np.ones((1, W, 1)), davriy=True, qator=np.linspace(0, 1, qator), ustun=np.linspace(0, 1, ustun), vazn=vazn)
    T.v, T.a = np.repeat(np.linspace(0, 1, H)[:, None], W, 1), np.repeat(a[None], H, 0)
    return T


@zich
def orim(x=0.075, uzun=0.46, y0=1.50, H=260, W=60, qator=14, ustun=6, boshi=()):
    """Soch o'rimi, ko'krak oldidan tushadi."""
    y1 = y0 - uzun
    yol = [*boshi, (x * 0.95, y0, 0.055), (x * 1.05, 1.42, 0.112), (x * 1.0, 1.32, 0.150), (x * 0.95, 1.20, 0.168), (x * 0.95, 1.10, 0.160), (x, y1, 0.158)]
    v = np.linspace(0, 1, H)[:, None]
    a = np.linspace(0, 2 * np.pi, W)[None]
    n = 11
    h = 0.0045 * np.maximum(np.abs(np.sin(np.pi * n * v + a / 2)), np.abs(np.sin(np.pi * n * v - a / 2 + 0.5 * np.pi))) - 0.003
    r = 0.0135 * (1 - 0.35 * v[:, 0]) * np.where(v[:, 0] > 0.97, 0.3, 1)

    def vz(P, uv):
        return tana_vazn(P, False) if not boshi else bosh_boyin_v(P, a=1.44, b=1.55)

    T = naycha("orim", yol, r, H, W, qator, ustun, h, vz, (1.1, 0.8), zichla=False)
    T.juft = True
    return T


@zich
def dubulga(H=150, W=256, old=80.4, orqa=77.0, qator=9, ustun=17):
    """Temuriylar davri konussimon dubulg'asi."""
    f = np.linspace(0, 2 * np.pi, W) + np.pi
    v = np.linspace(0, 1, H)
    r = egri(v, (0, 1.03), (0.10, 1.04), (0.28, 0.99), (0.46, 0.84), (0.62, 0.58), (0.75, 0.30), (0.84, 0.10), (0.90, 0.07), (1, 0.012))
    y = egri(v, (0, -0.004), (0.10, 0.022), (0.28, 0.062), (0.46, 0.100), (0.62, 0.132), (0.75, 0.158), (0.84, 0.182), (0.90, 0.205), (1, 0.245))
    yr = (yy(old) + yy(orqa)) / 2 + (yy(old) - yy(orqa)) / 2 * np.cos(f)
    S = np.stack([0.090 * r[:, None] * np.sin(f)[None], yr[None] + y[:, None], ZC + 0.130 * r[:, None] * np.cos(f)[None]], 2)
    h = 0.0035 * np.abs(np.sin(f * 9))[None] ** 0.6 * (zina(0.14, 0.2, v) * zina(0.80, 0.7, v))[:, None] + 0.004 * zina(0.14, 0.12, v)[:, None]
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = 1.68, ZC
    T = yasa("dubulga", S, h, C, davriy=True, qator=np.interp([0, 0.1, 0.14, 0.28, 0.46, 0.62, 0.75, 0.86, 1], v, v) if qator == 9 else np.linspace(0, 1, qator), ustun=np.linspace(0, 1, ustun), vazn=bosh_v)
    T.v, T.f = np.repeat(v[:, None], W, 1), np.repeat(np.degrees(f)[None], H, 0)
    return T


@zich
def zirh_parda(H=130, W=320, qator=6, ustun=17):
    """Dubulg'adan yelkaga tushgan zanjir to'r (oldi ochiq)."""
    fi = np.linspace(52, 308, W)
    f = np.radians(fi)[None]
    v = np.linspace(0, 1, H)[:, None]
    yr = (yy(80.4) + yy(77)) / 2 + (yy(80.4) - yy(77)) / 2 * np.cos(f)
    y = yr * (1 - v) + (1.440 - 0.012 * np.cos(f)) * v
    ax = egri(v[:, 0], (0, 0.090), (0.35, 0.098), (0.7, 0.112), (1, 0.150))[:, None]
    az = egri(v[:, 0], (0, 0.130), (0.35, 0.126), (0.7, 0.118), (1, 0.135))[:, None]
    S = np.stack([ax * np.sin(f), y, (ZC - 0.012 * v) + az * np.cos(f)], 2)
    h = 0.006 * burma(shovqin(H, W, H * 0.5, W * 0.03, 7)) * v
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = y, ZC
    T = yasa("zirh_parda", S, h, C, qator=np.linspace(0, 1, qator), ustun=np.linspace(0, 1, ustun), vazn=lambda P, uv: bosh_boyin_v(P))
    T.v = np.repeat(v, W, 1)
    return T
