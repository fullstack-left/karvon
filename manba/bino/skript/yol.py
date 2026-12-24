"""Yo'l bo'yi: quduq, sardoba, Raboti Malik peshtog'i, rabotlar, katta karvonsaroy, o'tov, chodir, gulxan, kema."""
import math

import numpy as np

from asos import *  # noqa: F403
from shahar import burj, eshik_qoy, deraza, kungura, kuza, loy_quti, tosin_uchlari

ROYXAT = {}


def bino(nom):
    def q(f):
        ROYXAT[nom] = f
        return f
    return q


CHARM = Boyoq("8a5a34", ola=0.15, burchak=60)
ARQON = Boyoq("b89a68", ola=0.1, burchak=80)


@bino("quduq_quruq")
def quduq_quruq(t):
    """Suvi yo'q: oxurida qum."""
    quduq(t, "c79c68")


@bino("quduq")
def quduq(t, oxur="3f5f5e"):
    """Quduq: xom g'isht halqa, ayri yog'och, g'altak, charm chelak, oxur."""
    u = t.uzoq
    n = 8 if u else 12
    b = PAXSA.bosh(h=0.9, burchak=45)
    t.aylana(0, 0, [(1.42, -1.5), (1.30, 0.55), (1.22, 0.78), (0.98, 0.80), (0.92, 0.55)][: 5], n, b)
    t.aylana(0, 0, [(0.92, 0.10), (0.92, 0.56)], n, b.bosh(naqsh=None, rang="8a6a48"), ich=True)
    t.disk(0, 0, 0.12, 0.93, n, QORA.bosh(rang="15130f", eskir=0))
    if u:
        for s_ in (-1, 1):
            t.tayoq((s_ * 1.5, 0, -0.4), (s_ * 1.42, 0, 2.3), 0.1, 0.08, YOGOCH, 3, uchlar=False)
        t.tayoq((-1.7, 0, 2.3), (1.7, 0, 2.3), 0.07, 0.07, YOGOCH, 3)
        t.quti(1.9, 2.6, -1.5, 1.5, -0.3, 0.55, YOGOCH)
        t.tayyor(asos=0.6)
        return
    for s_ in (-1, 1):  # ayri ustunlar
        t.tayoq((s_ * 1.56, 0.02, -1.0), (s_ * 1.46, 0, 1.9), 0.10, 0.085, YOGOCH, 5, uchlar=False)
        t.tayoq((s_ * 1.46, 0, 1.85), (s_ * 1.42, 0.22, 2.42), 0.075, 0.05, YOGOCH, 4)
        t.tayoq((s_ * 1.46, 0, 1.85), (s_ * 1.42, -0.20, 2.40), 0.075, 0.05, YOGOCH, 4)
        t.tayoq((s_ * 2.0, 0.85, -0.6), (s_ * 1.48, 0.03, 1.6), 0.055, 0.05, YOGOCH_T, 4, uchlar=False)
    t.tayoq((-1.85, 0, 2.05), (1.85, 0, 2.05), 0.065, 0.06, YOGOCH_T, 6)
    i0 = len(t.V)  # g'altak
    t.aylana(0, 0, [(0.10, -0.16), (0.23, -0.13), (0.12, -0.05), (0.12, 0.05), (0.23, 0.13), (0.10, 0.16)], 8, YOGOCH)
    t.eg(i0, lambda p: (p[2], p[0], p[1] + 2.05))
    t.tayoq((0.0, -0.18, 2.05), (0.02, -0.16, 1.16), 0.018, 0.018, ARQON, 3, uchlar=False)
    t.tayoq((0.0, 0.18, 2.05), (0.9, 1.0, 0.55), 0.018, 0.018, ARQON, 3, uchlar=False)
    # charm chelak
    t.aylana(0.02, -0.16, [(0.0, 0.70), (0.13, 0.72), (0.20, 0.92), (0.19, 1.06)], 7, CHARM)
    t.aylana(0.02, -0.16, [(0.17, 0.95), (0.19, 1.06)], 7, CHARM.bosh(rang="4d3220"), ich=True)
    t.disk(0.02, -0.16, 0.96, 0.17, 7, QORA)
    for a in (0, PI):
        t.tayoq((0.02 + 0.18 * math.cos(a), -0.16, 1.05), (0.02, -0.16, 1.24), 0.012, 0.012, ARQON, 3, uchlar=False)
    # arqon o'rami, oxur
    t.aylana(0.95, 1.15, [(0.32, 0.0), (0.34, 0.10), (0.20, 0.14)], 7, ARQON)
    y0, y1 = -1.55, 1.55
    ox = YOGOCH.bosh(rang="8a6540")
    t.quti(2.05, 2.75, y0, y1, -0.5, 0.52, ox, tor=-0.06, tomsiz=True, nu=1)
    X0, X1, Y0, Y1 = 1.99, 2.81, y0 - .06, y1 + .06
    k = 0.10
    P, Q = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], [(X0 + k, Y0 + k), (X1 - k, Y0 + k), (X1 - k, Y1 - k), (X0 + k, Y1 - k)]
    for i in range(4):
        j = (i + 1) % 4
        t.yuza([(*P[i], .52), (*P[j], .52), (*Q[j], .52), (*Q[i], .52)], None, ox)
        t.yuza([(*Q[j], .30), (*Q[i], .30), (*Q[i], .52), (*Q[j], .52)], None, ox)
    t.yuza([(*q, .36) for q in Q], None, Boyoq(oxur, ola=0.03, eskir=0))
    for i, (x, y, r) in enumerate(((-1.5, -1.0, .26), (-1.0, -1.45, .2), (1.4, -1.2, .24), (-1.65, .9, .2))):
        t.shar((x, y, 0.05), r, TOSH, 5, 3, (1, 1, .8), .3, seed=i)
    t.tayyor(asos=0.6, uzun=4)


# ---- Sardoba ------------------------------------------------------------------------------------
def _sardoba(t, xaroba):
    u = t.uzoq
    b, bt = GISHT.bosh(h=2.4), GISHT_T.bosh(h=2.4)
    R, H = 6.4, 6.6
    n = 14 if u else 36
    # past doira devor (tambur), tepasi zinapoya kabi
    t.aylana(0, 0, [(R + 0.75, -1.8), (R + 0.7, 1.1), (R + 0.62, 1.25), (R + 0.05, 1.3)], n, b)
    pog = 7  # g'isht pog'onalar: haqiqiy sardobalarda gumbaz siniq-siniq ko'tariladi
    prof = [(R * math.cos(PI / 2 * (j / pog) ** 1.06), 1.25 + (H - 0.6) * math.sin(PI / 2 * (j / pog) ** 1.06)) for j in range(pog + 1)]
    if not xaroba:
        if u:
            t.gumbaz(0, 0, 1.25, R, H - 0.6, n, b, nv=4)
        else:
            for j in range(pog - 1):
                (r0, z0), (r1, z1) = prof[j], prof[j + 1]
                t.aylana(0, 0, [(r0, z0), (r0 - 0.35 * (r0 - r1), z0 + (z1 - z0) * .75), (r1 + 0.13, z1 - 0.02), (r1, z1)], n, b if j % 2 else b.bosh(rang="c8a06f"))
            r1, z1 = prof[pog - 1]
            t.aylana(0, 0, [(r1, z1), (0.75, z1 + 0.35)], n, b)
        zt = prof[pog - 1][1] + 0.3
        t.aylana(0, 0, [(0.95, zt - 0.1), (0.9, zt + 0.75), (0.55, zt + 0.95), (0, zt + 1.25)], 6 if u else 12, bt)
        if not u:
            for i in range(4):
                a = PI / 4 + i * PI / 2
                d = np.array([-math.sin(a), math.cos(a)]) * 0.17
                x, y = 0.97 * math.cos(a), 0.97 * math.sin(a)
                t.devor((x - d[0], y - d[1]), (x + d[0], y + d[1]), zt + .1, zt + .6, QORA)
    else:
        # yarmi qulagan: tashqi va ichki qobiq, singan chet qalinligi
        n, m = (12, 2) if u else (40, 7)
        qal = 0.75

        def kes(i):   # shu burchakda gumbaz qayergacha saqlangan (0..1)
            a = 2 * PI * (i % n) / n + 0.6
            q = .60 + .40 * math.cos(a) + (.16 * shov(math.cos(a) * 3.1, math.sin(a) * 3.1, 2) + .07 * shov(i % n * 1.7, 3, 1))
            return min(.93, max(.13, q))

        def P(i, j, r_):
            a = 2 * PI * i / n + 0.6
            v = kes(i) * j / m
            f = PI / 2 * v
            k = 1 + (0.02 * shov(math.cos(a) * 3, math.sin(a) * 3, v * 3) if not u else 0)
            rr, zz = (R - r_) * k, (H - 0.6 - r_) * k
            return (rr * math.cos(f) * math.cos(a), rr * math.cos(f) * math.sin(a), 1.25 + zz * math.sin(f))
        ic = bt.bosh(rang="b08a5e")
        sin = bt.bosh(naqsh=None, rang="b98f62", ola=0.25, burchak=25)
        L = 2 * PI * R / n
        for i in range(n):
            for j in range(m):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                st = [(k[0] * L, 9.5 * kes(k[0]) * k[1] / m) for k in q]
                t.yuza([P(*k, 0) for k in q], st, b.bosh(burchak=30), True)
                t.yuza([P(*k, qal) for k in q][::-1], st[::-1], ic, True)
            t.yuza([P(i, m, 0), P(i + 1, m, 0), P(i + 1, m, qal), P(i, m, qal)], None, sin)
        t.aylana(0, 0, [(R - qal, -1.0), (R - qal, 1.3)], n, ic, ich=True)
        t.aylana(0, 0, [(R - qal, 1.3), (R + .05, 1.3)][::-1], n, bt.bosh(naqsh=None), ich=False)
        # ichida qum uyumi, ozgina suv
        i0 = len(t.V)
        qum = Boyoq("c99b68", ola=0.12, burchak=80, eskir=0.3)
        nn = 10 if u else 20
        t.aylana(0, 0, [(5.7, 0.95), (4.2, 0.55), (2.4, 0.32), (0, 0.28)][:: 1], nn, qum)
        t.eg(i0, lambda p: (p[0], p[1], p[2] + 0.35 * max(0, shov(p[0], p[1], 0, .4))))
        t.disk(0.9, 0.3, 0.42, 1.9, 7 if u else 14, Boyoq("33504c", ola=0.02, eskir=0, soya=0.4))
        if not u:
            r = np.random.default_rng(5)
            for i in range(16):
                a = PI + 0.6 + r.normal(0, 0.55)
                d = r.uniform(3.5, 8.6)
                s_ = r.uniform(0.22, 0.6)
                i0 = len(t.V)
                t.quti(-s_, s_, -s_ * .7, s_ * .7, -s_ * .8, s_ * .5, bt.bosh(naqsh=None, ola=.25), tor=s_ * .12)
                q1, q2 = r.uniform(0, 6), r.uniform(-.5, .5)
                t.eg(i0, lambda p: (p[0], p[1] * math.cos(q2) - p[2] * math.sin(q2), p[1] * math.sin(q2) + p[2] * math.cos(q2)))
                t.bur(i0, q1, kochir=(d * math.cos(a), d * math.sin(a), 0.5 if d < 5.5 else 0.12))
    # kirish: old tomonda peshtoqcha, ichkariga tushadigan zina
    w, y0, y1 = 2.1, -R - 2.6, -R * 0.80
    zt = 4.4 if not xaroba else 3.6
    ort = bt.bosh(naqsh=None, rang="4d3826")
    t.ravoqli((-w, y0), (w, y0), -1.5, zt, b, 2.1, 1.7, 2.9, chuqur=2.4, orqa=ort, n=2 if u else 4, nq=1 if u else 2, ichi=bt)
    for s_ in (-1, 1):
        p = [(s_ * w, y0), (s_ * w, y1)]
        t.devor(*(p if s_ > 0 else p[::-1]), -1.5, zt, b, 1 if u else 2)
    t.devor((w, y1 + .3), (-w, y1 + .3), 1.5, zt, b)
    t.panel((-w, y0, zt), (w, y0, zt), (w, y1 + .3, zt), (-w, y1 + .3, zt), TOM)
    if not u:
        t.quti(-w - .08, w + .08, y0 - .08, y0 + .4, zt - .1, zt + .18, bt.bosh(naqsh=None))
        t.quti(-w + .15, w - .15, y0 - .07, y0 + .1, 3.2 if not xaroba else 2.98, 3.9 if not xaroba else 3.45, BEZAK.bosh(h=.7 if not xaroba else .47))
        for i in range(3):
            t.quti(-1.0, 1.0, y0 + .5 + i * .6, y0 + 2.4, 0.02, 0.05 + 0.0 * i, bt.bosh(naqsh=None, rang="8f7050"))
    t.tayyor(asos=1.2, uzun=11)


@bino("sardoba")
def sardoba(t):
    _sardoba(t, False)


@bino("sardoba_xaroba")
def sardoba_xaroba(t):
    _sardoba(t, True)


# ---- Raboti Malik -------------------------------------------------------------------------------
@bino("peshtoq_raboti_malik")
def peshtoq_raboti_malik(t):
    """1078-yilgi peshtoq: 12 x 14 m, yulduzli o'yma ramka; ikki yonida eski devorning yarim ustunlari."""
    u = t.uzoq
    b, bt = GISHT.bosh(rang="cda472", h=2.4), GISHT_T.bosh(rang="b88e5e", h=2.4)
    X, H, y0, y1 = 6.0, 14.0, -1.6, 1.6
    a = 2.87
    bz = BEZAK.bosh(rang="d0a573", h=1.45)
    zi, xi = 10.9, 4.45
    # ichki maydon (ravoq bilan) biroz botiq, ramka bo'rtgan
    ym = y0 + 0.35
    t.ravoqli((-xi, ym), (xi, ym), -1.8, zi, b, 2 * a, 6.6, 10.0, chuqur=y1 - ym - 0.0, ochiq=True, n=3 if u else 9, nq=1 if u else 2, ichi=bt)
    t.ravoqli((X, y1), (-X, y1), -1.8, H - 1.3, b, 2 * a, 6.6, 10.0, n=3 if u else 9)
    # ramka
    for s_ in (-1, 1):
        x0, x1 = sorted((s_ * xi, s_ * X))
        t.panel((x0, y0, -1.8), (x1, y0, -1.8), (x1, y0, 0.6), (x0, y0, 0.6), b)
        # yulduzli tik belbog': naqsh tik yo'nalishda
        m = 1 if u else 9
        for i in range(m):
            z0, z1 = 0.6 + (H - 1.6 - 0.6) * i / m, 0.6 + (H - 1.6 - 0.6) * (i + 1) / m
            t._qosh([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
                    [(z0, 0.0), (z0, 1.0), (z1, 1.0), (z1, 0.0)] if t.naqshli else None, bz, False)
        p = [(s_ * X, y0), (s_ * X, y1)]
        t.devor(*(p if s_ > 0 else p[::-1]), -1.8, H - 1.3, b, 1, 1 if u else 4)
        q = [(s_ * xi, y0), (s_ * xi, ym)]
        t.devor(*(q[::-1] if s_ > 0 else q), -1.8, zi, bt.bosh(naqsh=None))
    t.panel((-X, y0, zi), (X, y0, zi), (X, y0, zi + 1.5), (-X, y0, zi + 1.5), bz.bosh(h=1.5), 1 if u else 6, st=(0, 0))
    t.panel((-xi, ym, zi), (xi, ym, zi), (xi, y0, zi), (-xi, y0, zi), bt.bosh(naqsh=None))
    # singan tepa: notekis chiziq
    r = [H - .1, H + .05, H, H - .18, H - .12, H - .4, H - .5, H - .95, H - 1.2] if not u else [H, H - .3, H - 1]
    m = len(r) - 1
    for i in range(m):
        xa, xb = -X + 2 * X * i / m, -X + 2 * X * (i + 1) / m
        A, B = r[i], r[i + 1]
        zq = zi + 1.5
        t.yuza([(xa, y0, zq), (xb, y0, zq), (xb, y0, B), (xa, y0, A)], [(xa, zq), (xb, zq), (xb, B), (xa, A)], b)
        t.yuza([(xb, y1, H - 1.3), (xa, y1, H - 1.3), (xa, y1, A), (xb, y1, B)], [(xb, 0), (xa, 0), (xa, 2), (xb, 2)], b)
        t.yuza([(xa, y0, A), (xb, y0, B), (xb, y1, B), (xa, y1, A)], None, bt.bosh(naqsh=None, ola=.2))
    for s_, z in ((-1, r[0]), (1, r[-1])):
        p = [(s_ * X, y0), (s_ * X, y1)]
        t.devor(*(p if s_ > 0 else p[::-1]), H - 1.3, z, b)
    if not u:  # ravoq hoshiyasi: bo'rtma chiziq va kufiy belbog'
        R = ravoq(a, 6.6, 10.0, 9)
        chap = [(-a, 0.6)] + R
        for (xa, za), (xb, zb) in zip(chap, chap[1:]):
            k = 0.42
            f = lambda x, z: (x * (1 + k / a), z if z < 6.6 else 6.6 + (z - 6.6) * (1 + k / 3.6))
            for g in (-1, 1):
                A, B = (xa, za), (xb, zb)
                C, D = f(*B), f(*A)
                q = [A, B, C, D] if g < 0 else [D, C, B, A]
                s1 = abs(zb - za) + abs(xb - xa)
                pts = [(g * -x if g > 0 else x, ym - 0.07, z) for x, z in (q[::-1] if g < 0 else q[::-1])]
                t.yuza(pts, None, b.bosh(naqsh=None, rang="dcb685"))
        # uch chekka ustuncha
        for s_ in (-1, 1):
            t.aylana(s_ * (xi - .02), y0 + 0.17, [(0.17, -1), (0.17, zi)], 8, b.bosh(naqsh=None, rang="d8b283"))
    # yarim ustunli eski devor
    r = np.random.default_rng(11)
    for s_, soni in ((-1, 5), (1, 6)):
        d, x = 2.35, X
        i_b, f_b = len(t.V), len(t.F)
        for i in range(soni):
            h = [8.6, 8.6, 8.3, 7.2, 4.6, 2.2][i] if s_ > 0 else [8.6, 8.4, 5.4, 3.0, 1.3][i]
            h2 = ([8.6, 8.6, 8.3, 7.2, 4.6, 2.2, 0.6] if s_ > 0 else [8.6, 8.4, 5.4, 3.0, 1.3, .4])[i + 1]
            xa, xb = x + d * i, x + d * (i + 1)
            butun = h2 > 8
            c = (xa + xb) / 2
            # yarim ustun
            tepa = h if not butun else 7.0
            m = 3 if u else 9
            i0 = len(t.V)
            t.aylana(c, 0.3, [(0.98, -1.8), (0.98, 0.4), (0.92, tepa * .55), (0.92, min(tepa, (h + h2) / 2))] if not u else [(0.98, -1.8), (0.94, (h + h2) / 2)],
                     m, b, PI, 2 * PI)
            t.yuza([(c + .92 * math.cos(PI + PI * k / m), .3 + .92 * math.sin(PI + PI * k / m), min(tepa, (h + h2) / 2)) for k in range(m + 1)], None, bt.bosh(naqsh=None))
            # orqa devor
            for A, B in (((xa, 0.3), (xb, 0.3)), ((xb, 1.5), (xa, 1.5))):
                hA, hB = (h, h2) if A[0] < B[0] else (h2, h)
                t.yuza([(*A, -1.8), (*B, -1.8), (*B, hB), (*A, hA)], [(A[0], 0), (B[0], 0), (B[0], hB + 1.8), (A[0], hA + 1.8)], b)
            t.yuza([(xa, .3, h), (xb, .3, h2), (xb, 1.5, h2), (xa, 1.5, h)], None, bt.bosh(naqsh=None, ola=.2))
            if i == soni - 1:
                t.devor((xb, .3), (xb, 1.5), -1.8, h2, bt.bosh(naqsh=None))
            # ustunlarni birlashtiruvchi ravoqcha
            if butun and not u:
                t.ravoqli((xa, -0.62), (xb, -0.62), 6.2, 8.55, b, 1.35, 6.9, 7.9, chuqur=0.92, n=3, orqa=bt, zp=6.2)
                t.yuza([(xa, -.62, 8.55), (xb, -.62, 8.55), (xb, .3, 8.55), (xa, .3, 8.55)], None, bt.bosh(naqsh=None))
                t.yuza([(xb, -.62, 6.2), (xa, -.62, 6.2), (xa, .3, 6.2), (xb, .3, 6.2)], None, bt.bosh(naqsh=None))
                t.devor((xb, -.62), (xb, .3), 6.2, 8.55, b)
        if s_ < 0:
            kozgu(t, i_b, f_b)
    if not u:
        for i in range(14):
            q = r.uniform(0.15, 0.5)
            x = r.choice([-1, 1]) * r.uniform(9, 21)
            t.shar((x, r.uniform(-2.8, 3), 0.05), q, bt.bosh(naqsh=None, ola=.2, burchak=30), 6, 3, (1.2, 1, .6), .3, seed=i)
    t.tayyor(asos=1.8, uzun=9)


def kozgu(t, i0, f0):
    """i0 dan boshlab nuqtalarni x bo'yicha ko'zgulaydi va yuzalarni teskari o'giradi."""
    t.eg(i0, lambda p: (-p[0], p[1], p[2]))
    for k in range(f0, len(t.F)):
        idx, b, uv, sm = t.F[k]
        t.F[k] = (idx[::-1], b, uv[::-1] if uv else uv, sm)


# ---- Karvonsaroylar -----------------------------------------------------------------------------
def saroy(t, L, D, h, hovli, darvoza_h, b, ic, ravoqlar, burj_r=0.0, burj_h=0.0, burjlar=(0, 1, 2, 3), koshin=False, eni=3.6,
          gumbazcha=False, sokin=False, kung=True, kvadrat=False, tor=0.25):
    """L x D karvonsaroy, h baland devor, hovli=(eni, bo'yi). Oldida peshtoq, ichida ravoqli hujralar."""
    u = t.uzoq
    X, Y = L / 2, D / 2
    hx, hy = hovli[0] / 2, hovli[1] / 2
    pw = eni / 2 + 1.5           # peshtoq yarim eni
    za = min(darvoza_h - 1.6, eni * 1.55)
    # tashqi devorlar
    xs = [(-X, -pw), (pw, X)]
    m = 1 if u else 4
    for a, c in xs:
        t.panel((a, -Y, -1.8), (c, -Y, -1.8), (c, -Y + tor, h), (a, -Y + tor, h), b, m // 2 or 1, 1 if u else 2, st=(0, -1.8), silliq=True)
    for p0, p1, d in (((X, -Y), (X, Y), (-tor, 0)), ((X, Y), (-X, Y), (0, -tor)), ((-X, Y), (-X, -Y), (tor, 0))):
        t.panel((*p0, -1.8), (*p1, -1.8), (p1[0] + d[0], p1[1] + d[1], h), (p0[0] + d[0], p0[1] + d[1], h), b, m, 1 if u else 2, st=(0, -1.8), silliq=True)
    # tom (hovli atrofida halqa), parapet
    zt = h - 0.55
    A = [(-X + tor, -Y + tor), (X - tor, -Y + tor), (X - tor, Y - tor), (-X + tor, Y - tor)]
    k = 0.45
    B = [(-X + tor + k, -Y + tor + k), (X - tor - k, -Y + tor + k), (X - tor - k, Y - tor - k), (-X + tor + k, Y - tor - k)]
    C = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    lab = b.bosh(naqsh=None)
    for i in range(4):
        j = (i + 1) % 4
        if not u:
            t.panel((*A[i], h), (*A[j], h), (*B[j], h), (*B[i], h), lab)
            t.panel((*B[j], zt), (*B[i], zt), (*B[i], h), (*B[j], h), lab)
        t.yuza([(*(A if u else B)[i], h if u else zt), (*(A if u else B)[j], h if u else zt), (*C[j], h if u else zt), (*C[i], h if u else zt)], None, TOM)
    if not u:   # hovli labi: tomdan qaraganda devor orqasi ochiq qolmasin
        q = .3
        E = [(-hx - q, -hy - q), (hx + q, -hy - q), (hx + q, hy + q), (-hx - q, hy + q)]
        for i in range(4):
            j = (i + 1) % 4
            t.devor(E[i], E[j], zt, h, lab)
            t.panel((*E[i], h), (*E[j], h), (*C[j], h), (*C[i], h), lab)
    # peshtoq
    yp = -Y - 0.9
    t.ravoqli((-pw, yp), (pw, yp), -1.8, darvoza_h, b, eni, za - eni * .55, za, chuqur=(-hy) - yp, ochiq=True,
              n=2 if u else 5, nq=1 if u else 3, ichi=ic)
    for s_ in (-1, 1):
        p = [(s_ * pw, yp), (s_ * pw, -hy)]
        t.devor(*(p if s_ > 0 else p[::-1]), -1.8, darvoza_h, b, 1 if u else 2)
    t.ravoqli((pw, -hy), (-pw, -hy), -1.0, darvoza_h, ic, eni, za - eni * .55, za, n=2 if u else 5)
    t.panel((-pw, yp, darvoza_h), (pw, yp, darvoza_h), (pw, -hy, darvoza_h), (-pw, -hy, darvoza_h), TOM)
    if not u:
        q = 0.55
        bz = (YULDUZ if koshin else BEZAK).bosh(h=q + .15)
        t.quti(-pw + .25, pw - .25, yp - .1, yp + .1, za + .45, za + .45 + q + .15, bz)
        for a in (-pw + .25, pw - .25 - q):
            t.quti(a, a + q, yp - .1, yp + .1, -1.2, za + .45, TOQUV.bosh(h=q), tomsiz=True)
        x = eni / 2 - .08
        for s_ in (-1, 1):
            yA, yB = yp + 1.0, yp + 1.0 + eni * .46
            t.panel(*[(s_ * x, y, z) for y, z in (((yB, .05), (yA, .05), (yA, za - eni * .55), (yB, za - eni * .55)) if s_ > 0 else
                                                  ((yA, .05), (yB, .05), (yB, za - eni * .55), (yA, za - eni * .55)))],
                    ESHIK.bosh(h=za - eni * .55, en=eni * .46 / (za - eni * .55)), 1, 1, st=(0, 0))
        if kung:
            nk = int(pw * 2 / 1.1)
            for i in range(nk):
                kungura(t, -pw + (i + .5) * 2 * pw / nk, yp + .25, darvoza_h, .75, .9, .4, b)
    # hovli devorlari: ravoqlar
    for i in range(4):
        j = (i + 1) % 4
        p0, p1 = np.array(C[j], float), np.array(C[i], float)     # hovliga qaragan
        W = np.linalg.norm(p1 - p0)
        n = ravoqlar[i % 2]
        d = (p1 - p0) / W
        bolak = [(0, W, n)]
        if i == 0:    # kirish bloki o'rtani egallaydi
            q = max(1, round((hx - pw) / (W / n)))
            bolak = [(0, hx - pw, q), (hx + pw, W, q)]
        for s0, s1, k in bolak:
            if u:
                t.devor(p0 + d * s0, p0 + d * s1, 0, h, ic)
                continue
            w = (s1 - s0) / k
            e = min(w * .66, 2.6)
            for q in range(k):
                t.ravoqli(p0 + d * (s0 + w * q), p0 + d * (s0 + w * (q + 1)), -1.0, h, ic, e, 1.9, 1.9 + e * .62, chuqur=1.7,
                          orqa=ic.bosh(naqsh=None, rang="7d6044"), ichi=ic.bosh(naqsh=None), zp=.35, n=3)
    if not u and not sokin:  # hovli o'rtasida past supa va quduqcha
        t.aylana(0, 0, [(1.1, -.6), (1.0, .7), (.75, .72), (.7, .3)], 10, b)
        t.disk(0, 0, .3, .72, 10, QORA)
    # burjlar
    if burj_r:
        for i in burjlar:
            cx, cy = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)][i]
            cx, cy = cx * (1 - .3 / X), cy * (1 - .3 / Y)
            if kvadrat:
                r = burj_r
                t.quti(cx - r, cx + r, cy - r, cy + r, -1.8, burj_h, b, tom=TOM, tor=.45, nu=1 if u else 2, nv=1 if u else 3)
                if not u:
                    for q in range(4):
                        for z_ in (-.5, .5):
                            a = q * PI / 2
                            x, y = z_ * (r - .4), -(r - .62)
                            kungura(t, cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a), burj_h, .85, .9, .36, b, burchak=a)
            else:
                burj(t, cx, cy, burj_r, burj_r * .82, burj_h, 6 if u else 14, b, kung=0 if u or not kung else 7, seed=i)
    if gumbazcha:
        for (x, y, r) in gumbazcha:
            t.aylana(x, y, [(r + .15, zt), (r + .1, zt + .5)], 6 if u else 14, b.bosh(naqsh=None))
            t.gumbaz(x, y, zt + .5, r, r * .95, 6 if u else 14, b.bosh(h=2.6), nv=2 if u else 4)


@bino("karvonsaroy")
def karvonsaroy(t):
    b = GISHT.bosh(h=2.9)
    q = [(s_ * 17.0, y, 1.9) for s_ in (-1, 1) for y in (-12.5, 0, 12.5)] + [(s_ * 8.5, 17.0, 1.9) for s_ in (-1, 1)]
    saroy(t, 40, 40, 6.2, (27, 27), 10.6, b, GISHT_T.bosh(h=2.9, rang="c59d6c"), (7, 7), burj_r=2.6, burj_h=7.6, koshin=True, eni=4.4,
          gumbazcha=q if not t.uzoq else q[:: 2])
    if not t.uzoq:  # hovlida toylar va oxur
        for i, (x, y) in enumerate(((-8, 6), (-7.2, 6.6), (-7.7, 6.2), (8.5, -5))):
            t.shar((x, y, .35 + (.6 if i == 2 else 0)), .5, Boyoq(("b98a4e", "8f3b2c", "a5814f", "7d6a4a")[i], burchak=70), 8, 5, (1.1, .8, .8), .15, seed=i, past=0)
        t.quti(-12.2, -11.4, -6, 0, -.4, .75, SUVOQ.bosh(naqsh=None))
    t.tayyor(uzun=12)


@bino("rabot_dabusiya")
def rabot_dabusiya(t):
    """Zarafshon bo'yidagi eski qal'a-rabot: paxsa, bitta burchagida baland qorovul burji."""
    saroy(t, 24, 20, 5.4, (13, 10), 8.2, PAXSA, SUVOQ.bosh(h=2.6), (3, 3), burj_r=2.3, burj_h=6.4, burjlar=(0, 2, 3), eni=3.6, sokin=True)
    burj(t, 11.6, -9.6, 3.0, 2.3, 10.6, 8 if t.uzoq else 16, PAXSA, kung=0 if t.uzoq else 8, seed=8)
    t.tayyor()


@bino("rabot_karmana")
def rabot_karmana(t):
    """Karmana: pishiq g'isht, burchakda gumbazli xona."""
    b = GISHT.bosh(h=2.6)
    saroy(t, 22, 20, 5.0, (12, 10), 8.4, b, GISHT_T.bosh(h=2.6, rang="c59d6c"), (3, 3), burj_r=1.7, burj_h=6.0, burjlar=(0, 2, 3), koshin=True, eni=3.6,
          gumbazcha=[(8.4, -7.4, 2.3)], sokin=True, kung=False)
    burj(t, 10.7, 9.6, 1.9, 1.5, 9.4, 8 if t.uzoq else 14, b, kung=0 if t.uzoq else 6, seed=5)
    t.tayyor()


@bino("rabot_hazorasp")
def rabot_hazorasp(t):
    """Hazorasp: Xorazm paxsasi, qiya devor, to'rtburchak burjlar."""
    saroy(t, 26, 22, 6.4, (14, 11), 8.6, PAXSA_X, PAXSA_X.bosh(rang="cdb084"), (3, 3), burj_r=2.4, burj_h=8.0, eni=3.6, kvadrat=True, tor=.8, sokin=True)
    t.tayyor()


# ---- Lager --------------------------------------------------------------------------------------
KIGIZ_OQ = Boyoq("ddd0b4", ola=.10, burchak=50, eskir=.8)
QAMISH = Boyoq("b79a66", ola=.12, burchak=60)


@bino("otov")
def otov(t):
    """Turkman va qoraqalpoq o'tovi: diametri 6 m, qamish chiy, qizil bog'ichlar, tepasida changaroq."""
    u = t.uzoq
    n = 12 if u else 30
    R = 3.0
    osh = KIGIZ_OQ
    a0, a1 = -PI / 2 + .24, 1.5 * PI - .24    # old tomonda eshik oralig'i
    if u:
        t.aylana(0, 0, [(R, -.3), (R, 1.0)], n, QAMISH)
        t.aylana(0, 0, [(R + .02, 1.0), (R, 1.7)], n, osh)
        t.aylana(0, 0, [(R + .04, 1.7), (R * .93, 2.05), (.75, 3.35), (0, 3.6)], n, osh)
        t.panel((-.55, -R - .05, 0), (.55, -R - .05, 0), (.55, -R - .05, 1.6), (-.55, -R - .05, 1.6), Boyoq("7a3a28"))
        t.tayyor(asos=.7)
        return
    t.aylana(0, 0, [(R, -.5), (R + .02, .5), (R + .02, 1.15)], n, QAMISH, a0, a1)
    t.aylana(0, 0, [(R + .07, 1.02), (R + .07, 1.42)], n, KIGIZ.bosh(h=.4), a0, a1, naqsh_soni=44)
    t.aylana(0, 0, [(R + .05, 1.42), (R + .03, 1.75)], n, osh, a0, a1)
    # gumbaz: kigiz parchalari, bukri uvuqlar
    prof = [(R + .02, 1.64), (R + .13, 1.62), (R + .10, 1.78), (R * .93, 2.12), (R * .74, 2.62), (R * .50, 3.08), (R * .27, 3.36)]

    def f(a, k):
        return 1 + .012 * math.sin(a * 15) * (1 - k)
    t.aylana(0, 0, prof[:4], n, osh, qovurga=f)
    t.aylana(0, 0, [(R * .945, 2.09), (R * .845, 2.40)], n, KIGIZ.bosh(h=.36), naqsh_soni=40)
    t.aylana(0, 0, [(R * .835, 2.38), (R * .74, 2.62), (R * .50, 3.08), (R * .27, 3.36)], n, osh.bosh(rang="d3c4a4"), qovurga=f)
    # changaroq
    t.aylana(0, 0, [(R * .27, 3.33), (R * .28, 3.43), (R * .23, 3.45), (R * .22, 3.36)], 15, YOGOCH)
    t.aylana(0, 0, [(R * .22, 3.36), (0, 3.38)], 15, QORA.bosh(rang="3a2c20"))
    for a in (.4, .4 + PI / 2):
        t.tayoq((-.62 * math.cos(a), -.62 * math.sin(a), 3.42), (0, 0, 3.58), .025, .025, YOGOCH, 4, uchlar=False)
        t.tayoq((0, 0, 3.58), (.62 * math.cos(a), .62 * math.sin(a), 3.42), .025, .025, YOGOCH, 4, uchlar=False)
    # arqonlar: tomdan qoziqqa
    for i in range(6):
        a = -PI / 2 + PI / 6 + i * PI / 3
        c, s_ = math.cos(a), math.sin(a)
        t.tayoq((c * R * .8, s_ * R * .8, 2.55), (c * (R + .17), s_ * (R + .17), 1.66), .02, .02, ARQON, 3, uchlar=False)
        t.tayoq((c * (R + .17), s_ * (R + .17), 1.66), (c * (R + .55), s_ * (R + .55), .0), .02, .02, ARQON, 3, uchlar=False)
        t.tayoq((c * (R + .57), s_ * (R + .57), -.3), (c * (R + .53), s_ * (R + .53), .16), .035, .03, YOGOCH_T, 4)
    # eshik: ramka, o'yma tavaqalar, tepada gilam
    y = -R - .03
    for s_ in (-1, 1):
        t.quti(s_ * .66 - .07, s_ * .66 + .07, y - .10, y + .35, -.3, 1.68, YOGOCH)
    t.quti(-.78, .78, y - .12, y + .35, 1.62, 1.78, YOGOCH)
    t.quti(-.62, .62, y - .1, y + .3, -.3, .08, YOGOCH_T)
    t.panel((-.59, y - .02, .08), (.59, y - .02, .08), (.59, y - .02, 1.62), (-.59, y - .02, 1.62), ESHIK.bosh(h=1.54, en=.383), 2, 1, st=(0, 0))
    t.panel((-.5, y - .16, 1.28), (.5, y - .16, 1.28), (.5, y - .14, 1.68), (-.5, y - .14, 1.68), KIGIZ.bosh(h=.4), 2, st=(0, 0))
    t.tayyor(asos=.6, uzun=5)


@bino("chodir")
def chodir(t):
    """Karvon chodiri: ikki ustunli, oldi ochiq, jun mato, ichida gilam va qoplar."""
    u = t.uzoq
    mato, ich_ = Boyoq("6e5440", ola=.10, burchak=70, eskir=.7), Boyoq("54402f", ola=.08, burchak=70, eskir=.5)
    yol = Boyoq("d8c7a0", ola=.08, burchak=70, eskir=.6)
    nx, ny = (4, 2) if u else (10, 5)
    X, Yo, Yf, H = 3.0, 2.5, -1.9, 2.35

    def P(i, j):
        x = -X + 2 * X * i / nx
        v = j / ny                       # 0 old chet, .5 atrofida tizma, 1 orqa chet
        if v < .4:
            k = v / .4
            y, z = Yf * (1 - k) + 0 * k, 1.55 * (1 - k) + H * k
        else:
            k = (v - .4) / .6
            y, z = Yo * k, H * (1 - k) + .02 * k
        s_ = math.cos(PI * x / X)        # ustunlar orasida osilish
        z -= (.17 * (1 - abs(math.sin(PI * (x + X) / (2 * X) * 2))) + .10 * abs(x / X) ** 3) * (1 - abs(v - .45)) * (0 if v == 1 else 1)
        z -= .20 * math.sin(PI * min(1, max(0, (v - .4) / .6)))
        return (x * (1 + .04 * (1 - v)), y, max(z, -.12) if v == 1 else z)
    for j in range(ny):
        for i in range(nx):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            b = yol if (i % 5 == 2 and not u) else mato
            t.yuza(q, None, b, True)
            t.yuza(teskari([(a, c, d - .02) for a, c, d in q]), None, ich_, True)
    for s_ in (-1, 1):   # yon to'siqlar
        i = nx if s_ > 0 else 0
        Q = [P(i, j) for j in range(ny + 1) if j / ny >= .39]
        pol = [(Q[0][0], 0, -.1)] + Q
        t.yuza(pol if s_ < 0 else pol[::-1], None, mato.bosh(rang="7a5f48"))
        t.yuza([(p[0] - s_ * .02, p[1], p[2]) for p in (pol[::-1] if s_ < 0 else pol)], None, ich_)
    for x in (-1.5, 1.5):
        t.tayoq((x, 0, -.3), (x, 0, H - .05), .05, .045, YOGOCH, 4 if u else 5, uchlar=False)
    for x in (-X * 1.02, 0, X * 1.02):
        z = P(0 if x < 0 else (nx if x > 0 else nx // 2), 0)[2]
        t.tayoq((x, Yf - .02, -.3), (x, Yf - .02, z + .08), .04, .035, YOGOCH, 3 if u else 5)
        if not u:
            t.tayoq((x, Yf, z), (x * 1.08, Yf - 1.7, 0), .014, .014, ARQON, 3, uchlar=False)
    if not u:
        t.panel((-1.9, -1.6, .03), (1.9, -1.6, .03), (1.9, .9, .03), (-1.9, .9, .03), KIGIZ.bosh(h=.62), 2, 1, st=(0, 0))
        for i, (x, y, r, c) in enumerate(((-2.2, 1.0, .42, "b08a52"), (-1.5, 1.25, .38, "9d7442"), (2.0, 1.0, .45, "a9824c"), (2.15, .2, .33, "8f3b2c"))):
            t.shar((x, y, r * .7), r, Boyoq(c, ola=.1, burchak=70), 7, 4, (1.15, .85, .85), .12, seed=i, past=0)
    t.tayyor(asos=.4, uzun=4)


@bino("gulxan")
def gulxan(t):
    """Gulxan o'chog'i: tosh halqa, kul, cho'g', yog'ochlar, tayoqda qumg'on. Alanga alohida: olov.glb."""
    u = t.uzoq
    r = np.random.default_rng(3)
    if not u:
        for i in range(8):
            a = 2 * PI * i / 8 + r.uniform(-.1, .1)
            t.shar((.72 * math.cos(a), .72 * math.sin(a), .06), r.uniform(.14, .21), Boyoq(("8d7a63", "77685a", "9c876b")[i % 3], ola=.2, burchak=60), 5, 3, (1.2, 1.1, .95), .3, seed=i, past=-.12)
    t.aylana(0, 0, [(.78, -.02), (.55, .05), (.25, .11), (0, .13)], 8 if u else 14, Boyoq("4a4440", ola=.25, burchak=80, eskir=0))
    t.aylana(0, 0, [(.33, .09), (.22, .15), (0, .19)], 6 if u else 9, Boyoq("ff7a24", ola=.35, burchak=80, eskir=0, soya=0))
    for i in range(3 if u else 6):
        a = i * PI / 3 + .3
        t.tayoq((.66 * math.cos(a), .66 * math.sin(a), .07), (.05 * math.cos(a + 1), .05 * math.sin(a + 1), .42), .06, .045, YOGOCH_T.bosh(rang="4a3122"), 3 if u else 6)
    if not u:
        for s_ in (-1, 1):  # ayri tayoqlar va qozon
            t.tayoq((s_ * 1.05, 0, -.3), (s_ * .98, 0, 1.12), .035, .03, YOGOCH, 5)
            t.tayoq((s_ * .98, 0, 1.08), (s_ * .94, .10, 1.26), .025, .02, YOGOCH, 4)
        t.tayoq((-1.2, .03, 1.14), (1.2, .03, 1.14), .03, .03, YOGOCH, 5)
        t.tayoq((.0, .03, 1.14), (0, .03, .92), .012, .012, QORA, 3, uchlar=False)
        t.aylana(0, .03, [(0, .55), (.17, .58), (.22, .70), (.19, .82), (.13, .86), (.15, .92)], 8, Boyoq("5c4632", ola=.12, burchak=60, eskir=0))
        t.disk(0, .03, .9, .145, 8, QORA)
        for i, (x, y, b) in enumerate(((1.5, 1.0, .5), (1.55, 1.22, .42), (1.4, 1.16, .55))):
            t.tayoq((x - .5, y, .07 + .1 * (i == 2)), (x + .45, y + .1 * b, .07 + .1 * (i == 2)), .06, .05, YOGOCH_T, 5)
    t.tayyor(asos=.2, uzun=2, kuch=.6)


@bino("olov")
def olov(t):
    """Alanga: kesishgan uchta til shaklidagi yassi karta, shaffofliksiz. Unshaded material bilan ishlatiladi.
    Nuqta rangi: osti oq-sariq, uchi qizil; harakat uchun olov.gdshader."""
    q0 = [np.array(lin(c)) for c in ("fff3c4", "ffd45c", "ff9a2c", "ee5a1a", "b52c10")]

    def rang(p):
        k = min(1, max(0, (p[2] - .10) / 1.05)) * 4
        i = min(3, int(k))
        return q0[i] * (1 - k + i) + q0[i + 1] * (k - i)
    t.yaruv = rang
    oq = Boyoq("ffffff", ola=0, eskir=0, soya=0)
    for k in range(3):
        a = k * PI / 3
        for w, h, dx in ((.40, 1.05, .0), (.24, .62, -.04)):
            L = [(-.55, 0), (-.92, .12), (-.98, .24), (-.80, .40), (-.50, .54), (-.40, .68), (-.16, .84), (.12, 1.0)]
            R_ = [(.55, 0), (.90, .12), (.96, .26), (.74, .42), (.62, .52), (.30, .70), (.22, .86), (.12, 1.0)]
            for o in (1, -1):
                yy = .012 * o * (2 if w < .3 else 1)
                for i in range(7):
                    q = [L[i], R_[i], R_[i + 1], L[i + 1]][:3 if i == 6 else 4]
                    pts = [(dx + x * w * (-1 if k == 1 else 1), -yy, .10 + z * h) for x, z in q]
                    i0 = len(t.V)
                    t.yuza(pts if (o > 0) != (k == 1) else pts[::-1], None, oq)
                    t.bur(i0, a)
    t.tayyor(yer=False, kuch=0)


@bino("kema")
def kema(t):
    """Amudaryo kechuv kemasi (qayiq): tagi yassi, 14 x 4.4 m, uchlari ko'tarilgan, tuya sig'adi."""
    u = t.uzoq
    tax = YOGOCH.bosh(rang="80603f", ola=.22)
    ichi = YOGOCH.bosh(rang="8f6d48", ola=.22)
    n = 6 if u else 16

    def kes(u_):
        x = -7 + 14 * u_
        k = abs(2 * u_ - 1)
        en = 2.2 * (1 - .62 * k ** 3.2)
        tub = -.45 + 1.0 * max(0, k - .55) ** 1.5 * 3.0
        bort = .95 + .75 * k ** 3
        return x, en, tub, bort
    for i in range(n):
        A, B = kes(i / n), kes((i + 1) / n)
        for s_ in (-1, 1):
            def P(K, d, z):
                return (K[0], s_ * (K[1] + d), z)
            q = [P(A, -.42, A[2]), P(B, -.42, B[2]), P(B, .0, B[3]), P(A, .0, A[3])]
            t.yuza(q if s_ < 0 else q[::-1], None, tax, True)
            q = [P(A, -.12, A[3]), P(B, -.12, B[3]), P(B, -.40, max(B[2], .0) + .06), P(A, -.40, max(A[2], .0) + .06)]
            t.yuza(q if s_ < 0 else q[::-1], None, ichi, True)
            q = [P(A, .06, A[3]), P(B, .06, B[3]), P(B, -.14, B[3] + .03), P(A, -.14, A[3] + .03)]
            t.yuza(q if s_ < 0 else q[::-1], None, YOGOCH_T, True)
            if not u:
                q = [P(A, .06, A[3] - .14), P(B, .06, B[3] - .14), P(B, .06, B[3]), P(A, .06, A[3])]
                t.yuza(q if s_ < 0 else q[::-1], None, YOGOCH_T, True)
        # tub va pol taxtalari
        t.yuza([(A[0], A[1] - .42, A[2]), (B[0], B[1] - .42, B[2]), (B[0], -B[1] + .42, B[2]), (A[0], -A[1] + .42, A[2])], None, tax)
        za, zb = max(A[2], 0) + .06, max(B[2], 0) + .06
        t.yuza([(A[0], -A[1] + .40, za), (B[0], -B[1] + .40, zb), (B[0], B[1] - .40, zb), (A[0], A[1] - .40, za)], None,
               ichi.bosh(rang=("94734d", "866542", "9c7a52")[i % 3]))
    for e in (0, 1):   # uchlari
        K = kes(e)
        s_ = -1 if e == 0 else 1
        q = [(K[0], -K[1] + .42, K[2]), (K[0], K[1] - .42, K[2]), (K[0], K[1], K[3]), (K[0], -K[1], K[3])]
        t.yuza(q if s_ > 0 else q[::-1], None, tax)
        q = [(K[0] - s_ * .03, -K[1] + .12, K[3]), (K[0] - s_ * .03, K[1] - .12, K[3]), (K[0] - s_ * .03, K[1] - .4, max(K[2], 0) + .06), (K[0] - s_ * .03, -K[1] + .4, max(K[2], 0) + .06)]
        t.yuza(q if s_ > 0 else q[::-1], None, ichi)
    if not u:
        for k in (.16, .84):    # ko'ndalang to'sinlar
            K = kes(k)
            t.quti(K[0] - .14, K[0] + .14, -K[1] + .05, K[1] - .05, K[3] - .22, K[3] - .04, YOGOCH, past=True)
        for s_ in (-1, 1):      # bort qovurg'alari
            for i in range(1, 8):
                K = kes(i / 8)
                t.tayoq((K[0], s_ * (K[1] - .40), .05), (K[0], s_ * (K[1] - .10), K[3]), .05, .045, YOGOCH_T, 4, uchlar=False)
        # uzun eshkak-rul va langar cho'p
        t.tayoq((5.6, .3, 1.9), (9.0, .9, -.15), .06, .05, YOGOCH, 5)
        i0 = len(t.V)
        t.quti(-.9, .9, -.03, .03, -.17, .17, YOGOCH, past=True)
        t.bur(i0, .18, kochir=(9.3, .96, -.25))
        t.tayoq((6.1, .35, .9), (6.1, .35, 1.95), .06, .05, YOGOCH_T, 5)
        t.tayoq((-6.2, -.9, .55), (-1.4, -1.55, 1.15), .045, .035, YOGOCH, 5)
        t.aylana(-5.6, .3, [(.30, .45), (.36, .53), (.28, .62), (.14, .58)], 9, ARQON)
    t.tayyor(asos=.3, uzun=4)
