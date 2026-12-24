# Naqsh rasmlari (numpy): gilam, sopol, chinni, xarita, tanga. Qaytadi: (h,w,3) sRGB 0..1, birinchi qator pastda.
import numpy as np
H = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class Boyoq:
    def __init__(s, w, h, fon, ax=1., ay=1.):
        s.y, s.x = np.mgrid[0:h, 0:w].astype(np.float32); s.x = (s.x + .5) / w * ax; s.y = (s.y + .5) / h * ay
        s.a = np.ones((h, w, 3), np.float32) * H(fon); s.px = ax / w

    def ber(s, d, rang, e=None):
        """d<0 — ichkari"""
        e = e or s.px * 1.2; k = 1 - ss(d, -e, e); s.a += (H(rang) - s.a) * k[..., None]

    def dog(s, kuch=.08, k=6, seed=1):
        import numpy as np
        r = np.random.default_rng(seed); n = np.zeros(s.x.shape, np.float32)
        for i in range(24):
            f = r.normal(0, k * (1 + i % 4), 2); n += np.sin(s.x * f[0] + s.y * f[1] + r.uniform(0, 6)) / (1 + i % 4)
        s.a *= (1 + kuch * n / 3)[..., None]


def gilam(w=768, h=1024, ay=1.34):
    b = Boyoq(w, h, '#8f1712', 1, ay); x, y = b.x, b.y
    chet = np.minimum.reduce([x, 1 - x, y])        # uzoq uchi o'ram ichida, chegarasiz
    # maydon: sakkizburchak gullar
    cx, cy = .5, .47; ix = (x - .24) / .26; iy = (y - .30) / .27
    for sj in (0, .5):
        gx, gy = ix - np.round(ix - sj) - sj, iy - np.round(iy - sj) - sj
        ok = 1.
        ax_, ay_ = np.abs(gx) * .26, np.abs(gy) * .27; o = np.maximum(np.maximum(ax_, ay_), (ax_ + ay_) * .72)
        if sj == 0:
            for r, c in ((.108, '#f0dcb0'), (.097, '#1c2340'), (.074, '#f0dcb0'), (.066, '#c8501c')): b.ber(o - r, c)
            b.ber(np.minimum(ax_, ay_) - .011 + (o > .066) * 9, '#1c2340'); b.ber(o - .026, '#f0dcb0'); b.ber(o - .016, '#8f1712')
        else:
            b.ber(ax_ + ay_ - .062, '#f0dcb0'); b.ber(ax_ + ay_ - .046, '#1c2340'); b.ber(ax_ + ay_ - .02, '#c8501c')
    # hoshiya
    for q, c in ((.17, '#f0dcb0'), (.158, '#1c2340'), (.148, '#b3341c'), (.052, '#1c2340'), (.042, '#f0dcb0'), (.026, '#7a120f')): b.ber(chet - q, c)
    yon = np.where(np.minimum(x, 1 - x) <= y, y, x); kk = .1; t = (yon / kk + .5) % 1 - .5; p = chet - .1
    band = (np.abs(p) > .044) * 9
    b.ber(np.abs(t) * kk + np.abs(p) - .046 + band, '#f0dcb0'); b.ber(np.abs(t) * kk + np.abs(p) - .031 + band, '#1c2340'); b.ber(np.abs(t) * kk + np.abs(p) - .013 + band, '#e08a2a')
    b.dog(.05, 9); i = np.sin(y * 2 * np.pi * 150) * .035; b.a *= (1 + i)[..., None]
    return b.a


def _gul(r, t, n, r0, r1, k=1., f=0.):
    """n yaproqli gul: r0..r1 oralig'ida barg shakli, <0 ichkari"""
    a = ((t + f) * n / (2 * np.pi) + .5) % 1 - .5; m = (r - r0) / (r1 - r0); en = np.sin(np.clip(m, 0, 1) ** .8 * np.pi) * .42 * k
    return np.where((m < 0) | (m > 1), 9, (np.abs(a) - en) * r * 2 * np.pi / n)


def sopol(n=1024, fon='#f3efe2', kuch='#17489c', och='#1fa3b8'):
    """Rishton uslubi: oq zamin, ko'k chiziq, firuza to'ldirish. Markaz (0,0), radius 1."""
    b = Boyoq(n, n, fon, 2, 2); x, y = b.x - 1, b.y - 1; r, t = np.hypot(x, y), np.arctan2(y, x)
    b.ber(np.abs(r - .985) - .045, kuch); b.ber(np.abs(r - .905) - .008, kuch)
    b.ber(_gul(r, t, 16, .655, .895, 1.05), kuch); b.ber(_gul(r, t, 16, .69, .86, .72), och); b.ber(_gul(r, t, 16, .74, .82, .5), fon)
    a = (t * 16 / (2 * np.pi)) % 1 - .5; b.ber(np.hypot(a * r * .39, r - .85) - .024, kuch)
    b.ber(np.abs(r - .63) - .024, kuch); b.ber(np.abs(r - .575) - .012, och)
    b.ber(_gul(r, t, 8, .10, .55, 1.12), kuch); b.ber(_gul(r, t, 8, .15, .50, .84), och); b.ber(_gul(r, t, 8, .22, .43, .5), fon)
    b.ber(_gul(r, t, 8, .27, .56, .5, np.pi / 8), kuch); b.ber(r - .115, kuch); b.ber(r - .075, '#e9b93a'); b.ber(r - .03, kuch)
    return b.a


def sopol_yon(w=1536, h=384, fon='#f3efe2', kuch='#17489c', och='#1fa3b8', n=12):
    b = Boyoq(w, h, fon, 4, 1); x, y = b.x, b.y; a = ((x * n / 4) % 1 - .5) * 4 / n
    b.ber(.90 - y, kuch); b.ber(np.abs(y - .84) - .015, kuch); b.ber(y - .16, kuch)
    m = (y - .22) / .56; e = np.sin(np.clip(m, 0, 1) ** .7 * np.pi)
    for k, c in ((.15, kuch), (.105, och), (.045, fon)): b.ber(np.where((m < 0) | (m > 1), 9, np.abs(a) - e * k), c)
    a2 = ((x * n / 4 + .5) % 1 - .5) * 4 / n; b.ber(np.hypot(a2, y - .68) - .042, kuch); b.ber(np.hypot(a2, y - .32) - .03, och)
    return b.a


def chinni(w=2048, h=1024, seed=4, fon='#f7f8f7', k='#1b3f9e'):
    """Ko'k gulli chinni: ingichka novda, barg va gullar; (u aylana, v balandlik)."""
    b = Boyoq(w, h, fon, 2, 1); x, y = b.x, b.y; o = '#5f86cf'
    for v, q in ((.045, .012), (.09, .005), (.60, .006), (.64, .012), (.93, .006), (.965, .014)): b.ber(np.abs(y - v) - q, k)
    a = (x * 16) % 1 - .5; m = (y - .10) / .12; e = np.sin(np.clip(m * .5 + .5, 0, 1) * np.pi)
    b.ber(np.where((m < 0) | (m > 1), 9, np.abs(a) / 16 - e * .026), k); b.ber(np.where((m < 0) | (m > .75), 9, np.abs(a) / 16 - e * .014), o)
    a = (x * 14) % 1 - .5; m = (y - .67) / .2; e = np.sin(np.clip(m, 0, 1) * np.pi * .9 + .15)
    b.ber(np.where((m < 0) | (m > 1), 9, np.abs(a) / 14 - e * .024), k); b.ber(np.where((m < .1) | (m > .8), 9, np.abs(a) / 14 - e * .011), fon)
    nv = 4; ph = x * nv * np.pi; c = .41 + .085 * np.sin(ph); b.ber((np.abs(y - c) - .007) / 1.2, k)
    for i in range(nv):
        for s in (0, 1):
            cx = (i + .25 + s * .5) * 2 / nv; cy = .41 + (.085 if s == 0 else -.085) * .15 + (-.0 if s else .0); dx = (x - cx + 1) % 2 - 1; dy = y - cy
            r, t = np.hypot(dx, dy), np.arctan2(dy, dx); R = .098
            b.ber(r - R * 1.0 * (.80 + .20 * np.abs(np.cos(t * 4))), k); b.ber(r - R * .82 * (.78 + .22 * np.abs(np.cos(t * 4))), '#dfe8f7')
            b.ber(_gul(r, t, 8, .02, R * .76, .8), o); b.ber(r - .026, k); b.ber(r - .012, fon)
            for q in range(5):
                an = q * 1.25 + s * .6 + .3; lx, ly = dx - np.cos(an) * R * 1.62, dy - np.sin(an) * R * 1.25; ca, sa = np.cos(an + .7), np.sin(an + .7)
                u, z = lx * ca + ly * sa, -lx * sa + ly * ca; b.ber((np.hypot(u / 2.3, z) - .0125), k)
    return b.a


def chinni_ich(n=768):
    b = Boyoq(n, n, '#f7f8f7', 2, 2); x, y = b.x - 1, b.y - 1; r, t = np.hypot(x, y), np.arctan2(y, x); k, o = '#1b3f9e', '#8fb0e6'
    b.ber(np.abs(r - .93) - .02, k); b.ber(np.abs(r - .86) - .01, k); b.ber(np.abs(r - .5) - .01, k); b.ber(_gul(r, t, 6, .05, .42, .9), k); b.ber(_gul(r, t, 6, .1, .37, .6), o); b.ber(r - .07, k)
    return b.a


def tanga(n=768, seed=0):
    """Kumush tanga: hoshiya nuqtalari, o'rtada to'rtburchak girih va kufiyga o'xshash bezak (haqiqiy yozuv emas)."""
    b = Boyoq(n, n, '#d4d3cc', 2, 2); x, y = b.x - 1, b.y - 1; r, t = np.hypot(x, y), np.arctan2(y, x); T, O = '#5b5850', '#f6f5ee'
    b.ber(np.abs(r - .86) - .028, T); b.ber(np.abs(r - .86) - .012, O); a = (t * 44 / (2 * np.pi)) % 1 - .5; b.ber(np.hypot(a * r * .1428, r - .775) - .036, T); b.ber(np.hypot(a * r * .1428, r - .775) - .024, O)
    q = np.maximum(np.abs(x), np.abs(y)); q2 = (np.abs(x) + np.abs(y)) * .7071; b.ber(np.abs(r - .70) - .012, T)
    for z in (q, q2): b.ber(np.abs(z - .47) - .034, T); b.ber(np.abs(z - .47) - .016, O)
    for k in range(4):  # markaz: aylanma kufiy zina
        c, s = np.cos(k * np.pi / 2 + seed), np.sin(k * np.pi / 2 + seed); u, v = x * c + y * s, -x * s + y * c
        for (x0, y0, x1, y1) in ((.05, .05, .33, .05), (.33, .05, .33, .22), (.19, .05, .19, .30), (.05, .17, .05, .30)):
            d = np.maximum(np.maximum(x0 - u, u - x1), np.maximum(y0 - v, v - y1)); b.ber(d - .036, T); b.ber(d - .02, O)
    b.dog(.10, 5, 3 + seed); return b.a


def xarita(w=1024, h=720):
    A = w / h; b = Boyoq(w, h, '#e6cd97', A, 1); x, y = b.x, b.y; T = '#5a3216'; b.dog(.10, 4, 2)
    chet = np.minimum.reduce([x, A - x, y, 1 - y]); b.a *= (1 - .45 * np.exp(-chet / .05) * 1)[..., None] * np.array([1, .96, .88], np.float32) ** np.exp(-chet / .1)[..., None]
    # dengiz va daryo
    d = np.hypot((x - .13) / 1.0, (y - .60) / 1.35) - .16 - .025 * np.sin(np.arctan2(y - .6, x - .13) * 5) - .012 * np.sin(np.arctan2(y - .6, x - .13) * 11); b.ber(d - .012, T); b.ber(d, '#5f9aa6'); b.ber(np.abs(d + .035) - .004, '#a8cdc9'); b.ber(np.abs(d + .07) - .003, '#a8cdc9')
    for f in (lambda q: .50 + .10 * np.sin(q * 5.2 + .4) + .05 * np.sin(q * 11), lambda q: .80 + .05 * np.sin(q * 6 + 2)): b.ber(np.where((x > .2) & (x < 1.27), np.abs(y - f(x)) - .017, 9), T); b.ber(np.where((x > .2) & (x < 1.27), np.abs(y - f(x)) - .011, 9), '#5f9aa6')
    # tog'lar
    for mx, my, s in ((.98, .90, .10), (1.10, .885, .13), (1.22, .90, .10), (.55, .20, .09), (.66, .17, .12), (.78, .20, .09), (1.17, .62, .08), (1.26, .60, .10)):
        u, v = (x - mx) / s, (y - my + s * .5) / s; e = np.maximum(-v, v - 1 + np.abs(u) * 1.35); b.ber(e * s - .008, T); b.ber(e * s, '#c49a5c'); b.ber(np.maximum(e, -u - .05 * np.sin(v * 14)) * s, '#83542b'); b.ber(np.maximum(e, .70 - v) * s, '#f6efdc')
    # yo'l: qizil uzuq chiziq
    P = np.array([(.36, .30), (.50, .40), (.66, .36), (.80, .50), (.92, .66), (1.06, .44), (1.22, .30)]); s0 = 0
    for p, q in zip(P[:-1], P[1:]):
        L = np.hypot(*(q - p)); t = np.clip(((x - p[0]) * (q - p)[0] + (y - p[1]) * (q - p)[1]) / L ** 2, 0, 1); dd = np.hypot(x - p[0] - t * (q - p)[0], y - p[1] - t * (q - p)[1]); uz = ((t * L + s0) / .062) % 1; b.ber(np.where(uz < .66, dd, 9) - .0135, '#b5190f'); s0 += L
    for i, (px, py) in enumerate(P[[0, 2, 4]]): r = np.hypot(x - px, y - py); b.ber(r - .034, T); b.ber(r - .024, '#f3e3b8'); b.ber(r - .013, '#b5190f')
    u, v = x - 1.22, y - .30; c, s = np.cos(.785), np.sin(.785); b.ber(np.minimum(np.maximum(np.abs(u * c + v * s) - .068, np.abs(-u * s + v * c) - .016), np.maximum(np.abs(-u * s + v * c) - .068, np.abs(u * c + v * s) - .016)), '#b5190f')
    # shamol guli
    u, v = x - .20, y - .20; r, t = np.hypot(u, v), np.arctan2(v, u); b.ber(np.abs(r - .10) - .005, T)
    for n_, R, k in ((4, .145, .30), (4, .09, .30)):
        f = 0 if R > .1 else np.pi / 4; a = np.abs(((t + f) * 2 / np.pi + .5) % 1 - .5) * np.pi / 2; b.ber(r * np.cos(a) + r * np.sin(a) * 3.2 - R, T if R > .1 else '#a5723a')
    return b.a


def muqova(w=640, h=900):
    """Charm muqova: bosma hoshiya, turunj (markaziy naqsh), burchaklar — tilla."""
    A = w / h; b = Boyoq(w, h, '#7a3616', A, 1); x, y = b.x, b.y; T, Q_ = '#e0ab45', '#451a08'; b.dog(.16, 7, 5)
    ch = np.minimum.reduce([x, A - x, y, 1 - y]); b.a *= (1 - .4 * np.exp(-ch / .02))[..., None]
    for q, k, c in ((.055, .013, Q_), (.055, .006, T), (.095, .009, Q_), (.095, .004, T)): b.ber(np.abs(ch - q) - k, c)
    u, v = x - A / 2, y - .5; r, t = np.hypot(u / .82, v / 1.22), np.arctan2(v / 1.22, u / .82); s = .185 + .014 * np.cos(t * 16)
    for q, c in ((.022, Q_), (.012, T), (-.004, '#5a1c10')): b.ber(r - s - q, c)
    b.ber(np.abs(r - .15) - .004, T); b.ber(_gul(r, t, 8, .02, .145, .95), T); b.ber(_gul(r, t, 8, .035, .12, .55), '#5a1c10'); b.ber(r - .028, T)
    for sy in (-1, 1): b.ber(np.hypot(u / .8, (v - sy * .30) / 1.5) - .022 * (1 + .25 * np.cos(np.arctan2(v - sy * .3, u) * 6)), T)
    for sx in (0, 1):
        for sy in (0, 1): d = np.hypot(np.abs(x - sx * A) - .1, np.abs(y - sy) - .1); a = np.arctan2(np.abs(y - sy) - .1, np.abs(x - sx * A) - .1); k = .12 + .010 * np.cos(a * 16); ic = np.minimum(np.abs(x - sx * A), np.abs(y - sy)) < .1; b.ber(np.where(ic, 9, d - k), T); b.ber(np.where(ic, 9, d - k + .018), '#5a1c10'); b.ber(np.where(ic, 9, np.abs(d - k + .05) - .005), T)
    return b.a


def osmon(n=768):
    """Quyosh botishi: disk ichidagi osmon."""
    b = Boyoq(n, n, '#f6b04a', 2, 2); x, y = b.x - 1, b.y - 1; t = np.clip((y + .45) / 1.4, 0, 1)
    P = [(0, H('#ffdf8e')), (.28, H('#ffb046')), (.6, H('#ee6a26')), (1, H('#a62c1c'))]; b.a[:] = np.stack([np.interp(t, [p[0] for p in P], [p[1][k] for p in P]) for k in range(3)], 2)
    r = np.hypot(x - .06, y - .12); b.a += (H('#fff0b8') - b.a) * (np.exp(-np.maximum(r - .40, 0) / .16) * .8)[..., None]; b.ber(r - .43, '#fff6d0'); b.a = np.where((r < .43)[..., None], H('#fffbe4') * (1 - .10 * (r / .43)[..., None] ** 3 * np.array([0, 1, 3])), b.a)
    for cy, cx, w_, h_ in ((.70, -.35, .42, .030), (.60, .45, .36, .026), (.80, .25, .34, .022), (.36, -.72, .22, .02)): b.ber((np.hypot((x - cx) / w_, (y - cy) / h_ + .5 * np.sin(x * 9)) - 1) * h_, '#ffd487', .02)
    return b.a


def koshin(n=512, k=5):
    """Ko'k koshin: sakkiz qirrali yulduz takrori."""
    b = Boyoq(n, n, '#1d57b0', k, k); x, y = b.x % 1 - .5, b.y % 1 - .5; O = '#f2ead4'
    s = np.minimum(np.maximum(np.abs(x), np.abs(y)), (np.abs(x) + np.abs(y)) * .7071); b.ber(np.abs(s - .37) - .035, O); b.ber(s - .335, '#21a7b8'); b.ber(np.abs(s - .20) - .025, O); b.ber(s - .175, '#e3a93a')
    c = np.hypot(np.abs(x) - .5, np.abs(y) - .5); b.ber(c - .14, O); b.ber(c - .09, '#21a7b8'); return b.a
