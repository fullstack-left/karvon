"""Odam yig'ish uchun tayyor bo'laklar: chopon, yeng, etik, belbog', salla, mo'yna, ro'mol... Har biri Odam ga qism qo'shadi."""
import numpy as np

import boshkiyim as bk
import kiyim as ki
import skelet as sk
import tor
from boyoq import *
from tor import egri, nuqta_vazn, shovqin, zina

KESISH = (((1.50, 42), (1.42, 25), (1.30, 7), (1.20, -6), (1.0, -16), (0.85, -14), (0.50, -9), (0.1, -6)),
          ((1.50, -42), (1.42, -25), (1.30, -7), (1.20, 5), (1.0, 13), (0.85, 10), (0.50, 3), (0.1, 1)))
OCHIQ = (((1.50, 46), (1.42, 36), (1.27, 34), (1.0, 30), (0.6, 34), (0.3, 38)), ((1.50, -46), (1.42, -36), (1.27, -34), (1.0, -30), (0.6, -34), (0.3, -38)))
USTUN = np.r_[0, 0.03, 0.08, np.linspace(0.14, 0.86, 16), 0.92, 0.97, 1]
QATOR = np.r_[0, 0.045, 0.10, 0.155, 0.21, 0.28, 0.35, 0.42, 0.465, 0.50, 0.535, 0.59, 0.68, 0.78, 0.88, 0.96, 0.985, 1]
QATOR_U = np.r_[0, 0.035, 0.08, 0.125, 0.17, 0.22, 0.28, 0.33, 0.365, 0.395, 0.43, 0.48, 0.56, 0.65, 0.74, 0.83, 0.92, 0.985, 1]
YENG = ((0, 0.064), (0.05, 0.073), (0.12, 0.080), (0.27, 0.072), (0.40, 0.066), (0.56, 0.062))


def ton(o, g, rang, past=0.50, jy=None, kesish=KESISH, urug=3, joy=(540, 390), uzoq=(9, 11), qavilgan=False, kir=0.0, mato=None, nom="chopon", qator=None, ustun=None, dog_=0.10, **k):
    """Chopon yoki ko'ylak tanasi. rang: rang nomi yoki f(T). jy = (c1, c2, en, naqsh): chet jiyagi."""
    qop = (lambda S, fi: qavima(None, np.radians(fi) * 0.165)[0] * zina(1.47, 1.42, S[..., 1])) if qavilgan else k.pop("qoplama", None)
    T = ki.tepa_kiyim(g, nom, H=420, W=580, past=past, chap=kesish and kesish[0], ong=kesish and kesish[1], yopiq=kesish is None, urug=urug, qoplama=qop,
                      qator=(QATOR if past > 0.35 else QATOR_U) if qator is None else qator, ustun=USTUN if ustun is None else ustun, **k)
    c = rang(T) if callable(rang) else tekis(T, rang)
    c = dona(T, c, dog_, urug + 2)
    if qavilgan:
        c = ara(c, c * 0.62, qavima(T, np.radians(T.fi) * 0.165)[1] * 0.55)
    if kir:  # etak changi
        c = ara(c, r("#9a8360"), zina(0.22, 0.0, T.etakdan) * kir * (0.75 + 0.25 * np.clip(shovqin(T.H, T.W, 12, 12, 9), -1, 1)))
    if jy:
        n = jy[3] if len(jy) > 3 else "romb"
        if kesish is not None:
            c = jiyak(T, c, "qirra", jy[2], jy[0], jy[1], n)
        c = jiyak(T, c, "yoqa", jy[2], jy[0], jy[1], n)
        if past < 0.9:
            c = jiyak(T, c, "etak", jy[2], jy[0], jy[1], n)
    c = ara(c, c * 0.55, zina(0.022, 0.018, T.etakdan))
    o.qosh(T, joy, c, uzoq, 1.0, mato=mato)
    return T


def yeng(o, rang, jy=None, radius=YENG, urug=7, joy=(240, 210), uzoq=(5, 6), burma=1.0, qavilgan=False, mato=None, oxir=0.555, nom="yeng", ustun=11, qator=None, qavat=0.0, dog_=0.10):
    Y = ki.yeng(nom, H=240, W=256, urug=urug, radius=radius, burma_kuch=burma, oxir=oxir, ustun=ustun, qator=qator, qavat=qavat)
    if qavilgan:
        Y.h += qavima(None, Y.a * 0.070, 0.036)[0]
    c = dona(Y, rang(Y) if callable(rang) else tekis(Y, rang), dog_, urug)
    if qavilgan:
        c = ara(c, c * 0.62, qavima(Y, Y.a * 0.070)[1] * 0.55)
    if jy:
        c = jiyak(Y, c, "uch", jy[2], jy[0], jy[1], jy[3] if len(jy) > 3 else "romb")
    o.qosh(Y, joy, ara(c, c * 0.6, zina(0.013, 0.010, Y.uchidan)), uzoq, mato=mato)
    return Y


def ich(o, g, rang="#d8cfbb", jy="#8a6a34", joy=(110, 90), urug=9, tik=False):
    """Yoqadan ko'rinadigan ich ko'ylak."""
    b = 47 if not tik else 60
    kq = ki.tepa_kiyim(g, "koylak", H=120, W=140, tepa=1.494, past=1.16, chap=((1.0, b),), ong=((1.0, -360 - b),), qavat=-0.014, urug=urug, lab=False, ochiq=True,
                       qator=np.linspace(0, 1, 6), ustun=np.linspace(0, 1, 8), burma_kuch=0.12, qatlam_h=0)
    kq.vazn = lambda P, uv: ki.tana_vazn(P)
    c = hoshiya(dona(kq, tekis(kq, rang), 0.04), kq.yoqadan, 0.016, rang, jy, 0.0025)
    c = ara(c, r(rang) * 0.6, np.exp(-((kq.u - 0.5) / 0.012) ** 2) * zina(0.02, 0.05, kq.yoqadan) * zina(0.20, 0.17, kq.yoqadan) * 0.7)  # ko'krak kesigi
    o.qosh(kq, joy, c, None)


def etik(o, charm, tag="#1d130d", naqsh=None, joy=(200, 200), uzoq=(5, 6), urug=21, **k):
    from qahramonlar import etik_rang
    E = ki.etik(urug=urug, **k)
    o.qosh(E, joy, etik_rang(E, charm, tag, naqsh), uzoq)


def ishton(o, rang, joy=(140, 120), uzoq=(3, 5), urug=15, radius=None):
    I = ki.ishton(urug=urug, radius=radius)
    o.qosh(I, joy, dona(I, tekis(I, rang), 0.11), uzoq)


def bel(o, g, rang, uchlar=((-20, 0.26, 0.085),), yollar_=None, urug=35, joy=(380, 46), charm=False, toqa="#c9a256", y=(1.036, 0.962), qalin=0.014, uzoq=(2, 9)):
    """Belbog' (mato) yoki charm kamar (toqa plastinkali)."""
    b = ki.belbog(g, y0=y[0], y1=y[1], qalin=qalin, qator=5 if not charm else 4, ustun=17, urug=urug, charm=charm)
    c = dona(b, tekis(b, rang), 0.09)
    v = np.linspace(-1, 1, b.H)[:, None] * np.ones((1, b.W))
    if charm and toqa:
        k = np.abs(np.mod(b.fi / 18, 1) - 0.5) * 2
        c = ara(c, r(toqa), zina(0.42, 0.36, k) * zina(0.75, 0.65, np.abs(v)))
    if yollar_:
        c = ara(c, r(yollar_), np.exp(-(np.abs(np.sin(v * 5 + 1.2 * np.sin(np.radians(b.fi) * 2))) / 0.14) ** 2) * 0.55)
    o.qosh(b, joy, c, uzoq, mato="charm" if charm else None)
    for i, u in enumerate(uchlar):
        t = ki.uchi(g, u[0], 1.005, u[1], u[2], urug=urug + 6 + i, og=u[3] if len(u) > 3 else 0, qatlam=0.021 + 0.006 * i, uchli=len(u) > 4 and u[4])
        c = dona(t, tekis(t, rang), 0.08)
        if yollar_:
            for m in (0.78, 0.84, 0.90):
                c = ara(c, r(yollar_), np.exp(-((t.v - m) / 0.012) ** 2))
        o.qosh(t, (44, 110), c, (3, 2) if i == 0 else None)
    return b


def salla(o, rang, kattalik=1.0, yol=None, qalpoq="#8c2f28", urug=51, soni=8, dum=None, joy=(420, 165), bal=1.0, old=81.0, orqa=76.8, ustun=29, tepa=None, burilish=0.020, bezak=None, uzoq=(5, 9)):
    from qahramonlar import salla_rang
    S = bk.salla(kattalik, qator=9, ustun=ustun, urug=urug, soni=soni, balandlik=bal, old=old, orqa=orqa, burilish=burilish)
    o.qosh(S, joy, salla_rang(S, rang, yol), uzoq)
    y0 = 1.746 + (kattalik - 1) * 0.07 if tepa is None else tepa
    q = bk.qalpoq(y0, 0.080, 0.060, uchli=0.4)
    c = dona(q, tekis(q, qalpoq), 0.06)
    if bezak:
        c = ara(c, r(bezak), np.exp(-(np.abs(np.sin(np.radians(q.f) * 4)) / 0.10) ** 2) * 0.8)
    o.qosh(q, (110, 40), c, (2, 6))
    if dum:
        d = bk.dumcha(dum[0], dum[1], en=dum[2], urug=urug + 9)
        c = dona(d, tekis(d, rang), 0.06)
        if yol:
            for m in (0.74, 0.80, 0.91):
                c = ara(c, r(yol), np.exp(-((d.v - m) / 0.012) ** 2) * 0.85)
        o.qosh(d, (44, 130), c, (3, 2))
    o.kesim = lambda q: q[:, 1] > old + 0.6 + (q[:, 2] - 3) * 0.17


def soqol(o, uzun, rang, oq="#a59c92", oq_kuch=0.6, joy=(160, 100), **k):
    """Osilgan soqol (alohida shakl)."""
    s = bk.soqol(bk.BoshShakl(o.B), uzun, **k)
    c = dona(s, tekis(s, rang), 0.10)
    c = c * (1 + 0.14 * shovqin(s.H, s.W, 30, 1.4, 6))[..., None]
    c = ara(np.clip(c, 0, 1), r(oq), zina(0.6, 1.6, shovqin(s.H, s.W, 34, 1.5, 5)) * oq_kuch)
    o.qosh(s, joy, c, (4, 4))


def tuk(S_shape, urug, kuch=0.0045):
    """Mo'yna tuklari balandligi."""
    H, W = S_shape
    return kuch * (shovqin(H, W, 5 * tor.ZICH, 1.3 * tor.ZICH, urug) + 0.6 * shovqin(H, W, 12, 5, urug + 1))


def moyna_rang(T, asos, uchi_, urug=3):
    k = shovqin(T.H, T.W, 6 * tor.ZICH, 1.0 * tor.ZICH, urug)
    c = ara(tekis(T, asos), r(uchi_), zina(-0.6, 1.4, k))
    return np.clip(c * (1 + 0.10 * shovqin(T.H, T.W, 16, 16, urug + 1))[..., None], 0, 1)


def moyna_yoqa(o, g, asos="#3a2a1f", uchi_="#7b6148", joy=(110, 200)):
    """Mo'ynali yoqa: old qirralar bo'ylab, bo'yin orqasida tutashadi."""
    ch = ((1.50, 40), (1.42, 23), (1.30, 5), (1.20, -8), (1.12, -11))
    d = ((1.50, 142), (1.475, 142), (1.45, 70), (1.40, 40), (1.30, 27), (1.12, 22))
    y = np.array([1.50, 1.475, 1.45, 1.42, 1.40, 1.35, 1.30, 1.25, 1.20, 1.12])
    on = tuple(zip(y, egri(y, *ch) + egri(y, *d) - 360))
    T = ki.tepa_kiyim(g, "moyna", H=260, W=130, tepa=1.494, past=1.12, chap=ch, ong=on, qavat=0.006, dumaloq=0.024, burma_kuch=0, bel_burma=0, etak_burma=0, qatlam_h=0, lab=False, urug=5,
                      qator=np.linspace(0, 1, 10), ustun=np.linspace(0, 1, 6), qoplama=lambda S, fi: tuk(S.shape[:2], 5))
    T.juft = True
    T.vazn = lambda P, uv: ki.tana_vazn(P)
    o.qosh(T, joy, moyna_rang(T, asos, uchi_), (4, 3), mato="moyna")


def bosh_romol(o, rang, naqsh, jy, uzoq=(7, 9), joy=(330, 240), oldi=True, orim=None, gul_=True, jad=None):
    """Yuzni o'rab yelkaga tushgan ro'mol."""
    R = bk.romol(jad=bk.YOY if jad is None else jad)
    c = dona(R, tekis(R, rang), 0.04)
    c = hoshiya(c, np.maximum(np.minimum((1 - np.abs(R.w)) * 0.30, R.v * 0.5), 0), 0.016, rang, naqsh, 0.003)
    c = hoshiya(c, np.maximum((1 - R.v) * 0.5 - 0.004, 0), 0.030, naqsh, jy, 0.003)
    if gul_:
        c = ara(c, r(naqsh), gul(R.w * 0.42, R.v * 0.62, 0.085, 0.20)[0] * 0.45 * zina(0.25, 0.4, R.v))
    o.qosh(R, joy, c, uzoq)
    if oldi:
        F = bk.romol_oldi()
        o.qosh(F, (180, 80), dona(F, tekis(F, rang), 0.04), (3, 5), 0.6)
    if orim:
        soch_orim(o, orim)
    o.kesim = lambda q: q[:, 1] > 86.0 - np.clip(8 - q[:, 2], 0, 20) * 1.2


def soch_orim(o, rang="#241812", x=0.075, uzun=0.46, taqinchoq="#d9b25c"):
    O = bk.orim(x, uzun)
    c = dona(O, tekis(O, rang), 0.12)
    o.qosh(O, (40, 200), ara(c, r(taqinchoq), zina(0.90, 0.915, O.v) * zina(0.965, 0.95, O.v)), None, 1.3)


def peshona(o, rang="#c9a24a", tosh="#2a7a5c", y=81.6, en=0.016):
    """Peshonabog' (tilla qosh): ro'mol ostidan ko'rinadi."""
    b = bk.BoshShakl(o.B)
    H, W = 24 * tor.ZICH, 200 * tor.ZICH
    fi = np.linspace(-78, 78, W)
    yy = bk.yy(y) - 0.020 * (np.abs(fi) / 78) ** 2
    R = np.convolve(np.pad(b.r(fi, yy), 9, "edge"), np.ones(19) / 19, "valid")
    v = np.linspace(0, 1, H)[:, None]
    f = np.radians(fi)[None]
    S = np.stack([(R + 0.0035) * np.sin(f) * np.ones_like(v), yy[None] + en * (0.5 - v), bk.ZC + (R + 0.0035) * np.cos(f) * np.ones_like(v)], 2)
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = S[..., 1], bk.ZC
    T = bk.yasa("peshona", S, 0.0015 * np.sqrt(np.clip(1 - (2 * v - 1) ** 2, 0, 1)) * np.ones((1, W)), C, qator=(0, 0.5, 1), ustun=np.linspace(0, 1, 11), vazn=bk.bosh_v)
    x = np.abs(np.mod(fi / 11, 1) - 0.5) * 2
    c = tekis(T, rang) * (0.72 + 0.42 * np.clip(1 - x, 0, 1) ** 0.7)[None, :, None]
    d = np.hypot((np.mod(fi / 11, 1) - 0.5)[None] / 0.30, (v - 0.5) / 0.32)
    c = ara(c, r(tosh), zina(1.0, 0.8, d))
    c = ara(c, np.array([1, 1, 1.0]), zina(0.30, 0.15, np.hypot((np.mod(fi / 11, 1) - 0.43)[None] / 0.30, (v - 0.40) / 0.32)) * 0.7)
    o.qosh(T, (150, 14), c, None, 0.4, mato="bronza")


def arqon(o, g, fi=-70, rang="#a98a5a", soni=2):
    """Yonga osilgan arqon o'rami."""
    for i in range(soni):
        p = g.nuqta(g.qator(np.array([1.0]))[0], fi) * (1.16 + 0.06 * i, 1, 1.16 + 0.06 * i)
        n = np.array([np.sin(np.radians(fi)), 0, np.cos(np.radians(fi))])
        t = np.array([n[2], 0, -n[0]])
        a = np.linspace(0, 2 * np.pi, 11) + 0.4 * i
        yol = [p + np.array([0, -0.105, 0]) + t * 0.062 * np.sin(x) + np.array([0, 0.115 * np.cos(x), 0]) + n * (0.012 * i + 0.012 * np.cos(x)) for x in a]
        T = bk.naycha("arqon", yol, 0.0085, 300, 24, 12, 5, None, lambda P, uv: nuqta_vazn(len(P), Hips=0.6, **{("SkirtSideR1" if fi < 0 else "SkirtSideL1"): 0.4}))
        k = np.sin(T.v * 170 + T.a)
        T.h += 0.0011 * k
        o.qosh(T, (20, 160), np.clip(dona(T, tekis(T, rang), 0.1) * (0.85 + 0.22 * k)[..., None], 0, 1), None, 0.6, mato="jun")


def orqa_bog(o, rang, naqsh, dum=((196, 0.24, 0.075), (166, 0.20, 0.065)), old=80.6, orqa=68.8, urug=97):
    """Orqaga bog'langan durra: boshni yopadi, uchlari yelkaga tushadi."""
    b = bk.BoshShakl(o.B)
    H, W = 120 * tor.ZICH, 260 * tor.ZICH
    fi = np.linspace(0, 360, W) + 180
    f = np.radians(fi)
    k = (1 + np.cos(f)) / 2
    y0 = bk.yy(orqa) + (bk.yy(old) - bk.yy(orqa)) * zina(0.12, 0.92, k)
    v = np.linspace(0, 1, H)[:, None]
    tepa = 1.752
    y = y0[None] + (tepa - y0[None]) * np.sin(v * np.pi / 2) ** 0.95
    R = b.r(fi[::5], np.minimum(y[::4, ::5], 1.705))
    R = np.stack([np.interp(np.arange(W), np.arange(W)[::5], q) for q in R])
    R = np.stack([np.interp(v[:, 0], v[::4, 0], R[:, j]) for j in range(W)], 1)
    from scipy import ndimage as nd
    yc = 1.645  # shundan yuqorisi - sochi bor bosh: yumaloq gumbaz
    rc = b.r(fi[::5], np.full(len(fi[::5]), yc))
    rc = nd.gaussian_filter1d(np.interp(np.arange(W), np.arange(W)[::5], rc), 6, mode="wrap") + 0.013
    q = np.clip((y - yc) / (tepa - yc), 0, 1)
    k2 = zina(yc - 0.03, yc + 0.01, y)
    R = (nd.gaussian_filter(R, (3, 6), mode=("nearest", "wrap")) + 0.008) * (1 - k2) + (rc[None] * np.sqrt(np.clip(1 - q ** 2.1, 0, 1))) * k2
    S = np.stack([R * np.sin(f)[None], y, bk.ZC + R * np.cos(f)[None]], 2)
    h = 0.0042 * bk.burma(shovqin(H, W, H * 0.045, W * 0.10, urug, True, 0.35) + shovqin(H, W, H * 0.045, W * 0.10, urug + 1, True, -0.35)) * zina(0, 0.15, v) + 0.004 * np.exp(-((v - 0.06) / 0.05) ** 2)
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = 1.64, bk.ZC
    T = bk.yasa("durra", S, h, C, davriy=True, qator=(0, 0.06, 0.16, 0.32, 0.50, 0.68, 0.84, 1), ustun=np.linspace(0, 1, 21), vazn=bk.bosh_v)
    c = dona(T, tekis(T, rang), 0.07)
    V, U = v * np.ones((1, W)) * 0.17, np.radians(fi)[None] * 0.10 * np.ones_like(v)
    c = ara(c, r(naqsh), gul(U, V, 0.045, 0.22)[0] * 0.7)
    c = hoshiya(c, V, 0.014, naqsh, rang, 0.0022)
    o.qosh(T, (300, 130), c, (4, 9))
    for i, (a, u, en) in enumerate(dum):
        d = bk.dumcha(a, u, 1.625, en, urug=urug + 3 + i, ustun=3, qator=6)
        c = dona(d, tekis(d, rang), 0.07)
        c = ara(c, r(naqsh), np.exp(-((d.v - 0.86) / 0.02) ** 2) + np.exp(-((d.v - 0.93) / 0.012) ** 2))
        o.qosh(d, (44, 100), c, (3, 2) if i == 0 else None)
    o.kesim = lambda q: q[:, 1] > np.where(q[:, 2] > 4, old + 0.8, orqa + 1.6 + np.clip(q[:, 2] + 2, 0, 6) * 1.4)


def uzuk(o, rang="#d1a545", tosh="#8f2130"):
    """Chap qo'lning nomsiz barmog'ida uzuk."""
    p0, p1 = o.uzuk_joy
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    m = p0 * 0.62 + p1 * 0.38
    T = bk.naycha("uzuk", [m - d * 0.0035, m, m + d * 0.0035], [0.0112, 0.0122, 0.0112], 20, 48, 3, 9, None, lambda P, uv: nuqta_vazn(len(P), LeftMiddleProximal=1.0))
    ich_ = np.clip(np.cos(T.a - 2.4) * 3 - 2.0, 0, 1)
    T.h += 0.0035 * ich_
    o.qosh(T, (48, 12), ara(tekis(T, rang), r(tosh), ich_), None, 0.3, ao=0, mato="bronza")


def quti(nom, m, o1, o2, o3, olch, vazn, H=24, W=96):
    """Burchakli quti (naycha: to'rtburchak kesim). o1: uzunlik o'qi."""
    v = np.linspace(-0.5, 0.5, 5)
    T = bk.naycha(nom, [np.array(m) + np.array(o1) * olch[0] * k for k in v], 1.0, H, W, 4, 9, None, vazn)
    a = T.a
    s = np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a)))
    kes = np.where((T.v < 0.02) | (T.v > 0.98), 0.02, 1.0)
    S = np.array(m) + ((T.v - 0.5) * olch[0])[..., None] * np.array(o1) + (np.cos(a) / s * olch[1] / 2 * kes)[..., None] * np.array(o2) + (np.sin(a) / s * olch[2] / 2 * kes)[..., None] * np.array(o3)
    Q = bk.yasa(nom, S, np.zeros(a.shape), np.array(m) * np.ones_like(S), davriy=True, qator=(0, 0.04, 0.96, 1), ustun=np.r_[0, 0.125, 0.375, 0.625, 0.875, 1], vazn=vazn)
    Q.a, Q.v = a, T.v
    return Q


def bel_vazn(P, uv=None):
    return ki.tana_vazn(P * (1, 0, 1) + (0, 0.985, 0), False)
