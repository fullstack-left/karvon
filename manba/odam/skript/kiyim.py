"""Kiyim bichimi: chopon/ko'ylak tanasi, yeng, ishton, etik, belbog'. Hammasi Tor (tor.py) bo'laklari."""
import numpy as np

import skelet as sk
from tor import Tor, burma, egri, etak_vazn, shovqin, tana_vazn, zich, zina

# yon y, yon x | old y, old z | orqa y, orqa z | burchakdorlik (1 = ellips, kichik = to'rtburchakroq)
HALQA = np.array([
    [1.492, 0.066, 1.452, 0.066, 1.500, -0.074, 1.00],
    [1.470, 0.098, 1.420, 0.086, 1.468, -0.098, 0.98],
    [1.442, 0.148, 1.378, 0.106, 1.425, -0.120, 0.92],
    [1.414, 0.190, 1.332, 0.122, 1.368, -0.133, 0.88],
    [1.340, 0.206, 1.272, 0.134, 1.292, -0.138, 0.88],
    [1.250, 0.194, 1.205, 0.138, 1.212, -0.133, 0.92],
    [1.150, 0.176, 1.130, 0.135, 1.132, -0.120, 0.96],
    [1.068, 0.170, 1.062, 0.136, 1.066, -0.120, 1.00],
    [1.000, 0.150, 1.000, 0.118, 1.002, -0.106, 1.00],
    [0.955, 0.166, 0.950, 0.128, 0.952, -0.124, 1.00],
    [0.880, 0.194, 0.875, 0.148, 0.880, -0.152, 1.00],
    [0.720, 0.218, 0.715, 0.170, 0.720, -0.176, 1.00],
    [0.500, 0.244, 0.495, 0.198, 0.500, -0.204, 1.00],
    [0.150, 0.276, 0.145, 0.232, 0.150, -0.240, 1.00],
    [0.020, 0.286, 0.015, 0.242, 0.020, -0.250, 1.00]])


class Gavda:
    """Kiyim ichidagi gavda shakli. semiz: qorin (0..1), keng: etak kengligi, belsiz: belbog'siz to'g'ri bichim."""

    def __init__(self, semiz=0.0, keng=1.0, belsiz=0.0, kokrak=0.0, elka=1.0, qalin=0.0):
        h = HALQA.copy()
        y = h[:, 0]
        q = np.exp(-((y - 1.06) / 0.17) ** 2) * semiz
        h[:, 1] += q * 0.055 + 0.012 * semiz
        h[:, 3] += q * 0.095
        h[:, 5] -= q * 0.030
        k = zina(1.0, 0.6, y) * (keng - 1)
        h[:, [1, 3, 5]] *= (1 + k)[:, None]
        b = np.exp(-((y - 1.0) / 0.055) ** 2) * belsiz
        h[:, 1] += b * 0.026
        h[:, 3] += b * 0.018
        h[:, 5] -= b * 0.018
        h[:, 3] += kokrak * np.exp(-((y - 1.27) / 0.075) ** 2) * 0.034
        h[:, 1] *= 1 + (elka - 1) * zina(1.15, 1.35, y)
        h[:, 1] += qalin
        h[:, 3] += qalin
        h[:, 5] -= qalin
        self.t = np.arange(len(h)) * 1.0
        self.h = h
        self.zich = np.linspace(0, len(h) - 1, 600)
        self.jad = np.stack([egri(self.zich, *zip(self.t, h[:, c])) for c in range(7)], 1)

    def qator(self, y):
        """Yon balandlik y bo'yicha halqa o'lchovlari."""
        return np.stack([np.interp(-np.asarray(y, float), -self.jad[:, 0], self.jad[:, c]) for c in range(7)], -1)

    def nuqta(self, q, fi):
        """q: (...,7) halqa, fi: burchak (daraja; 0 = old, + = chap)."""
        s, c = np.sin(np.radians(fi)), np.cos(np.radians(fi))
        p = q[..., 6]
        x = q[..., 1] * np.sign(s) * np.abs(s) ** p
        z = np.where(c > 0, q[..., 3], -q[..., 5]) * np.sign(c) * np.abs(c) ** p
        yy = np.where(c > 0, q[..., 2], q[..., 4])
        y = q[..., 0] * s * s + yy * c * c
        return np.stack([x, y, z], -1)


@zich
def tepa_kiyim(g, nom="chopon", H=400, W=560, tepa=1.492, past=0.52, chap=None, ong=None, yopiq=False, urug=1, bel=1.0, qavat=0.0,
               burma_kuch=1.0, etak_burma=1.0, qator=None, ustun=None, qoplama=None, ochiq=None, lab=True, bel_burma=1.0, qatlam_h=0.007, dumaloq=0.0, tish=0.0):
    """Tana + etak bitta mato. chap/ong: old qirralar burchagi ((y, daraja), ...); yopiq: oldi butun (ko'ylak)."""
    # qatorlar yon uzunlik bo'yicha teng
    m = (g.jad[:, 0] <= tepa + 1e-6) & (g.jad[:, 0] >= past - 1e-6)
    J = g.jad[m]
    L = np.r_[0, np.cumsum(np.hypot(np.diff(J[:, 0]), np.diff(J[:, 1])))]
    s = np.linspace(0, L[-1], H)
    q = np.stack([np.interp(s, L, J[:, c]) for c in range(7)], 1)
    if lab:  # etak labi ichkariga qayrilgan
        n = max(3, H // 60)
        k = np.linspace(0, 1, n)
        for c in (1, 3, 5):
            q[-n:, c] = q[-n - 1, c] - np.sign(q[-1, c]) * 0.022 * k
        for c in (0, 2, 4):
            q[-n:, c] = q[-n - 1, c] + 0.012 * k
    yf = q[:, 2]
    u = np.linspace(0, 1, W)
    if yopiq:
        fi = np.broadcast_to(180 + 360 * (u - 0.5) - 180, (H, W)) + 180.0  # choki orqada
        fi = fi + 0.0
    else:
        eL, eR = egri(yf, *chap)[:, None], egri(yf, *ong)[:, None]
        fi = eL + u[None] * (360 + eR - eL)
    S = g.nuqta(np.repeat(q[:, None], W, 1), fi)
    if tish:  # pastki cheti notekis (mo'yna, yirtiq etak)
        S[..., 1] -= tish * np.abs(shovqin(3, W, 1, W * 0.012, urug + 20, yopiq))[:1] * zina(0.55, 1.0, np.linspace(0, 1, H))[:, None]
    y = S[..., 1]
    f = np.radians(fi)
    C = np.stack([np.zeros_like(y), y, np.zeros_like(y)], 2)
    # burmalar
    dav = yopiq
    e = zina(0.97, 0.60, y)
    b1 = burma(1.3 * shovqin(H, W, H * 0.6, W * 0.022, urug, dav) + 0.2 * shovqin(H, W, H * 0.12, W * 0.02, urug + 1, dav))
    b0 = shovqin(H, W, H * 0.8, W * 0.035, urug + 9, dav)
    h = (0.0050 * b1 + 0.0065 * b0) * etak_burma * (0.25 + 1.25 * e) * zina(0.985, 0.90, y)
    b2 = burma(shovqin(H, W, H * 0.10, W * 0.009, urug + 2, dav))
    h += 0.0045 * bel_burma * b2 * np.exp(-((y - bel) / 0.055) ** 2)
    b3 = shovqin(H, W, H * 0.035, W * 0.05, urug + 3, dav, 0.35) + shovqin(H, W, H * 0.035, W * 0.05, urug + 4, dav, -0.35)
    h += 0.0032 * burma_kuch * burma(b3 * 0.8) * zina(1.02, 1.10, y) * zina(1.46, 1.36, y)
    if not yopiq:
        ust = 1 - zina(0.03, 0.10, u)[None]
        ost = zina(0.90, 0.97, u)[None]
        h = h * (1 - 0.6 * ust) + qatlam_h * ust - 0.004 * ost
    h = h + qavat + dumaloq * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))[None]
    if qoplama is not None:
        h = h + qoplama(S, fi)
    qs = qator if qator is not None else np.linspace(0, 1, 24)
    us = ustun if ustun is not None else np.linspace(0, 1, 30)
    t = Tor(nom, S, h, dav, qator=qs, ustun=us)
    if (t.N0 * (S - C)).sum(2).mean() < 0:
        t = Tor(nom, S, h, dav, teskari=True, qator=qs, ustun=us)
    t.fi, t.u, t.y = fi, np.broadcast_to(u[None], (H, W)), y
    op = (not yopiq) if ochiq is None else ochiq

    def vz(P, uv):
        return etak_vazn(P, op, np.where(uv[:, 0] < 0.5, 1.0, -1.0)) if past < 0.9 else tana_vazn(P)

    t.vazn = vz
    if yopiq:
        t.qirra = np.full((H, W), 9.0)
    else:
        a = t.cu
        t.qirra = np.minimum(a, a[:, -1:] - a)  # old qirragacha masofa
    t.etakdan = t.cv[-1:] - t.cv
    t.yoqadan = t.cv
    return t


YENG = ((0, 0.064), (0.05, 0.073), (0.12, 0.079), (0.27, 0.070), (0.40, 0.063), (0.56, 0.058))


@zich
def yeng(nom="yeng", H=200, W=256, radius=None, oxir=0.555, urug=5, qavat=0.0, burma_kuch=1.0, qator=None, ustun=11, bosh=-0.062, lab=True, vazn_bilak=True):
    """Yeng: yelka bo'g'imi atrofida yarim shar bo'lib boshlanadi, qo'l ko'tarilsa ham ochilib qolmaydi."""
    radius = radius or YENG
    t = np.linspace(bosh, oxir, H)
    r = egri(np.maximum(t, 0), *radius)
    r0 = egri(0.0, *radius)
    m = t < 0
    if bosh < 0:
        r[m] = np.sqrt(np.maximum(1 - (t[m] / (-r0 * 1.0)) ** 2, 0)) * r0
        r[0] = max(r[0], 0.004)
    if lab:
        n = max(3, H // 40)
        k = np.linspace(0, 1, n)
        r[-n:] = r[-n] * (1 - 0.22 * k)
        t[-n:] = t[-n] - 0.006 * k
    e1, e2 = np.array([0.766, 0.643, 0]), np.array([0, 0, 1.0])
    a = np.linspace(0, 2 * np.pi, W)
    C = sk.YELKA + t[:, None] * sk.QOL
    C = C - e1 * (0.017 * zina(0.12, -0.03, t))[:, None]
    S = C[:, None] + r[:, None, None] * (-np.cos(a)[None, :, None] * e1 + np.sin(a)[None, :, None] * e2)
    b = shovqin(H, W, H * 0.022, W * 0.16, urug, True, 0.35) + shovqin(H, W, H * 0.022, W * 0.16, urug + 1, True, -0.35)
    k = 0.35 + 0.9 * np.exp(-((t - 0.275) / 0.07) ** 2) + 1.1 * zina(0.36, 0.52, t)
    h = 0.0042 * burma_kuch * burma(b * 0.75) * k[:, None] * zina(-0.02, 0.05, t)[:, None] * zina(oxir + 0.01, oxir - 0.03, t)[:, None] + qavat
    qs = qator if qator is not None else np.interp([-0.062, -0.052, -0.03, 0.005, 0.07, 0.15, 0.215, 0.25, 0.275, 0.30, 0.335, 0.41, 0.48, oxir - 0.004], np.linspace(bosh, oxir, H), np.linspace(0, 1, H))
    qs = np.r_[qs, 1.0]
    T = Tor(nom, S, h, True, qator=qs, ustun=np.linspace(0, 1, ustun))
    if (T.N0 * (S - C[:, None])).sum(2).mean() < 0:
        T = Tor(nom, S, h, True, teskari=True, qator=qs, ustun=np.linspace(0, 1, ustun))
    T.t = np.broadcast_to(t[:, None], (H, W))
    T.a = np.broadcast_to(a[None], (H, W))
    T.uchidan = T.cv[-1:] - T.cv
    T.juft = True

    def vz(P, uv):
        s = (P - sk.YELKA) @ sk.QOL
        A = np.zeros((len(P), sk.N))
        q = zina(0.275 - 0.055, 0.275 + 0.055, s)
        y = zina(0.03, -0.05, s) * 0.45
        A[:, sk.IDX["LeftShoulder"]] = y
        A[:, sk.IDX["LeftUpperArm"]] = (1 - q) * (1 - y)
        A[:, sk.IDX["LeftLowerArm"]] = q * (1 - y)
        return A

    T.vazn = vz
    return T


@zich
def ishton(H=170, W=160, radius=None, past=0.36, urug=11, ustun=9, qator=9):
    """Keng ishton, etik ichiga kiritilgan. Bitta oyoq."""
    radius = radius or ((0.90, 0.078), (0.75, 0.090), (0.55, 0.086), (0.475, 0.092), (0.44, 0.082), (0.415, 0.060), (0.38, 0.057), (0.30, 0.055))
    y = np.linspace(0.965, past, H)
    o = np.array([sk.SON, sk.TIZZA, sk.TOPIQ])
    C = np.stack([np.interp(-y, -o[:, 1], o[:, 0]), y, np.interp(-y, -o[:, 1], o[:, 2])], 1)
    r = egri(y, *radius) * np.sqrt(np.clip(1 - np.clip((y - 0.90) / 0.068, 0, 1) ** 2, 0.02, 1))
    a = np.linspace(0, 2 * np.pi, W)
    S = C[:, None] + r[:, None, None] * np.stack([-np.cos(a), 0 * a, np.sin(a)], 1)[None]
    b = burma(shovqin(H, W, H * 0.05, W * 0.12, urug, True, 0.4) + shovqin(H, W, H * 0.16, W * 0.05, urug + 1, True))
    h = 0.006 * b * zina(past + 0.03, past + 0.08, y)[:, None] * zina(0.98, 0.9, y)[:, None]
    qs = np.interp(-np.array([0.955, 0.92, 0.83, 0.70, 0.59, 0.505, 0.468, 0.436, 0.417, 0.385]), -y, np.linspace(0, 1, H))
    T = Tor("ishton", S, h, True, qator=qs, ustun=np.linspace(0, 1, ustun))
    if (T.N0 * (S - C[:, None])).sum(2).mean() < 0:
        T = Tor("ishton", S, h, True, teskari=True, qator=qs, ustun=np.linspace(0, 1, ustun))
    T.juft = True
    T.vazn = oyoq_vazn
    return T


def oyoq_vazn(P, uv=None):
    A = np.zeros((len(P), sk.N))
    y, z = P[:, 1], P[:, 2]
    b = zina(0.86, 0.96, y) * 0.6
    q = zina(sk.TIZZA[1] + 0.06, sk.TIZZA[1] - 0.06, y)
    A[:, sk.IDX["Hips"]] = b
    A[:, sk.IDX["LeftUpperLeg"]] = (1 - b) * (1 - q)
    A[:, sk.IDX["LeftLowerLeg"]] = q
    return A


@zich
def etik(H=230, W=200, qonj=0.42, keng=0.066, uch=0.018, ustun=10, urug=21, qator=None):
    """Charm etik: qo'nji pastga, keyin halqalar to'piq atrofida buriladi va uchiga boradi (uchi sal qayrilgan)."""
    a = np.linspace(0, 2 * np.pi, W)
    R = []
    n1, n2, n3 = int(H * 0.42), int(H * 0.24), H - int(H * 0.42) - int(H * 0.24)
    pz, py = 0.050, 0.125
    for y in np.linspace(qonj, py + 0.004, n1):  # qo'nj
        k = (y - py) / (qonj - py)
        cx, cz = np.interp(y, [0.095, 0.505], [0.120, 0.110]), np.interp(y, [py, qonj], [-0.006, -0.004])
        rz = np.interp(k, [0, 0.25, 0.7, 1], [0.052, 0.052, 0.066, keng + 0.003])
        rx = np.interp(k, [0, 0.25, 0.7, 1], [0.043, 0.045, 0.060, keng])
        R.append(np.stack([cx - rx * np.cos(a), np.full(W, y), cz + rz * np.sin(a)], 1))
    for th in np.linspace(0, 90, n2):  # to'piq va tovon
        t = np.radians(th)
        L = egri(th, (0, 0.108), (25, 0.126), (45, 0.158), (58, 0.140), (75, 0.128), (90, 0.125))
        w = egri(th, (0, 0.043), (45, 0.037), (90, 0.039))
        k = (1 - np.sin(a)) / 2  # 0 = old (burilish nuqtasi), 1 = orqa-past
        z, y = pz - np.cos(t) * L * k, py - np.sin(t) * L * k
        yas = np.where(k > 0.5, 0.88, 1.0) if th > 40 else np.ones(W)
        R.append(np.stack([0.120 - w * np.cos(a) * yas ** 0.0, np.maximum(y, 0.0), z], 1))
    for s in np.linspace(0, 1, n3):  # oyoq uchi
        z = pz + s * 0.165
        yt = egri(s, (0, py), (0.35, 0.088), (0.7, 0.060), (0.9, 0.047 + uch * 0.7), (1, 0.030 + uch))
        yb = egri(s, (0, 0.0), (0.7, 0.0), (0.9, 0.006 + uch * 0.4), (1, 0.020 + uch))
        w = egri(s, (0, 0.039), (0.4, 0.046), (0.65, 0.045), (0.88, 0.028), (1, 0.004))
        sn = np.sin(a)
        yy = (yt + yb) / 2 + (yt - yb) / 2 * np.where(sn < 0, np.sign(sn) * np.abs(sn) ** 0.45, sn)
        w = w if s < 1 else 0.0005
        yt, yb = (yt, yb) if s < 1 else ((yt + yb) / 2 + 0.0005, (yt + yb) / 2)
        R.append(np.stack([0.120 + 0.012 * s - w * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.8, yy, np.full(W, z)], 1))
    S = np.array(R)
    y = S[..., 1]
    v = np.linspace(0, 1, H)[:, None]
    b = burma(shovqin(H, W, H * 0.02, W * 0.2, urug, True, 0.2))
    h = 0.0035 * b * np.exp(-((v - 0.42) / 0.10) ** 2) + 0.0022 * b * zina(0.02, 0.1, v) * zina(0.4, 0.2, v)
    h = h + 0.004 * zina(0.035, 0.02, v)  # qo'nj labi
    sol = zina(0.020, 0.010, y) * zina(0.5, 0.62, v)
    h = h * (1 - sol) + 0.003 * sol
    qs = qator if qator is not None else [0, 0.03, 0.18, 0.32, 0.42, 0.49, 0.55, 0.60, 0.66, 0.76, 0.86, 0.94, 1.0]
    C = S.mean(1, keepdims=True)
    us = np.linspace(0, 1, ustun)
    T = Tor("etik", S, h, True, qator=qs, ustun=us)
    if (T.N0 * (S - C)).sum(2).mean() < 0:
        T = Tor("etik", S, h, True, teskari=True, qator=qs, ustun=us)
    T.juft, T.v = True, np.broadcast_to(v, (H, W))
    T.y = y

    def vz(P, uv):
        A = np.zeros((len(P), sk.N))
        k = uv[:, 1]
        f = zina(0.36, 0.52, k)
        t = zina(0.105, 0.135, P[:, 2]) * (k > 0.6)
        A[:, sk.IDX["LeftLowerLeg"]] = 1 - f
        A[:, sk.IDX["LeftFoot"]] = f * (1 - t)
        A[:, sk.IDX["LeftToes"]] = f * t
        return A

    T.vazn = vz
    return T


@zich
def belbog(g, H=48, W=400, y0=1.036, y1=0.962, qalin=0.014, urug=31, ustun=17, qator=5, charm=False):
    """Belga o'ralgan mato (yoki charm kamar)."""
    y = np.linspace(y0, y1, H)
    q = g.qator(np.full(H, 1.0))
    q2 = g.qator(y)
    v = np.linspace(-1, 1, H)
    k = 0.35
    for c in (1, 3, 5):
        a, b = np.abs(q[:, c]) * (1 - k) + np.abs(q2[:, c]) * k, np.abs(q2[:, c]) + 0.004
        q[:, c] = np.sign(q[0, c]) * np.maximum(a, b) + np.sign(q[0, c]) * (0.006 + qalin * np.sqrt(np.clip(1 - v ** 2, 0, 1)) ** (0.4 if charm else 1))
    q[:, 0] = q[:, 2] = q[:, 4] = y
    fi = np.linspace(0, 360, W) + 180
    S = g.nuqta(np.repeat(q[:, None], W, 1), np.repeat(fi[None], H, 0))
    h = np.zeros((H, W)) if charm else 0.0035 * burma(shovqin(H, W, H * 0.07, W * 0.09, urug, True, 0.0) + 0.4 * shovqin(H, W, H * 0.09, W * 0.03, urug + 1, True, 1.5))
    C = np.stack([0 * S[..., 0], S[..., 1], 0 * S[..., 0]], 2)
    T = Tor("belbog", S, h, True, qator=np.linspace(0, 1, qator), ustun=np.linspace(0, 1, ustun))
    if (T.N0 * (S - C)).sum(2).mean() < 0:
        T = Tor("belbog", S, h, True, teskari=True, qator=np.linspace(0, 1, qator), ustun=np.linspace(0, 1, ustun))
    T.fi = np.repeat(fi[None], H, 0)
    T.vazn = lambda P, uv: tana_vazn(P * (1, 0, 1) + (0, 0.985, 0), False)
    return T


@zich
def uchi(g, fi=22, y0=1.005, uzun=0.24, en=0.075, H=100, W=40, urug=41, qatlam=0.022, uchli=False, nom="belbog_uchi", qator=5, ustun=4, og=0.0):
    """Belbog'ning osilib turgan uchi."""
    v = np.linspace(0, 1, H)
    y = y0 - v * uzun
    q = g.qator(y)
    q0 = g.qator(np.full(H, 1.0))
    for c in (1, 3, 5):
        q[:, c] = np.maximum(np.abs(q[:, c]), np.abs(q0[:, c]) + 0.012) * np.sign(q[:, c]) + np.sign(q[:, c]) * (qatlam * (1 - 0.35 * v))
    q[:, 0] = q[:, 2] = q[:, 4] = y
    w = en * (0.45 + 0.55 * zina(0, 0.35, v)) * (np.clip((1 - v) / 0.45, 0.04, 1) if uchli else 1)
    u = np.linspace(-0.5, 0.5, W)
    r = np.abs(q[:, 1]) * 0.5 + np.abs(q[:, 3]) * 0.5
    f = fi + og * v[:, None] + np.degrees(w[:, None] * u[None] / r[:, None])
    S = g.nuqta(np.repeat(q[:, None], W, 1), f)
    h = 0.0055 * burma(shovqin(H, W, H * 0.4, W * 0.075, urug)) * zina(-0.1, 0.3, v)[:, None]
    C = np.stack([0 * S[..., 0], S[..., 1], 0 * S[..., 0]], 2)
    qs, us = np.linspace(0, 1, qator), np.linspace(0, 1, ustun)
    T = Tor(nom, S, h, False, qator=qs, ustun=us)
    if (T.N0 * (S - C)).sum(2).mean() < 0:
        T = Tor(nom, S, h, False, teskari=True, qator=qs, ustun=us)
    T.v = np.repeat(v[:, None], W, 1)
    s = np.sign(fi) or 1
    T.vazn = lambda P, uv: etak_vazn(P, True, np.full(len(P), s), tepa=(0.99, 0.80))
    return T
