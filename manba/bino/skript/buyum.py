"""Yo'ldagi buyumlar: qoplar, gilamlar, ko'za, dutor, mash'ala, sandiq, singan g'ildirak, dasturxon. Voqea sahnalari uchun."""
import math

from asos import *  # noqa: F403

ROYXAT = {}
UZOQSIZ = {"qoplar", "gilamlar", "koza", "dutor", "mashala", "sandiq", "gildirak", "dasturxon", "qoziqlar", "quduq_quruq", "qoy", "qoy_oyoq", "qora", "qilich_q", "qalqon_q", "kamon_q", "oq_q", "sadoq_q"}


def bino(nom):
    def q(f):
        ROYXAT[nom] = f
        return f
    return q


def yotgan_qop(t, x, y, r, c, bur, s, b=1.75):
    """To'la qop yonboshlab yotibdi, og'zi arqon bilan bog'langan."""
    i0 = len(t.V)
    m = Boyoq(c, ola=.14, burchak=70)
    t.shar((0, 0, r * .72), r, m, 9, 6, (b, 1.0, .80), .10, seed=s, past=0.0)
    t.aylana(0, 0, [(r * .20, 0), (r * .15, r * .10), (r * .34, r * .42), (0, r * .40)], 7, m)
    k = len(t.V)
    t.eg(k - 0, lambda p: p)
    # og'zi yonda: shu oxirgi aylana x bo'ylab yotqiziladi
    n0 = k - (7 * 4 + 7 * 4 + 7 * 3)
    t.eg(n0, lambda p: (r * (b - .12) + p[2], p[0], r * .66 + p[1]))
    t.tayoq((r * (b - .06), -r * .19, r * .66), (r * (b - .06), r * .19, r * .66), r * .17, r * .17, YOGOCH_T, 7, uchlar=False)
    t.bur(i0, bur, kochir=(x, y, 0))


@bino("qoplar")
def qoplar(t):
    yotgan_qop(t, -.75, .15, .30, "b89766", .5, 1)
    yotgan_qop(t, .05, -.50, .32, "a78150", 2.4, 2)
    yotgan_qop(t, .62, .45, .28, "b08d58", 1.2, 3)
    yotgan_qop(t, -.20, .78, .27, "9c7a4a", -.4, 4)
    # yirtilgani: don to'kilgan
    t.shar((1.05, -.35, .02), .50, Boyoq("d8b35c", ola=.12, burchak=80), 12, 6, (1.15, .85, .32), .12, seed=9, past=0.0)
    yotgan_qop(t, 1.35, .10, .26, "94713f", 3.5, 5)
    t.tayyor(asos=.3, uzun=1.5)


def orama(t, a, b_, r, b, uch):
    """O'ralgan gilam: yonidan naqsh, uchidan o'ram."""
    t.tayoq(a, b_, r, r, b, 10, uchlar=False)
    a, b_ = np.asarray(a, float), np.asarray(b_, float)
    d = (b_ - a) / np.linalg.norm(b_ - a)
    for k, (rr, c) in enumerate(((r, uch), (r * .72, "3a2420"), (r * .50, uch), (r * .26, "3a2420"))):
        t.tayoq(a - d * (.004 * k), a + d * .01, rr, rr, Boyoq(c), 10)
        t.tayoq(b_ - d * .01, b_ + d * (.004 * k), rr, rr, Boyoq(c), 10)


@bino("gilamlar")
def gilamlar(t):
    q = Boyoq("8f2f26", ola=.10, burchak=70)
    k = Boyoq("2c3f6b", ola=.10, burchak=70)
    j = Boyoq("b9893c", ola=.10, burchak=70)
    for i, (y, z, b, u) in enumerate(((-.40, .17, q, "c9a35a"), (-.02, .17, k, "b04a34"), (.36, .17, q, "c9a35a"), (-.21, .47, j, "7b241d"), (.17, .47, q, "2c3f6b"))):
        e = .05 * math.sin(i * 2.1)
        orama(t, (-.95 + e, y, z), (.95 + e, y + .04 * math.cos(i), z), .17, b, u)
    # bittasi yarim yoyilgan
    m = KIGIZ.bosh(h=.62, burchak=70)
    N = 8
    for i in range(N):
        x0, x1 = -1.0 + 1.9 * i / N, -1.0 + 1.9 * (i + 1) / N

        def z(x):
            return .035 + .012 * math.sin(x * 5)
        for v in range(2):
            y0, y1 = -1.95 + .62 * v, -1.95 + .62 * (v + 1)
            t.yuza([(x0, y0, z(x0)), (x1, y0, z(x1)), (x1, y1, z(x1)), (x0, y1, z(x0))], [(x0, v * .62), (x1, v * .62), (x1, (v + 1) * .62), (x0, (v + 1) * .62)], m, True)
    orama(t, (.98, -1.97, .13), (.98, -.70, .13), .12, q, "c9a35a")
    t.tayyor(asos=.3, uzun=1.5)


@bino("koza")
def koza(t):
    qum = Boyoq("cda06a", ola=.08, burchak=80, eskir=.2)
    t.shar((0, .05, -.05), .85, qum, 16, 7, (1.25, 1.0, .30), .10, seed=3, past=-.10)
    i0 = len(t.V)
    s = Boyoq("a8623c", ola=.16, burchak=60)
    t.aylana(0, 0, [(.10, -.30), (.27, -.12), (.33, .10), (.28, .30), (.15, .42), (.12, .48), (.17, .55), (.15, .56), (.10, .50)], 14, s)
    t.aylana(0, 0, [(.30, .17), (.312, .19), (.30, .215)], 14, Boyoq("5e2f1d"))
    t.disk(0, 0, .50, .11, 12, QORA)
    t.tayoq((.13, 0, .46), (.29, 0, .40), .022, .022, s, 5)
    t.tayoq((.29, 0, .40), (.30, 0, .24), .022, .022, s, 5)
    a = .55  # yonboshlagan
    t.eg(i0, lambda p: (p[0], p[1] * math.cos(a) - p[2] * math.sin(a), p[1] * math.sin(a) + p[2] * math.cos(a) + .16))
    for i, (x, y) in enumerate(((.42, -.30), (.55, -.12), (.33, -.48), (.62, -.36), (.48, -.44))):  # to'kilgan tangalar
        t.aylana(x, y, [(.035, .10), (.035, .112), (0, .112)], 8, Boyoq("e0a83a", ola=.02))
    t.tayyor(asos=.2, uzun=1.2)


@bino("dutor")
def dutor(t):
    """Tik turadi: kosasi pastda, bo'yi 1,15 m."""
    k = Boyoq("8a4a22", ola=.10, burchak=60)
    t.shar((0, 0, .20), .17, k, 12, 8, (.92, .55, 1.25), 0.0)
    t.shar((0, -.055, .20), .15, Boyoq("d2a466", ola=.05, burchak=60), 12, 8, (.92, .28, 1.27), 0.0)
    t.tayoq((0, -.03, .36), (0, -.03, 1.08), .021, .016, Boyoq("5b3018"), 7)
    for i in range(6):
        t.tayoq((-.026, -.045, .50 + .08 * i), (.026, -.045, .50 + .08 * i), .005, .005, OQ, 3)
    t.tayoq((-.05, -.03, 1.02), (.0, -.03, 1.02), .009, .009, YOGOCH_T, 4)
    t.tayoq((0, -.03, 1.06), (.05, -.03, 1.06), .009, .009, YOGOCH_T, 4)
    for x in (-.007, .007):
        t.tayoq((x, -.108, .12), (x, -.052, 1.07), .0022, .0022, OQ, 3, uchlar=False)
    t.tayyor(asos=.1, uzun=.5, yer=False)


@bino("mashala")
def mashala(t):
    """Ushlaydigan joyi nolda, uchi yuqorida."""
    t.tayoq((0, 0, -.28), (0, 0, .42), .020, .026, YOGOCH, 7)
    t.aylana(0, 0, [(.03, .36), (.055, .42), (.062, .52), (.045, .60), (0, .62)], 8, Boyoq("3a2a20", ola=.2))
    for z in (.40, .47, .54):
        t.aylana(0, 0, [(.058, z), (.066, z + .012), (.058, z + .024)], 8, Boyoq("6e4a2a"))
    t.tayyor(asos=.1, uzun=.4, yer=False)


@bino("sandiq")
def sandiq(t):
    y = YOGOCH.bosh(rang="7a4526")
    t.quti(-.50, .50, -.29, .29, 0, .44, y, nu=2)
    R = .29
    for i in range(6):
        a, b = PI * i / 6, PI * (i + 1) / 6
        P = lambda x, q: (x, -R * math.cos(q), .44 + R * .62 * math.sin(q))
        t.yuza([P(-.5, a), P(.5, a), P(.5, b), P(-.5, b)], None, y, True)
        for x, s in ((-.5, 1), (.5, -1)):
            q = [(x, 0, .44), P(x, a), P(x, b)]
            t.yuza(q if s < 0 else q[::-1], None, y)
    tm = Boyoq("b88a3a", ola=.05)
    for x in (-.40, 0, .40):
        t.quti(x - .03, x + .03, -.305, .305, 0, .44, tm, tomsiz=True)
        for i in range(6):
            a, b = PI * i / 6, PI * (i + 1) / 6
            P = lambda xx, q: (xx, -(R + .015) * math.cos(q), .44 + (R * .62 + .015) * math.sin(q))
            t.yuza([P(x - .03, a), P(x + .03, a), P(x + .03, b), P(x - .03, b)], None, tm, True)
    t.quti(-.07, .07, -.335, -.29, .34, .50, Boyoq("d9b04c"), past=True)
    t.tayyor(asos=.2, uzun=1.0)


@bino("gildirak")
def gildirak(t):
    """Singan g'ildirak yerda, bir bo'lagi ajralgan."""
    y = YOGOCH.bosh(rang="8a6440")
    R, n = .98, 14
    for i in range(n):
        if i in (3, 4):
            continue
        a, c = 2 * PI * i / n, 2 * PI * (i + 1) / n
        P = lambda q, r, z: (r * math.cos(q), r * math.sin(q), z)
        r0 = R - .13
        t.yuza([P(a, r0, .11), P(a, R, .11), P(c, R, .11), P(c, r0, .11)], None, y)
        t.yuza([P(a, R, .01), P(c, R, .01), P(c, R, .11), P(a, R, .11)], None, YOGOCH_T)
        t.yuza([P(c, r0, .01), P(a, r0, .01), P(a, r0, .11), P(c, r0, .11)], None, YOGOCH_T)
        if i in (2, 5):
            q = c if i == 2 else a
            z = [P(q, r0, .01), P(q, R, .01), P(q, R, .11), P(q, r0, .11)]
            t.yuza(z if i == 5 else z[::-1], None, Boyoq("c89a64"))
    for i in range(7):
        a = 2 * PI * i / 7 + .1
        L = R - .1 if i not in (1, 2) else .52
        t.tayoq((.1 * math.cos(a), .1 * math.sin(a), .06), (L * math.cos(a), L * math.sin(a), .06), .032, .028, y, 5)
    t.aylana(0, 0, [(.13, 0), (.14, .06), (.12, .17), (0, .17)], 9, YOGOCH_T)
    t.tayoq((.55, 1.15, .05), (1.25, .95, .05), .06, .05, y, 6)
    t.tayyor(asos=.2, uzun=1.0)


@bino("dasturxon")
def dasturxon(t):
    """Yerga yozilgan dasturxon: non, choynak o'rnida ko'zacha, piyolalar."""
    m = IKAT.bosh(h=.55, burchak=80)
    t.yuza([(-.8, -.55, .02), (.8, -.55, .02), (.8, .55, .02), (-.8, .55, .02)], [(0, 0), (1.6, 0), (1.6, 1.1), (0, 1.1)], m)
    non = Boyoq("c98a45", ola=.12, burchak=70)
    for x, y, z in ((-.30, .05, .02), (-.18, .12, .055), (-.36, -.18, .02), (.45, .22, .02)):
        t.aylana(x, y, [(.13, z), (.145, z + .02), (.12, z + .04), (.07, z + .025), (0, z + .02)], 14, non)
    kk = Boyoq("2a5f9a", ola=.06, burchak=60)
    for x, y in ((.10, -.22), (.32, -.10), (.02, .28), (.55, -.28)):
        t.aylana(x, y, [(.03, .02), (.055, .05), (.065, .085), (.058, .083), (.04, .05), (0, .045)], 12, kk)
    t.aylana(.15, .10, [(.06, .02), (.12, .09), (.13, .15), (.07, .24), (.05, .28), (.065, .32), (.05, .31), (0, .28)], 14, Boyoq("1f7f86", ola=.08))
    t.tayyor(asos=.1, uzun=.6)


@bino("qoziqlar")
def qoziqlar(t):
    """Ko'chayotgan ovulning yig'ilgan yuki: kigizlar, chang'aroq, qoziqlar, qozon."""
    k = Boyoq("ded2bc", ola=.12, burchak=70)
    for i, (y, z, r) in enumerate(((-.30, .22, .22), (.18, .22, .22), (-.06, .60, .20))):
        orama(t, (-.85, y, z), (.85, y + .03, z), r, k, "9a8a72")
        for x in (-.45, .45):
            t.tayoq((x - .02, y, z), (x + .02, y, z), r + .012, r + .012, Boyoq("8f2f26"), 10, uchlar=False)
    for i in range(7):
        t.tayoq((1.15 + .05 * (i % 3), -.9 + .02 * i, .05 + .055 * (i // 3)), (1.05 + .06 * (i % 3), 1.05, .05 + .055 * (i // 3)), .024, .020, YOGOCH, 5)
    t.aylana(-1.25, .1, [(.06, .02), (.24, .10), (.30, .26), (.31, .34), (.27, .33), (0, .20)], 12, Boyoq("2f2a28", ola=.1))
    t.tayyor(asos=.25, uzun=1.4)


@bino("qoy")
def qoy(t):
    """Hisori qo'y: jigarrang jun, dumbasi katta, qulog'i osilgan. Oyog'i alohida (qoy_oyoq), kodda qadam tashlaydi."""
    jun = Boyoq("6a4632", ola=.20, burchak=80)
    och = Boyoq("7d5640", ola=.18, burchak=80)
    bosh = Boyoq("3a2419", ola=.10, burchak=70)
    t.shar((0, .02, .66), .33, jun, 14, 9, (.84, 1.36, .92), .13, k=1.5, seed=3)
    t.shar((0, .50, .66), .20, och, 11, 7, (1.10, .72, .95), .10, k=1.4, seed=5)      # dumba
    t.shar((0, -.40, .74), .19, jun, 10, 7, (.86, .95, 1.10), .10, k=1.4, seed=7)      # bo'yin juni
    t.tayoq((0, -.44, .84), (0, -.60, 1.00), .105, .085, bosh, 8)
    t.shar((0, -.66, 1.01), .105, bosh, 10, 7, (.80, 1.45, .92), 0.0)                  # bosh
    t.shar((0, -.79, .965), .062, Boyoq("2b1a12"), 8, 5, (.85, 1.0, .85), 0.0)         # tumshuq
    for x in (-1, 1):
        t.tayoq((x * .075, -.58, 1.06), (x * .175, -.57, .90), .034, .020, bosh, 5)    # osilgan quloq
        t.shar((x * .078, -.72, 1.045), .014, Boyoq("e8c98a"), 5, 4)
    t.tayyor(asos=.1, uzun=.8)


@bino("qoy_oyoq")
def qoy_oyoq(t):
    """Bitta oyoq: tepasi nolda, pastga qaraydi."""
    t.tayoq((0, 0, .06), (0, .01, -.24), .055, .036, Boyoq("4a2f20", ola=.1), 6)
    t.tayoq((0, .01, -.24), (0, 0, -.46), .033, .028, Boyoq("2e1c13"), 6)
    t.tayoq((0, -.01, -.45), (0, -.01, -.50), .038, .042, Boyoq("191009"), 6)
    t.tayyor(asos=.05, uzun=.3, yer=False)


@bino("qora")
def qora(t):
    """Cho'pon qo'rasi: qoziqlar va shox-shabba, og'zi ochiq (old tomoni). Ichi 6 m."""
    R, n = 5.2, 26
    for i in range(n):
        a = -PI / 2 + .42 + (2 * PI - .84) * i / (n - 1)
        x, y = R * math.cos(a), R * math.sin(a)
        h = 1.05 + .16 * math.sin(i * 2.7)
        t.tayoq((x, y, -.2), (x + .05 * math.sin(i), y + .05 * math.cos(i * 1.7), h), .05, .035, YOGOCH, 5)
        if i:
            for z in (.34, .66, .92):
                q = .06 * math.sin(i * 3.1 + z * 9)
                t.tayoq((x0, y0, z + q), (x, y, z - q * .6), .026, .020, YOGOCH_T if (i + int(z * 9)) % 2 else YOGOCH, 4, uchlar=False)
        x0, y0 = x, y
    for s_ in (-1, 1):
        a = -PI / 2 + s_ * .42
        t.tayoq((R * math.cos(a), R * math.sin(a), -.2), (R * math.cos(a), R * math.sin(a), 1.7), .075, .06, YOGOCH, 6)
    t.tayyor(asos=.2, uzun=1.5)


# Qo'lda ushlanadigan aslaha: ushlaydigan joyi nolda, uchi yuqorida
PULAT, MIS = Boyoq("c9d2da", ola=.03, burchak=40), Boyoq("c08a36", ola=.05)


@bino("qilich_q")
def qilich_q(t):
    """Egri qilich, dami +x tomonda."""
    t.tayoq((0, 0, -.10), (0, 0, .09), .017, .020, Boyoq("3a1c12"), 6)
    t.shar((0, 0, -.125), .026, MIS, 7, 5)
    t.tayoq((-.085, 0, .10), (.085, 0, .10), .013, .013, MIS, 6)
    N, L = 9, .78
    P = lambda q: (-.17 * q * q, .11 + L * q)  # ensa egri chizig'i
    for i in range(N):
        a, b = i / N, (i + 1) / N
        wa, wb = [.050 * (1 - .25 * q) * min(1, (1 - q) * 5 + .02) for q in (a, b)]
        (xa, za), (xb, zb) = P(a), P(b)
        for s in (-1, 1):
            q = [(xa - wa * .5, s * .006, za), (xa + wa * .5, 0, za), (xb + wb * .5, 0, zb), (xb - wb * .5, s * .006, zb)]
            t.yuza(q if s < 0 else q[::-1], None, PULAT, True)
        q = [(xa - wa * .5, -.006, za), (xb - wb * .5, -.006, zb), (xb - wb * .5, .006, zb), (xa - wa * .5, .006, za)]
        t.yuza(q, None, PULAT, True)
    t.tayyor(asos=.05, uzun=.4, yer=False)


@bino("qalqon_q")
def qalqon_q(t):
    """Dumaloq qalqon, yuzi +z tomonda."""
    q = Boyoq("8e2119", ola=.08)
    t.aylana(0, 0, [(.33, -.03), (.34, 0), (.30, .02), (.20, .055), (.09, .075), (.0, .08)], 18, q)
    t.aylana(0, 0, [(.0, -.0), (.20, .02), (.33, -.03)], 18, Boyoq("5a3a20", ola=.1))
    for r, z in ((.335, .004), (.19, .062)):
        t.aylana(0, 0, [(r - .016, z), (r, z + .016), (r + .014, z - .002)], 18, MIS)
    t.aylana(0, 0, [(.085, .075), (.07, .105), (.035, .125), (0, .13)], 12, MIS)
    for i in range(8):
        a = 2 * PI * i / 8
        t.shar((.265 * math.cos(a), .265 * math.sin(a), .04), .017, MIS, 5, 4)
    t.tayyor(asos=.05, uzun=.4, yer=False)


@bino("kamon_q")
def kamon_q(t):
    """Kamon tik turadi, ipi -x tomonda."""
    N = 14
    P = lambda q: (.10 - .42 * abs(q) ** 2.0 + .10 * abs(q) ** 6 * 1.6, 0, .66 * q)
    for i in range(N):
        a, b = -1 + 2 * i / N, -1 + 2 * (i + 1) / N
        m = Boyoq("7d1c16") if abs((a + b) / 2) < .16 else YOGOCH.bosh(rang="8a4a20")
        t.tayoq(P(a), P(b), .024 * (1 - .55 * abs(a)), .024 * (1 - .55 * abs(b)), m, 6, uchlar=False)
    t.tayoq(P(-.98), P(.98), .004, .004, OQ, 4, uchlar=False)
    t.tayyor(asos=.05, uzun=.4, yer=False)


@bino("oq_q")
def oq_q(t):
    """O'q: uchi +z tomonda, bo'yi 0,8 m."""
    t.tayoq((0, 0, -.36), (0, 0, .36), .008, .008, YOGOCH, 5)
    t.aylana(0, 0, [(.017, .35), (.010, .38), (0, .44)], 5, PULAT)
    for i in range(3):
        a = 2 * PI * i / 3
        x, y = math.cos(a), math.sin(a)
        for s in (0, 1):
            q = [(x * .008, y * .008, -.36), (x * .045, y * .045, -.37), (x * .045, y * .045, -.24), (x * .008, y * .008, -.20)]
            t.yuza(q if s else q[::-1], None, Boyoq("d8d0bc"), False)
    t.tayyor(asos=.05, uzun=.4, yer=False)


@bino("sadoq_q")
def sadoq_q(t):
    """Yelkadagi sadoq, og'zi yuqorida."""
    t.aylana(0, 0, [(.045, -.30), (.055, -.28), (.075, .26), (.082, .28), (.07, .28), (.0, .20)], 9, Boyoq("28507c", ola=.1))
    for z in (-.24, .0, .24):
        t.aylana(0, 0, [(.066 + .02 * z, z), (.076 + .02 * z, z + .015), (.066 + .02 * z, z + .03)], 9, MIS)
    for i in range(5):
        a = 2 * PI * i / 5
        x, y = .035 * math.cos(a), .035 * math.sin(a)
        t.tayoq((x, y, .15), (x * 1.3, y * 1.3, .42), .006, .006, YOGOCH_T, 4)
        t.tayoq((x * 1.25, y * 1.25, .33), (x * 1.3, y * 1.3, .42), .016, .010, Boyoq("d8d0bc" if i % 2 else "b32a1e"), 4)
    t.tayyor(asos=.05, uzun=.4, yer=False)
