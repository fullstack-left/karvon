"""Kiyim to'ri: har qism - silliq to'rtburchak "mato" (qator x ustun). Bir xil to'rdan kam uchburchakli shakl va
teksturadagi burma soyasi chiqadi, shuning uchun naqsh va burma shaklga aniq tushadi."""
import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator

import skelet as sk


ZICH = 1  # 1 = telefon, 2 = desktop (_hd): to'r va naqsh ikki barobar zich


def zich(f):
    """Bichim funksiyasining H va W (qator, ustun piksellari) ni ZICH ga ko'paytiradi."""
    import functools
    import inspect
    s = inspect.signature(f).parameters

    @functools.wraps(f)
    def g(*a, **k):
        for n in ("H", "W"):
            if n in s:
                k[n] = int((k[n] if n in k else s[n].default) * ZICH)
        return f(*a, **k)
    return g


def egri(x, *nuq):
    """Nuqtalardan silliq o'tuvchi egri: egri(x, (x0,y0), (x1,y1), ...)."""
    n = np.array(sorted(nuq), float)
    if len(n) == 1:
        return np.full(np.shape(x), n[0, 1])
    return PchipInterpolator(n[:, 0], n[:, 1])(np.clip(x, n[0, 0], n[-1, 0]))


def zina(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def shovqin(h, w, sv, su, urug, davriy=False, qiya=0.0):
    """Cho'zilgan silliq shovqin (o'rtacha 0, tarqoqlik 1). sv, su: piksel; qiya: diagonal siljish."""
    r = np.random.default_rng(urug).normal(size=(h, w))
    r = nd.gaussian_filter(r, (sv, su), mode=("reflect", "wrap" if davriy else "reflect"))
    if qiya:
        y, x = np.mgrid[0:h, 0:w].astype(float)
        r = nd.map_coordinates(r, [y, x + y * qiya], order=1, mode="grid-wrap")
    return (r - r.mean()) / (r.std() + 1e-9)


def burma(x):
    """Shovqindan mato burmasi: do'mboqlar keng va yumaloq, orasidagi chuqur torroq."""
    a = np.sqrt(np.clip(x, -3, 3) ** 2 + 0.05)
    return 2.0 * (1 - np.exp(-1.15 * a)) - 1.0


def tnormal(P, davriy=False):
    if davriy:
        q = np.concatenate([P[:, -2:-1], P, P[:, 1:2]], 1)
        du = (q[:, 2:] - q[:, :-2])
    else:
        du = np.gradient(P, axis=1)
    dv = np.gradient(P, axis=0)
    n = np.cross(dv, du)
    l = np.linalg.norm(n, axis=2, keepdims=True)
    yom = l[..., 0] < 1e-10
    n = n / np.maximum(l, 1e-12)
    if yom.any() and not yom.all():
        i = nd.distance_transform_edt(yom, return_distances=False, return_indices=True)
        n = n[tuple(i)]
    return n


def tangens4(N, du, dyuq):
    """Tangent (n,4): X = u bo'ylab, w = bitangent rasm tepasiga qarasin."""
    T = du - N * (du * N).sum(1, keepdims=True)
    l = np.linalg.norm(T, axis=1, keepdims=True)
    yo = l[:, 0] < 1e-9
    T = T / np.maximum(l, 1e-12)
    if yo.any():
        e = np.cross(N[yo], [0.0, 1.0, 0.0]) + 1e-6
        T[yo] = e / np.linalg.norm(e, axis=1, keepdims=True)
    w = np.where((np.cross(N, T) * dyuq).sum(1) < 0, -1.0, 1.0)
    return np.c_[T, w]


def teginma(n, n0, t0, w):
    """Obyekt fazosidagi n ni (n0, t0, w) asosiga o'tkazadi."""
    nr = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
    n0 = nr(n0)
    t0 = nr(t0 - n0 * (t0 * n0).sum(-1, keepdims=True))
    b0 = np.cross(n0, t0) * (w if np.isscalar(w) else w[..., None])
    r = np.stack([(n * t0).sum(-1), (n * b0).sum(-1), np.maximum((n * n0).sum(-1), 0.25)], -1)
    return nr(r)


class Tor:
    """Bir mato bo'lagi. S: asosiy shakl (H,W,3), h: burma balandligi (H,W) metr."""

    def __init__(self, nom, S, h=None, davriy=False, teskari=False, qator=None, ustun=None, vazn=None, rang=None, juft=False, aks=False, silliq=2.0):
        self.nom, self.davriy, self.vazn, self.juft = nom, davriy, vazn, juft
        H, W = S.shape[:2]
        n = tnormal(S, davriy)
        self.belgi = -1.0 if teskari else 1.0
        n = n * self.belgi
        self.h = np.zeros((H, W)) if h is None else h
        self.S, self.P = S, S + n * self.h[..., None]
        self.N0 = n
        self.N = tnormal(self.P, davriy) * self.belgi
        self.qator = np.unique(np.round(np.asarray(qator) * (H - 1)).astype(int))
        self.ustun = np.unique(np.round(np.asarray(ustun) * (W - 1)).astype(int))
        self.rang = rang  # (H,W,3) 0..1, soya qo'shilmagan
        self.H, self.W = H, W
        self.silliq = silliq
        # mato bo'ylab masofa (metr)
        self.cu = np.cumsum(np.linalg.norm(np.diff(S, axis=1, prepend=S[:, :1]), axis=2), 1)
        self.cv = np.cumsum(np.linalg.norm(np.diff(S, axis=0, prepend=S[:1]), axis=2), 0)

    def tugun(self):
        """Tanlangan qator va ustunlar (HD da oraliqlar bo'linadi)."""
        q, u = self.qator, self.ustun
        if ZICH > 1:
            b = lambda a, k: np.unique(np.round(np.interp(np.linspace(0, len(a) - 1, int(round((len(a) - 1) * k)) + 1), range(len(a)), a)).astype(int))
            q, u = b(q, 2), b(u, 1.5)
        return q, u

    def past(self, tangens=False):
        """Kam uchburchakli to'r: P, N, uv (0..1), F [, T (n,4)]."""
        qator, ustun = self.tugun()
        sil = 90 if ZICH == 1 else 170
        Pq = np.stack([nd.gaussian_filter(self.P[..., k], (self.H / sil, self.W / sil), mode=("nearest", "wrap" if self.davriy else "nearest")) for k in range(3)], 2)
        Pq[0], Pq[-1] = self.P[0], self.P[-1]
        if not self.davriy:
            Pq[:, 0], Pq[:, -1] = self.P[:, 0], self.P[:, -1]
        else:
            Pq[:, -1] = Pq[:, 0]
        Nq = tnormal(Pq, self.davriy) * self.belgi
        i, j = np.meshgrid(qator, ustun, indexing="ij")
        P, N = Pq[i, j].reshape(-1, 3), Nq[i, j].reshape(-1, 3)
        uv = np.stack([j / (self.W - 1), i / (self.H - 1)], 2).reshape(-1, 2)
        a, b = len(qator), len(ustun)
        q = np.arange(a * b).reshape(a, b)
        F = np.concatenate([np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:]], 2).reshape(-1, 3), np.stack([q[:-1, :-1], q[1:, 1:], q[:-1, 1:]], 2).reshape(-1, 3)])
        if self.belgi < 0:
            F = F[:, ::-1]
        a_ = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)
        if not tangens:
            return P, N, uv, F[a_ > 1e-8]
        if self.davriy:
            e = np.concatenate([Pq[:, -2:-1], Pq, Pq[:, 1:2]], 1)
            du = e[:, 2:] - e[:, :-2]
        else:
            du = np.gradient(Pq, axis=1)
        du, dv = du[i, j].reshape(-1, 3), np.gradient(Pq, axis=0)[i, j].reshape(-1, 3)
        return P, N, uv, F[a_ > 1e-8], tangens4(N, du, -dv)

    def normal_rasm(self, mikro=None):
        """Teginma fazodagi normal (H,W,3): zich burma va to'qima, kam uchburchakli shaklga nisbatan."""
        P, N, uv, _, T = self.past(True)
        q, u = self.tugun()
        a, b = len(q), len(u)

        def yoy(x):
            x = x.reshape(a, b, -1)
            r = np.stack([np.interp(np.arange(self.H), q, x[:, j, k]) for j in range(b) for k in range(x.shape[2])], 1).reshape(self.H, b, -1)
            r = np.stack([np.stack([np.interp(np.arange(self.W), u, r[i, :, k]) for k in range(x.shape[2])], 1) for i in range(self.H)])
            return r

        n0, t0 = yoy(N), yoy(T[:, :3])
        w = np.sign(np.median(T[:, 3]))
        n = self.N if mikro is None else tnormal(self.P + self.N0 * mikro[..., None], self.davriy) * self.belgi
        return teginma(n, n0, t0, w)

    def soya(self, kuch=1.0):
        """Burmaning qo'lda bo'yalgandek soyasi: yuqoridan yumshoq yorug'lik + chuqurlik."""
        g = lambda a, s: nd.gaussian_filter(a, s, mode=("nearest", "wrap" if self.davriy else "nearest"))
        Nq = np.stack([g(self.N[..., k], 14) for k in range(3)], 2)
        Nq /= np.linalg.norm(Nq, axis=2, keepdims=True) + 1e-9
        L = Nq * 0.55 + np.array([0.12, 0.85, 0.1])
        L /= np.linalg.norm(L, axis=2, keepdims=True)
        d = ((self.N - Nq) * L).sum(2)
        px = np.median(np.diff(self.cu, axis=1)[self.H // 2]) + 1e-6
        c = sum((self.h - g(self.h, s)) / (s * px) for s in (2.5, 6, 14))
        return np.clip(1 + kuch * (0.75 * d + 0.55 * np.clip(c, -0.5, 0.35)), 0.35, 1.45)


def nuqta_vazn(n, **k):
    W = np.zeros((n, sk.N))
    for a, b in k.items():
        W[:, sk.IDX[a]] = b
    return W


def tana_vazn(P, yelka=True):
    """Tananing bel-ko'krak-yelka qismi uchun vazn."""
    x, y = np.abs(P[:, 0]), P[:, 1]
    W = np.zeros((len(P), sk.N))
    j = [("Hips", None), ("Spine", 1.03), ("Chest", 1.15), ("UpperChest", 1.29), ("Neck", 1.475)]
    qol = np.ones(len(P))
    for k in range(len(j) - 1, 0, -1):
        t = zina(j[k][1] - 0.05, j[k][1] + 0.05, y) if j[k][0] != "Neck" else 0.6 * zina(1.455, 1.51, y)
        W[:, sk.IDX[j[k][0]]] = qol * t
        qol = qol * (1 - t)
    W[:, sk.IDX["Hips"]] = qol
    if yelka:
        t = zina(0.05, 0.17, x) * zina(1.24, 1.37, y) * 0.85   # o'mrov
        q = zina(0.150, 0.215, x) * zina(1.20, 1.33, y) * 0.55  # yelka uchi qo'l bilan
        for s, m in (("Left", P[:, 0] > 0), ("Right", P[:, 0] <= 0)):
            tt, qq = t * m * (1 - q), q * m
            W *= (1 - tt - qq)[:, None]
            W[:, sk.IDX[s + "Shoulder"]] += tt
            W[:, sk.IDX[s + "UpperArm"]] += qq
    return W


def etak_vazn(P, ochiq=False, tomon=None, tepa=(0.985, 0.86)):
    """Etak: yuqorida Hips, pastda etak zanjirlari. ochiq: oldi ochiq (chap va o'ng aralashmaydi).
    tomon: +1/-1 (n,) oldingi qirrada qaysi tomonga tegishli."""
    W = tana_vazn(P)
    k = 1 - zina(tepa[1], tepa[0], P[:, 1])
    fi = np.degrees(np.arctan2(P[:, 0], P[:, 2] / 0.8))
    nomlar = sorted(sk.ETAK, key=lambda q: sk.ETAK[q])
    b = np.array([sk.ETAK[q] for q in nomlar], float)
    A = np.zeros((len(P), len(b)))
    for i in range(len(P)):
        d = (b - fi[i] + 180) % 360 - 180
        l, r = np.where(d <= 0, d, -999).argmax(), np.where(d > 0, d, 999).argmin()
        t = -d[l] / (d[r] - d[l] + 1e-9)
        t = t * t * (3 - 2 * t)
        if ochiq and {nomlar[l], nomlar[r]} == {"FrontL", "FrontR"}:
            t = 1.0 if (tomon[i] if tomon is not None else fi[i]) > 0 else 0.0
        A[i, l] += 1 - t
        A[i, r] += t
    q = zina(sk.ETAK_TIZZA + 0.07, sk.ETAK_TIZZA - 0.07, P[:, 1])
    W *= (1 - k)[:, None]
    for c, n in enumerate(nomlar):
        W[:, sk.IDX["Skirt%s1" % n]] += k * A[:, c] * (1 - q)
        W[:, sk.IDX["Skirt%s2" % n]] += k * A[:, c] * q
    return W


def aks(P, N, F, W, T=None):
    """Chap qismdan o'ng qism (X bo'ylab aks)."""
    q = np.array([sk.IDX[sk.CHAP_ONG[n]] for n in sk.NOM])
    r = P * (-1, 1, 1), N * (-1, 1, 1), F[:, ::-1], W[:, q]
    return r if T is None else (*r, T * (-1, 1, 1, -1))
