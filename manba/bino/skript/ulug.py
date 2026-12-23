"""Ulug' binolar: Ulug'bek madrasasi, rasadxona, ayvonli masjid, Xorazm cho'l qal'asi."""
import math

import numpy as np

from asos import *  # noqa: F403
from shahar import eshik_qoy, kungura, loy_quti, muqarnas

ROYXAT = {}


def bino(nom):
    def q(f):
        ROYXAT[nom] = f
        return f
    return q


def tik(t, x0, x1, y, z0, z1, b, m):
    """Tik belbog': naqsh yo'li yuqoriga qarab yuradi (yo'l balandligi = belbog' eni)."""
    k = b.bosh(h=abs(x1 - x0))
    for i in range(m):
        a, c = z0 + (z1 - z0) * i / m, z0 + (z1 - z0) * (i + 1) / m
        t._qosh([(x0, y, a), (x1, y, a), (x1, y, c), (x0, y, c)], [(a, 0.0), (a, 1.0), (c, 1.0), (c, 0.0)] if t.naqshli else None, k, False)


def aylan_ravoq(t, p0, p1, nuq, r, b, n=5):
    """Ravoq labi bo'ylab arg'amchi hoshiya."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    for (xa, za), (xb, zb) in zip(nuq, nuq[1:]):
        for s_ in (-1, 1):
            t.tayoq((s_ * xa, p0[1], za), (s_ * xb, p0[1], zb), r, r, b, n, uchlar=False)


@bino("madrasa_ulugbek")
def madrasa_ulugbek(t):
    """Samarqand, 1417-1420. 56 x 81 m, peshtoq 34 m, to'rt burchakda minora, darsxonalar ustida baland gumbazlar."""
    u = t.uzoq
    t.naqshli = True     # uzoqdan ham koshin bilinib tursin
    b, bt = GISHT_S.bosh(h=4.2), GISHT_S.bosh(rang="c19c6d", h=4.2)
    X, Y, Zb = 28.0, 40.5, 13.4
    yp, xp, Hp = -43.6, 13.4, 34.2          # peshtoq old tekisligi, yarim eni, balandligi
    a, zs, za, ch = 8.1, 14.5, 24.6, 7.4    # ravoq
    if u:
        b, bt = b.bosh(naqsh=None), bt.bosh(naqsh=None)
    # peshtoq maydoni
    gir = GIRIH.bosh(h=4.0)
    xi, zi = 10.0, 30.5
    t.ravoqli((-xi, yp), (xi, yp), -1.8, zi, bt, 2 * a, zs, za, chuqur=ch, orqa=BANNOI.bosh(h=5.0) if not u else bt.bosh(rang="b08a62"), n=2 if u else 5, nq=1 if u else 2,
              ichi=bt if u else BANNOI.bosh(h=5.0), rang_tepa=gir if not u else gir.bosh(h=8.0), t0=-0.3)
    m = 1 if u else 7
    for s_ in (-1, 1):
        x0, x1 = sorted((s_ * xi, s_ * 11.3))
        tik(t, x0, x1, yp, -0.0, zi, YULDUZ, m)
        t.panel((x0, yp, -1.8), (x1, yp, -1.8), (x1, yp, 0), (x0, yp, 0), bt.bosh(naqsh=None))
        x0, x1 = sorted((s_ * 11.3, s_ * xp))
        tik(t, x0, x1, yp, 0, Hp - 2.4, BANNOI, m)
        t.panel((x0, yp, -1.8), (x1, yp, -1.8), (x1, yp, 0), (x0, yp, 0), bt.bosh(naqsh=None))
        p = [(s_ * xp, yp), (s_ * xp, yp + ch + 1.4)]
        t.devor(*(p if s_ > 0 else p[::-1]), -1.8, Hp, b, 1, 1 if u else 4)
    t.panel((-11.3, yp, zi), (11.3, yp, zi), (11.3, yp, zi + 1.3), (-11.3, yp, zi + 1.3), YULDUZ.bosh(h=1.3), m, st=(0, 0))
    t.panel((-xp, yp, Hp - 2.4), (xp, yp, Hp - 2.4), (xp, yp, Hp), (-xp, yp, Hp), BANNOI.bosh(h=2.4), m, st=(0, 0))
    t.panel((xp, yp + ch + 1.4, 11), (-xp, yp + ch + 1.4, 11), (-xp, yp + ch + 1.4, Hp), (xp, yp + ch + 1.4, Hp), b, 1 if u else 2, 1 if u else 3)
    t.panel((-xp, yp, Hp), (xp, yp, Hp), (xp, yp + ch + 1.4, Hp), (-xp, yp + ch + 1.4, Hp), TOM)
    yb = yp + ch
    if not u:
        # bo'rtma ramka qirralari va arg'amchi
        for s_ in (-1, 1):
            x = s_ * 11.3
            t.quti(x - .14, x + .14, yp - .16, yp + .05, -1.0, zi + 1.3, bt.bosh(naqsh=None, rang="dcbd90"))
            x = s_ * xi
            t.quti(x - .10, x + .10, yp - .12, yp + .05, -1.0, zi, KOK)
        t.quti(-11.3, 11.3, yp - .16, yp + .05, zi + 1.3 - .12, zi + 1.3 + .12, bt.bosh(naqsh=None, rang="dcbd90"))
        R = [(-a, 0.0)] + ravoq(a, zs, za, 5)
        aylan_ravoq(t, (0, yp - .02), None, R, .30, FERUZA)
        # peshtoq ichi: eshik ravog'i, izorasi, tepasida panjara
        t.ravoqli((-4.2, yb - .45), (4.2, yb - .45), 0, 11.4, YULDUZ.bosh(h=1.9), 3.8, 4.4, 7.4, chuqur=.42, orqa=ESHIK.bosh(h=7.4, en=1.9 / 7.4), n=4, ichi=KOK)
        for s_ in (-1, 1):
            p = [(s_ * 4.2, yb - .45), (s_ * 4.2, yb)]
            t.devor(*(p if s_ > 0 else p[::-1]), 0, 11.4, bt.bosh(naqsh=None))
        t.panel((-4.2, yb - .45, 11.4), (4.2, yb - .45, 11.4), (4.2, yb, 11.4), (-4.2, yb, 11.4), bt.bosh(naqsh=None))
        t.ravoqli((-3.0, yb - .3), (3.0, yb - .3), 13.0, 21.0, GIRIH.bosh(h=2.0), 3.4, 17.0, 19.8, chuqur=.28, orqa=QORA.bosh(rang="3a3a44"), n=3, zp=14)
        for s_ in (-1, 1):   # yon devorlar izorasi
            x = s_ * (a - .06)
            q = [(x, yp + .4, 0), (x, yb, 0), (x, yb, 2.4), (x, yp + .4, 2.4)]
            t.panel(*(q if s_ < 0 else [q[1], q[0], q[3], q[2]]), YULDUZ.bosh(h=2.4), 2, 1, st=(0, 0))
    else:
        t.panel((-2.2, yb - .2, 0), (2.2, yb - .2, 0), (2.2, yb - .2, 7.4), (-2.2, yb - .2, 7.4), YOGOCH_T)
    # old qanotlar
    xm = 24.6
    for s_ in (-1, 1):
        p0, p1 = sorted(((s_ * xp, -Y), (s_ * (X - .5), -Y)))
        W = p1[0] - p0[0]
        sx = (xm + xp) / 2 - xp
        sx = sx if s_ > 0 else W - sx
        if u:
            t.devor(p0, p1, -1.8, Zb, b)
            c = p0[0] + sx
            t.panel((c - 2.2, -Y - .12, 0), (c + 2.2, -Y - .12, 0), (c + 2.2, -Y - .12, 8), (c - 2.2, -Y - .12, 8), QORA.bosh(rang="6b5038"))
            t.panel((p0[0], -Y - .12, Zb - 1.6), (p1[0], -Y - .12, Zb - 1.6), (p1[0], -Y - .12, Zb - .3), (p0[0], -Y - .12, Zb - .3), YULDUZ.bosh(h=1.3), st=(0, 0))
            continue
        t.ravoqli(p0, p1, -1.8, Zb - 1.7, b, 4.6, 5.4, 9.0, chuqur=1.9, orqa=bt, ichi=BANNOI.bosh(h=2.3), sx=sx, n=5, rang_tepa=b)
        t.panel((*p0, Zb - 1.7), (*p1, Zb - 1.7), (*p1, Zb - .4), (*p0, Zb - .4), YULDUZ.bosh(h=1.3), 4, st=(0, 0))
        t.panel((*p0, Zb - .4), (*p1, Zb - .4), (*p1, Zb), (*p0, Zb), bt.bosh(naqsh=None), 2)
        c = p0[0] + sx
        for q in (-1, 1):
            x0, x1 = sorted((c + q * 3.0, c + q * 5.0))
            t.quti(x0, x1, -Y - .10, -Y + .05, .8, 10.6, BANNOI.bosh(h=2.0))
        t.panel((c - 1.1, -Y + 1.8, 0), (c + 1.1, -Y + 1.8, 0), (c + 1.1, -Y + 1.8, 3.6), (c - 1.1, -Y + 1.8, 3.6), ESHIK.bosh(h=3.6, en=1.1 / 3.6), 2, st=(0, 0))
        t.ravoqli((c - 1.9, -Y + 1.7), (c + 1.9, -Y + 1.7), 4.2, 7.6, GIRIH.bosh(h=1.7), 1.5, 5.6, 6.8, chuqur=.18, orqa=QORA.bosh(rang="3a3a44"), n=2, zp=4.7)
    # yon va orqa devorlar
    for p0, p1 in (((X - .5, -Y), (X - .5, Y)), ((X - .5, Y), (-X + .5, Y)), ((-X + .5, Y), (-X + .5, -Y))):
        t.devor(p0, p1, -1.8, Zb, b.bosh(h=5.2), 1 if u else 4, 1)
        d = np.array(p1) - np.array(p0)
        L = np.linalg.norm(d)
        d = d / L
        o = np.array([d[1], -d[0]])
        if not u:
            k = 6 if L > 60 else 4
            for i in range(k):
                c = np.array(p0) + d * L * (i + .5) / k + o * .10
                w = L / k * .30
                e0, e1 = c - d * w, c + d * w
                t.panel((*e0, .8), (*e1, .8), (*e1, 10.8), (*e0, 10.8), BANNOI.bosh(h=5.0), 1, 1, st=(0, 0))
                ic_ = c + o * .05
                t.panel((*(ic_ - d * w * .55), 1.8), (*(ic_ + d * w * .55), 1.8), (*(ic_ + d * w * .55), 9.6), (*(ic_ - d * w * .55), 9.6), bt.bosh(naqsh=None))
    # tom va hovli
    hx, hy = 14.5, 17.0
    A = [(-X + .5, -Y), (X - .5, -Y), (X - .5, Y), (-X + .5, Y)]
    C = [(-hx, -hy + 3), (hx, -hy + 3), (hx, hy + 3), (-hx, hy + 3)]
    for i in range(4):
        j = (i + 1) % 4
        if i:
            t.yuza([(*A[i], Zb), (*A[j], Zb), (*C[j], Zb), (*C[i], Zb)], None, TOM)
        else:
            q = yp + ch + 1.0
            t.yuza([(-X + .5, -Y, Zb), (-xp + .1, -Y, Zb), (-xp + .1, q, Zb), (*C[0], Zb)], None, TOM)
            t.yuza([(-xp + .1, q, Zb), (xp - .1, q, Zb), (*C[1], Zb), (*C[0], Zb)], None, TOM)
            t.yuza([(xp - .1, -Y, Zb), (X - .5, -Y, Zb), (*C[1], Zb), (xp - .1, q, Zb)], None, TOM)
        p0, p1 = np.array(C[j], float), np.array(C[i], float)
        if u:
            t.devor(p0, p1, 0, Zb, bt)
            continue
        W = np.linalg.norm(p1 - p0)
        d = (p1 - p0) / W
        w = 4.6
        s0 = (W - w * 2) / 4
        t.ravoqli(p0 + d * s0 * 2, p1 - d * s0 * 2, -1, Zb, BANNOI.bosh(h=4.8), 6.4, 6.0, 10.6, chuqur=4.0, orqa=bt.bosh(naqsh=None), n=3, ichi=bt.bosh(naqsh=None))
        for q in (0, 1, 2, 3):
            e0 = p0 + d * (s0 * q if q < 2 else W - s0 * (4 - q))
            for z0, z1 in ((-1, Zb),):
                t.ravoqli(e0, e0 + d * s0, z0, z1, bt.bosh(naqsh=None), s0 * .62, 6.0, 9.6, chuqur=1.6, orqa=bt.bosh(naqsh=None, rang="6f5338"), n=2,
                          zp=max(z0, 0) + .3, ichi=bt.bosh(naqsh=None))
    # minoralar
    for x, y in ((-X + .6, -Y + .6), (X - .6, -Y + .6), (X - .6, Y - .6), (-X + .6, Y - .6)):
        n = (6 if y < 0 else 4) if u else (18 if y < 0 else 9)
        H = 28.6
        q = (7 if y < 0 else 4) if not u else (3 if y < 0 else 1)
        mb = BANNOI.bosh(h=(H - .2) / q, burchak=50)
        mb = mb.bosh(naqsh=None) if u and y > 0 else mb
        t.aylana(x, y, [(3.15, -1.8), (3.12, .2)], n, b.bosh(naqsh=None)) if not u else None
        t.aylana(x, y, [(3.12, -1.8), (3.1, .2)], n, b.bosh(naqsh=None)) if u and y < 0 else None
        t.aylana(x, y, [(3.1 - .75 * j / q, .2 + (H - .2) * j / q) for j in range(q + 1)], n, mb, naqsh_soni=(4 if y < 0 else 3) if not u else 3)
        t.aylana(x, y, [(2.36, H), (2.34, H + 1.2)], n, YULDUZ.bosh(h=1.2) if not u else KOK)
        i0 = len(t.V)
        if u:
            t.aylana(x, y, [(2.36, H + 1.2), (3.2, H + 4.0)], n, bt, silliq=False)
        else:
            muqarnas(t, 2.36, 3.25, H + 1.2, H + 3.6, n, 3 if y < 0 else 2, FERUZA.bosh(rang="6f9c92"), amp=.09, cx=x, cy=y)
            t.aylana(x, y, [(2.9, H + 3.58), (3.32, H + 3.6), (3.32, H + 4.1)], n, bt.bosh(naqsh=None))
        t.disk(x, y, H + (4.0 if u else 4.1), 3.32 if not u else 3.2, n, TOM)
    # burchak darsxonalari: baland poy ustida qovurg'ali moviy gumbaz
    for x, y in ((-19.2, -31.5), (19.2, -31.5), (19.2, 31.5), (-19.2, 31.5)):
        old = y < 0
        n = (6 if old else 5) if u else (24 if old else 10)
        r = 5.0
        t.aylana(x, y, [(r + .5, Zb - .2), (r + .5, Zb + 1.2), (r + .1, Zb + 1.4)][:2 if u else 3], 8, b, silliq=False, fz=.5) if not u else None
        t.aylana(x, y, [(r, Zb + 1.2), (r, 21.0)] if u else [(r, Zb + 1.2), (r, 17.5), (r, 20.0)], n, BANNOI.bosh(h=2.8 if not u else 7.8), naqsh_soni=10 if not u else 4)
        if not u:
            t.aylana(x, y, [(r + .06, 20.0), (r + .06, 21.1), (r - .1, 21.2)], n, YULDUZ.bosh(h=1.3))
        t.gumbaz(x, y, 21.1, r * 1.02, 8.3, n, FERUZA, nv=2 if u else (5 if old else 3), qovurga=0 if u else n // 2, amp=.07, shish=.05, uch=0 if u else 1.0)
    t.tayyor(uzun=14, nurlar=32)


@bino("rasadxona")
def rasadxona(t):
    """Ulug'bek rasadxonasi (1420-yillar): diametri 46.4 m, uch qavatli doira bino, 30 m. Tiklash loyihasi asosida."""
    u = t.uzoq
    t.naqshli = True
    b, bt = GISHT_S.bosh(h=4.2), GISHT_S.bosh(rang="c19c6d", h=4.2)
    if u:
        b, bt = b.bosh(naqsh=None), bt.bosh(naqsh=None)
    R, n = 23.2, 18 if u else 32
    qav = ((0.9, 10.6), (11.6, 19.8), (20.8, 28.0))
    f0 = -PI / 2 - PI / n

    def p(i, r):
        a = f0 + 2 * PI * i / n
        return (r * math.cos(a), r * math.sin(a))
    # poydevor halqasi, kirish oldida uzilgan
    k0, k1 = (1, n) if u else (2, n - 1)
    t.aylana(0, 0, [(R + .5, -1.8), (R + .5, .8), (R, .9)][: 2 if u else 3], k1 - k0, bt.bosh(naqsh=None), f0 + 2 * PI * k0 / n, f0 + 2 * PI * k1 / n)
    for k, (z0, z1) in enumerate(qav):
        r = R - .25 * k
        for i in range(n):
            old = (i in (0, 1, n - 1))
            if k == 0 and old and not u:
                continue
            A, B = p(i, r), p(i + 1, r)
            e = math.dist(A, B)
            if u:
                M = tuple(np.array(A) * .45 + np.array(B) * .55)
                t.devor(A, M, z0 - .3, z1, QORA.bosh(rang="7d6042" if k == 0 else "5d4630"))
                t.devor(M, B, z0 - .3, z1, b)
            else:
                h = z1 - z0
                t.ravoqli(A, B, z0, z1, b, e * .66, z0 + h * .55, z1 - 1.3, chuqur=.7 if k == 0 else 1.1, orqa=(BANNOI.bosh(h=2.6) if k == 0 else QORA.bosh(rang="4e3b2a")),
                          n=3 if k == 0 else 2, ichi=bt.bosh(naqsh=None), zp=z0 + (.0 if k == 0 else .9), rang_tepa=BANNOI.bosh(h=2.3) if k else b)
        # koshin belbog'
        za, zb = (z1, qav[k + 1][0]) if k < 2 else (z1, 29.2)
        if u:
            za -= .9
            r += .15
        t.aylana(0, 0, [(r + .10, za), (r + .10, zb), (r - .3, zb + .02)][: 2 if u else 3], n, YULDUZ.bosh(h=zb - za, en=1 if not u else 1.6), f0, f0 + 2 * PI, silliq=False)
    # kungurali labi, tom, sekstant yo'li
    t.aylana(0, 0, [(R - .5, 29.2), (R - .5, 30.0), (R - 1.1, 30.0), (R - 1.1, 28.6)][: 2 if u else 4], n, bt.bosh(naqsh=None), f0, f0 + 2 * PI, silliq=False)
    t.disk(0, 0, 28.6 if not u else 29.9, R - .5, n, TOM)
    z = 28.5
    for s_ in (-1, 1):   # sekstant shimol-janub o'qi bo'ylab: ikki to'siq devor, janubiy uchi baland
        x0, x1 = sorted((s_ * .9, s_ * 1.6))
        y0, y1 = -R + 2.2, R - 2.2
        t.panel(*[(x1, y, zz) for y, zz in ((y0, z), (y1, z), (y1, 33.2), (y0, 30.6))], bt.bosh(naqsh=None))
        t.panel(*[(x0, y, zz) for y, zz in ((y1, z), (y0, z), (y0, 30.6), (y1, 33.2))], bt.bosh(naqsh=None))
        t.panel((x0, y0, 30.6), (x1, y0, 30.6), (x1, y1, 33.2), (x0, y1, 33.2), OQ)
        t.panel((x0, y0, z), (x1, y0, z), (x1, y0, 30.6), (x0, y0, 30.6), bt.bosh(naqsh=None))
        t.panel((x1, y1, z), (x0, y1, z), (x0, y1, 33.2), (x1, y1, 33.2), bt.bosh(naqsh=None))
    # kirish peshtog'i
    yp, xp, Hp = -R - 1.6, 6.2, 15.4
    t.ravoqli((-xp + 1.2, yp), (xp - 1.2, yp), -1.8, Hp - 1.3, bt, 6.2, 6.4, 10.8, chuqur=3.0, orqa=BANNOI.bosh(h=3.1) if not u else bt.bosh(rang="8a6a48"), n=2 if u else 5, ichi=bt,
              rang_tepa=GIRIH.bosh(h=3.85) if not u else GIRIH.bosh(h=16, en=.25), t0=-.35)
    for s_ in (-1, 1):
        x0, x1 = sorted((s_ * (xp - 1.2), s_ * xp))
        tik(t, x0, x1, yp, -1.8, Hp - 1.3, YULDUZ, 1 if u else 4)
        q = [(s_ * xp, yp), (s_ * xp, -R + 3)]
        t.devor(*(q if s_ > 0 else q[::-1]), -1.8, Hp, b, 1, 1 if u else 3)
    t.panel((-xp, yp, Hp - 1.3), (xp, yp, Hp - 1.3), (xp, yp, Hp), (-xp, yp, Hp), BANNOI.bosh(h=1.3), 1 if u else 4, st=(0, 0))
    t.panel((-xp, yp, Hp), (xp, yp, Hp), (xp, -R + 3, Hp), (-xp, -R + 3, Hp), TOM)
    if not u:
        aylan_ravoq(t, (0, yp - .02), None, [(-3.1, 0)] + ravoq(3.1, 6.4, 10.8, 5), .16, FERUZA)
        t.panel((-1.3, yp + 2.9, 0), (1.3, yp + 2.9, 0), (1.3, yp + 2.9, 4.0), (-1.3, yp + 2.9, 4.0), ESHIK.bosh(h=4.0, en=1.3 / 4), 2, st=(0, 0))
        t.quti(-1.6, 1.6, yp + 2.7, yp + 3.1, 4.0, 4.3, YOGOCH)
    t.tayyor(uzun=10, nurlar=32)


def ustun(t, x, y, H, b, u, r=.19):
    """Xiva ustuni: tosh poy, noksimon 'kuzagi', ingichkalashgan tana, qalpoq."""
    if u:
        t.tayoq((x, y, 0), (x, y, H), r * 1.2, r * .8, b, 4, uchlar=False)
        return
    t.quti(x - .36, x + .36, y - .36, y + .36, -.6, .42, TOSH.bosh(rang="b7a488"), tor=.06)
    t.aylana(x, y, [(.17, .42), (.36, .62), (.37, .86), (.20, 1.22), (.235, 1.36), (r, 1.5), (r * .72, H - .75), (r * .95, H - .6), (.34, H - .28)], 8, b)
    t.quti(x - .36, x + .36, y - .36, y + .36, H - .28, H - .12, b, past=True)
    t.quti(x - .95, x + .95, y - .14, y + .14, H - .12, H + .10, b, past=True)


@bino("masjid_ayvon")
def masjid_ayvon(t):
    """Yog'och ustunli ayvonli masjid, 16 x 15 m. Xiva va Buxoro mahalla masjidi turi."""
    u = t.uzoq
    b = SUVOQ.bosh(rang="d6b88c", h=3.0)
    yog = YOGOCH.bosh(rang="8a603a")
    X, yd, y0, y1 = 8.0, 0.0, -7.5, 7.5
    H = 6.6
    loy_quti(t, -X, X, yd, y1, -1.5, 6.4, b, nu=3, tor=.18)
    # yon devorlar
    for s_ in (-1, 1):
        x0, x1 = sorted((s_ * X * .985, s_ * (X - .75)))
        t.quti(x0, x1, y0 + .6, yd + .4, -1.5, H, b, nu=1 if u else 2, nv=1 if u else 2)
    # supa va zina
    t.quti(-X, X, y0, yd + .3, -1.5, .55, GISHT.bosh(h=2.0), tom=GISHT_T.bosh(rang="b4946c", naqsh=None))
    t.quti(-1.6, 1.6, y0 - .45, y0 + .1, -1.0, .36, GISHT.bosh(h=2.0), tom=GISHT_T.bosh(naqsh=None))
    t.quti(-1.6, 1.6, y0 - .9, y0 - .4, -1.0, .18, GISHT.bosh(h=2.0), tom=GISHT_T.bosh(naqsh=None)) if not u else None
    # ustunlar va tom
    qx = (-6.2, -2.07, 2.07, 6.2)
    for y in ((y0 + .7,) if u else (y0 + .7, y0 + 4.0)):
        for x in qx:
            i0 = len(t.V)
            ustun(t, x, y, H - .55 - .1, yog, u)
            t.eg(i0, lambda p: (p[0], p[1], p[2] + .55))
        t.quti(-X + .7, X - .7, y - .16, y + .16, H, H + .34, yog, past=not u)
    shift = yog.bosh(rang="9b6f45")
    if not u:
        t.panel((-X + .1, yd + .4, H + .52), (X - .1, yd + .4, H + .52), (X - .1, y0 - .5, H + .52), (-X + .1, y0 - .5, H + .52), shift, 4, 3)
        for i in range(15):   # vassa to'sinlar
            x = -X + .8 + (2 * X - 1.6) * i / 14
            t.panel((x - .07, yd, H + .36), (x + .07, yd, H + .36), (x + .07, y0 - .4, H + .36), (x - .07, y0 - .4, H + .36), YOGOCH_T)
            for s_ in (-1, 1):
                q = [(x + s_ * .07, y0 - .4, H + .36), (x + s_ * .07, yd, H + .36), (x + s_ * .07, yd, H + .52), (x + s_ * .07, y0 - .4, H + .52)]
                t.yuza(q if s_ > 0 else [q[1], q[0], q[3], q[2]], None, YOGOCH_T)
    t.quti(-X - .1, X + .1, y0 - .7, yd + .5, H + .52, H + 1.0, yog if u else TOQUV.bosh(rang="9a6c42", h=.48), tom=TOM, past=u)
    t.quti(-X - .25, X + .25, y0 - .85, yd + .5, H + 1.0, H + 1.14, yog, tom=TOM, past=True)
    # ichki devor: mehrob va ikki eshik
    yy = yd - .06
    if not u:
        t.ravoqli((-1.5, yy - .1), (1.5, yy - .1), .55, 5.0, YULDUZ.bosh(h=1.1), 1.7, 2.7, 3.9, chuqur=.6 if False else .14, orqa=KOK.bosh(rang="2a4c86"), n=4)
        for s_ in (-1, 1):
            q = [(s_ * 1.5, yy - .1), (s_ * 1.5, yy + .2)]
            t.devor(*(q if s_ > 0 else q[::-1]), .55, 5.0, b.bosh(naqsh=None))
        t.panel((-1.5, yy - .1, 5), (1.5, yy - .1, 5), (1.5, yy + .2, 5), (-1.5, yy + .2, 5), b.bosh(naqsh=None))
        for x in (-4.6, 4.6):
            i0 = len(t.V)
            eshik_qoy(t, x, yy, 1.7, 2.7, qosh=True)
            t.eg(i0, lambda p: (p[0], p[1], p[2] + .5))
            t.ravoqli((x - 1.0, yy - .06), (x + 1.0, yy - .06), 3.6, 5.0, b.bosh(naqsh=None), 1.1, 4.1, 4.7, chuqur=.05, orqa=QORA, n=2, zp=3.8)
    else:
        for x, w in ((-4.6, 1.7), (0, 1.8), (4.6, 1.7)):
            t.panel((x - w / 2, yy - .1, .55), (x + w / 2, yy - .1, .55), (x + w / 2, yy - .1, 3.4), (x - w / 2, yy - .1, 3.4), YOGOCH_T if x else KOK)
    t.tayyor(uzun=8)


@bino("qala_xorazm")
def qala_xorazm(t):
    """Ayozqal'a turidagi cho'l qal'asi: tepalik ustida yemirilgan qo'sh devor, yarim doira burjlar. Tepaligi bilan 150 m."""
    _xorazm(t, 17.0, 31.0, 24.0, 1.3, .8)


@bino("qala_xorazm_past")
def qala_xorazm_past(t):
    """Shuning tekislikdagi, ko'proq yemirilgan nusxasi (Tuproqqal'a, Jonbosqal'a), 74 x 58 m."""
    _xorazm(t, 0.0, 35.0, 27.0, 4.6, 1.9)


def _xorazm(t, HT, A, B, urug, past):
    """HT: tepalik balandligi, A va B: qal'aning yarim o'lchamlari, past: devor yerga qancha kiradi."""
    u = t.uzoq
    yer = Boyoq("cf9f6c", ola=.16, burchak=75, eskir=.4, soya=0 if u else .8)
    n, m = (18, 3) if u else (44, 9)
    if HT:
        # tepalik
        i0 = len(t.V)
        ks = [0, .06, .16, .28, .42, .57, .72, .86, .95, 1.0] if not u else [0, .3, .75, 1.0]
        t.aylana(0, 0, [(75 - (75 - 41) * k, -1.5 + (HT + 1.5) * k) for k in ks], n, yer)

        def f(p):
            a = math.atan2(p[1], p[0])
            k = (p[2] + 1.5) / (HT + 1.5)
            q = 1 + .22 * shov(math.cos(a) * 1.3, math.sin(a) * 1.3, 2) * (1 - k) + .05 * shov(math.cos(a) * 7, math.sin(a) * 7, k * 2) * math.sin(PI * k)
            z = -1.5 + (HT + 1.5) * (k ** 1.35 if k < 1 else 1)
            return (p[0] * q, p[1] * q * .86, z)
        t.eg(i0, f)
        t.yuza([(41 * math.cos(2 * PI * i / n), 41 * .86 * math.sin(2 * PI * i / n), HT) for i in range(n)], None, yer)
    b = PAXSA_X.bosh(rang="d3ab78", h=3.2)
    och = b.bosh(naqsh=None, rang="dab784")

    def balandlik(x, y, asos_, seed):
        q = shov(x * .11 + seed, y * .11, seed) * 1.5 + shov(x * .35, y * .35 + seed, 3) * .7
        return max(1.2, asos_ * (.78 + .42 * q))

    def halqa(A_, B_, H, qal, burj_, seed, col):
        """To'rtburchak devor halqasi; burj_: yarim doira burjlar orasidagi masofa."""
        C = [(-A_, -B_), (A_, -B_), (A_, B_), (-A_, B_)]
        for i in range(4):
            p0, p1 = np.array(C[i], float), np.array(C[(i + 1) % 4], float)
            L = np.linalg.norm(p1 - p0)
            d = (p1 - p0) / L
            o = np.array([d[1], -d[0]])
            nb = max(1, round(L / burj_)) if burj_ else 1
            ust = []
            for k in range(nb):
                c0 = L * k / nb
                w = L / nb
                if u or not burj_:
                    ust += [(c0 + w * q, 0) for q in ((0,) if u and burj_ == 0 else (0, .5))]
                    if not burj_:
                        ust = [(L * q / col, 0) for q in range(col)]
                else:
                    r = 2.5
                    ust += [(c0, 0), (c0 + w / 2 - r, 0)] + [(c0 + w / 2 - r * math.cos(PI * q / 5), r * 1.05 * math.sin(PI * q / 5)) for q in range(1, 5)] + [(c0 + w / 2 + r, 0)]
            ust.append((L, 0))
            darv = i == 0
            nuq = []
            for s_, off in ust:
                p = p0 + d * s_
                h = balandlik(p[0], p[1], H, seed) + (.7 if off else 0)
                if darv and abs(s_ - L / 2) < 2.6 and not off:
                    h = min(h, 2.0) if seed > 5 else h
                nuq.append((p, off, h, s_))
            for (pa, oa, ha, sa), (pb, ob, hb, sb) in zip(nuq, nuq[1:]):
                if darv and abs((sa + sb) / 2 - L / 2) < 2.7 and u is False and burj_ == 0:
                    continue
                rows = 1 if u else 3
                for j in range(rows):
                    v0, v1 = j / rows, (j + 1) / rows

                    def T(p, off, h, v, s_):
                        q = p + o * (off + .9 * (1 - v) + (0 if u else .25 * shov(p[0] * .5, p[1] * .5, v * 3 + seed)))
                        return (q[0], q[1], HT - past + (h + past) * v)
                    P = [T(pa, oa, ha, v0, sa), T(pb, ob, hb, v0, sb), T(pb, ob, hb, v1, sb), T(pa, oa, ha, v1, sa)]
                    t.yuza(P, [(sa, P[0][2]), (sb, P[1][2]), (sb, P[2][2]), (sa, P[3][2])], b, True)
                ia, ib = pa - o * qal, pb - o * qal
                Ta, Tb = P[3], P[2]
                t.yuza([Ta, Tb, (*ib, Tb[2] - .25), (*ia, Ta[2] - .25)], None, och, True)
                for j in range(1 if u else 2):
                    k = 1 if u else 2
                    v0, v1 = j / k, (j + 1) / k
                    za, zb = Ta[2] - .25, Tb[2] - .25
                    g0, g1 = .6 * (1 - v0), .6 * (1 - v1)
                    P = [(*(ib - o * g0), HT - past + (zb - HT + past) * v0), (*(ia - o * g0), HT - past + (za - HT + past) * v0),
                         (*(ia - o * g1), HT - past + (za - HT + past) * v1), (*(ib - o * g1), HT - past + (zb - HT + past) * v1)]
                    t.yuza(P, [(sb, P[0][2]), (sa, P[1][2]), (sa, P[2][2]), (sb, P[3][2])], b, True)
            # o'q tuynuklari
            if burj_ and not u:
                for s_ in np.arange(1.5, L - 1, 2.6):
                    p = p0 + d * s_
                    if balandlik(p[0], p[1], H, seed) < 6.0 or min(abs(s_ - L * (k + .5) / nb) for k in range(nb)) < 3.0:
                        continue
                    q = p + o * .72
                    t.yuza([(*(q - d * .1), HT + 3.6), (*(q + d * .1), HT + 3.6), (*(q + d * .1 - o * .1), HT + 5.0), (*(q - d * .1 - o * .1), HT + 5.0)], None, QORA)
    halqa(A, B, 9.0 if HT else 8.0, 1.3, 12.4, urug, 0)
    if not u:
        halqa(A - 3.8, B - 3.8, 6.8, 1.1, 0, 8.7, 13)
        # darvoza oldi labirinti va ichkaridagi xaroba uyumlar
        for x0, x1, y0, y1, h in ((3.6, 5.0, -B - 8.5, -B - .4, 5.0), (-5.2, 5.0, -B - 9.4, -B - 8.2, 4.2), (-9, -2, 4, 5.2, 2.6), (4, 5.2, 0, 9, 2.0), (8, 15, 9, 10.2, 3.1)):
            i0 = len(t.V)
            t.quti(x0, x1, y0, y1, HT - past - .5, HT + h, b, tor=.25, nu=3, nv=2, tom=och)
            t.eg(i0, lambda p: (p[0] + .3 * shov(p[0], p[1], p[2], .4), p[1] + .3 * shov(p[1], p[0], p[2], .4), p[2] + (1.6 * shov(p[0], p[1], 1, .33) if p[2] > HT + 1 else 0)))
    t.tayyor(uzun=10, nurlar=32)
