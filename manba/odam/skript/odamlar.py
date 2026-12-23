"""Hikoyadagi alohida odamlar: har biriga o'z yuzi va kiyimi. Nom = o'yindagi `model`."""
import numpy as np

import boshkiyim as bk
import kiyim as ki
from bichim import *
from kiyim import Gavda
from qahramonlar import pichoq, qilich, qin
from tor import egri, nuqta_vazn, shovqin, zina
from yasa import Odam
from yuzlar import KISHI

ODAMLAR = {}


def odam(f):
    ODAMLAR[f.__name__] = f
    return f


@odam
def xolmat():
    """Bosh sarbon, 60: quyoshda qoraygan, ko'zi kulib turadi. Tuya junidan chopon, kichik salla, belida arqon."""
    o = Odam("xolmat", KISHI["xolmat"], 1.0, soqol=0.0042, soqol_past=0.003, soqol_tur=dict(yonoq=-0.3, moylov=1.15))
    o.yuz_c = dict(teri="#b98a66", kuygan=0.60, qari=0.95, soch="#8f877c", soqol="#8d857a", soqol_oq=0.35, soqol_kuch=0.90, qosh=1.45, qosh_rang="#7d756a", qosh_egri=1.5, qosh_bal=0.12, lab="#99594a", koz="#4a2e19", kiprik_rang="#3a2c22")
    g = Gavda(keng=1.04, elka=0.97, qalin=0.003)

    def jun(T):
        c = tekis(T, "#8f6c46")
        c = ara(c, r("#745334"), (np.abs(np.mod(T.fi / 9.0, 1) - 0.5) < 0.13) * 0.55)
        c = ara(c, r("#b0905f"), (np.abs(np.mod(T.fi / 9.0 + 0.32, 1) - 0.5) < 0.035) * 0.6)
        # yamoq: chap etakda va o'ng yonda
        for f0, y0, w_, h_, q in ((34, 0.66, 11, 0.055, "#5f6a63"), (292, 0.78, 9, 0.045, "#7f4a36")):
            d = np.maximum(np.abs(T.fi - f0) / w_, np.abs(T.y - y0) / h_)
            c = ara(c, r(q), zina(1.0, 0.96, d))
            c = ara(c, r("#d8c8a0"), zina(0.10, 0.05, np.abs(d - 0.90)) * (np.sin((T.fi + T.y * 200) * 2.2) > 0) * 0.8)
        return c

    ton(o, g, jun, 0.47, ("#5f4329", "#b0905f", 0.020, "chiziq"), urug=113, kir=0.55, burma_kuch=1.35, etak_burma=1.2, mato="jun", dog_=0.14)
    yeng(o, lambda Y: ara(tekis(Y, "#8f6c46"), r("#745334"), (np.abs(np.mod(Y.a * 1.6, 1) - 0.5) < 0.13) * 0.5), ("#5f4329", "#b0905f", 0.020, "chiziq"), urug=117, burma=1.4, mato="jun", dog_=0.14)
    ich(o, g, "#93a0a4", "#5f6a70")
    ishton(o, "#5b4c3a", urug=115)
    etik(o, "#6b4a31", urug=121)
    bel(o, g, "#50616b", ((-22, 0.22, 0.075, -6),), "#8fa0a6", urug=135)
    arqon(o, g, 74)
    salla(o, "#c9b998", 0.84, "#7c6a55", "#6b4a35", urug=151, soni=7, dum=(200, 0.20, 0.055), joy=(400, 155), ustun=27, burilish=0.026)
    soqol(o, 0.050, "#8d857a", "#c9c2b6", 0.75, qalin=0.012, urug=171, joy=(150, 70), keng=64)
    o.yig(bosh_n=1650, qol_n=300)


@odam
def bahrom():
    """Qo'riqchilar boshi, polvon: keng yelka, qalin mo'ylov, charm nimcha, yonida qilich (qinida)."""
    o = Odam("bahrom", KISHI["bahrom"], 1.02, soqol=0.0036, soqol_tur=dict(yonoq=-1.2, bakan=0.15, moylov=1.75, moylov_uz=0.5))
    o.yuz_c = dict(teri="#bf8b66", kuygan=0.35, qari=0.18, soch="#17100c", soqol_kuch=0.92, qosh=1.55, qosh_bal=-0.18, qosh_egri=0.55, lab="#98573f", koz="#38220f", chandiq=(((2.2, 79.6), (3.4, 78.1), 0.10),))
    g = Gavda(keng=0.98, elka=1.13, qalin=0.012, semiz=0.16)
    ton(o, g, "#b99a63", 0.56, ("#7a5a34", "#d8c08a", 0.018, "tolqin"), urug=213, etak_burma=1.1, joy=(500, 340), uzoq=(8, 10))
    yeng(o, "#b99a63", ("#7a5a34", "#d8c08a", 0.020, "tolqin"), ((0, 0.070), (0.05, 0.082), (0.12, 0.092), (0.27, 0.082), (0.40, 0.072), (0.56, 0.064)), urug=217, burma=1.2)
    # charm nimcha
    z = lambda S, fi: 0.0004 * shovqin(*S.shape[:2], 4, 4, 5)
    kes = (((1.5, 40), (1.42, 32), (1.34, 20), (1.2, 12), (0.8, 10)), ((1.5, -40), (1.42, -32), (1.34, -20), (1.2, -12), (0.8, -10)))
    N = ki.tepa_kiyim(g, "nimcha", H=330, W=520, tepa=1.474, past=0.80, chap=kes[0], ong=kes[1], urug=239, qavat=0.019, burma_kuch=0.30, etak_burma=0.4, bel_burma=0.3, qoplama=z, qatlam_h=0.0,
                      qator=np.r_[0, 0.07, 0.15, 0.23, 0.32, 0.43, 0.54, 0.61, 0.67, 0.73, 0.80, 0.90, 0.975, 1], ustun=np.r_[0, 0.05, np.linspace(0.12, 0.88, 15), 0.95, 1])
    c = dona(N, tekis(N, "#6a4226"), 0.12, 6)
    c = ara(c, r("#7d5432"), zina(0.6, 2.2, shovqin(N.H, N.W, 26, 14, 8)) * 0.4)
    for m in (0.016, 0.024):
        c = ara(c, r("#c79a5a"), np.exp(-((np.minimum(np.minimum(N.qirra, N.yoqadan), np.maximum(N.etakdan - 0.02, 0)) - m) / 0.0018) ** 2) * (np.mod(N.cv * 90 + N.cu * 90, 1) > 0.35) * 0.9)
    f = np.abs(np.where(N.fi > 180, N.fi - 360, N.fi))
    for y0 in (1.28, 1.20, 1.12):  # tasma va to'qalar
        c = ara(c, r("#3b2415"), zina(0.013, 0.010, np.abs(N.y - y0)) * zina(34, 30, f))
        c = ara(c, r("#c9a256"), zina(0.012, 0.009, np.abs(N.y - y0)) * zina(3.2, 2.4, np.abs(f - 26)))
    o.qosh(N, (440, 240), c, (6, 9), mato="charm")
    ich(o, g, "#d9ccb2", "#7a3a2a")
    ishton(o, "#3f4a3c", urug=216)
    etik(o, "#4a2d1c", naqsh="#8a6a3c", urug=226, joy=(180, 180))
    bel(o, g, "#38210f", (), charm=True, y=(1.030, 0.970), qalin=0.024, urug=237, joy=(300, 32))
    qin(o, g, 72, "#2d1b14", "#b08a48")
    # qindagi qilich dastasi
    p = g.nuqta(g.qator(np.array([1.0]))[0], 72) * (1.14, 1, 1.14) + (0, 0.055, 0.060)
    d = np.array([-0.015, 0.105, 0.095]) / np.linalg.norm([-0.015, 0.105, 0.095])
    D = bk.naycha("dasta", [p - d * 0.01, p + d * 0.05, p + d * 0.11, p + d * 0.135 + (0, -0.012, 0.006)], egri(np.linspace(0, 1, 60), (0, 0.019), (0.10, 0.021), (0.16, 0.013), (0.8, 0.014), (0.92, 0.018), (1, 0.006)), 100, 32, 7, 6, None, bel_vazn, (0.75, 1.1))
    c = ara(tekis(D, "#4a2a1a"), r("#c9a256"), np.clip(zina(0.17, 0.14, D.v) + zina(0.82, 0.85, D.v) + (np.sin(D.v * 70) > 0.75) * 0.5, 0, 1))
    o.qosh(D, (28, 60), c, None, 0.4)
    salla(o, "#8a3a2c", 0.72, "#c9a256", "#2f2a26", urug=251, soni=6, dum=(160, 0.26, 0.06), joy=(380, 145), bal=1.0, ustun=25)
    qilich(o)
    o.yig(bosh_n=1450, qol_n=280, bosh_joy=(480, 320))


def ayol_kiyim(o, g, koylak, jy, nimcha=None, nimcha_jy=None, yengi=None, urug=43, past=0.05, kalta=True, koylak_mato="ipak", nimcha_past=0.34, nimcha_gul=None, joy=(490, 360)):
    """Uzun ko'ylak va (bo'lsa) ustidan ochiq nimcha."""
    q_ = [0, 0.04, 0.085, 0.13, 0.175, 0.22, 0.27, 0.32, 0.37, 0.42, 0.50, 0.60, 0.70, 0.80, 0.90, 0.985, 1]
    ton(o, g, koylak, past, jy, None, urug, joy, (9, 10), nom="koylak", qator=q_, ustun=np.linspace(0, 1, 23), etak_burma=1.5, bel_burma=0.9, burma_kuch=0.9, mato=koylak_mato, dog_=0.06)
    rd = ((0, 0.058), (0.05, 0.066), (0.12, 0.069), (0.27, 0.066), (0.40, 0.072), (0.55, 0.090))
    yeng(o, yengi or koylak, jy, rd, urug + 10, (200, 160), burma=1.2, mato=koylak_mato, oxir=0.548, dog_=0.06)
    if nimcha:
        def rang(T, U, V):
            c = tekis(T, nimcha)
            if nimcha_gul:
                gl, oz = gul(U, V, 0.075)
                c = ara(ara(c, r(nimcha_gul[0]), gl * 0.75), r(nimcha_gul[1]), oz * 0.9)
            return c
        N = ki.tepa_kiyim(g, "nimcha", H=430, W=520, past=nimcha_past, chap=OCHIQ[0], ong=OCHIQ[1], urug=urug + 16, qavat=0.011, qoplama=lambda S, fi: 0.020 * zina(0.95, 0.75, S[..., 1]), etak_burma=0.9, bel_burma=0.5, burma_kuch=0.6, qatlam_h=0.0,
                          qator=np.r_[0, 0.05, 0.10, 0.155, 0.21, 0.27, 0.34, 0.41, 0.48, 0.56, 0.67, 0.78, 0.89, 0.985, 1], ustun=np.linspace(0, 1, 18))
        c = dona(N, rang(N, np.radians(N.fi) * 0.19, N.y), 0.07, 5)
        for q in ("qirra", "yoqa", "etak"):
            c = jiyak(N, c, q, nimcha_jy[2], nimcha_jy[0], nimcha_jy[1], "tolqin")
        o.qosh(N, (390, 270), c, (8, 9))
        if kalta:
            rk = tuple((a, b + 0.010) for a, b in rd[:3]) + ((0.27, 0.086),)
            K = ki.yeng("kalta_yeng", H=140, W=256, urug=urug + 18, oxir=0.225, radius=rk, burma_kuch=0.7, qator=np.r_[0.06, 0.18, 0.32, 0.50, 0.75, 0.96, 1], ustun=10)
            c = dona(K, rang(K, K.a * 0.0716, K.t), 0.07, 5)
            o.qosh(K, (190, 90), hoshiya(c, np.maximum(K.uchidan - 0.008, 0), 0.026, nimcha_jy[0], nimcha_jy[1]), (3, 5))


@odam
def zumrad():
    """Buxorolik savdogar ayol, 27: zumrad rang ipak, to'q nimcha, o'tkir nigoh."""
    o = Odam("zumrad", KISHI["zumrad"], 1.03)
    o.masshtab = 0.95
    o.yuz_c = dict(teri="#cd9f7c", soch="#19100c", lab="#a94f48", koz="#5a3a1a", qosh=0.80, qosh_egri=1.45, qosh_bal=0.10, qosh_ich=1.15, ayol=True, qizil=0.75, surma=1.0, xol=((2.95, 71.2, 0.085),))
    g = Gavda(belsiz=0.40, kokrak=0.85, elka=0.90, keng=1.06, qalin=-0.004)

    def ipak(T):
        U, V = (np.radians(T.fi) * 0.185, T.y) if hasattr(T, "fi") else (T.a * 0.075, T.t)
        c = tekis(T, "#1d6350")
        d = np.mod(U / 0.062 + 0.5 * np.mod(np.floor(V / 0.085), 2), 1) - 0.5, np.mod(V / 0.085, 1) - 0.5
        b = np.hypot(d[0] * 1.5 + 0.25 * d[1] ** 2, d[1] * (1 + 0.7 * d[1]))  # bodom naqsh
        c = ara(c, r("#d9b661"), zina(0.030, 0.015, np.abs(b - 0.17)) * 0.9)
        c = ara(c, r("#c4584a"), zina(0.075, 0.05, b) * 0.85)
        return ara(c, r("#2f8069"), 0.35 * (np.abs(np.mod(U / 0.031, 1) - 0.5) < 0.06))

    ayol_kiyim(o, g, ipak, ("#123d33", "#d9b661", 0.026), "#4b2036", ("#2a1220", "#d9b661", 0.026), urug=343)
    etik(o, "#4b2036", naqsh="#d9b661", joy=(140, 120), uzoq=(4, 5), uch=0.024, qonj=0.30, keng=0.052, qator=[0, 0.42, 0.5, 0.58, 0.66, 0.76, 0.86, 0.94, 1], ustun=9)
    bosh_romol(o, "#dccfb6", "#1d6350", "#d9b661", orim="#1c120d")
    peshona(o, "#d3aa50", "#1f7a58")
    o.yig(bosh_n=1330, qol_n=250, bosh_joy=(460, 310))


@odam
def oytoldi():
    """Iztopar qiz, 24: kalta chopon, etik, belda pichoq, orqaga bog'langan durra, bitta o'rim."""
    o = Odam("oytoldi", KISHI["oytoldi"], 1.03)
    o.masshtab = 0.96
    o.yuz_c = dict(teri="#c6946e", kuygan=0.40, soch="#150e0b", lab="#a55a4a", koz="#33200f", qosh=1.05, qosh_egri=0.8, ayol=True, surma=0, qizil=1.3)
    g = Gavda(belsiz=0.05, kokrak=0.55, elka=0.93, keng=0.98, qalin=0.0)

    def kigiz(T):  # ko'chmanchi naqshi: shox (qo'chqor muguzi) etak va yelkada
        c = tekis(T, "#87442d")
        if hasattr(T, "fi"):  # etakda ikki qator tasma va uchburchaklar
            x, y = np.abs(np.mod(T.fi / 15, 1) - 0.5) * 2, T.etakdan - 0.022
            c = ara(c, r("#2f3b4c"), zina(0.0, 0.004, y - 0.046) * zina(0.0, -0.004, y - 0.046 - 0.052 * x))
            c = ara(c, r("#e6cf9c"), np.exp(-((y - 0.108) / 0.0022) ** 2) + np.exp(-((y - 0.116) / 0.0022) ** 2))
        return c

    ton(o, g, kigiz, 0.63, ("#2f3b4c", "#e6cf9c", 0.028, "tolqin"), urug=413, etak_burma=1.0, joy=(520, 330), kir=0.3, mato="jun")
    yeng(o, "#87442d", ("#2f3b4c", "#e6cf9c", 0.030, "tolqin"), ((0, 0.057), (0.05, 0.065), (0.12, 0.069), (0.27, 0.062), (0.40, 0.056), (0.56, 0.052)), urug=417, mato="jun")
    ich(o, g, "#e2d6bd", "#87442d")
    ishton(o, "#34445a", urug=415, joy=(170, 150))
    etik(o, "#6a3d22", naqsh="#e6cf9c", urug=421, uch=0.026)
    bel(o, g, "#3a2416", (), charm=True, y=(1.026, 0.974), qalin=0.018, urug=435, joy=(320, 30), toqa="#b9b3a4")
    pichoq(o, g, 40, dasta="#d8c8a8", qin="#3a2416", temir="#b9b3a4")
    orqa_bog(o, "#d0a040", "#7a2f22")
    O = bk.orim(0.078, 0.44, 1.46, boshi=((0.045, 1.585, -0.085), (0.082, 1.52, -0.030)))
    O.juft = False
    c = dona(O, tekis(O, "#1b120e"), 0.12)
    o.qosh(O, (40, 190), ara(c, r("#c4483a"), zina(0.88, 0.90, O.v) * zina(0.965, 0.95, O.v)), None, 1.3)
    o.yig(bosh_n=1650, qol_n=300)


@odam
def saodat():
    """Sanjarning onasi, 50: oq ro'mol, sodda ko'ylak, mehribon yuz."""
    o = Odam("saodat", KISHI["saodat"], 1.03)
    o.masshtab = 0.93
    o.yuz_c = dict(teri="#c99c7a", soch="#4a423c", lab="#a8655a", koz="#4f3219", qosh=0.85, qosh_egri=1.15, qosh_rang="#3a2e27", ayol=True, surma=0, qari=0.38, qizil=1.0, kiprik_rang="#2a1c15")
    g = Gavda(belsiz=0.75, kokrak=0.95, elka=0.92, keng=1.05, qalin=0.004, semiz=0.22)

    def chit(T):
        U, V = (np.radians(T.fi) * 0.185, T.y) if hasattr(T, "fi") else (T.a * 0.075, T.t)
        gl, oz = gul(U, V, 0.058, 0.17)
        return ara(ara(tekis(T, "#6c7f92"), r("#d9d3c0"), gl * 0.65), r("#9a5a4c"), oz * 0.7)

    ayol_kiyim(o, g, chit, ("#4b5c70", "#d9d3c0", 0.020, "chiziq"), "#6e5742", ("#4c3a2b", "#a88d62", 0.018), urug=543, koylak_mato="paxta", nimcha_past=0.56, kalta=False)
    etik(o, "#5a3b28", joy=(140, 120), uzoq=(4, 5), qonj=0.30, keng=0.052, qator=[0, 0.42, 0.5, 0.58, 0.66, 0.76, 0.86, 0.94, 1], ustun=9)
    bosh_romol(o, "#dcd6c8", "#c8bfac", "#c5bba6", gul_=False)
    o.yig(bosh_n=1450, qol_n=270, bosh_joy=(480, 320))


@odam
def nosir():
    """Sarrof, 55: to'la, shirinso'z, hisobchi. Kimxob chopon, katta oq salla, tartibli soqol, uzuk."""
    o = Odam("nosir", KISHI["nosir"], 1.03, soqol=0.0035, soqol_tur=dict(yonoq=-1.3, bakan=0.7, moylov=0.85))
    o.yuz_c = dict(teri="#cc9d7a", soch="#5b524a", soqol="#5b5148", soqol_oq=0.30, soqol_kuch=0.92, qosh=1.0, qosh_egri=1.7, qosh_bal=0.15, qosh_rang="#40372f", lab="#a85f52", koz="#4a3018", qari=0.35, koz_ost=0.6, qizil=1.2)
    g = Gavda(semiz=1.15, keng=1.12, qalin=0.007)
    kes = (((1.50, 44), (1.42, 28), (1.30, 12), (1.20, 0), (1.0, -14), (0.6, -12), (0.1, -8)), ((1.50, -44), (1.42, -28), (1.30, -12), (1.20, -1), (1.0, 11), (0.6, 8), (0.1, 3)))

    def kimxob(T):
        U, V = (np.radians(T.fi) * 0.20, T.y) if hasattr(T, "fi") else (T.a * 0.085, T.t)
        c = tekis(T, "#4a2a4e")
        s = np.mod(np.floor(V / 0.115), 2)
        x, y = np.mod(U / 0.088 + 0.5 * s, 1) - 0.5, np.mod(V / 0.115, 1) - 0.5
        d = np.abs(x) * 1.25 + np.abs(y) * 0.95 + 0.05 * np.cos(np.arctan2(y, x) * 8)
        c = ara(c, r("#c9a04c"), zina(0.028, 0.012, np.abs(d - 0.46)) * 0.9)
        c = ara(c, r("#d9b765"), zina(0.17, 0.14, np.hypot(x, y) * (1 + 0.28 * np.cos(np.arctan2(y, x) * 6))) * 0.9)
        return ara(c, r("#7d3440"), zina(0.055, 0.04, np.hypot(x, y)))

    ton(o, g, kimxob, 0.085, ("#2a1830", "#d9b765", 0.044), kes, urug=613, joy=(540, 420), uzoq=(10, 11), mato="ipak", dog_=0.05, etak_burma=1.1)
    yeng(o, kimxob, ("#2a1830", "#d9b765", 0.040), ((0, 0.070), (0.05, 0.084), (0.12, 0.096), (0.27, 0.090), (0.42, 0.084), (0.57, 0.084)), 617, (240, 200), burma=1.4, mato="ipak", oxir=0.565, dog_=0.05)
    ich(o, g, "#f0e9da", "#b08a48")
    etik(o, "#3a2018", naqsh="#c9a04c", joy=(170, 140), uzoq=(4, 5), uch=0.030, qator=[0, 0.2, 0.42, 0.5, 0.58, 0.66, 0.76, 0.86, 0.94, 1])
    bel(o, g, "#b9893e", ((16, 0.30, 0.10),), "#7d3440", urug=635, joy=(380, 60), y=(1.055, 0.945), qalin=0.016)
    salla(o, "#ddd6c6", 1.50, None, "#4a2a4e", urug=657, soni=11, joy=(420, 180), bezak="#d9b765")
    soqol(o, 0.062, "#5b5148", "#a39a8e", 0.7, qalin=0.014, urug=671, joy=(150, 80), uchli=0.9, keng=66)
    o.uzuk_joy = None
    from bosh import qol
    J = qol(KISHI["nosir"], 120)["uzuk"]
    o.uzuk_joy = J
    uzuk(o)
    o.yig(bosh_n=1420, qol_n=290, bosh_joy=(500, 330))
