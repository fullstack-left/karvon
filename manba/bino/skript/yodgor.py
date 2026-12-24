"""Shaharlarning o'z belgilari: Oqsaroy (Shahrisabz), moviy gumbazli maqbara (Xiva), qirrali tomli maqbara (Toshkent)."""
import math

import numpy as np

from asos import BANNOI, ESHIK, FERUZA, GIRIH, GISHT_S, KOK, PI, QORA, TOM, YULDUZ, ravoq
from ulug import aylan_ravoq, tik

ROYXAT = {}
UZOQSIZ = set()


def bino(nom):
    def q(f):
        ROYXAT[nom] = f
        return f
    return q


@bino("oqsaroy")
def oqsaroy(t):
    """Amir Temur saroyining peshtog'i, 1380-1404. Haqiqiysi 70 m keng, ravog'i 22 m; bu yerda yarmidan sal katta."""
    u = t.uzoq
    t.naqshli = True
    b, bt = GISHT_S.bosh(h=4.2), GISHT_S.bosh(rang="c19c6d", h=4.2)
    if u:
        b, bt = b.bosh(naqsh=None), bt.bosh(naqsh=None)
    a, zs, za, ch = 7.6, 15.5, 25.5, 9.0     # ravoq
    xi, xp, zi, H = 9.6, 14.6, 30.0, 34.0    # ichki ramka, ustun tashqi cheti, tepasi
    yp = -5.0
    m = 1 if u else 6
    t.ravoqli((-xi, yp), (xi, yp), -1.8, zi, bt, 2 * a, zs, za, chuqur=ch, orqa=bt.bosh(rang="b08a62") if u else BANNOI.bosh(h=5.0), n=2 if u else 5, nq=1 if u else 2,
              ichi=bt if u else BANNOI.bosh(h=5.0), rang_tepa=GIRIH.bosh(h=8.0 if u else 4.0), t0=-0.3)
    t.panel((-xi, yp, zi), (xi, yp, zi), (xi, yp, H), (-xi, yp, H), YULDUZ.bosh(h=2.0), m, st=(0, 0))
    for s_ in (-1, 1):
        x0, x1 = sorted((s_ * xi, s_ * xp))
        tik(t, x0, x1, yp, 0.0, H, BANNOI.bosh(h=4.2), m)
        t.panel((x0, yp, -1.8), (x1, yp, -1.8), (x1, yp, 0), (x0, yp, 0), bt.bosh(naqsh=None))
        # yonidagi yumaloq minora: pastda sakkiz qirra, tepada bannoi
        x, n = s_ * (xp + 2.6), 7 if u else 20
        t.aylana(x, yp + 2.2, [(4.3, -1.8), (4.2, 3.2), (3.7, 3.6)], 8, b, silliq=False, fz=.5)
        q = 2 if u else 6
        t.aylana(x, yp + 2.2, [(3.7 - .5 * j / q, 3.6 + (H + 4.0 - 3.6) * j / q) for j in range(q + 1)], n, BANNOI.bosh(h=5.7 if not u else 17.0, burchak=50), naqsh_soni=5 if not u else 3)
        t.aylana(x, yp + 2.2, [(3.24, H + 4.0), (3.5, H + 4.6), (3.5, H + 5.6)], n, YULDUZ.bosh(h=1.2) if not u else KOK)
        t.disk(x, yp + 2.2, H + 5.6, 3.5, n, TOM)
        # yon qanot: ikki qavatli, ravoqli, tepasi yemirilmagan
        x0, x1 = sorted((s_ * (xp + 5.4), s_ * (xp + 16.0)))
        if u:
            t.devor((x0, yp + 2.6), (x1, yp + 2.6), -1.8, 15.0, b)
        else:
            t.ravoqli((x0, yp + 2.6), (x1, yp + 2.6), -1.8, 8.0, b, 5.6, 4.0, 6.8, chuqur=1.8, orqa=bt.bosh(naqsh=None), ichi=BANNOI.bosh(h=2.3), n=4, rang_tepa=b)
            t.ravoqli((x0, yp + 2.6), (x1, yp + 2.6), 8.0, 15.0, b, 5.6, 11.0, 13.6, chuqur=1.4, orqa=bt.bosh(naqsh=None), ichi=BANNOI.bosh(h=2.3), n=4, rang_tepa=b, zp=8.8)
            t.quti(x0, x1, yp + 2.5, yp + 2.7, 7.7, 8.3, YULDUZ.bosh(h=.6))
        xt, xq = s_ * (xp + 16.0), s_ * (xp + 5.4)
        p = [(xt, yp + 2.6), (xt, yp + 13.0)]
        t.devor(*(p if s_ > 0 else p[::-1]), -1.8, 15.0, b, 1 if u else 2)
        p = [(xq, yp + 13.0), (xq, yp + 2.6)]
        t.devor(*(p if s_ > 0 else p[::-1]), -1.8, 15.0, b)
        t.devor(*(((x1, yp + 13.0), (x0, yp + 13.0))), -1.8, 15.0, b, 1 if u else 2)
        t.panel((x0, yp + 2.6, 15.0), (x1, yp + 2.6, 15.0), (x1, yp + 13.0, 15.0), (x0, yp + 13.0, 15.0), TOM)
        # ustunning yoni va orqasi
        p = [(s_ * xp, yp), (s_ * xp, yp + ch + 2.0)]
        t.devor(*(p if s_ > 0 else p[::-1]), -1.8, H, b, 1, 1 if u else 4)
    t.devor((xp, yp + ch + 2.0), (-xp, yp + ch + 2.0), -1.8, H, b, 1 if u else 3, 1 if u else 4)
    t.panel((-xp, yp, H), (xp, yp, H), (xp, yp + ch + 2.0, H), (-xp, yp + ch + 2.0, H), TOM)
    if not u:
        for s_ in (-1, 1):
            t.quti(s_ * xi - .14, s_ * xi + .14, yp - .16, yp + .05, -1.0, H, bt.bosh(naqsh=None, rang="dcbd90"))
        aylan_ravoq(t, (0, yp - .02), None, [(-a, 0.0)] + ravoq(a, zs, za, 5), .30, FERUZA)
        yb = yp + ch
        t.ravoqli((-4.4, yb - .4), (4.4, yb - .4), 0, 12.0, YULDUZ.bosh(h=2.0), 4.4, 5.4, 8.6, chuqur=.38, orqa=ESHIK.bosh(h=8.6, en=2.2 / 8.6), n=4, ichi=KOK)
        for s_ in (-1, 1):
            p = [(s_ * 4.4, yb - .4), (s_ * 4.4, yb)]
            t.devor(*(p if s_ > 0 else p[::-1]), 0, 12.0, bt.bosh(naqsh=None))
        t.panel((-4.4, yb - .4, 12.0), (4.4, yb - .4, 12.0), (4.4, yb, 12.0), (-4.4, yb, 12.0), bt.bosh(naqsh=None))
        # zinapoya
        for i in range(3):
            t.quti(-a - 1.6 + i * .4, a + 1.6 - i * .4, yp - 2.4 + i * .8, yp + .2, -1.0, .22 * (i + 1), bt.bosh(naqsh=None, rang="b89468"))
    t.tayyor(uzun=14, nurlar=32)


def _maqbara(t, S, H, tom):
    """Kvadrat xona, oldida peshtoq; `tom(z)` ustini yopadi."""
    u = t.uzoq
    t.naqshli = True
    b, bt = GISHT_S.bosh(h=2.6), GISHT_S.bosh(rang="c19c6d", h=2.6)
    if u:
        b, bt = b.bosh(naqsh=None), bt.bosh(naqsh=None)
    yp, xp, Hp = -S - 1.8, S * .74, H + 3.4
    a = xp - 1.5
    t.ravoqli((-a - .5, yp), (a + .5, yp), -1.2, Hp - 1.5, bt, 2 * a, H * .52, H * .9, chuqur=1.7, orqa=bt.bosh(rang="8a6a48") if u else GIRIH.bosh(h=2.6), n=2 if u else 5,
              ichi=bt if u else BANNOI.bosh(h=2.0), rang_tepa=GIRIH.bosh(h=2.4) if not u else YULDUZ.bosh(h=2.4), t0=-.2)
    for s_ in (-1, 1):
        x0, x1 = sorted((s_ * (a + .5), s_ * xp))
        tik(t, x0, x1, yp, 0, Hp - 1.5, YULDUZ.bosh(h=1.0), 1 if u else 4)
        t.panel((x0, yp, -1.2), (x1, yp, -1.2), (x1, yp, 0), (x0, yp, 0), bt.bosh(naqsh=None))
        p = [(s_ * xp, yp), (s_ * xp, -S + .6)]
        t.devor(*(p if s_ > 0 else p[::-1]), -1.2, Hp, b)
        p0, p1 = sorted(((s_ * xp, -S), (s_ * S, -S)))
        t.devor(p0, p1, -1.2, H, b)
    t.panel((-xp, yp, Hp - 1.5), (xp, yp, Hp - 1.5), (xp, yp, Hp), (-xp, yp, Hp), YULDUZ.bosh(h=1.5), 1 if u else 4, st=(0, 0))
    t.devor((xp, -S + .6), (-xp, -S + .6), H - .2, Hp, b)
    t.panel((-xp, yp, Hp), (xp, yp, Hp), (xp, -S + .6, Hp), (-xp, -S + .6, Hp), TOM)
    if not u:
        aylan_ravoq(t, (0, yp - .02), None, [(-a, 0.0)] + ravoq(a, H * .52, H * .9, 5), .16, FERUZA)
        t.panel((-1.0, yp + 1.62, 0), (1.0, yp + 1.62, 0), (1.0, yp + 1.62, 3.2), (-1.0, yp + 1.62, 3.2), ESHIK.bosh(h=3.2, en=1.0 / 3.2), 2, st=(0, 0))
    for p0, p1 in (((S, -S), (S, S)), ((S, S), (-S, S)), ((-S, S), (-S, -S))):
        if u:
            t.devor(p0, p1, -1.2, H, b)
        else:
            t.ravoqli(p0, p1, -1.2, H, b, S * .9, H * .5, H * .82, chuqur=.35, orqa=BANNOI.bosh(h=2.4), n=4, ichi=bt.bosh(naqsh=None), zp=.8, rang_tepa=b)
    t.panel((-S, -S, H), (S, -S, H), (S, S, H), (-S, S, H), TOM)
    if not u:
        t.quti(-S - .08, S + .08, -S - .08, S + .08, H - .7, H - .1, YULDUZ.bosh(h=.6), tomsiz=True)
    tom(H)
    t.tayyor(uzun=10, nurlar=32)


@bino("maqbara_moviy")
def maqbara_moviy(t):
    u = t.uzoq
    n = 8 if u else 28

    def tom(z):
        t.aylana(0, 0, [(5.9, z - .1), (5.9, z + 1.4), (5.2, z + 1.7)], 8, GISHT_S.bosh(h=2.6) if not u else GISHT_S.bosh(naqsh=None), silliq=False, fz=.5)
        t.aylana(0, 0, [(4.7, z + 1.6), (4.7, z + 4.2)], n, BANNOI.bosh(h=2.6), naqsh_soni=10 if not u else 5)
        t.aylana(0, 0, [(4.78, z + 4.2), (4.78, z + 5.2), (4.6, z + 5.3)], n, YULDUZ.bosh(h=1.0) if not u else KOK)
        t.gumbaz(0, 0, z + 5.2, 4.95, 7.4, n, FERUZA, nv=2 if u else 6, qovurga=0 if u else 14, amp=.07, shish=.07, uch=0 if u else 1.1)
    _maqbara(t, 6.4, 7.6, tom)


@bino("maqbara_qirra")
def maqbara_qirra(t):
    """Qaldirg'ochbiy maqbarasi (Toshkent, 15-asr): o'n ikki qirrali baland chodir tom."""
    u = t.uzoq

    def tom(z):
        g = GISHT_S.bosh(naqsh=None) if u else GISHT_S.bosh(h=2.0)
        t.aylana(0, 0, [(5.6, z - .1), (5.6, z + 1.2), (5.0, z + 1.5)], 8, g, silliq=False, fz=.5)
        t.aylana(0, 0, [(4.5, z + 1.4), (4.5, z + 4.6)], 12, BANNOI.bosh(h=3.2, burchak=10), silliq=False, naqsh_soni=12 if not u else 6)
        t.aylana(0, 0, [(4.62, z + 4.6), (4.62, z + 5.4)], 12, YULDUZ.bosh(h=.8, burchak=10), silliq=False)
        t.aylana(0, 0, [(5.0, z + 5.35), (5.0, z + 5.6), (3.4, z + 9.2), (1.7, z + 12.8), (.12, z + 15.8)], 12, FERUZA.bosh(burchak=10), silliq=False)
        if not u:
            t.disk(0, 0, z + 5.36, 5.0, 12, KOK, past=True)
            t.shar((0, 0, z + 16.0), .32, GISHT_S.bosh(naqsh=None, rang="d8b25a"), n=8, nv=5)
    _maqbara(t, 6.0, 7.2, tom)
