"""Shahar qismlari: minoralar, qal'a devori va darvoza, oddiy uylar, gumbazli bozor chorrahasi."""
import math

import numpy as np

from asos import *  # noqa: F403

ROYXAT = {}


def bino(nom):
    def q(f):
        ROYXAT[nom] = f
        return f
    return q


# ---- Minoralar ----------------------------------------------------------------------------------
def muqarnas(t, r0, r1, z0, z1, n, qator, b, amp=0.11, cx=0, cy=0):
    """Muqarnas belbog'i: har qatorda bo'rtgan va botgan kataklar."""
    b2 = b.bosh(burchak=8)

    def P(i, j):
        a = 2 * PI * i / n
        chet = j in (0, qator)
        r = (r0 + (r1 - r0) * j / qator) * (1 - (0 if chet or (i + j) % 2 else amp))
        return (cx + r * math.cos(a), cy + r * math.sin(a), z0 + (z1 - z0) * j / qator)
    for j in range(qator):
        for i in range(n):
            A, B, C, D = P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)
            if (i + j) % 2:
                t.yuza([A, B, C], None, b2), t.yuza([A, C, D], None, b2)
            else:
                t.yuza([B, C, D], None, b2), t.yuza([B, D, A], None, b2)


def minora(t, H, r0, r1, zs, rf, zf, zt, belbog, na, n, ks, kosh_z=None, plint=True):
    """H: uchi, zs: tana tepasi, zf..zt: fonus (ravoqli xona), rf: fonus radiusi, belbog: soni."""
    u = t.uzoq

    def r(z):
        k = max(0, min(1, z / zs))
        return r0 + (r1 - r0) * (k * 0.92 + 0.08 * k * k)
    g, gt = GISHT, GISHT_T
    if plint:
        t.aylana(0, 0, [(r0 * 1.22, -1.8), (r0 * 1.20, 1.6), (r0 * 0.9, 1.9)], 10, g.bosh(burchak=10), silliq=False)
    zb = 1.75 if plint else -1.8
    # belbog'lar: tekis g'isht va naqshli qatorlar navbat bilan
    q = (zs - 1.8) / belbog
    if u:
        m = 6
        for i in range(m):
            a, b = zb + (zs - zb) * i / m, zb + (zs - zb) * (i + 1) / m
            t.aylana(0, 0, [(r(a), a), (r(b), b)], n, g if i % 2 else gt.bosh(rang="c39a68"))
    else:
        for i in range(belbog):
            a, b = 1.8 + q * i, 1.8 + q * (i + 1)
            ip = 0.28 if q > 1.6 else 0.18
            if i == 0:
                a = zb
            nq = (TOQUV, g, BEZAK, TOQUV.bosh(rang="cda573"), g, TOQUV)[i % 6]
            bb = nq if nq.naqsh == "gisht" else nq.bosh(h=(b - a - ip) / max(1, round((b - a - ip) / 1.35)))
            if nq.naqsh == "gisht":
                bb = nq.bosh(h=1.35)
            nm = max(1, round((b - a) / 2.4))
            t.aylana(0, 0, [(r(a + (b - ip - a) * k / nm), a + (b - ip - a) * k / nm) for k in range(nm + 1)], n, bb)
            # bo'rtma belbog' halqasi
            k = 0.05
            t.aylana(0, 0, [(r(b - ip), b - ip), (r(b) + k, b - ip * 0.6), (r(b), b)], n,
                     g.bosh(rang="d0a978", naqsh=None) if i % 3 else gt.bosh(rang="ab8152", naqsh=None))
    if kosh_z:  # yagona sirli belbog'
        a, b = kosh_z
        t.aylana(0, 0, [(r1 + 0.03, zs), (r1 + 0.06, a), (r1 + 0.06, b), (r1 + 0.03, b + 0.02)], n,
                 YULDUZ.bosh(h=b - a) if not u else FERUZA)
        zs = b + 0.02
    # muqarnas va fonus
    if u:
        t.aylana(0, 0, [(r1, zs), (rf * 1.06, zf)], n, gt, silliq=False)
    else:
        muqarnas(t, r1 + 0.02, rf * 1.08, zs, zf - 0.25, 2 * na, 3, g.bosh(rang="d2ab7a", naqsh=None))
        t.aylana(0, 0, [(rf * 0.95, zf - 0.27), (rf * 1.10, zf - 0.25), (rf * 1.10, zf), (rf, zf + 0.01)], 2 * na, g.bosh(rang="d4af80", naqsh=None))
    h = zt - zf
    eni = 2 * rf * math.sin(PI / na)
    for i in range(na):
        a, b = 2 * PI * i / na, 2 * PI * (i + 1) / na
        p0, p1 = (rf * math.cos(a), rf * math.sin(a)), (rf * math.cos(b), rf * math.sin(b))
        if u:
            w = 0.24
            P = [tuple(np.array(p0) * (1 - k) + np.array(p1) * k) for k in (0, w, 1 - w, 1)]
            t.devor(P[0], P[1], zf, zt, g)
            t.devor(P[1], P[2], zf, zt - h * 0.14, QORA.bosh(rang="5a4530"))
            t.devor(P[2], P[3], zf, zt, g)
            t.devor(P[1], P[2], zt - h * 0.14, zt, g)
        else:
            t.ravoqli(p0, p1, zf, zt, g.bosh(h=1.2), eni * 0.62, zf + h * 0.60, zf + h * 0.88, chuqur=min(0.7, rf * .3),
                      orqa=QORA.bosh(rang="4a3826"), ichi=gt.bosh(naqsh=None), zp=zf + h * 0.14, n=3,
                      rang_tepa=g.bosh(h=1.2))
    if u:
        t.aylana(0, 0, [(rf, zt), (rf * 1.24, zt + (H - zt) * 0.52)], n, gt, silliq=False)
        zk = zt + (H - zt) * 0.52
        t.disk(0, 0, zk, rf * 1.24, n, TOM)
    else:
        zk = zt + (H - zt) * 0.52
        muqarnas(t, rf * 1.0, rf * 1.24, zt, zk - 0.25, 2 * na, 3, g.bosh(rang="d2ab7a", naqsh=None))
        t.aylana(0, 0, [(rf * 1.05, zk - 0.27), (rf * 1.26, zk - 0.25), (rf * 1.26, zk), (rf * 0.4, zk + 0.35)], 2 * na, g.bosh(rang="d8b688", naqsh=None, burchak=20))
    t.aylana(0, 0, [(rf * 0.34, zk), (rf * 0.30, zk + (H - zk) * 0.55), (rf * 0.16, zk + (H - zk) * 0.8), (0, H)],
             6 if u else 10, gt.bosh(naqsh=None))


@bino("minora_kalon")
def minora_kalon(t):
    minora(t, 46.5, 4.6, 3.0, 32.0, 3.75, 35.6, 41.2, 13, 16, 12 if t.uzoq else 30, 0, kosh_z=(32.3, 33.5))
    t.tayyor(uzun=9)


@bino("minora_vobkent")
def minora_vobkent(t):
    minora(t, 38.7, 3.1, 1.42, 30.6, 1.83, 32.9, 36.0, 10, 10, 10 if t.uzoq else 24, 0, kosh_z=(30.8, 31.6))
    t.tayyor(uzun=7)


KUNG = "cfab7d"       # kungura va lab rangi


# ---- Qal'a devori -------------------------------------------------------------------------------
KESIM = [(-2.7, -2.0), (-2.6, 0.0), (-2.2, 2.7), (-1.85, 5.4), (-1.5, 8.2), (-1.42, 9.0), (-0.95, 9.0), (-0.9, 8.1), (1.5, 8.1),
         (1.95, 4.0), (2.4, 0.0), (2.5, -2.0)]
KESIM_U = [(-2.7, -2.0), (-1.45, 9.0), (-0.9, 8.6), (1.5, 8.1), (2.5, -2.0)]


def oyna(x, x0, x1, c, d):
    """Bo'lak uchida 0: qo'shni bo'laklar choksiz ulanadi."""
    k = 1.0
    if c:
        k = min(k, max(0, (x - x0) / 2.5))
    if d:
        k = min(k, max(0, (x1 - x) / 2.5))
    return k * k * (3 - 2 * k)


def kungura(t, x, y, z, en, bo, qal, b, burchak=0.0, c=None):
    """Bitta kungura: uchi yumaloqlangan til shakli, z dan boshlab."""
    i0 = len(t.V)
    e, q = en / 2, qal / 2
    sh = [(-e, 0), (e, 0), (e, bo * 0.55), (e * 0.55, bo * 0.86), (0, bo), (-e * 0.55, bo * 0.86), (-e, bo * 0.55)]
    if t.uzoq:
        sh = [(-e, 0), (e, 0), (e, bo * 0.6), (0, bo), (-e, bo * 0.6)]
    b = b.bosh(naqsh=None, rang=KUNG) if c is None else b.bosh(naqsh=None, rang=c)
    t.yuza([(px, -q, pz) for px, pz in sh], None, b)
    t.yuza([(px, q, pz) for px, pz in sh][::-1], None, b)
    if not t.uzoq:
        for (ax, az), (bx, bz) in list(zip(sh, sh[1:] + sh[:1]))[1:]:
            t.yuza([(ax, -q, az), (ax, q, az), (bx, q, bz), (bx, -q, bz)], None, b)
    t.bur(i0, burchak, kochir=(x, y, z - 0.15))


def devor_bolak(t, x0, x1, b, c=True, d=True, rang_k=None, kung=True, past=0.0):
    """x0..x1 bo'ylab devor; c, d: shu uchi qo'shniga ulanadi."""
    K = KESIM_U if t.uzoq else KESIM
    nu = max(1, round((x1 - x0) / (10 if t.uzoq else 2.0)))
    i0 = len(t.V)
    for i in range(nu):
        a, e = x0 + (x1 - x0) * i / nu, x0 + (x1 - x0) * (i + 1) / nu
        L = 0
        for (y, z), (y2, z2) in zip(K, K[1:]):
            l2 = L + math.hypot(y2 - y, z2 - z)
            bb = b if abs(z2 - z) > 0.6 else TOM.bosh(burchak=70)
            t.yuza([(a, y, z), (e, y, z), (e, y2, z2), (a, y2, z2)], [(a + 20, z), (e + 20, z), (e + 20, z2), (a + 20, z2)], bb, True)
            L = l2

    # uch yuzalari: yolg'iz turganda ichi ko'rinmasin
    for x, o in ((x0, 1), (x1, -1)):
        tana = [q for q in K if q[1] < 8.95] if not t.uzoq else K
        t.yuza([(x, *q) for q in tana][::o], [(y, z) for y, z in tana][::o], b)
        if not t.uzoq:
            t.yuza([(x, *q) for q in ((-1.5, 8.2), (-0.9, 8.1), (-0.95, 9.0), (-1.42, 9.0))][::-o], None, b)

    def pasay(x):
        return oyna(x, x0, x1, c, d) * (past * (0.5 + 0.9 * abs(shov(x, 7, 0, 0.2))) + 0.22 + 0.5 * shov(x, 5, 0, 0.45))

    def f(p):
        w = oyna(p[0], x0, x1, c, d)
        s_ = -1 if p[1] < 0 else 1
        y = p[1] + s_ * w * (0.28 * shov(p[0], 3 + s_, p[2], 0.23) + 0.12 * shov(p[0], s_, p[2], 0.8))
        z = p[2] - pasay(p[0]) * max(0, min(1, (p[2] - 4.5) / 4))
        return (p[0], y, z)
    t.eg(i0, f)
    for s_, bor in ((x0 - 3, c), (x1 + 3, d)):
        if bor:
            for (y, z), (y2, z2) in zip(K, K[1:]):
                t.soya_yuza([(s_ - 3, y, z), (s_ + 3, y, z), (s_ + 3, y2, z2), (s_ - 3, y2, z2)])
    if kung:
        n = round((x1 - x0) / 1.667)
        r = np.random.default_rng(int(abs(x0 * 7 + x1 * 13)) + 3)
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n
            w = oyna(x, x0, x1, c, d)
            q = r.random()
            if q < 0.10 and 0.5 < w:
                continue
            bo = 1.25 * (1 - 0.35 * w * (r.random() ** 2))
            kungura(t, x, -1.18, 9.0 - pasay(x), 1.08, bo + 0.1, 0.46, b, c=rang_k)


def burj(t, cx, cy, r0, r1, z1, n, b, a0=0.0, a1=2 * PI, kung=8, rang_k=None, seed=0, tom=True):
    """Yumaloq qo'rg'on burji, yuqoriga torayadi."""
    i0 = len(t.V)
    if t.uzoq:
        prof = [(r0 + .1, -2.0), (r1, z1)]
    else:
        m = 5
        prof = [(r0 + 0.1, -2.0)] + [(r0 + (r1 - r0) * j / m, z1 * j / m) for j in range(m + 1)]
    t.aylana(cx, cy, prof, n, b, a0, a1)

    def f(p):
        k = 0.05 * shov(p[0] + seed * 9, p[1], p[2], 0.35)
        return (cx + (p[0] - cx) * (1 + k), cy + (p[1] - cy) * (1 + k), p[2])
    if not t.uzoq:
        t.eg(i0, f)
    if tom:
        t.aylana(cx, cy, [(r1, z1), (r1 - 0.45, z1 + 0.02), (r1 - 0.5, z1 - 0.7)], n, b.bosh(naqsh=None, rang=rang_k or KUNG), a0, a1)
        if a1 - a0 > 6:
            t.disk(cx, cy, z1 - 0.7, r1 - 0.5, n, TOM)
    if kung:
        for i in range(kung):
            a = a0 + (a1 - a0) * (i + 0.5) / kung
            kungura(t, cx + (r1 - 0.25) * math.cos(a), cy + (r1 - 0.25) * math.sin(a), z1, 1.05, 1.3, 0.46, b,
                    burchak=a + PI / 2, c=rang_k)


@bino("qala_devori")
def qala_devori(t):
    devor_bolak(t, -10, 10, PAXSA)
    burj(t, 0, -1.7, 2.9, 2.0, 9.6, 6 if t.uzoq else 14, PAXSA, PI * 0.98, PI * 2.02, kung=0 if t.uzoq else 4)
    if not t.uzoq:
        t.disk(0, -1.7, 8.7, 1.7, 12, TOM)
    t.tayyor()


@bino("qala_devori_tekis")
def qala_devori_tekis(t):
    """Burjsiz va yemirilgan variant: takror ko'rinmasligi uchun."""
    devor_bolak(t, -10, 10, PAXSA, past=0.7)
    t.tayyor()


@bino("qala_burji")
def qala_burji(t):
    burj(t, 0, 0, 4.0, 3.1, 11.6, 8 if t.uzoq else 20, PAXSA, kung=6 if t.uzoq else 11)
    for i in range(0 if t.uzoq else 5):
        a = PI + PI * (i + 0.5) / 5
        x, y = 3.66 * math.cos(a), 3.66 * math.sin(a)
        d = np.array([-math.sin(a), math.cos(a)]) * 0.13
        t.devor((x - d[0], y - d[1]), (x + d[0], y + d[1]), 6.2, 7.5, QORA)
    for z in (3, 6, 8):
        t.soya_yuza([(-8, -2, 0), (-3, -2, 0), (-3, -1.4, 8), (-8, -1.4, 8)])
        t.soya_yuza([(3, -2, 0), (8, -2, 0), (8, -1.4, 8), (3, -1.4, 8)])
    t.tayyor()


@bino("qala_burchak")
def qala_burchak(t):
    """Burchak: uchlari (-10, 0) va (0, 10). Ichki tomoni +y va -x orasida."""
    devor_bolak(t, -10, 0, PAXSA, True, False)
    i0, k0 = len(t.V), len(t.toqsoya)
    devor_bolak(t, 0, 10, PAXSA, False, True)
    t.bur(i0, PI / 2)
    t.toqsoya[k0:] = [[(-p[1], p[0], p[2]) for p in q] for q in t.toqsoya[k0:]]
    burj(t, 0.4, -0.4, 4.4, 3.5, 11.9, 8 if t.uzoq else 22, PAXSA, kung=6 if t.uzoq else 12, seed=3)
    t.tayyor()


@bino("qala_darvoza")
def qala_darvoza(t):
    """Shahar darvozasi, 28 m: ikki burj, o'tkir ravoqli yo'lak (eni 5, balandligi 7.4), tepada kuzatuv ravoqlari."""
    u = t.uzoq
    devor_bolak(t, -14, -8, PAXSA, True, False)
    devor_bolak(t, 8, 14, PAXSA, False, True)
    nb = 8 if u else 20
    for s_ in (-1, 1):
        burj(t, s_ * 7.1, -1.6, 3.9, 3.1, 13.2, nb, PAXSA, kung=5 if u else 10, seed=s_)
    b = GISHT.bosh(h=1.9)
    y0, y1, X, Z = -3.4, 4.0, 4.9, 12.0
    bt = PAXSA
    # oldi va orqasi
    t.ravoqli((-X, y0), (X, y0), -2, 10.0, b, 5.0, 4.6, 7.4, chuqur=y1 - y0, ochiq=True, zp=-2 if u else -2,
              n=2 if u else 6, nq=1 if u else 5, ichi=GISHT_T.bosh(h=1.9))
    t.ravoqli((X, y1), (-X, y1), -2, 10.0, b, 5.0, 4.6, 7.4, chuqur=0, n=2 if u else 6)
    for s_ in (-1, 1):
        p = [(s_ * X, y0), (s_ * X, y1)]
        p = p if s_ > 0 else p[::-1]
        t.devor(*p, -2, Z, bt, 1 if u else 2, 1 if u else 3)
    # yuqori qavat: oldida uch ravoqcha
    for (p0, p1) in (((-X, y0), (X, y0)), ((X, y1), (-X, y1))):
        d = np.sign(p1[0] - p0[0])
        if u:
            t.devor(p0, p1, 10.0, Z, b)
            continue
        for i in range(5):
            xa, xb = p0[0] + d * 2 * X * i / 5, p0[0] + d * 2 * X * (i + 1) / 5
            t.ravoqli((xa, p0[1]), (xb, p0[1]), 10.0, Z, b, 1.0, 10.9, 11.6, chuqur=0.45, orqa=QORA.bosh(rang="4a3826"), n=2, zp=10.2)
    t.panel((-X, y0, Z), (X, y0, Z), (X, y1, Z), (-X, y1, Z), TOM)
    for i in range(6):
        kungura(t, -X + (i + 0.5) * 2 * X / 6, y0 + 0.25, Z, 1.05, 1.25, 0.46, PAXSA)
        if not u:
            kungura(t, -X + (i + 0.5) * 2 * X / 6, y1 - 0.25, Z, 1.05, 1.25, 0.46, PAXSA, burchak=PI)
    if not u:
        # ravoq hoshiyasi: kichik koshin va bo'rtma ramka
        for x0, x1 in ((-4.0, -3.35), (3.35, 4.0)):
            t.quti(x0, x1, y0 - 0.14, y0 + 0.1, -1.5, 9.1, TOQUV.bosh(h=0.65))
        t.quti(-4.0, 4.0, y0 - 0.14, y0 + 0.1, 9.1, 9.75, YULDUZ.bosh(h=0.65))
        # yog'och tavaqalar: ichkariga ochilgan
        for s_ in (-1, 1):
            x = s_ * 2.36
            i0 = len(t.V)
            if s_ > 0:
                t.panel((x, -0.9, 0.05), (x, -3.0, 0.05), (x, -3.0, 5.2), (x, -0.9, 5.2), ESHIK.bosh(h=5.2, en=0.41), 2, 2, st=(0, 0))
            else:
                t.panel((x, -3.0, 0.05), (x, -0.9, 0.05), (x, -0.9, 5.2), (x, -3.0, 5.2), ESHIK.bosh(h=5.2, en=0.41), 2, 2, st=(0, 0))
            t.panel((x - 0.07, -3.0, 0.05), (x + 0.07, -3.0, 0.05), (x + 0.07, -3.0, 5.2), (x - 0.07, -3.0, 5.2), YOGOCH_T)
        # yo'lak ostidagi tosh yo'l
        t.panel((-2.6, y0 - 1.2, 0.03), (2.6, y0 - 1.2, 0.03), (2.6, y1 + 1.0, 0.03), (-2.6, y1 + 1.0, 0.03),
                GISHT_T.bosh(rang="a98a66", h=2.0), 2, 5, st=(0, 0))
        for s_ in (-1, 1):
            for z in (5.0, 8.4):
                for i in range(3):
                    a = -PI / 2 + (i - 1) * 0.8
                    rr = 3.92 - 0.8 * z / 13.2 + 0.12
                    x, y = s_ * 7.1 + rr * math.cos(a), -1.6 + rr * math.sin(a)
                    d = np.array([-math.sin(a), math.cos(a)]) * 0.12
                    t.devor((x - d[0], y - d[1]), (x + d[0], y + d[1]), z, z + 1.1, QORA)
    t.tayyor()


# ---- Uylar --------------------------------------------------------------------------------------
def loy_quti(t, x0, x1, y0, y1, z0, z1, b, tom=True, labi=0.4, tor=0.12, kes=0.22, nu=2, nv=2, s=0.0):
    """Paxsa blok: burchaklari yumaloqlangan, tepasida labi bor tekis tom."""
    if t.uzoq:
        t.quti(x0, x1, y0, y1, z0, z1, b, tom=TOM, tor=tor)
        return

    def iz(d, k):
        X0, X1, Y0, Y1 = x0 + d, x1 - d, y0 + d, y1 - d
        return [(X0 + k, Y0), (X1 - k, Y0), (X1, Y0 + k), (X1, Y1 - k), (X1 - k, Y1), (X0 + k, Y1), (X0, Y1 - k), (X0, Y0 + k)]
    i0 = len(t.V)
    nvv = nv
    for j in range(nvv):
        zA, zB = z0 + (z1 - z0) * j / nvv, z0 + (z1 - z0) * (j + 1) / nvv
        A, B = iz(tor * j / nvv, kes), iz(tor * (j + 1) / nvv, kes)
        L = 0.0
        for i in range(8):
            k = (i + 1) % 8
            l = math.dist(A[i], A[k])
            m = nu if i % 2 == 0 else 1
            t.panel((*A[i], zA), (*A[k], zA), (*B[k], zB), (*B[i], zB), b, m, 1, st=(L + s, zA), silliq=True)
            L += l
    A, B, C = iz(tor, kes), iz(tor + 0.09, kes), iz(tor + 0.28, kes)
    och = b.bosh(naqsh=None, rang="d8b88b")
    for i in range(8):
        k = (i + 1) % 8
        t.yuza([(*A[i], z1), (*A[k], z1), (*B[k], z1 + 0.07), (*B[i], z1 + 0.07)], None, och, True)
        t.yuza([(*B[i], z1 + 0.07), (*B[k], z1 + 0.07), (*C[k], z1 + 0.02), (*C[i], z1 + 0.02)], None, och, True)
        t.yuza([(*C[i], z1 + 0.02), (*C[k], z1 + 0.02), (*C[k], z1 - labi), (*C[i], z1 - labi)], None, och, False)
    if tom:
        t.yuza([(*p, z1 - labi) for p in C], None, TOM)

    def f(p):
        z = p[2]
        k = 0.10 if z > z1 - 0.2 else 0.0
        return (p[0] + 0.06 * shov(p[0] + s, p[1], z, 0.31), p[1] + 0.06 * shov(p[1] - s, p[0] + 5, z, 0.31), z + k * shov(p[0], p[1], s, 0.5))
    t.eg(i0, f)


def eshik_qoy(t, x, y, w, h, qosh=False, burchak=0.0, rang=None):
    """Yog'och eshik: ramka va tavaqa. (x, y) o'rtasi, old tomoni -y."""
    if t.uzoq:
        i0 = len(t.V)
        t.panel((-w / 2, -0.12, 0), (w / 2, -0.12, 0), (w / 2, -0.12, h), (-w / 2, -0.12, h), YOGOCH_T)
        t.bur(i0, burchak, kochir=(x, y, 0))
        return
    i0 = len(t.V)
    n = 2 if qosh else 1
    t.panel((-w / 2, -0.1, 0.08), (w / 2, -0.1, 0.08), (w / 2, -0.1, h), (-w / 2, -0.1, h),
            ESHIK.bosh(h=h, en=w / n / h, **({"rang": rang} if rang else {})), n, 1, st=(0, -0.0))
    q = 0.13
    for a, b in ((-w / 2 - q, -w / 2), (w / 2, w / 2 + q)):
        t.quti(a, b, -0.16, 0.15, -0.4, h, YOGOCH)
    t.quti(-w / 2 - q * 2, w / 2 + q * 2, -0.19, 0.15, h, h + 0.17, YOGOCH)
    t.quti(-w / 2 - q, w / 2 + q, -0.34, 0.15, -0.5, 0.09, TOSH)
    t.bur(i0, burchak, kochir=(x, y, 0))


def deraza(t, x, y, z, w, h, burchak=0.0):
    i0 = len(t.V)
    if t.uzoq:
        t.panel((-w / 2, -0.12, z), (w / 2, -0.12, z), (w / 2, -0.12, z + h), (-w / 2, -0.12, z + h), QORA.bosh(rang="4a3523"))
        t.bur(i0, burchak, kochir=(x, y, 0))
        return
    x, y = x + 0.05 * math.sin(burchak), y - 0.05 * math.cos(burchak)
    t.panel((-w / 2, -0.03, z), (w / 2, -0.03, z), (w / 2, -0.03, z + h), (-w / 2, -0.03, z + h), QORA.bosh(rang="33251a"))
    t.quti(-w / 2 - 0.14, w / 2 + 0.14, -0.09, 0.1, z + h, z + h + 0.11, YOGOCH)
    t.quti(-w / 2 - 0.07, w / 2 + 0.07, -0.08, 0.1, z - 0.07, z, YOGOCH)
    for k in (0.33, 0.67):
        a = -w / 2 + w * k
        t.panel((a - 0.025, -0.06, z), (a + 0.025, -0.06, z), (a + 0.025, -0.06, z + h), (a - 0.025, -0.06, z + h), YOGOCH_T)
    t.bur(i0, burchak, kochir=(x, y, 0))


def tosin_uchlari(t, x0, x1, y, z, n, uz=0.42, burchak=0.0, c=(0, 0)):
    """Devordan chiqib turgan to'sin uchlari."""
    if t.uzoq:
        return
    i0 = len(t.V)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        t.tayoq((x, y + 0.15, z), (x, y - uz * (0.8 + 0.4 * abs(shov(x, z, 1, 3))), z - 0.02), 0.075, 0.07, YOGOCH, 4)
    t.bur(i0, burchak, c=c)


def kuza(t, x, y, r=0.22, h=0.6, rang="a8673c"):
    if not t.uzoq:
        t.aylana(x, y, [(r * .55, 0), (r, h * .4), (r * .85, h * .68), (r * .4, h * .85), (r * .55, h)], 7, Boyoq(rang, burchak=60))
        t.disk(x, y, h * .97, r * .54, 7, QORA)


def yon_bezak(t, X, y, z, tosin=0, burch=PI / 2, h=.8):
    """Yon devorga kichik darcha va to'sin uchlari (ko'cha tomoni quruq qolmasin)."""
    s_ = 1 if burch > 0 else -1
    deraza(t, X, y, z, .6, h, burchak=burch)
    if tosin and not t.uzoq:
        for i in range(tosin):
            yy = y + (i - (tosin - 1) / 2) * 1.15
            t.tayoq((X - s_ * .15, yy, z + h + .55), (X + s_ * .4, yy, z + h + .53), .075, .07, YOGOCH, 4)


@bino("uy_1")
def uy_1(t):
    """Oddiy bir xonali uy, 9 x 7 m."""
    loy_quti(t, -4.5, 4.5, -3.5, 3.5, -1.5, 3.9, SUVOQ, nu=3)
    eshik_qoy(t, -1.2, -3.42, 1.05, 2.05)
    deraza(t, 2.0, -3.41, 1.6, 0.7, 0.8)
    tosin_uchlari(t, -4.1, 4.1, -3.4, 3.15, 8)
    kuza(t, -2.6, -3.95), kuza(t, -3.05, -3.8, 0.16, 0.42, "94603c")
    yon_bezak(t, 4.42, 0.4, 2.2)
    if not t.uzoq:   # devor yonidagi loy supa
        t.quti(0.6, 3.4, -4.25, -3.3, -0.8, 0.45, SUVOQ.bosh(naqsh=None, rang="c39a6b"), tor=0.05)
    t.tayyor()


@bino("uy_2")
def uy_2(t):
    """Kichik ayvonli uy, 11 x 8 m."""
    u = t.uzoq
    loy_quti(t, -5.5, 0.6, -4, 4, -1.5, 4.1, SUVOQ, nu=2, s=3)
    loy_quti(t, 0.3, 5.5, -1.2, 4, -1.5, 3.8, SUVOQ, nu=2, s=9)
    eshik_qoy(t, 2.0, -1.12, 1.05, 2.05)
    deraza(t, 4.2, -1.11, 1.3, 0.7, 0.8)
    deraza(t, -2.6, -3.9, 2.2, 0.6, 0.7)
    # ayvon: ikki ustun, to'sin, qamish tom
    t.quti(0.4, 5.6, -4.1, -1.1, 3.25, 3.52, YOGOCH if u else YOGOCH.bosh(rang="8d6a45"), tom=TOM, past=True)
    for x in (3.0, 5.35):
        t.tayoq((x, -3.9, -0.5), (x, -3.9, 3.0), 0.13, 0.10, YOGOCH, 3 if u else 6, uchlar=False)
        if not u:
            t.quti(x - 0.42, x + 0.42, -4.0, -3.8, 3.0, 3.25, YOGOCH_T, past=True)
    if not u:
        t.quti(0.5, 5.6, -4.1, -1.1, -0.8, 0.22, SUVOQ.bosh(naqsh=None, rang="c29a6b"))
        kuza(t, 1.0, -4.5), kuza(t, 5.0, -1.6, 0.2, 0.75)
    tosin_uchlari(t, -5.1, 0.2, -3.9, 3.4, 5)
    yon_bezak(t, -5.4, -1.0, 2.2, 4, burch=-PI / 2, h=.65)
    t.tayyor()


@bino("uy_3")
def uy_3(t):
    """Hovlili uy, 13 x 12 m: ichkari xona, past devor, ko'cha eshigi."""
    u = t.uzoq
    loy_quti(t, -6.5, 6.5, 1.2, 6, -1.5, 3.9, SUVOQ, nu=3, s=21)
    loy_quti(t, -6.5, -2.4, -6, 1.6, -1.5, 3.5, SUVOQ, nu=1, s=27)
    # hovli devori
    d = SUVOQ.bosh(rang="c69f70")
    for (x0, x1, y0, y1) in ((-2.6, 6.5, -6, -5.55), (6.05, 6.5, -5.7, 1.4)):
        if u:
            t.quti(x0, x1, y0, y1, -1.5, 2.3, d)
        else:
            t.quti(x0, x1, y0, y1, -1.5, 2.15, d, tor=0.05, nu=2, nv=2)
            t.quti(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, 2.15, 2.36, d.bosh(naqsh=None, rang="d8b88b"), tor=0.12)
    eshik_qoy(t, 1.6, -5.95, 1.5, 2.1, qosh=True)
    if not u:
        t.quti(0.45, 2.75, -6.1, -5.4, 2.3, 2.95, SUVOQ, tor=0.05)
        eshik_qoy(t, 0.8, 1.28, 1.0, 2.0)
        deraza(t, 3.6, 1.29, 1.5, 0.7, 0.8)
        kuza(t, 4.8, 0.7, 0.3, 0.9)
    deraza(t, -4.5, -5.9, 1.9, 0.6, 0.7)
    tosin_uchlari(t, -6.0, -2.8, -5.9, 2.85, 3)
    tosin_uchlari(t, -2.0, 6.0, 1.3, 3.2, 7)
    yon_bezak(t, -6.4, 3.6, 2.1, 3, burch=-PI / 2)
    t.tayyor()


@bino("uy_4")
def uy_4(t):
    """Boloxonali uy, 9 x 8 m, balandligi 6.6 m."""
    u = t.uzoq
    loy_quti(t, -4.5, 4.5, -4, 4, -1.5, 3.7, SUVOQ, nu=3, s=33)
    loy_quti(t, -4.3, 1.4, -2.4, 3.85, 3.2, 6.5, SUVOQ.bosh(rang="d8b689"), nu=2, nv=1, s=39)
    # boloxona ayvoni
    t.quti(-4.4, 1.5, -4.75, -2.3, 3.62, 3.80, YOGOCH.bosh(rang="8d6a45"), past=True)
    t.quti(-4.5, 1.6, -4.7, -2.2, 6.0, 6.2, YOGOCH.bosh(rang="8d6a45"), tom=TOM, past=True)
    for x in ((-4.2, 1.3) if u else (-4.2, -2.4, -0.5, 1.3)):
        t.tayoq((x, -4.6, 3.75), (x, -4.6, 6.05), 0.08, 0.07, YOGOCH, 3 if u else 5, uchlar=False)
    if not u:
        for z in (4.15, 4.6):
            t.quti(-4.25, 1.35, -4.64, -4.56, z, z + 0.07, YOGOCH_T, past=True)
        eshik_qoy(t, -1.5, -2.34, 0.95, 1.9)
        t.eg(len(t.V) - 0, lambda p: p)
        for x in (-3.8, -2.0, -0.2, 1.1):
            t.tayoq((x, -3.9, 2.75), (x, -4.6, 3.62), 0.06, 0.06, YOGOCH, 4, uchlar=False)
    eshik_qoy(t, 2.6, -3.92, 1.25, 2.1, qosh=True)
    deraza(t, -1.6, -3.91, 1.5, 0.7, 0.85)
    deraza(t, -3.4, -2.31, 4.5, 0.7, 0.9)
    kuza(t, 1.2, -4.4, 0.24, 0.7)
    yon_bezak(t, 4.42, 0.2, 1.6, 0)
    yon_bezak(t, -4.42, 1.2, 1.7, 0, burch=-PI / 2)
    t.tayyor()


# ---- Gumbazli bozor -----------------------------------------------------------------------------
@bino("gumbaz_toq")
def gumbaz_toq(t):
    """Chorraha ustidagi bozor gumbazi (Toqi Zargaron turida), 30 x 30 m. To'rt tomondan o'tiladi (eni 5.2 m)."""
    u = t.uzoq
    b, bt = GISHT.bosh(h=2.9), GISHT_T.bosh(h=2.9)
    S, X, Z = 14.0, 4.6, 7.5
    ic = bt.bosh(rang="b98f62")
    for k in range(4):
        i0 = len(t.V)
        # peshtoq
        yp = -S - 0.9
        t.ravoqli((-X, yp), (X, yp), -1.8, 9.9, b, 5.2, 4.2, 6.7, chuqur=S + 0.9 - 6.6, ochiq=True, n=2 if u else 4,
                  nq=1 if u else 2, ichi=ic.bosh(h=3.4))
        for s_ in (-1, 1):
            p = [(s_ * X, yp), (s_ * X, -S + 1.4)]
            t.devor(*(p if s_ > 0 else p[::-1]), -1.8, 9.9, b)
        t.devor((X, -S + 1.4), (-X, -S + 1.4), Z, 9.9, b)
        t.panel((-X, yp, 9.9), (X, yp, 9.9), (X, -S + 1.4, 9.9), (-X, -S + 1.4, 9.9), TOM)
        if not u:
            t.quti(-X + 0.35, X - 0.35, yp - 0.10, yp + 0.1, 8.0, 8.9, BEZAK.bosh(h=0.9))
            for a in (-X + 0.35, X - 0.95):
                t.quti(a, a + 0.6, yp - 0.10, yp + 0.1, -1.0, 8.0, TOQUV.bosh(h=0.6), tomsiz=True)
        # yon devorlar: har qanotda do'kon tokchalari
        for s_ in (-1, 1):
            xa, xb = (X, S) if s_ > 0 else (-S, -X)
            if u:
                t.devor((xa, -S), (xb, -S), -1.8, Z + 0.5, b)
                for q in (0.27, 0.73):
                    c = xa + (xb - xa) * q
                    t.devor((c - 1.4, -S - 0.02), (c + 1.4, -S - 0.02), 0, 3.6, QORA.bosh(rang="6b4f35"))
            else:
                for i in range(2):
                    c0, c1 = xa + (xb - xa) * i / 2, xa + (xb - xa) * (i + 1) / 2
                    t.ravoqli((c0, -S), (c1, -S), -1.8, Z + 0.5, b, 2.8, 3.0, 4.7, chuqur=0.95, orqa=ic, ichi=ic.bosh(naqsh=None), zp=0.45, n=3)
                    m = (c0 + c1) / 2
                    if (i + k) % 2:
                        t.panel((m - 1.35, -S + 0.88, 0.5), (m + 1.35, -S + 0.88, 0.5), (m + 1.35, -S + 0.88, 2.7), (m - 1.35, -S + 0.88, 2.7),
                                ESHIK.bosh(h=2.2, en=0.62), 2, 1, st=(0, 0))
        # ichki zal devori
        t.ravoqli((6.6, -6.6), (-6.6, -6.6), -1.8, 7.4, ic, 5.2, 4.2, 6.7, chuqur=0, n=2 if u else 5)
        t.bur(i0, k * PI / 2)
    # tom
    t.yuza([(-S, -S, Z + .1), (S, -S, Z + .1), (S, S, Z + .1), (-S, S, Z + .1)], None, TOM)
    if not u:
        i0 = len(t.V)
        for k in range(4):
            i0 = len(t.V)
            for xa, xb in ((-S, -X), (X, S)):
                t.panel((xb, -S + .4, Z + .1), (xa, -S + .4, Z + .1), (xa, -S + .4, Z + .5), (xb, -S + .4, Z + .5), b.bosh(naqsh=None))
                t.panel((xa, -S, Z + .5), (xb, -S, Z + .5), (xb, -S + .4, Z + .5), (xa, -S + .4, Z + .5), b.bosh(naqsh=None, rang="dcbd90"))
            t.bur(i0, k * PI / 2)
        # zal shiftidagi halqa va ichki gumbaz
        n = 16
        for i in range(n):
            a0, a1 = 2 * PI * i / n + PI / 4, 2 * PI * (i + 1) / n + PI / 4

            def kv(a):
                c, d = math.cos(a), math.sin(a)
                m = 6.6 / max(abs(c), abs(d))
                return (c * m, d * m, 7.4)
            p, q = (6.5 * math.cos(a0), 6.5 * math.sin(a0), 7.6), (6.5 * math.cos(a1), 6.5 * math.sin(a1), 7.6)
            t.yuza([kv(a0), p, q, kv(a1)], None, ic.bosh(naqsh=None), True)
        t.gumbaz(0, 0, 7.6, 6.5, 6.6, n, ic.bosh(h=5.2), nv=4, ich=True)
    # katta gumbaz: sakkiz qirrali poy, 16 qovurg'a, fonus
    R8 = 8.7
    P8 = [(R8 * math.cos(PI / 8 + i * PI / 4), R8 * math.sin(PI / 8 + i * PI / 4)) for i in range(8)]
    for i in range(8):
        a, c = P8[i], P8[(i + 1) % 8]
        if u:
            t.devor(a, c, Z, 10.5, b)
        else:
            t.ravoqli(a, c, Z + 0.1, 10.5, b, 2.0, 9.0, 9.9, chuqur=0.5, orqa=QORA.bosh(rang="5a4530"), zp=8.3, n=3)
    t.yuza([(*p, 10.5) for p in P8], None, TOM)
    qov = Boyoq("c39c6c", "gisht", 5.2, burchak=30)
    t.aylana(0, 0, [(7.75, 10.45), (7.75, 11.1), (7.5, 11.15)], 12 if u else 24, bt)
    t.gumbaz(0, 0, 11.1, 7.45, 7.6, 16 if u else 64, qov, nv=3 if u else 6, qovurga=0 if u else 16, amp=0.12)
    t.aylana(0, 0, [(1.35, 18.0), (1.25, 19.3)], 6 if u else 8, bt, silliq=False)
    if not u:
        for i in range(8):
            a = 2 * PI * (i + 0.5) / 8
            d = np.array([-math.sin(a), math.cos(a)]) * 0.26
            x, y = 1.27 * math.cos(a), 1.27 * math.sin(a)
            t.devor((x - d[0], y - d[1]), (x + d[0], y + d[1]), 18.5, 19.1, QORA)
    t.gumbaz(0, 0, 19.3, 1.4, 1.2, 6 if u else 12, bt, nv=1 if u else 3)
    # kichik gumbazlar
    joy = [(x, y) for x in (-10.7, 10.7) for y in (-10.7, 10.7)]
    if not u:
        joy += [(a * 10.9, c * 5.4) for a in (-1, 1) for c in (-1, 1)] + [(c * 5.4, a * 10.9) for a in (-1, 1) for c in (-1, 1)]
    for x, y in joy:
        r = 2.35 if (abs(x) > 9 and abs(y) > 9) else 2.05
        t.aylana(x, y, [(r + 0.2, Z), (r + 0.15, Z + 0.7), (r, Z + 0.75)][u:], 6 if u else 9, b.bosh(naqsh=None))
        t.gumbaz(x, y, Z + 0.7, r, r * 0.95, 6 if u else 9, b.bosh(h=3.4), nv=1 if u else 3)
        if not u:
            t.aylana(x, y, [(0.32, Z + 0.6 + r * 0.92), (0.30, Z + 1.05 + r * 0.95), (0, Z + 1.3 + r * 0.95)], 5, bt.bosh(naqsh=None))
    t.tayyor(uzun=12)


# ---- Xiva: shu qismlarning oqish paxsali nusxasi --------------------------------------------------
def _xiva(f):
    def q(t):
        global PAXSA, KUNG, GISHT
        eski = PAXSA, KUNG, GISHT
        PAXSA, KUNG, GISHT = PAXSA_X, "dcc397", GISHT.bosh(rang="d6b98c")
        try:
            f(t)
        finally:
            PAXSA, KUNG, GISHT = eski
    return q


for _n in ("devori", "devori_tekis", "burji", "burchak", "darvoza"):
    ROYXAT["xiva_" + _n] = _xiva(ROYXAT["qala_" + _n])
