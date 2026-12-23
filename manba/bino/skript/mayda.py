"""Mayda narsalar: rasta, arava, daraxtlar, ishkom, xaroba, qoya va jar bo'laklari."""
import math

import numpy as np

from asos import *  # noqa: F403
from shahar import kuza

ROYXAT = {}
UZOQSIZ = {"olov"}


def bino(nom):
    def q(f):
        ROYXAT[nom] = f
        return f
    return q


# ---- Bozor --------------------------------------------------------------------------------------
def soyabon(t, x0, x1, y0, y1, zo, zt, b, osma=True):
    """Osilgan mato soyabon, ikki yuzli."""
    u = t.uzoq
    nx, ny = (2, 1) if u else (6, 3)

    def P(i, j):
        a, c = i / nx, j / ny
        z = zo + (zt - zo) * c - .16 * math.sin(PI * c) * (1 if not u else 0) - .10 * abs(math.sin(PI * a * 2)) * math.sin(PI * c + .3) * (0 if u else 1)
        return (x0 + (x1 - x0) * a, y0 + (y1 - y0) * c, z)
    w, L = x1 - x0, math.hypot(y1 - y0, zt - zo)
    k = b.bosh(h=L / 3, burchak=60)
    for j in range(ny):
        for i in range(nx):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            st = [(w * a / nx, L * c / ny) for a, c in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            t.yuza(q, st, k, True)
            t.yuza(teskari([(p[0], p[1], p[2] - .02) for p in q]), None, k.bosh(naqsh=None, rang="8c5a40"), True)
    if osma and not u:
        for i in range(nx):
            A, B = P(i, 0), P(i + 1, 0)
            q = [(A[0], A[1], A[2] - .24), ((A[0] + B[0]) / 2, A[1], A[2] - .34), (B[0], B[1], B[2] - .24), B, A]
            t.yuza(q, None, Boyoq("d8c096" if i % 2 else "9c2f28", eskir=.4))
            t.yuza(teskari([(p[0], p[1] + .02, p[2]) for p in q]), None, Boyoq("7a4434", eskir=.4))


def rasta_asos(t, b, W=3.6, D=2.4):
    u = t.uzoq
    for x in (-W / 2, W / 2):
        t.tayoq((x, -D / 2, -.6), (x, -D / 2, 2.02), .06, .05, YOGOCH, 3 if u else 5, uchlar=False)
        t.tayoq((x, D / 2, -.6), (x, D / 2, 2.75), .06, .05, YOGOCH, 3 if u else 5, uchlar=False)
    if not u:
        t.tayoq((-W / 2 - .1, -D / 2, 1.98), (W / 2 + .1, -D / 2, 1.98), .045, .045, YOGOCH, 4)
        t.tayoq((-W / 2 - .1, D / 2, 2.72), (W / 2 + .1, D / 2, 2.72), .045, .045, YOGOCH, 4)
    soyabon(t, -W / 2 - .3, W / 2 + .3, -D / 2 - .45, D / 2 + .15, 2.08, 2.84, b)


def qop(t, x, y, r, c, ichi=None, h=1.15, s=0):
    """Og'zi ochiq qop: ichida ziravor yoki don uyumi."""
    n = 5 if t.uzoq else 7
    b = Boyoq(c, ola=.1, burchak=70)
    if t.uzoq:
        t.aylana(x, y, [(r, 0), (r * .85, h * r * 2 * .8), (0, h * r * 2)], n, Boyoq(ichi or c))
        return
    t.aylana(x, y, [(r * .82, -.04), (r * 1.04, r * .7), (r * .86, r * 1.45 * h), (r * .98, r * 1.62 * h), (r * .84, r * 1.60 * h)], n, b, fz=s)
    if ichi:
        t.aylana(x, y, [(r * .85, r * 1.52 * h), (0, r * 2.05 * h)], n, Boyoq(ichi, ola=.08, burchak=70, eskir=.2), fz=s)
    else:
        t.aylana(x, y, [(r * .84, r * 1.6 * h), (r * .3, r * 1.8 * h), (r * .34, r * 2.1 * h), (0, r * 2.1 * h)], n, b, fz=s)


@bino("rasta_1")
def rasta_1(t):
    """Ziravor va don rastasi: ochiq qoplar, savat, tarozi."""
    u = t.uzoq
    rasta_asos(t, IKAT)
    t.quti(-1.7, 1.7, -.75, .9, -.5, .42, YOGOCH.bosh(rang="87603c"), nu=1 if u else 2)
    q = (("c8862a", -1.3), ("a63a22", -.62), ("8a5a2c", .06), ("d8b13c", .74), ("6e7a36", 1.36))
    for i, (c, x) in enumerate(q if not u else q[::2]):
        i0 = len(t.V)
        qop(t, x, -.36, .27, "b99a68", c, s=i * .3)
        t.eg(i0, lambda p: (p[0], p[1], p[2] + .42))
    if not u:
        for i, x in enumerate((-1.2, -.4, .5, 1.25)):
            i0 = len(t.V)
            qop(t, x, .45, .3, ("a88a5a", "97794c", "b59866", "a58555")[i], None, 1.25, i * .4)
            t.eg(i0, lambda p: (p[0], p[1], p[2] + .42))
        for i, (x, y, r) in enumerate(((-1.5, -1.25, .36), (-.75, -1.15, .32), (1.45, -1.2, .38))):
            qop(t, x, y, r, ("b3935f", "a07f4f", "ab8b58")[i], ("e2cf9c", None, "c9a25a")[i], s=i * .5)
        # tarozi
        t.tayoq((.1, -.62, 1.72), (.1, -.62, 1.92), .012, .012, QORA, 3)
        t.tayoq((-.22, -.62, 1.72), (.42, -.62, 1.72), .014, .014, Boyoq("a07a3a"), 4)
        for x in (-.2, .4):
            t.tayoq((x, -.62, 1.72), (x, -.62, 1.36), .008, .008, YOGOCH, 3, uchlar=False)
            t.aylana(x, -.62, [(0, 1.32), (.12, 1.37)], 7, Boyoq("b08a44", eskir=0))
            t.disk(x, -.62, 1.37, .12, 7, Boyoq("8a6a34", eskir=0))
    t.tayyor(asos=.5, uzun=4)


@bino("rasta_2")
def rasta_2(t):
    """Gilam va mato rastasi: osilgan gilamlar, toylar."""
    u = t.uzoq
    rasta_asos(t, Boyoq("c9b48a", ola=.08, burchak=60))
    # orqada va yonda osilgan gilamlar
    for x0, x1, h in ((-1.7, -.45, .62), (-.3, .75, .52), (.9, 1.75, .42)):
        y = 1.12
        z0, z1 = .35 + (h * .3), 2.55
        k = KIGIZ.bosh(h=h)
        nn = 1 if u else round((z1 - z0) / h)
        k = k.bosh(h=(z1 - z0) / nn)
        t.panel((x0, y, z0), (x1, y, z0), (x1, y + .05, z1), (x0, y + .05, z1), k, 1, nn, st=(0, 0))
        t.panel((x1, y + .07, z0), (x0, y + .07, z0), (x0, y + .09, z1), (x1, y + .09, z1), Boyoq("7a3a2c"))
    if not u:
        for s_ in (-1, 1):
            x = s_ * 1.82
            q = [(x, -.9, .7), (x, .7, .7), (x, .7, 2.2), (x, -.9, 2.05)]
            k = KIGIZ.bosh(h=.5) if s_ > 0 else IKAT.bosh(h=.75)
            t.panel(*(q if s_ > 0 else [q[1], q[0], q[3], q[2]]), k, 1, 3 if s_ > 0 else 2, st=(0, 0))
            q = [(p[0] - s_ * .03, *p[1:]) for p in q]
            t.panel(*(q if s_ < 0 else [q[1], q[0], q[3], q[2]]), Boyoq("6e3428"))
    t.quti(-1.6, 1.6, -.7, .75, -.5, .38, YOGOCH.bosh(rang="87603c"))
    # mato toylari
    c = ("9c2f2c", "27406f", "d0a03a", "2f7d78", "e0d0a8", "7a2a4a", "b4552c", "3d5a34")
    r = np.random.default_rng(4)
    if u:
        t.quti(-1.4, 1.4, -.5, .5, .38, .85, Boyoq("8a3a34"))
    else:
        for i in range(9):
            x, z = -1.35 + (i % 5) * .62 + (.3 if i > 4 else 0), .47 + (.17 if i > 4 else 0)
            t.tayoq((x, -.62, z), (x + r.uniform(-.05, .05), .3, z), .095, .095, Boyoq(c[i % 8], ola=.08, burchak=60), 7)
        t.panel((-1.5, -2.3, .03), (.5, -2.35, .03), (.5, -1.0, .03), (-1.5, -.95, .03), KIGIZ.bosh(h=.46), 2, 3, st=(0, 0))
        for i, (x, y) in enumerate(((.95, -1.3), (1.35, -1.15), (1.2, -1.6))):
            t.tayoq((x, y, 0), (x + .04, y + .03, 1.25 - i * .15), .12, .12, Boyoq(("8f2f28", "a7853f", "2f4a70")[i], ola=.1, burchak=60), 7)
    t.tayyor(asos=.5, uzun=4)


@bino("rasta_3")
def rasta_3(t):
    """Kulol rastasi: ko'zalar, tovoqlar, sirli lagan."""
    u = t.uzoq
    rasta_asos(t, Boyoq("a9552f", ola=.1, burchak=60))
    yog = YOGOCH.bosh(rang="87603c")
    for j, (y0, y1, z) in enumerate(((-.85, -.35, .45), (-.35, .15, .85), (.15, .65, 1.25))):
        t.quti(-1.65, 1.65, y0, y1 + (0 if u else .05), z - .07 if not u else -.4, z, yog, past=not u)
        if not u and j:
            for x in (-1.6, 1.53):
                t.quti(x, x + .07, y0 + .03, y0 + .1, -.4, z - .07, YOGOCH_T)
    rang = ("b0683a", "9a5a34", "c98d58", "2a9094", "e0d3b4", "27508c")
    r = np.random.default_rng(8)
    if u:
        for j, (y, z) in enumerate(((-.6, .45), (-.1, .85), (.4, 1.25))):
            t.quti(-1.4, 1.4, y - .12, y + .12, z, z + .26, Boyoq(rang[j]))
    else:
        for j, (y, z) in enumerate(((-.6, .45), (-.1, .85), (.4, 1.25))):
            for i in range(5):
                x = -1.35 + i * .67
                k = (i + j * 2) % 3
                b = Boyoq(rang[(i * 2 + j) % 6], ola=.08, burchak=60, eskir=.2)
                s = r.uniform(.85, 1.1)
                pr = {0: [(.09, 0), (.17, .14), (.13, .27), (.06, .34), (.09, .40)], 1: [(.07, 0), (.20, .12), (.215, .15), (.02, .05)], 2: [(.10, 0), (.13, .12), (.10, .24), (.12, .27)]}[k]
                t.aylana(x, y, [(a * s, z + q * s) for a, q in pr], 6, b)
                if k != 1:
                    t.disk(x, y, z + pr[-1][1] * s - .01, pr[-1][0] * s, 6, QORA)
        for i, (x, y, h) in enumerate(((-1.55, -1.35, .95), (-1.0, -1.5, .75), (1.5, -1.4, 1.05), (1.0, -1.2, .62))):
            kuza(t, x, y, h * .30, h, rang[i % 3])
    t.tayyor(asos=.5, uzun=4)


@bino("arava")
def arava(t):
    """Ikki baland g'ildirakli arava, shotisi old tomonda (-y)."""
    u = t.uzoq
    yog = YOGOCH.bosh(rang="8a6440")
    R, zo = .98, .98
    for s_ in (-1, 1):
        x = s_ * 1.0
        n = 8 if u else 12
        i0 = len(t.V)
        w = .05
        for i in range(n):
            a, c = 2 * PI * i / n, 2 * PI * (i + 1) / n

            def P(q, r, d):
                return (x + d, r * math.cos(q), zo + r * math.sin(q))
            r0 = R - .13
            t.yuza([P(a, R, w), P(c, R, w), P(c, r0, w), P(a, r0, w)], None, yog)
            t.yuza([P(a, R, -w), P(c, R, -w), P(c, r0, -w), P(a, r0, -w)][::-1], None, yog)
            t.yuza([P(a, R, -w), P(a, R, w), P(c, R, w), P(c, R, -w)][::-1], None, YOGOCH_T)
            if not u:
                t.yuza([P(a, r0, -w), P(a, r0, w), P(c, r0, w), P(c, r0, -w)], None, YOGOCH_T)
        for i in range(3 if u else 7):
            a = 2 * PI * i / (3 if u else 7)
            t.tayoq((x, .1 * math.cos(a), zo + .1 * math.sin(a)), (x, (R - .1) * math.cos(a), zo + (R - .1) * math.sin(a)), .032, .028, yog, 3, uchlar=False)
        t.tayoq((x - .13 * s_, 0, zo), (x + .16 * s_, 0, zo), .13, .10, YOGOCH_T, 3 if u else 6)
    t.tayoq((-1.0, 0, zo), (1.0, 0, zo), .055, .055, YOGOCH_T, 3 if u else 5, uchlar=False)
    z = 1.12
    t.quti(-.78, .78, -1.0, 1.15, z, z + .08, yog, past=True, nu=1)
    for s_ in (-1, 1):
        t.tayoq((s_ * .62, 1.25, z - .03), (s_ * .42, -3.3, z - .12), .055, .045, yog, 3 if u else 5)
        if u:
            continue
        for i in range(4):
            y = -.9 + i * .64
            t.tayoq((s_ * .74, y, z), (s_ * .84, y, z + .62), .026, .022, yog, 3, uchlar=False)
        t.tayoq((s_ * .84, -1.05, z + .62), (s_ * .84, 1.2, z + .62), .03, .03, YOGOCH_T, 4)
    t.tayoq((-.55, -3.1, z - .10), (.55, -3.1, z - .10), .05, .05, YOGOCH_T, 3 if u else 5)
    if not u:   # yuk
        for i, (x, y, r, c) in enumerate(((-.36, -.45, .36, "b08d58"), (.36, -.4, .36, "9c7a4a"), (.0, .4, .42, "a9462f"))):
            t.shar((x, y, z + .08 + r * .62), r, Boyoq(c, ola=.1, burchak=70), 7, 4, (1.0, 1.15, .75), .1, seed=i, past=z + .08)
        t.tayoq((.42, -3.0, z - .15), (.5, -2.9, -.1), .03, .03, YOGOCH, 4)   # tirgak
    t.tayyor(asos=.4, uzun=3)


# ---- Daraxtlar ----------------------------------------------------------------------------------
def barglar(t, markaz, soni, o_l, ranglar, seed, tik=0.0, past=None):
    """Tashqariga qaragan barg to'plari. markaz: [(c, (rx, ry, rz))]. Normal toj markazidan: silliq yoritiladi."""
    r = np.random.default_rng(seed)
    hajm = np.array([m[1][0] * m[1][2] for m in markaz])
    hajm = hajm / hajm.sum()
    for q in range(soni):
        c, R = markaz[r.choice(len(markaz), p=hajm)]
        z = r.uniform(-.75, 1)
        a = r.uniform(0, 2 * PI)
        n = np.array([math.sqrt(max(0, 1 - z * z)) * math.cos(a), math.sqrt(max(0, 1 - z * z)) * math.sin(a), z])
        p = np.array(c) + n * np.array(R) * r.uniform(.88, 1.12)
        if past is not None and p[2] < past:
            continue
        ichida = any(np.linalg.norm((p - np.array(c2)) / np.array(R2)) < .80 for c2, R2 in markaz)
        if ichida:
            continue
        nn = n / np.array(R)
        nn /= np.linalg.norm(nn)
        g = nn + r.normal(0, .26, 3)
        g /= np.linalg.norm(g)
        t1 = np.cross(g, [0, 0, 1.0]) + 1e-6
        t1 /= np.linalg.norm(t1)
        t2 = np.cross(g, t1)
        s = o_l * r.uniform(.75, 1.25)
        k = 4
        f0 = r.uniform(0, 2 * PI) if not tik else PI / 2 + r.normal(0, .4)
        pts = []
        for i in range(4):
            an = f0 + PI / 2 * i
            rr = s * (r.uniform(.95, 1.25) if i % 2 == 0 else r.uniform(.45, .65))
            pts.append(tuple(p + t1 * math.cos(an) * rr + t2 * math.sin(an) * rr))
        N = np.cross(np.array(pts[1]) - pts[0], np.array(pts[2]) - pts[0])
        if N @ g < 0:
            pts = pts[::-1]
        yor = .55 + .45 * (nn[2] * .5 + .5) + r.uniform(-.06, .06)
        i_r = ranglar[r.integers(len(ranglar))]
        b = Boyoq("ffffff", ola=0, eskir=0, soya=0)
        b.rang = lin(i_r) * max(.25, yor) ** 1.5
        b.yassi = b.rang
        t.yuza(pts, None, b)
        m = nn * .8 + g * .35 + np.array([0, 0, .15])
        m /= np.linalg.norm(m)
        t.mah_normal[len(t.F) - 1] = {i: m for i in range(k)}


def toj(t, markaz, c, n, nv, shovq=.12):
    for i, (m, R) in enumerate(markaz):
        i0 = len(t.V)
        b = Boyoq(c, ola=.15, burchak=80, eskir=0, soya=.9)
        prof = [(math.sin(PI * j / nv), -math.cos(PI * j / nv)) for j in range(nv + 1)]
        t.aylana(0, 0, prof, n, b)
        t.eg(i0, lambda p: tuple(np.array(m) + np.array(p) * np.array(R) * (1 + shovq * 2 * shov(p[0] + i * 5, p[1], p[2], 1.4))))


@bino("tut")
def tut(t):
    """Tut daraxti: yo'g'on kalta tana, keng yumaloq toj, balandligi 6.8 m."""
    u = t.uzoq
    pol = Boyoq("6d5138", ola=.25, burchak=60)
    t.aylana(0, 0, [(.42, -1.0), (.36, .1), (.27, .8), (.25, 1.7), (.31, 2.2)] if not u else [(.40, -1.0), (.27, 3.6)], 4 if u else 7, pol)
    M = [((0, 0, 4.9), (2.0, 1.95, 1.65)), ((1.25, .5, 4.2), (1.45, 1.4, 1.15)), ((-1.2, .7, 4.35), (1.4, 1.35, 1.15)), ((-.2, -1.35, 4.15), (1.45, 1.3, 1.1))]
    if u:
        toj(t, M[:1], "64793a", 7, 4)
        toj(t, M[1:3], "566b33", 5, 3)
        t.tayyor(asos=.5, uzun=4)
        return
    for x, y, z in ((1.2, .5, 3.7), (-1.15, .65, 3.8), (-.2, -1.25, 3.6), (.15, .1, 4.4)):
        t.tayoq((0, 0, 1.9), (x, y, z), .16, .07, pol, 5, uchlar=False)
    toj(t, [(m, tuple(.90 * r for r in R)) for m, R in M], "4d6230", 8, 5)
    barglar(t, M, 600, .33, ("6b8540", "76904a", "617b38", "80974f"), 3, past=2.75)
    t.tayyor(asos=.5, uzun=4)


@bino("terak")
def terak(t):
    """Terak: tik, ingichka, 13 m."""
    u = t.uzoq
    pol = Boyoq("a39a86", ola=.2, burchak=60)
    t.aylana(0, 0, [(.24, -1.0), (.19, .5), (.15, 2.4), (.08, 8)] if not u else [(.24, -1), (.12, 4)], 4 if u else 6, pol)
    M = [((0, 0, 4.4), (.95, .95, 2.6)), ((.08, .05, 7.4), (.90, .88, 3.0)), ((-.03, 0, 10.2), (.60, .60, 2.7))]
    if u:
        toj(t, [((0, 0, 7.4), (1.05, 1.05, 5.7))], "61753c", 7, 5)
        t.tayyor(asos=.5, uzun=4)
        return
    toj(t, [(m, tuple(.84 * r for r in R)) for m, R in M], "4c6032", 7, 5)
    barglar(t, M, 540, .32, ("6a8344", "768f4c", "607a3c", "869a5a"), 5, tik=.5, past=1.7)
    t.tayyor(asos=.5, uzun=4)


@bino("tok_ishkom")
def tok_ishkom(t):
    """Tok ishkomi, 6 x 3.4 m, balandligi 2.6 m: tagidan o'tsa bo'ladi."""
    u = t.uzoq
    X, Y, H = 3.0, 1.7, 2.45
    for x in ((-X, X) if u else (-X, -1, 1, X)):
        for y in (-Y, Y):
            t.tayoq((x, y, -.7), (x, y, H), .065, .05, YOGOCH, 3 if u else 5, uchlar=False)
        if not u:
            t.tayoq((x, -Y - .25, H), (x, Y + .25, H), .045, .045, YOGOCH, 4)
    b1, b2 = Boyoq("66803a", ola=.25, burchak=80, eskir=0), Boyoq("3e5226", ola=.2, burchak=80, eskir=0)
    if u:
        t.quti(-X - .3, X + .3, -Y - .3, Y + .3, H, H + .3, b1, past=True)
        t.tayyor(asos=.4, uzun=3)
        return
    for y in (-Y, 0, Y):
        t.tayoq((-X - .3, y, H + .07), (X + .3, y, H + .07), .035, .035, YOGOCH_T, 4)
    tana = Boyoq("5e4630", ola=.25, burchak=60)
    for x, y in ((-X + .2, Y), (1.1, -Y), (X - .2, Y)):
        t.tayoq((x, y + .15, -.3), (x + .12, y + .08, 1.3), .07, .05, tana, 5, uchlar=False)
        t.tayoq((x + .12, y + .08, 1.3), (x - .05, y * .9, H + .1), .05, .04, tana, 5, uchlar=False)
    r = np.random.default_rng(12)

    def barg(p, g, s, c, n_):
        t1 = np.cross(g, [1, .2, 0]); t1 /= np.linalg.norm(t1)
        t2 = np.cross(g, t1)
        f0 = r.uniform(0, 6.28)
        pts = [tuple(np.array(p) + (t1 * math.cos(f0 + 2 * PI * i / 5) + t2 * math.sin(f0 + 2 * PI * i / 5)) * s * r.uniform(.6, 1.15)) for i in range(5)]
        b = Boyoq("ffffff", ola=0, eskir=0, soya=0)
        b.rang = lin(c) * r.uniform(.6, 1.05)
        b.yassi = b.rang
        t.yuza(pts, None, b)
        t.mah_normal[len(t.F) - 1] = {i: n_ for i in range(5)}
    for i in range(120):
        x, y = r.uniform(-X - .25, X + .25), r.uniform(-Y - .2, Y + .2)
        g = np.array([r.normal(0, .25), r.normal(0, .25), 1.0])
        z = H + .14 + r.uniform(0, .22)
        barg((x, y, z), g / np.linalg.norm(g), r.uniform(.30, .46), ("6f8a3c", "7f9a48", "5f7a34")[i % 3], np.array([0, 0, 1.0]))
        if i % 2 == 0:
            barg((x, y, z - .10), -g / np.linalg.norm(g), r.uniform(.30, .45), "445a2a", np.array([0, 0, -1.0]))
    for i in range(26):   # chetdan osilgan barglar
        a = r.choice(4)
        x, y, n_ = ((r.uniform(-X, X), -Y - .3, (0, -1, .3)), (r.uniform(-X, X), Y + .3, (0, 1, .3)), (-X - .35, r.uniform(-Y, Y), (-1, 0, .3)), (X + .35, r.uniform(-Y, Y), (1, 0, .3)))[a]
        g = np.array(n_, float) / np.linalg.norm(n_)
        barg((x, y, H + .05 - r.uniform(0, .25)), g, .30, "6a8439", g)
    for i in range(9):    # uzum boshlari
        x, y = r.uniform(-X + .4, X - .4), r.uniform(-Y + .3, Y - .3)
        t.aylana(x, y, [(0, H - .36), (.07, H - .22), (.09, H - .10), (.03, H + .02)], 5, Boyoq(("5a2f4e", "8a9a48")[i % 2], ola=.1, burchak=80, eskir=0))
    t.tayyor(asos=.4, uzun=3)


# ---- Xaroba -------------------------------------------------------------------------------------
def siniq_devor(t, p0, p1, hs, qal, b, nu=8, nv=3, seed=0, qiya=.35):
    """Tepasi yemirilgan devor: hs(0..1) -> balandlik."""
    if t.uzoq:
        nu, nv = max(2, nu // 3), 1
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = np.linalg.norm(p1 - p0)
    d = (p1 - p0) / L
    o = np.array([d[1], -d[0]])

    def P(i, v, s_):
        a = i / nu
        h = hs(a)
        z = -1.5 + (h + 1.5) * v
        q = p0 + d * L * a + o * s_ * (qal / 2 + qiya * (1 - max(z, 0) / 6) * .5)
        k = .22 if not t.uzoq else 0
        q = q + o * k * shov(q[0] + seed, q[1], z * .8, .6) + d * k * shov(q[1], q[0] + seed, z, .5) * (1 if 0 < i < nu else .3)
        return (q[0], q[1], z)
    och = b.bosh(naqsh=None)
    for s_ in (1, -1):
        for j in range(nv):
            for i in range(nu):
                q = [P(i, j / nv, s_), P(i + 1, j / nv, s_), P(i + 1, (j + 1) / nv, s_), P(i, (j + 1) / nv, s_)]
                st = [(L * i / nu, q[0][2]), (L * (i + 1) / nu, q[1][2]), (L * (i + 1) / nu, q[2][2]), (L * i / nu, q[3][2])]
                t.yuza(q if s_ > 0 else q[::-1], st if s_ > 0 else st[::-1], b, True)
    for i in range(nu):
        t.yuza([P(i, 1, 1), P(i + 1, 1, 1), P(i + 1, 1, -1), P(i, 1, -1)], None, och, True)
    for i, r_ in ((0, 1), (nu, -1)):
        for j in range(nv):
            q = [P(i, j / nv, -1), P(i, j / nv, 1), P(i, (j + 1) / nv, 1), P(i, (j + 1) / nv, -1)]
            t.yuza(q if r_ > 0 else q[::-1], None, och)


def uyum(t, x, y, r, h, b, seed=0):
    """Devor tagidagi to'kilgan loy uyumi."""
    n = 6 if t.uzoq else 12
    i0 = len(t.V)
    t.aylana(x, y, [(r, -.4), (r * .72, h * .45), (r * .35, h * .85), (0, h)] if not t.uzoq else [(r, -.4), (0, h)], n, b.bosh(naqsh=None, burchak=80))
    t.eg(i0, lambda p: (p[0] + .3 * r * shov(p[0] + seed, p[1], 0, .5), p[1] + .3 * r * shov(p[1], p[0] + seed, 0, .5), p[2]))


XAR = PAXSA.bosh(rang="c59d6e", h=2.2)


@bino("xaroba_1")
def xaroba_1(t):
    """Burchak: ikki siniq devor, 11 x 8 m."""
    siniq_devor(t, (-5.5, 0), (5.5, 0), lambda a: 1.0 + 4.0 * a ** 1.3 + .8 * shov(a * 5, 1, 2), 1.0, XAR, 10, 3, 1)
    siniq_devor(t, (5.0, -.2), (5.0, 8), lambda a: 4.6 - 3.6 * a + .8 * shov(a * 4, 4, 2), 1.0, XAR, 7, 3, 5)
    uyum(t, -4, .9, 2.4, .9, XAR, 3), uyum(t, 3.4, 1.8, 2.2, 1.1, XAR, 8), uyum(t, 5.2, 7.6, 1.9, .8, XAR, 5)
    t.tayyor(uzun=6)


@bino("xaroba_2")
def xaroba_2(t):
    """Ravoqli devor bo'lagi: eshik o'rni saqlangan, 9 m."""
    u = t.uzoq
    b = XAR
    t.ravoqli((-2.2, -.6), (2.2, -.6), -1.5, 5.0, b, 1.9, 2.0, 3.3, chuqur=1.2, ochiq=True, n=2 if u else 4, ichi=b)
    t.ravoqli((2.2, .6), (-2.2, .6), -1.5, 5.0, b, 1.9, 2.0, 3.3, n=2 if u else 4)
    for s_ in (-1, 1):
        q = [(s_ * 2.2, -.6), (s_ * 2.2, .6)]
        t.devor(*(q if s_ > 0 else q[::-1]), -1.5, 5.0, b)
    t.panel((-2.2, -.6, 5.0), (2.2, -.6, 5.0), (2.2, .6, 5.0), (-2.2, .6, 5.0), b.bosh(naqsh=None), 2)
    t.eg(0, lambda p: (p[0], p[1], p[2] - max(0, p[2] - 3.4) / 1.6 * (.55 + .5 * shov(p[0], 2, 5, .6) + .16 * (p[0] + 2.2))))
    siniq_devor(t, (-5.2, 0), (-2.0, 0), lambda a: 1.2 + 3.2 * a, 1.2, b, 4, 3, 2, .1)
    siniq_devor(t, (2.0, 0), (4.6, 0), lambda a: 3.6 - 2.9 * a, 1.2, b, 4, 3, 7, .1)
    uyum(t, 4.2, -.9, 1.8, .9, b, 1), uyum(t, -4.6, .9, 1.7, .7, b, 2)
    t.tayyor(uzun=6)


@bino("xaroba_3")
def xaroba_3(t):
    """Burj qoldig'i: ichi bo'sh, bir yoni o'pirilgan, balandligi 8 m."""
    u = t.uzoq
    n, m = (8, 1) if u else (20, 4)
    b = XAR

    def H(a):
        return max(1.0, 5.0 + 3.2 * math.cos(a - 1.9) + 1.0 * shov(math.cos(a) * 3, math.sin(a) * 3, 1))

    def P(i, v, r):
        a = 2 * PI * i / n
        z = -1.5 + (H(a) + 1.5) * v
        rr = r + .5 * (1 - max(z, 0) / 8) * (1 if r > 2.8 else 0) + (.18 * shov(a * 3, z * .5, r) if not u else 0) * (1 if 0 < i < n else 1)
        if i == n:
            a = 0
            rr = r + .5 * (1 - max(z, 0) / 8) * (1 if r > 2.8 else 0) + (.18 * shov(0, z * .5, r) if not u else 0)
        return (rr * math.cos(a), rr * math.sin(a), z)
    for i in range(n):
        for j in range(m):
            for r, s_ in ((3.3, 1), (2.3, -1)):
                q = [P(i, j / m, r), P(i + 1, j / m, r), P(i + 1, (j + 1) / m, r), P(i, (j + 1) / m, r)]
                L = 2 * PI * 3.3 / n
                st = [(L * i, q[0][2]), (L * (i + 1), q[1][2]), (L * (i + 1), q[2][2]), (L * i, q[3][2])]
                t.yuza(q if s_ > 0 else q[::-1], st if s_ > 0 else st[::-1], b, True)
        t.yuza([P(i, 1, 3.3), P(i + 1, 1, 3.3), P(i + 1, 1, 2.3), P(i, 1, 2.3)], None, b.bosh(naqsh=None), True)
    uyum(t, 1.6, -3.4, 2.8, 1.5, b, 4), uyum(t, .2, -.4, 2.5, .8, b, 9)
    t.tayyor(uzun=7)


# ---- Qoya va jar --------------------------------------------------------------------------------
QAT = [("b98355", 1.0), ("cda06c", .0), ("a8704a", .8), ("d6b080", .2), ("bb8a5c", .9), ("9d6a48", .4), ("cfa474", 1.0), ("b58050", .1)]


def _yaqin(c, k=.45):
    m = (186, 137, 92)
    return ''.join('%02x' % round(int(c[i:i + 2], 16) * (1 - k) + m[i // 2] * k) for i in (0, 2, 4))


QAT = [(_yaqin(c), b) for c, b in QAT]


def qoya_devor(t, L, H, seed, qiya, chuq, past=.35, nx=16, qator=9):
    """Qatlamli tik yon: x bo'ylab L metr, old tomoni -y. Orqasi yopiq emas, tepaga orqaga ketadi."""
    if t.uzoq:
        nx, qator = 5, 3
    r_z = [-2.0]
    for i in range(1, qator + 1):
        r_z.append(-.0 + H * (i / qator) ** 1.02)

    def P(i, j, lab=0.0):
        a = i / nx
        x = L * (a - .5)
        chet = min(1, min(a, 1 - a) * 4.5)
        h = past + (1 - past) * chet ** .7
        z = r_z[j] * (h if j else 1) + (.5 * shov(x, j, seed, .25) if j > 1 else 0)
        y = -chuq + qiya * max(z, 0) + 2.0 * shov(x * .16, z * .06, seed, 1) + .8 * shov(x * .5, z * .3, seed + 4, 1)
        y += (1 - chet) * chuq * (1.0 if past < .5 else .35)
        return (x * (1 + .03 * shov(z, seed, 1, .4)), y + lab, z)
    for j in range(qator):
        c, bort = QAT[(j + seed) % len(QAT)]
        b = Boyoq(c, ola=.18, burchak=58, tik=.7, eskir=.7)
        lab = .55 * (.5 - bort)
        for i in range(nx):
            A, B, C, D = P(i, j, lab), P(i + 1, j, lab), P(i + 1, j + 1, lab), P(i, j + 1, lab)
            t.yuza([A, B, C, D], None, b, True)
            if j + 1 < qator and not t.uzoq:
                l2 = .55 * (.5 - QAT[(j + 1 + seed) % len(QAT)][1])
                E, F = P(i, j + 1, l2), P(i + 1, j + 1, l2)
                q = [D, C, F, E] if l2 > lab else [E, F, C, D][::1]
                if l2 > lab:
                    t.yuza(q, None, b.bosh(rang="d3aa78"), True)
                else:
                    t.yuza([D, C, F, E], None, b, True)
    ust = Boyoq("cfa26e", ola=.14, burchak=70, eskir=.3)
    yo = 7.0
    for i in range(nx):
        lab = .55 * (.5 - QAT[(qator - 1 + seed) % len(QAT)][1])
        D, C = P(i, qator, lab), P(i + 1, qator, lab)
        t.yuza([D, C, (C[0], yo, C[2] + .5), (D[0], yo, D[2] + .5)], None, ust, True)
        t.yuza([(D[0], yo, D[2] + .5), (C[0], yo, C[2] + .5), (C[0], yo + 7, -1.5), (D[0], yo + 7, -1.5)], None, ust, True)
    for i in (0, nx):   # yon uchlari: qatlamlar burchakdan aylanib o'tadi
        T = P(i, qator, .55 * (.5 - QAT[(qator - 1 + seed) % len(QAT)][1]))
        xb = T[0]
        for j in range(qator):
            c, bort = QAT[(j + seed) % len(QAT)]
            lab = .55 * (.5 - bort)
            A, D = P(i, j, lab), P(i, j + 1, lab)
            q = [A, D, (xb, yo, D[2] + (.5 if j == qator - 1 else 0)), (xb, yo, A[2])]
            t.yuza(q if i == 0 else q[::-1], None, Boyoq(c, ola=.18, burchak=30, tik=.7, eskir=.7))
            if j + 1 < qator:   # pog'ona yuzasi
                E = P(i, j + 1, .55 * (.5 - QAT[(j + 1 + seed) % len(QAT)][1]))
                t.soya_yuza([D, E, (D[0], yo, D[2])])
        q = [(xb, yo, -2.0), (xb, yo, T[2] + .5), (xb, yo + 7, -1.5)]
        t.yuza(q if i == 0 else q[::-1], None, Boyoq("c4945f", ola=.2, burchak=30))
    r = np.random.default_rng(seed + 50)
    for i in range(3 if t.uzoq else 8):
        s_ = r.uniform(.5, 1.3)
        t.shar((r.uniform(-L * .42, L * .42), -chuq - r.uniform(.2, 2.4), .05), s_, Boyoq(QAT[r.integers(8)][0], ola=.2, burchak=32), 4 if t.uzoq else 6, 2 if t.uzoq else 4, (1.2, 1, .75), .32, seed=i)


@bino("jar_1")
def jar_1(t):
    """Jar yoni, 26 m, balandligi 12 m. Ikki qarama-qarshi qo'yilsa dara bo'ladi."""
    qoya_devor(t, 26, 12, 1, .26, 4.0, past=.86)
    t.tayyor(uzun=8)


@bino("jar_2")
def jar_2(t):
    """Jar yoni, 20 m, pastroq (8.5 m) va qiyaroq."""
    qoya_devor(t, 20, 8.5, 4, .42, 3.4, nx=13, qator=7)
    t.tayyor(uzun=8)


@bino("qoya_1")
def qoya_1(t):
    """Yolg'iz qoya ustuni, 10 m: uzoqdan taniladigan belgi."""
    u = t.uzoq
    n, q = (7, 4) if u else (16, 10)
    lar = ([-1.5 + 11.5 * j / q for j in range(q + 1)] if u else [-1.5, .7, 1.5, 3.0, 3.7, 5.3, 6.6, 7.2, 8.5, 9.2, 10.0])

    def P(i, j, m):
        a = 2 * PI * (i % n) / n
        z = lar[j]
        k = max(0, z) / 10
        r = (3.3 - 2.0 * k ** .7 + .9 * math.exp(-((k - .86) / .16) ** 2)) * (1 + .42 * shov(math.cos(a) * 1.3, math.sin(a) * 1.3, z * .16 + 3) + .16 * shov(math.cos(a) * 3.2, math.sin(a) * 3.2, z * .1)) + m
        return (r * math.cos(a) + .7 * k, r * math.sin(a) * .85, z + .3 * shov(a, j, 3, 1))
    for j in range(q):
        c, bort = QAT[(j + 2) % len(QAT)]
        m = .20 * (bort - .5)
        b = Boyoq(c, ola=.18, burchak=42, tik=.7, eskir=.7)
        for i in range(n):
            t.yuza([P(i, j, m), P(i + 1, j, m), P(i + 1, j + 1, m), P(i, j + 1, m)], None, b, True)
            if j + 1 < q:
                m2 = .20 * (QAT[(j + 3) % len(QAT)][1] - .5)
                t.yuza([P(i, j + 1, m), P(i + 1, j + 1, m), P(i + 1, j + 1, m2), P(i, j + 1, m2)], None, b, True)
    t.yuza([P(i, q, .20 * (QAT[(q + 1) % len(QAT)][1] - .5)) for i in range(n)], None, Boyoq("d3aa78", ola=.15))
    r = np.random.default_rng(2)
    for i in range(3 if u else 7):
        a = r.uniform(0, 2 * PI)
        s_ = r.uniform(.4, 1.1)
        d = r.uniform(3.4, 5.4)
        t.shar((d * math.cos(a), d * math.sin(a), .05), s_, Boyoq(QAT[r.integers(8)][0], ola=.2, burchak=32), 4 if u else 6, 2 if u else 4, (1.2, 1, .75), .32, seed=i)
    t.tayyor(uzun=6)


@bino("qoya_2")
def qoya_2(t):
    """Yo'l bo'yidagi xarsanglar to'pi, 6 m."""
    u = t.uzoq
    for i, (x, y, z, r_, e) in enumerate(((0, .4, .7, 1.7, (1.15, 1, .95)), (-1.9, -.3, .3, 1.15, (1.1, 1, .8)), (1.8, -.5, .25, 1.0, (1.2, .9, .8)),
                                          (.6, -1.5, .1, .7, (1.2, 1, .75)), (-.7, 1.9, .15, .9, (1, 1.1, .8)), (2.9, .6, 0, .5, (1.2, 1, .7)))):
        if u and i > 2:
            break
        t.shar((x, y, z), r_, Boyoq(QAT[(i * 3) % 8][0], ola=.22, burchak=34, tik=.5), 6 if u else 9, 3 if u else 6, e, .30, .5, seed=i * 2 + 1)
    t.tayyor(uzun=4)
