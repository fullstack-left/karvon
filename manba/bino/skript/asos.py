"""Karvon binolari uchun qurish kutubxonasi: to'r yig'ish, naqsh UV, pishirilgan soya, GLB yozish.

Chizishda: metr, Z yuqoriga, old tomon -Y. GLB'da: Y yuqoriga, old tomon -Z.
Har yuza bir `Boyoq` bilan bo'yaladi: xohlangan rang (sRGB) va ixtiyoriy naqsh yo'li.
"""
import json
import math
import os
import struct

import bpy  # noqa: F401  mathutils shu bilan keladi
import numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

UY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLB = os.path.join(UY, "glb")
YOL = json.load(open(os.path.join(UY, "naqsh.json")))
RANGLI = ("yulduz", "girih", "bannoi", "eshik", "ikat", "kigiz")  # o'z rangi bor naqshlar
PI = math.pi
SRGB = True


def lin(c):
    if isinstance(c, str):
        c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c])


def bosma(c):
    """1 dan oshsa, tusini saqlab pasaytiradi."""
    return c / max(1.0, c.max())


class Boyoq:
    """rang: xohlangan rang; naqsh: yo'l nomi; h: yo'lning balandligi metrda; en: katakning eni/bo'yi."""

    def __init__(s, rang="ffffff", naqsh=None, h=1.0, en=1.0, ola=0.10, burchak=38, eskir=1.0, soya=1.0, tik=0.0):
        s.rang, s.naqsh, s.h, s.en = lin(rang), naqsh, h, en
        s.ola, s.burchak, s.eskir, s.soya, s.tik = ola, math.cos(math.radians(burchak)), eskir, soya, tik
        s.yassi = s.rang  # uzoq nusxa rangi
        if naqsh:
            ort = np.array(YOL[naqsh]["ort"])
            if naqsh in RANGLI:
                s.yassi = s.rang * ort
            else:
                s.yassi = s.rang * np.array([0.96, 1.0, 1.08])     # uzoq nusxa yaqinidagi naqsh bilan bir tusda
                s.rang = bosma(s.rang / ort)

    def bosh(s, **k):
        import copy
        b = copy.copy(s)
        for a, v in sorted(k.items(), key=lambda q: q[0] != "naqsh"):
            if a == "rang":
                v = lin(v)
                if b.naqsh and b.naqsh not in RANGLI:
                    b.yassi = v * np.array([0.96, 1.0, 1.08])
                    v = bosma(v / np.array(YOL[b.naqsh]["ort"]))
                else:
                    b.yassi = v * (np.array(YOL[b.naqsh]["ort"]) if b.naqsh else 1)
            if a == "burchak":
                v = math.cos(math.radians(v))
            if a == "naqsh" and v is None and "rang" not in k:
                b.rang = b.yassi
            setattr(b, a, v)
        return b


# ---- Shaharlar ranglari -------------------------------------------------------------------------
GISHT = Boyoq("cfa878", "gisht", 2.0)          # Buxoro qumrang g'ishti
GISHT_T = Boyoq("b98f60", "gisht", 2.0)        # to'qroq g'isht
GISHT_S = Boyoq("d3b182", "gisht", 2.4)        # Samarqand g'ishti
PAXSA = Boyoq("c9a274", "paxsa", 2.6, burchak=70, tik=0.5)       # Buxoro devori
PAXSA_X = Boyoq("d8bd93", "paxsa", 2.6, burchak=70, tik=0.5)     # Xiva, oqishroq
SUVOQ = Boyoq("d2ae80", "paxsa", 4.0, burchak=50, tik=0.25)       # uy suvog'i
BEZAK = Boyoq("cfa674", "bezak", 1.2)
TOQUV = Boyoq("d6b184", "toquv", 1.2)
YULDUZ = Boyoq("ffffff", "yulduz", 1.2, ola=0.05)
GIRIH = Boyoq("ffffff", "girih", 4.0, ola=0.05)
BANNOI = Boyoq("ffffff", "bannoi", 3.0, ola=0.05)
ESHIK = Boyoq("ffffff", "eshik", 2.4, en=0.42, ola=0.04)
IKAT = Boyoq("ffffff", "ikat", 0.8, ola=0.05)
KIGIZ = Boyoq("ffffff", "kigiz", 0.5, ola=0.05)
FERUZA = Boyoq("23969b", ola=0.10, burchak=45)
KOK = Boyoq("1d3f86", ola=0.08)
OQ = Boyoq("e2d5b8", ola=0.06)
YOGOCH = Boyoq("7d5533", ola=0.16, burchak=50)
YOGOCH_T = Boyoq("5b3a22", ola=0.16, burchak=50)
TOM = Boyoq("bf9a6c", ola=0.14, burchak=40, soya=0.8)
QORA = Boyoq("2b2018", ola=0.03)
TOSH = Boyoq("a08a6e", ola=0.2, burchak=50)


def shov(x, y, z, k=1.0):
    return noise.noise(Vector((x * k, y * k, z * k)))


def teskari(q):
    """Orqa yuz: birinchi nuqta saqlanadi, shunda diagonal bir xil bo'lib, ikki yuz bir-birini teshmaydi."""
    return [q[0]] + list(q[:0:-1])


def ravoq(a, zs, za, n):
    """O'tkir ravoqning chap yarmi: (x, z) lar, tayanchdan uchigacha. a: yarim eni."""
    H = za - zs
    if H < a * 1.001:
        H = a * 1.001
    R = (a * a + H * H) / (2 * a)
    t1 = math.atan2(H, R - a)
    p = []
    for i in range(n + 1):
        t = t1 * i / n
        p.append((-a + R - R * math.cos(t), zs + R * math.sin(t) * ((za - zs) / H)))
    p[-1] = (0.0, za)
    return p


class Tor:
    def __init__(s, nom, uzoq=False, naqshli=None):
        s.nom, s.uzoq = nom + ("_uzoq" if uzoq else ""), uzoq
        s.naqshli = (not uzoq) if naqshli is None else naqshli
        s.V, s.F = [], []        # F: (idx, boyoq, uv yoki None, silliq)
        s.toqsoya = []           # faqat soya uchun uchburchaklar (qo'shni bo'laklar)
        s.ustun_yoq = False
        s.yaruv = None           # (x,y,z)->ko'paytuvchi, ixtiyoriy
        s.mah_normal = {}

    # -- asosiy yuza
    def yuza(s, pts, st, b, silliq=False):
        """pts: tashqaridan qaraganda soat miliga teskari. st: metrdagi (gorizontal, vertikal)."""
        if b.naqsh and s.naqshli and st is not None:
            for P, S in s._qator(pts, st, b):
                s._qosh(P, S, b, silliq)
        else:
            s._qosh(pts, None, b, silliq)

    def _qator(s, pts, st, b):
        t = [q[1] for q in st]
        k0, k1 = math.floor(min(t) / b.h + 1e-4), math.ceil(max(t) / b.h - 1e-4)
        if k1 <= k0:
            k1 = k0 + 1
        for k in range(k0, k1):
            P = [(np.asarray(p, float), q) for p, q in zip(pts, st)]
            for lim, yuq in ((k * b.h, False), ((k + 1) * b.h, True)):
                N = []
                for i in range(len(P)):
                    (p, q), (p2, q2) = P[i], P[(i + 1) % len(P)]
                    d1 = (lim - q[1]) if yuq else (q[1] - lim)
                    d2 = (lim - q2[1]) if yuq else (q2[1] - lim)
                    if d1 >= -1e-5:
                        N.append((p, q))
                    if (d1 > 1e-5 and d2 < -1e-5) or (d1 < -1e-5 and d2 > 1e-5):
                        f = d1 / (d1 - d2)
                        N.append((p + (p2 - p) * f, (q[0] + (q2[0] - q[0]) * f, lim)))
                P = N
                if len(P) < 3:
                    break
            if len(P) >= 3:
                yield [p for p, _ in P], [(q[0], min(max(q[1] / b.h - k, 0), 1)) for _, q in P]

    def _qosh(s, pts, st, b, silliq):
        i0 = len(s.V)
        s.V.extend([tuple(float(c) for c in p) for p in pts])
        uv = None
        if st is not None:
            y = YOL[b.naqsh]
            eni = y["katak"] * b.h * b.en
            uv = [(q[0] / eni, y["v0"] + (y["v1"] - y["v0"]) * q[1]) for q in st]
        s.F.append((list(range(i0, i0 + len(pts))), b, uv, silliq))

    # -- bo'laklar
    def panel(s, a, b_, c, d, boyoq, nu=1, nv=1, st=None, silliq=False):
        """To'rt burchak: a past-chap, b past-o'ng, c yuqori-o'ng, d yuqori-chap (tashqaridan)."""
        a, b_, c, d = (np.asarray(q, float) for q in (a, b_, c, d))
        en, bo = np.linalg.norm(b_ - a), max(np.linalg.norm(d - a), 1e-6)
        s0, t0 = st if st else (0, 0)

        def P(u, v):
            return (a * (1 - u) + b_ * u) * (1 - v) + (d * (1 - u) + c * u) * v
        for j in range(nv):
            for i in range(nu):
                q = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]
                s.yuza([P(*k) for k in q], [(s0 + k[0] * en, t0 + k[1] * bo) for k in q], boyoq, silliq)

    def devor(s, p0, p1, z0, z1, boyoq, nu=1, nv=1, t0=None):
        """Tik devor. Yo'nalish p0->p1, old tomoni o'ngda (oldi: +x yo'nalish, normal -y)."""
        s.panel((*p0, z0), (*p1, z0), (*p1, z1), (*p0, z1), boyoq, nu, nv, st=(0, z0 if t0 is None else t0))

    def quti(s, x0, x1, y0, y1, z0, z1, boyoq, tom=None, past=False, tor=0.0, nu=1, nv=1, tomsiz=False):
        """Quti; tor: yuqoriga torayish (metr, har tomondan)."""
        k = tor
        B = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        T = [(x0 + k, y0 + k), (x1 - k, y0 + k), (x1 - k, y1 - k), (x0 + k, y1 - k)]
        for i in range(4):
            j = (i + 1) % 4
            s.panel((*B[i], z0), (*B[j], z0), (*T[j], z1), (*T[i], z1), boyoq, nu, nv, st=(0, z0))
        if not tomsiz:
            s.panel((*T[0], z1), (*T[1], z1), (*T[2], z1), (*T[3], z1), tom or boyoq)
        if past:
            s.panel((*B[3], z0), (*B[2], z0), (*B[1], z0), (*B[0], z0), boyoq)

    def aylana(s, cx, cy, prof, n, boyoq, a0=0.0, a1=2 * PI, silliq=True, qovurga=None, naqsh_soni=None, ich=False,
               fz=0.0):
        """Aylanma sirt. prof: [(r, z)] pastdan yuqoriga. qovurga(burchak, t)->radius ko'paytuvchisi.
        naqsh_soni: aylanada nechta katak (butun son). ich: ichki tomoni ko'rinadi."""
        L = [0.0]
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            L.append(L[-1] + math.hypot(r1 - r0, z1 - z0))
        rr = max(r for r, _ in prof)
        uz = rr * (a1 - a0)
        if boyoq.naqsh:
            y = YOL[boyoq.naqsh]
            kat = boyoq.h * boyoq.en
            if naqsh_soni is None:
                naqsh_soni = max(1, round(uz / kat))
                if boyoq.naqsh in ("gisht", "paxsa"):
                    naqsh_soni = max(1, round(uz / kat / y["katak"])) * y["katak"]
            uz = naqsh_soni * kat
        z00 = prof[0][1]

        def P(i, j):
            a = a0 + (a1 - a0) * (i + fz) / n
            r, z = prof[j]
            if qovurga:
                r *= qovurga(a, j / (len(prof) - 1))
            return (cx + r * math.cos(a), cy + r * math.sin(a), z)
        for j in range(len(prof) - 1):
            for i in range(n):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if prof[j + 1][0] < 1e-6:
                    q = q[:3]
                if prof[j][0] < 1e-6:
                    q = [(i, j), (i + 1, j + 1), (i, j + 1)]
                if ich:
                    q = q[::-1]
                s.yuza([P(*k) for k in q], [(k[0] / n * uz, z00 + L[k[1]] if boyoq.naqsh in ("gisht", "paxsa") else L[k[1]])
                                            for k in q], boyoq, silliq)

    def disk(s, cx, cy, z, r, n, boyoq, past=False):
        p = [(cx + r * math.cos(2 * PI * i / n), cy + r * math.sin(2 * PI * i / n), z) for i in range(n)]
        if past:
            p = p[::-1]
        s.yuza(p, [(q[0], q[1]) for q in p], boyoq)

    def ravoqli(s, p0, p1, z0, z1, boyoq, eni, zs, za, chuqur=0.0, orqa=None, ichi=None, zp=None, sx=None, n=4,
                t0=None, nq=1, ochiq=False, tepa=None, rang_tepa=None):
        """Ravoqli devor: p0->p1, z0..z1, ravoq eni `eni`, tayanch zs, uchi za, osti zp (z0 dan past emas).
        chuqur: ichkariga. orqa: orqa devor bo'yog'i (None va ochiq=True: teshik)."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        W = np.linalg.norm(p1 - p0)
        d = (p1 - p0) / W
        m = np.array([-d[1], d[0]])  # ichkariga
        sx = W / 2 if sx is None else sx
        zp = z0 if zp is None else zp
        ichi = ichi or boyoq
        a = eni / 2

        def P(x, z, ch=0.0):
            q = p0 + d * x + m * ch
            return (q[0], q[1], z)

        def Y(pl, b, ch=0.0):
            s.yuza([P(x, z, ch) for x, z in pl], [(x, z if t0 is None else z - z0 + t0) for x, z in pl], b)
        R = ravoq(a, zs, za, n)
        chap = [(sx - a, zp)] + [(sx + x, z) for x, z in R]
        if zp > z0 + 1e-4:
            Y([(0, z0), (W, z0), (W, zp), (0, zp)], boyoq)
        bt = rang_tepa or boyoq
        for (xa, za_), (xb, zb) in zip(chap, chap[1:]):
            bb = boyoq if zb <= zs + 1e-6 else bt
            if zb - za_ < 1e-5:
                continue
            Y([(0, za_), (xa, za_), (xb, zb), (0, zb)], bb)
            Y([(2 * sx - xa, za_), (W, za_), (W, zb), (2 * sx - xb, zb)], bb)
        if z1 > za + 1e-4:
            Y([(0, za), (sx, za), (sx, z1), (0, z1)], bt)
            Y([(sx, za), (W, za), (W, z1), (sx, z1)], bt)
        if chuqur > 0:
            L = 0
            for (xa, za_), (xb, zb) in zip(chap, chap[1:]):
                l1 = L + math.hypot(xb - xa, zb - za_)
                for k in range(nq):
                    c0, c1 = chuqur * k / nq, chuqur * (k + 1) / nq
                    s.yuza([P(xa, za_, c0), P(xa, za_, c1), P(xb, zb, c1), P(xb, zb, c0)],
                           [(c0, za_), (c1, za_), (c1, zb), (c0, zb)], ichi)
                    s.yuza([P(2 * sx - xa, za_, c1), P(2 * sx - xa, za_, c0), P(2 * sx - xb, zb, c0), P(2 * sx - xb, zb, c1)],
                           [(c1, za_), (c0, za_), (c0, zb), (c1, zb)], ichi)
                L = l1
            if orqa is not None and not ochiq:
                for (xa, za_), (xb, zb) in zip(chap, chap[1:]):
                    q = [(xa, za_), (2 * sx - xa, za_), (2 * sx - xb, zb), (xb, zb)]
                    if abs(xb - sx) < 1e-6:
                        q = q[:3]
                    Y(q, orqa, chuqur)
            if zp > z0 + 1e-4:
                s.yuza([P(sx - a, zp), P(sx + a, zp), P(sx + a, zp, chuqur), P(sx - a, zp, chuqur)],
                       [(0, 0), (eni, 0), (eni, chuqur), (0, chuqur)], ichi)

    def gumbaz(s, cx, cy, z, r, h, n, boyoq, nv=6, qovurga=0, amp=0.05, shish=0.0, uch=0.0, ich=False):
        """O'tkir gumbaz: r radius, h balandlik; shish: bel qismi bo'rtishi; qovurga: soni."""
        R = ravoq(r, 0, h, nv * 2)
        prof = []
        for i in range(0, len(R), 2):
            x, zz = R[i]
            t = zz / h
            prof.append((max(-x * (1 + shish * math.sin(PI * min(t * 1.6, 1.0))), 0.0), z + zz))
        prof[-1] = (0.0, z + h)
        f = None
        if qovurga:
            def f(a, t):
                return 1 + amp * (abs(math.sin(a * qovurga / 2)) ** 0.7 - 0.6) * (1 - t ** 3)
        s.aylana(cx, cy, prof, n, boyoq, qovurga=f, ich=ich)
        if uch:
            s.aylana(cx, cy, [(0.10 * uch, z + h - 0.12), (0.05 * uch, z + h + 0.5 * uch), (0.16 * uch, z + h + 0.62 * uch),
                              (0.03 * uch, z + h + 0.8 * uch), (0, z + h + 1.3 * uch)], 5, Boyoq("c08d3c"))

    def shar(s, c, r, boyoq, n=8, nv=5, ezik=(1, 1, 1), shovq=0.0, k=0.6, seed=0, past=None):
        """Notekis shar (tosh, qop, barg to'pi)."""
        i0 = len(s.V)
        prof = [(math.sin(PI * j / nv), -math.cos(PI * j / nv)) for j in range(nv + 1)]
        s.aylana(0, 0, prof, n, boyoq)
        s.eg(i0, lambda p: s._shar_nuqta(p, c, r, ezik, shovq, k, seed, past))

    @staticmethod
    def _shar_nuqta(p, c, r, e, q, k, seed, past):
        m = 1 + q * 2.0 * shov(p[0] + seed * 3.7, p[1] - seed * 1.3, p[2] + seed, k * 2)
        z = c[2] + p[2] * r * e[2] * m
        if past is not None:
            z = max(z, past)
        return (c[0] + p[0] * r * e[0] * m, c[1] + p[1] * r * e[1] * m, z)

    def tayoq(s, a, b_, r0, r1, boyoq, n=6, uchlar=True, nv=1):
        """Ikki nuqta orasidagi yumaloq yog'och."""
        a, b_ = np.asarray(a, float), np.asarray(b_, float)
        d = b_ - a
        L = np.linalg.norm(d)
        d = d / L
        t = np.cross(d, [0, 0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0, 0])
        t /= np.linalg.norm(t)
        w = np.cross(d, t)

        def P(i, v):
            r = r0 + (r1 - r0) * v
            q = 2 * PI * i / n
            return a + d * L * v + (t * math.cos(q) + w * math.sin(q)) * r
        for j in range(nv):
            for i in range(n):
                q = [(i, j / nv), (i + 1, j / nv), (i + 1, (j + 1) / nv), (i, (j + 1) / nv)]
                s.yuza([P(*k) for k in q], None, boyoq, True)
        if uchlar:
            s.yuza([P(i, 0) for i in range(n)][::-1], None, boyoq)
            s.yuza([P(i, 1) for i in range(n)], None, boyoq)

    # -- o'zgartirish
    def eg(s, i0, f, i1=None):
        for i in range(i0, len(s.V) if i1 is None else i1):
            s.V[i] = tuple(float(c) for c in f(s.V[i]))

    def bur(s, i0, burchak, c=(0, 0), kochir=(0, 0, 0)):
        ca, sa = math.cos(burchak), math.sin(burchak)
        s.eg(i0, lambda p: (c[0] + (p[0] - c[0]) * ca - (p[1] - c[1]) * sa + kochir[0],
                            c[1] + (p[0] - c[0]) * sa + (p[1] - c[1]) * ca + kochir[1], p[2] + kochir[2]))

    def soya_yuza(s, pts):
        s.toqsoya.append([tuple(map(float, p)) for p in pts])

    def uchb(s):
        return sum(len(f[0]) - 2 for f in s.F)

    # -- tayyorlash
    def tayyor(s, nurlar=40, uzun=14.0, asos=1.6, kuch=0.80, qoldir=False, yer=True, eski=1.0):
        V = np.array(s.V)
        # ustma-ust nuqtalar birlashadi: silliqlash va soya uchun
        kal = np.round(V * 500).astype(np.int64)
        _, un, inv = np.unique(kal, axis=0, return_index=True, return_inverse=True)
        inv = inv.reshape(-1)
        N, A, tri = [], [], []
        for idx, b, uv, sm in s.F:
            p = V[idx]
            n = np.zeros(3)
            for i in range(1, len(idx) - 1):
                n += np.cross(p[i] - p[0], p[i + 1] - p[0])
            L = np.linalg.norm(n)
            N.append(n / L if L > 1e-12 else np.array([0, 0, 1.0]))
            A.append(L)
        qosh = {}
        for fi, f in enumerate(s.F):
            for i in f[0]:
                qosh.setdefault(inv[i], []).append(fi)
        # soya daraxti
        T = [(tuple(V[f[0][0]]), tuple(V[f[0][i]]), tuple(V[f[0][i + 1]])) for f in s.F for i in range(1, len(f[0]) - 1)]
        for q in s.toqsoya:
            T += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
        bvh = BVHTree.FromPolygons([v for t in T for v in t], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(T))])
        r = np.random.default_rng(7)
        i = np.arange(nurlar) + 0.5
        fi, z = PI * (3 - math.sqrt(5)) * i, np.sqrt(1 - i / nurlar)
        yarim = np.stack([np.sqrt(1 - z * z) * np.cos(fi), np.sqrt(1 - z * z) * np.sin(fi), z], 1)

        kesh = {}

        def ochiqlik(p, n, k):
            kk = (k, tuple(np.round(n * 6).astype(int)), tuple(np.round(p * 4).astype(int)))
            if kk in kesh:
                return kesh[kk]
            t = np.cross(n, [0, 0, 1.0] if abs(n[2]) < 0.9 else [1.0, 0, 0])
            t /= np.linalg.norm(t)
            w = np.cross(n, t)
            D = yarim[:, :1] * t + yarim[:, 1:2] * w + yarim[:, 2:] * n
            o = p + n * 0.03
            jami = 0.0
            O = Vector(o)
            for d in D:
                h = bvh.ray_cast(O, Vector(d), uzun)
                if h[0] is not None:
                    jami += min(1.0, 0.10 + 0.9 * (h[3] / uzun) ** 0.8)
                    continue
                if yer and d[2] < 0 and o[2] > 0:
                    m = o[2] / -d[2]
                    jami += 0.55 + 0.45 * min(1, m / 10)
                else:
                    jami += 1.0
            kesh[kk] = jami / nurlar
            return kesh[kk]

        if s.uzoq:
            kuch *= 0.7
        zmin, zmax = max(0, V[:, 2].min()), V[:, 2].max()
        chiq = {0: ([], [], [], []), 1: ([], [], [], [])}
        for fi_, (idx, b, uv, sm) in enumerate(s.F):
            if A[fi_] < 1e-9:
                continue
            mk = V[idx].mean(0)
            burch = []
            for k, i in enumerate(idx):
                p = V[i]
                n = N[fi_]
                q = np.zeros(3)
                for g in qosh[inv[i]]:
                    if g == fi_ or N[g] @ n > b.burchak:
                        q += N[g] * A[g]
                n2 = q / max(np.linalg.norm(q), 1e-12)
                if s.mah_normal:
                    n2 = s.mah_normal.get(fi_, {}).get(k, n2)
                ich = mk - p
                L = np.linalg.norm(ich)
                pp = p + ich * (0.35 if s.uzoq else min(0.12 / max(L, 1e-6), 0.35))
                o = ochiqlik(pp, n, inv[i]) if b.soya > 0 else 1.0
                o = 1 - (1 - o) * b.soya
                # rang: olachiplik, yer yaqinida namlik va kir, tepada oftob oqartirgani
                c = b.rang if (uv is not None or not b.naqsh) else b.yassi
                e = b.ola * eski * b.eskir
                ton = 1 + e * (0.9 * shov(p[0], p[1], p[2], 0.23) + 0.7 * shov(p[0] + 31, p[1], p[2] * 0.5, 0.9))
                ton += b.tik * 0.16 * eski * shov(p[0] * 1.6, p[1] * 1.6, p[2] * 0.12 + 9, 1.0)
                h = p[2]
                kir = max(0.0, 1 - max(h, 0) / asos) * b.eskir * eski * (0.25 if s.uzoq else 1)
                c = c * ton * (1 - 0.36 * kir * np.array([0.72, 0.95, 1.15]))
                if zmax > 3:
                    u = min(1, max(0, (h - zmin) / (zmax - zmin)))
                    c = c * (1 + 0.07 * u * b.eskir)
                if n[2] > 0.7:
                    c = c * (1 + 0.05 * b.eskir)
                f = max(0.0, min(1.0, (o - 0.12) / 0.80)) ** 0.85
                s_ = (1 - kuch) + kuch * f
                c = c * s_ * (np.array([1.05, 0.98, 0.93]) * (1 - f) + f)
                if s.yaruv:
                    c = c * s.yaruv(p)
                burch.append((p, n2, np.clip(c, 0.004, 1.0), uv[k] if uv is not None else (0, 0)))
            m = 1 if uv is not None else 0
            P, Q, C, U = chiq[m]
            for i in range(1, len(idx) - 1):
                if np.linalg.norm(np.cross(burch[i][0] - burch[0][0], burch[i + 1][0] - burch[0][0])) < 1e-7:
                    continue
                for g in (burch[0], burch[i], burch[i + 1]):
                    P.append(g[0]), Q.append(g[1]), C.append(g[2]), U.append(g[3])
        n = glb_yoz(os.path.join(GLB, s.nom + ".glb"), s.nom, chiq)
        fz = V if s.uzoq else V[V[:, 2] > -0.2]
        hajm = [round(float(fz[:, i].max() - (0 if i == 2 else fz[:, i].min())), 1) for i in (0, 2, 1)]
        rad = round(float(np.hypot(fz[:, 0], fz[:, 1]).max()), 1)
        rek = {"nom": s.nom, "uch": n, "hajm": hajm, "tepa": round(float(V[:, 2].max()), 1), "radius": rad,
               "material": [k for k, m in (("rang", 0), ("naqsh", 1)) if chiq[m][0]],
               "kb": os.path.getsize(os.path.join(GLB, s.nom + ".glb")) // 1024}
        os.makedirs("/tmp/bino_sinov/r", exist_ok=True)
        json.dump(rek, open(f"/tmp/bino_sinov/r/{s.nom}.json", "w"))
        print(f"{s.nom:26} {n:5} uchb  {hajm}  {rek['kb']} KB", flush=True)
        return n


def glb_yoz(fayl, nom, chiq):
    """GLB: Y yuqoriga, old tomon -Z. (x, y, z) -> (-x, z, y)  [180 gradus burilgan: old -Y edi]."""
    bufer, view, acc, prim = b"", [], [], []
    jami = 0

    def qosh(a, tur, komp, nishon, norm=False, mm=False):
        nonlocal bufer
        d = a.tobytes()
        view.append({"buffer": 0, "byteOffset": len(bufer), "byteLength": len(d), "target": nishon})
        bufer += d + b"\0" * (-len(d) % 4)
        q = {"bufferView": len(view) - 1, "componentType": komp, "count": len(a), "type": tur}
        if norm:
            q["normalized"] = True
        if mm:
            q["min"], q["max"] = [float(x) for x in a.min(0)], [float(x) for x in a.max(0)]
        acc.append(q)
        return len(acc) - 1
    mats = []
    for m, mn in ((0, "rang"), (1, "naqsh")):
        P, Q, C, U = chiq[m]
        if not P:
            continue
        P, Q, C, U = (np.array(a, float) for a in (P, Q, C, U))
        P = np.stack([-P[:, 0], P[:, 2], P[:, 1]], 1)
        Q = np.stack([-Q[:, 0], Q[:, 2], Q[:, 1]], 1)
        C = np.concatenate([C, np.ones((len(C), 1))], 1)
        # Godot Compatibility nuqta rangini doim sRGB deb oladi (o'lchangan), shuning uchun rang sRGB yoziladi.
        # Mobile/Forward+ da bir xil chiqishi uchun materialda vertex_color_is_srgb = true.
        if SRGB:
            C[:, :3] = np.where(C[:, :3] <= 0.0031308, C[:, :3] * 12.92, 1.055 * C[:, :3] ** (1 / 2.4) - 0.055)
        kal = np.concatenate([np.round(P * 1000), np.round(Q * 60), np.round(C * 255), np.round(U * 2000)], 1).astype(np.int64)
        _, un, inv = np.unique(kal, axis=0, return_index=True, return_inverse=True)
        inv = inv.reshape(-1)
        P, Q, C, U = P[un], Q[un], C[un], U[un]
        at = {"POSITION": qosh(P.astype("<f4"), "VEC3", 5126, 34962, mm=True),
              "NORMAL": qosh(Q.astype("<f4"), "VEC3", 5126, 34962),
              "COLOR_0": qosh((C * 65535 + 0.5).astype("<u2"), "VEC4", 5123, 34962, norm=True)}
        if m == 1:
            at["TEXCOORD_0"] = qosh(U.astype("<f4"), "VEC2", 5126, 34962)
        ix = qosh(inv.astype("<u2" if len(P) < 65535 else "<u4"), "SCALAR", 5123 if len(P) < 65535 else 5125, 34963)
        jami += len(inv) // 3
        pbr = {"metallicFactor": 0.0, "roughnessFactor": 0.95}
        if m == 1:
            pbr["baseColorTexture"] = {"index": 0}
        mats.append({"name": mn, "pbrMetallicRoughness": pbr, "doubleSided": False})
        prim.append({"attributes": at, "indices": ix, "material": len(mats) - 1})
    g = {"asset": {"version": "2.0", "generator": "Karvon bino skriptlari"}, "scene": 0, "scenes": [{"nodes": [0]}],
         "nodes": [{"mesh": 0, "name": nom}], "meshes": [{"name": nom, "primitives": prim}], "materials": mats,
         "accessors": acc, "bufferViews": view, "buffers": [{"byteLength": len(bufer)}]}
    if any(m["name"] == "naqsh" for m in mats):
        g["images"] = [{"uri": "naqsh.png", "name": "naqsh"}]
        g["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
        g["textures"] = [{"sampler": 0, "source": 0}]
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(fayl, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(bufer)))
        f.write(struct.pack("<II", len(j), 0x4E4F534A) + j)
        f.write(struct.pack("<II", len(bufer), 0x004E4942) + bufer)
    return jami
