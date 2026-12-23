"""Hikoyadagi alohida odamlar, ikkinchi qism: salim, shohmurod, rustam, qora_bori, dehqon, usta."""
import numpy as np

import boshkiyim as bk
import kiyim as ki
import tor
from bichim import *
from kiyim import Gavda
from odamlar import odam
from qahramonlar import chopon_rang, pichoq, qilich, qin
from tor import egri, nuqta_vazn, shovqin, zina
from yasa import Odam
from yuzlar import KISHI


@odam
def salim():
    """Rasadxona shogirdi, 20: ozg'in, soqolsiz, uzun to'q jubba, oq yoqa, belida qalamdon va o'ralgan qog'oz."""
    o = Odam("salim", KISHI["salim"], 1.0)
    o.yuz_c = dict(teri="#d0a17d", soch="#1a120d", lab="#b06a5a", koz="#4a2e18", qosh=0.85, qosh_egri=1.25, qosh_bal=0.15, qizil=1.25, lab_kuch=0.62)
    g = Gavda(keng=0.95, elka=0.90, qalin=-0.004)
    kes = (((1.50, 40), (1.42, 20), (1.30, 3), (1.20, -6), (1.0, -14), (0.6, -11), (0.1, -7)), ((1.50, -40), (1.42, -20), (1.30, -3), (1.20, 4), (1.0, 11), (0.6, 7), (0.1, 2)))
    ton(o, g, "#3d4656", 0.14, ("#262d3a", "#8e98a8", 0.014, "chiziq"), kes, urug=713, joy=(480, 410), etak_burma=1.15, dog_=0.07)
    yeng(o, "#3d4656", ("#262d3a", "#8e98a8", 0.014, "chiziq"), ((0, 0.058), (0.05, 0.066), (0.12, 0.071), (0.27, 0.068), (0.42, 0.072), (0.56, 0.080)), 717, burma=1.35, dog_=0.07)
    ich(o, g, "#dcd4c2", "#b9ad95")
    etik(o, "#4a3324", urug=721, joy=(170, 150), uzoq=(4, 6))
    bel(o, g, "#7d6a4a", ((-24, 0.24, 0.07),), "#c9b98e", urug=735)
    # qalamdon: sirlangan uzun quticha, yonida o'ralgan qog'ozlar
    q0 = g.qator(np.array([1.0]))[0]
    for fi, nom in ((36, "qalamdon"), (55, "qogoz"), (62, "qogoz2")):
        p = g.nuqta(q0, fi) * (1.13, 1, 1.15)
        n = np.array([np.sin(np.radians(fi)), 0, np.cos(np.radians(fi))])
        t = np.array([n[2], 0, -n[0]])
        d = np.array([0, 1.0, 0]) + t * (0.35 if nom == "qalamdon" else 0.22)
        d /= np.linalg.norm(d)
        e = np.cross(d, n)
        if nom == "qalamdon":
            T = quti(nom, p + (0, 0.010, 0) + n * 0.012, d, e, n, (0.215, 0.040, 0.026), bel_vazn)
            c = tekis(T, "#5a1d1a")
            x = np.mod(T.v * 9, 1) - 0.5
            c = ara(c, r("#c9a04c"), zina(0.10, 0.05, np.abs(np.hypot(x, np.sin(T.a * 2) * 0.35) - 0.28)) * 0.85 + zina(0.035, 0.025, np.abs(np.abs(T.v - 0.5) - 0.46)))
            o.qosh(T, (60, 110), c, None, 0.4, mato="charm")
        else:
            k = 0.0 if nom == "qogoz" else 0.020
            T = bk.naycha(nom, [p + n * (0.012 + k * 0.4) + d * (s * 0.145 + 0.02 + k) for s in (-0.6, 0, 0.6, 1.0)], 0.0125 - k * 0.1, 100, 40, 4, 7, None, bel_vazn)
            c = tekis(T, "#d8c8a2") * (0.88 + 0.12 * np.sin(T.a * 2 + 1))[..., None]
            c = ara(c, r("#8a2f2a"), zina(0.03, 0.02, np.abs(T.v - 0.62)))
            o.qosh(T, (32, 80), dona(T, c, 0.08), None, 0.4)
    salla(o, "#dcd6c8", 0.86, None, "#262d3a", urug=751, soni=7, joy=(400, 155), ustun=27, dum=(190, 0.22, 0.05))
    o.yig(bosh_n=1700, qol_n=290)


@odam
def shohmurod():
    """Bojxona boshlig'i, amir, 45: qora-qizil kimxob, keng zarhal hoshiya, suvsar yoqa, oltin kamar; sovuq yuz."""
    o = Odam("shohmurod", KISHI["shohmurod"], 1.0, soqol=0.0022, soqol_tur=dict(yonoq=-1.5, bakan=0.15, moylov=0.72, moylov_uz=0.25, iyak=3.1))
    o.yuz_c = dict(teri="#c69c7c", soch="#1b1512", soqol="#211a17", soqol_oq=0.02, soqol_kuch=0.94, qosh=1.0, qosh_egri=0.75, qosh_bal=-0.15, lab="#8f5a4e", koz="#2e2219", qari=0.40, qizil=0.35, koz_ost=0.5)
    g = Gavda(keng=1.02, elka=1.04, qalin=0.006)
    kes = (((1.50, 42), (1.42, 25), (1.30, 7), (1.20, -6), (1.0, -14), (0.6, -11), (0.1, -7)), ((1.50, -42), (1.42, -25), (1.30, -7), (1.20, 5), (1.0, 11), (0.6, 7), (0.1, 2)))

    def zar(T):
        U, V = (np.radians(T.fi) * 0.18, T.y) if hasattr(T, "fi") else (T.a * 0.075, T.t)
        c = tekis(T, "#4a1319")
        s = np.mod(np.floor(V / 0.13), 2)
        x, y = np.mod(U / 0.105 + 0.5 * s, 1) - 0.5, np.mod(V / 0.13, 1) - 0.5
        q, a = np.hypot(x, y * 1.1), np.arctan2(y, x)
        nok = q * (1 + 0.16 * np.cos(4 * a) + 0.35 * np.clip(y, 0, 1) * np.abs(np.cos(a)))
        c = ara(c, r("#b98a35"), zina(0.030, 0.014, np.abs(nok - 0.36)) * 0.95)
        c = ara(c, r("#d0a24a"), zina(0.05, 0.02, np.abs(q * (1 + 0.45 * np.cos(6 * a)) - 0.13)) * 0.9)
        return ara(c, r("#c9a04c"), zina(0.05, 0.035, np.hypot(np.mod(x + 1.0, 1) - 0.5, y)) * 0.9)

    ton(o, g, zar, 0.16, ("#241012", "#d0a24a", 0.052), kes, urug=813, joy=(520, 410), mato="ipak", dog_=0.05, etak_burma=1.05)
    yeng(o, zar, ("#241012", "#d0a24a", 0.055), ((0, 0.066), (0.05, 0.077), (0.12, 0.085), (0.27, 0.078), (0.42, 0.074), (0.56, 0.076)), 817, burma=1.2, mato="ipak", dog_=0.05)
    ich(o, g, "#1f1a1c", "#d0a24a")
    moyna_yoqa(o, g, "#2b1e17", "#70543b")
    etik(o, "#1f1613", naqsh="#c9a04c", urug=821, joy=(170, 150), uzoq=(4, 5), uch=0.026)
    bel(o, g, "#2a1a14", (), charm=True, y=(1.030, 0.970), qalin=0.022, urug=835, joy=(340, 34), toqa="#d9ae52")
    pichoq(o, g, 26, dasta="#1d1614", qin="#4a1319", temir="#d9ae52")
    salla(o, "#dad4c6", 1.12, "#c9a04c", "#4a1319", urug=851, soni=9, bezak="#d9b765", ustun=31)
    # jig'a: salla oldidagi taqinchoq va pat
    b0 = np.array([0.0, 1.700, bk.ZC + 0.168])
    T = bk.naycha("jiga", [b0 + (0, -0.018, -0.006), b0 + (0, 0, 0.004), b0 + (0, 0.018, -0.004)], egri(np.linspace(0, 1, 60), (0, 0.004), (0.3, 0.016), (0.7, 0.016), (1, 0.004)), 60, 48, 6, 9, None, bk.bosh_v, (1, 0.45))
    c = ara(tekis(T, "#d9ae52"), r("#8a1f2c"), zina(0.30, 0.20, np.abs(T.v - 0.5)) * zina(0.2, 0.6, np.sin(T.a)))
    o.qosh(T, (40, 30), c, None, 0.4, ao=0.3, mato="bronza")
    P = bk.naycha("pat", [b0 + (0, 0.012, -0.004), b0 + (0.004, 0.060, -0.006), b0 + (0.012, 0.115, -0.022), b0 + (0.022, 0.150, -0.050)], egri(np.linspace(0, 1, 100), (0, 0.004), (0.35, 0.016), (0.8, 0.014), (1, 0.001)), 100, 40, 7, 5, None, bk.bosh_v, (1, 0.12))
    x = np.linspace(0, 2 * np.pi, P.W)[None]
    c = ara(tekis(P, "#e2dccf"), r("#8f887b"), (np.abs(np.sin(P.v * 60 + 3 * np.abs(np.cos(x)))) < 0.3) * 0.5)
    o.qosh(P, (40, 70), ara(c, r("#4a4038"), zina(0.10, 0.04, np.abs(np.cos(x)) * np.ones((P.H, 1)))), None, 0.3, ao=0, mato="moyna")
    soqol(o, 0.052, "#231b17", "#6a5f57", 0.35, qalin=0.008, urug=871, joy=(90, 80), keng=27, uchli=1.1, tepa=((0, 68.7), (14, 68.6), (27, 67.6)), ustun=7, qator=8)
    o.yig(bosh_n=1500, qol_n=290)


@odam
def rustam():
    """Sanjarning otasi, 48: o'sha yuz, qarigan; o'sha bichimdagi, o'ngib ketgan chopon."""
    o = Odam("rustam", KISHI["rustam"], 1.0, soqol=0.0060, soqol_past=0.005, soqol_tur=dict(yonoq=-0.2, bakan=0.9, moylov=1.2))
    o.yuz_c = dict(teri="#b98c69", kuygan=0.45, qari=0.62, soch="#3a312b", soqol="#3b322c", soqol_oq=0.30, soqol_kuch=0.94, qosh=1.25, qosh_rang="#2c241f", lab="#94584a", koz="#4b2c16", xol=((-4.6, 72.0, 0.10),))
    g = Gavda(keng=1.0, qalin=0.004)
    ton(o, g, "#4d6266", 0.50, ("#8a7042", "#5d2f27", 0.026), qavilgan=True, urug=3, kir=0.6, joy=(550, 395), dog_=0.16)
    yeng(o, "#4d6266", ("#8a7042", "#5d2f27", 0.030), ((0, 0.066), (0.05, 0.076), (0.12, 0.083), (0.27, 0.073), (0.42, 0.065), (0.56, 0.061)), 7, (245, 220), qavilgan=True, dog_=0.16)
    ich(o, g, "#cdc2aa", "#7a5a3a")
    ishton(o, "#5b4a35", urug=11)
    etik(o, "#4d3222", naqsh="#8a6a42", urug=21)
    bel(o, g, "#7f3a2f", ((-20, 0.27, 0.088, -8), (-9, 0.20, 0.080, 6)), "#b89a62", urug=31)
    pichoq(o, g, 38, dasta="#cfc0a0", qin="#4a261a")
    salla(o, "#c9b78f", 1.0, "#8a5a34", "#5d2f27", urug=151, dum=(205, 0.30, 0.060), soni=8)
    soqol(o, 0.040, "#40372f", "#a89f94", 0.75, qalin=0.012, urug=971, joy=(150, 64), keng=64)
    o.yig(bosh_n=1600, qol_n=300)


@odam
def qora_bori():
    """Yetti qaroqchi boshlig'i, 50: yuzi ochiq, chap ko'zi ustidan chandiq, yelkasida bo'ri terisi."""
    o = Odam("qora_bori", KISHI["qora_bori"], 1.02, soqol=0.0062, soqol_past=0.006, soqol_tur=dict(yonoq=0.3, bakan=1.0, moylov=1.45, moylov_uz=0.3))
    o.yuz_c = dict(teri="#ad7f5e", kuygan=0.60, qari=0.72, soch="#1f1a18", soqol="#262120", soqol_oq=0.20, soqol_kuch=0.95, qosh=1.6, qosh_egri=0.6, qosh_bal=-0.25, lab="#855046", koz="#6a5030",
                   chandiq=(((4.3, 80.4), (3.5, 77.9), 0.16), ((3.3, 75.4), (2.5, 71.4), 0.17), ((-4.8, 72.8), (-3.4, 71.6), 0.09)), koz_ost=0.4)
    g = Gavda(keng=1.0, elka=1.08, qalin=0.009)
    ton(o, g, "#3a3634", 0.52, ("#211d1c", "#7a6a55", 0.018, "chiziq"), urug=1013, joy=(500, 350), uzoq=(8, 10), burma_kuch=1.4, etak_burma=1.2, dog_=0.15, kir=0.4)
    yeng(o, lambda Y: ara(tekis(Y, "#3a3634"), r("#4a3020"), zina(0.125, 0.118, Y.uchidan) * 0.95), None, ((0, 0.068), (0.05, 0.079), (0.12, 0.087), (0.27, 0.077), (0.40, 0.066), (0.56, 0.058)), 1017, burma=1.3, dog_=0.15)
    ich(o, g, "#5a2a24", "#2a1a16")
    ishton(o, "#33302f", urug=1015)
    etik(o, "#2a1e18", urug=1021, joy=(180, 180))
    bel(o, g, "#33211a", ((-26, 0.24, 0.07, -5, True),), charm=True, y=(1.034, 0.966), qalin=0.022, urug=1035, joy=(300, 34), toqa="#a39a88")
    qin(o, g, 72, "#1f1613", "#a39a88")
    # bo'ri terisi: yelka va ko'krak ustida, chekkasi notekis
    g2 = Gavda(keng=1.0, elka=1.30, qalin=0.016)
    k = (((1.50, 34), (1.42, 26), (1.30, 24), (1.10, 34)), ((1.50, -34), (1.42, -26), (1.30, -24), (1.10, -34)))
    B = ki.tepa_kiyim(g2, "moyna", H=240, W=520, tepa=1.500, past=1.225, chap=k[0], ong=k[1], urug=1039, qavat=0.016, burma_kuch=0.8, etak_burma=0, bel_burma=0, qatlam_h=0, lab=False, tish=0.030,
                      qoplama=lambda S, fi: tuk(S.shape[:2], 1040, 0.0055), qator=np.linspace(0, 1, 9), ustun=np.linspace(0, 1, 22))
    B.vazn = lambda P, uv: ki.tana_vazn(P)
    c = moyna_rang(B, "#4a4643", "#a79c8c", 1041)
    c = ara(c, r("#2a2725"), zina(26, 6, np.abs(B.fi - 180)) * 0.7)       # yelin bo'ylab qora yo'l
    c = ara(c, r("#c4b9a6"), zina(0.75, 1.0, np.linspace(0, 1, B.H))[:, None] * 0.45)
    o.qosh(B, (430, 170), c, (4, 9), mato="moyna")
    for i, f in enumerate((21, -23)):  # oldinga tushgan panjalar
        t = ki.uchi(g, f, 1.40, 0.21, 0.056, urug=1050 + i, qatlam=0.030, nom="moyna", qator=6, ustun=4)
        t.h += tuk((t.H, t.W), 1052 + i, 0.003)
        q = g.qator(np.full(t.H, 1.0))
        t.vazn = lambda P, uv: ki.tana_vazn(P, False)
        c = moyna_rang(t, "#45413d", "#8c8274", 1055 + i)
        c = ara(c, r("#1c1816"), (t.v > 0.93) * (np.abs(np.sin(np.linspace(0, 4 * np.pi, t.W)))[None] > 0.6))
        o.qosh(t, (40, 90), c, None, mato="moyna")
    salla(o, "#2b2726", 0.90, "#5a2a24", "#1f1b1a", urug=1051, soni=7, dum=(152, 0.34, 0.075), joy=(400, 155), ustun=27, burilish=0.028)
    soqol(o, 0.070, "#262120", "#8f867c", 0.55, qalin=0.015, urug=1071, joy=(150, 80), keng=66, uchli=1.0)
    qilich(o)
    o.yig(bosh_n=1450, qol_n=280, bosh_joy=(480, 320))


def kigiz_qalpoq(o, rang="#cfc3a8", jy="#5a4632", y0=80.6, orqa=76.8, bal=0.150):
    """Kigiz qalpoq: gumbaz tepa, sal qayrilgan chet."""
    H, W = 130 * tor.ZICH, 240 * tor.ZICH
    f = np.linspace(0, 2 * np.pi, W) + np.pi
    v = np.linspace(0, 1, H)
    rr = egri(v, (0, 0.017), (0.07, 0.020), (0.16, 0.013), (0.26, 0.009), (0.55, 0.0), (0.80, -0.030), (0.93, -0.058), (1, -0.082))
    yy = egri(v, (0, 0.018), (0.07, 0.004), (0.16, -0.004), (0.26, 0.010), (0.55, 0.075), (0.80, 0.122), (0.93, 0.140), (1, 0.146)) * bal / 0.146
    yr = (bk.yy(y0) + bk.yy(orqa)) / 2 + (bk.yy(y0) - bk.yy(orqa)) / 2 * np.cos(f)
    S = np.stack([np.maximum(0.082 + rr, 0.0005)[:, None] * np.sin(f)[None], yr[None] + yy[:, None], bk.ZC + np.maximum(0.121 + rr * 1.42, 0.0005)[:, None] * np.cos(f)[None]], 2)
    C = np.zeros_like(S)
    C[..., 1], C[..., 2] = 1.68, bk.ZC
    T = bk.yasa("kigiz", S, 0.0018 * shovqin(H, W, 9, 9, 3, True), C, davriy=True, qator=(0, 0.07, 0.16, 0.26, 0.42, 0.58, 0.74, 0.87, 0.95, 1), ustun=np.linspace(0, 1, 23), vazn=bk.bosh_v)
    c = dona(T, tekis(T, rang), 0.10, 4)
    V = np.repeat(v[:, None], W, 1)
    c = ara(c, r(jy), np.exp(-((V - 0.13) / 0.010) ** 2) * 0.8 + np.exp(-((V - 0.30) / 0.008) ** 2) * 0.8 + (np.abs(np.sin(f * 2))[None] < 0.035) * (V > 0.3) * 0.8)
    o.qosh(T, (300, 120), c, (4, 9), ao=0.35, mato="jun")
    o.kesim = lambda q: q[:, 1] > y0 + 0.7 + (q[:, 2] - 3) * 0.17


@odam
def dehqon():
    """Oddiy qishloq odami, 40: cho'pon, suvchi, otboqar uchun. Kigiz qalpoq, bo'z ko'ylak, kalta to'n."""
    o = Odam("dehqon", KISHI["dehqon"], 1.0, soqol=0.0018, soqol_tur=dict(yonoq=0.2, bakan=0.5, moylov=0.9))
    o.yuz_c = dict(teri="#b88a66", kuygan=0.70, qari=0.35, soch="#1c1511", soqol_kuch=0.85, siyrak=0.45, qosh=1.2, lab="#99584a", koz="#3c2513")
    g = Gavda(keng=0.98, qalin=0.0)
    ton(o, g, "#a89878", 0.54, ("#7d6c4e", "#d5c8a8", 0.014, "chiziq"), urug=1113, kir=0.8, burma_kuch=1.4, etak_burma=1.15, dog_=0.13)
    yeng(o, "#a89878", ("#7d6c4e", "#d5c8a8", 0.014, "chiziq"), urug=1117, burma=1.45, dog_=0.13)
    ich(o, g, "#cbbf9f", "#8a7a58")
    ishton(o, "#6e6a5c", urug=1115, radius=((0.90, 0.078), (0.75, 0.092), (0.55, 0.090), (0.475, 0.098), (0.44, 0.088), (0.415, 0.060), (0.38, 0.055), (0.30, 0.053)))
    etik(o, "#7a5a3c", "#3a2a1c", urug=1121, uch=0.012)
    bel(o, g, "#5f4a32", ((24, 0.18, 0.05),), urug=1135, qalin=0.010, y=(1.026, 0.974))
    kigiz_qalpoq(o)
    o.yig(bosh_n=1750, qol_n=320)


def bilak(o, teri, urug=5):
    """Shimarilgan yeng ostidagi yalang'och bilak."""
    B = ki.yeng("bilak", H=140, W=160, urug=urug, bosh=0.20, oxir=0.560, radius=((0.0, 0.044), (0.20, 0.044), (0.30, 0.0455), (0.38, 0.041), (0.47, 0.031), (0.535, 0.0275), (0.56, 0.028)), burma_kuch=0, lab=False, ustun=10, qator=np.linspace(0, 1, 9))
    B.vazn_ = B.vazn
    c = tekis(B, teri) * (1 + 0.04 * np.cos(B.a))[..., None]
    k = shovqin(B.H, B.W, 14, 1.2, 9, True)
    c = ara(c, r(teri) * 0.55, zina(1.0, 2.2, k) * 0.35 * zina(0.52, 0.45, B.t))
    o.qosh(B, (150, 110), dona(B, c, 0.05), (3, 5), 0.5)


@odam
def usta():
    """Hunarmand, 50 (qog'ozgar, gumbazchi): fartuk, shimarilgan yeng, do'ppi ustidan kichik salla."""
    o = Odam("usta", KISHI["usta"], 1.02, soqol=0.0045, soqol_past=0.003, soqol_tur=dict(yonoq=-0.5, bakan=0.9, moylov=1.2))
    teri = "#bd906c"
    o.yuz_c = dict(teri=teri, kuygan=0.25, qari=0.55, soch="#4b433c", soqol="#4d453d", soqol_oq=0.28, soqol_kuch=0.92, qosh=1.35, qosh_rang="#3a322c", lab="#99594b", koz="#4a3420")
    g = Gavda(keng=0.98, elka=1.05, qalin=0.005, semiz=0.30)
    ton(o, g, "#6f7a6a", 0.50, ("#4c5548", "#b5ad8c", 0.016, "chiziq"), urug=1213, burma_kuch=1.3, joy=(520, 370), dog_=0.12)
    Y = yeng(o, "#6f7a6a", None, ((0, 0.066), (0.05, 0.078), (0.12, 0.086), (0.22, 0.080), (0.30, 0.074), (0.33, 0.076)), 1217, (220, 130), burma=1.5, oxir=0.315, dog_=0.12, qator=np.r_[0, 0.03, 0.09, 0.17, 0.32, 0.50, 0.66, 0.80, 0.90, 0.97])
    # o'ralgan yeng labi
    L = ki.yeng("yeng_labi", H=60, W=256, urug=1219, bosh=0.262, oxir=0.318, radius=((0.0, 0.080), (0.262, 0.074), (0.29, 0.086), (0.318, 0.072)), burma_kuch=1.2, lab=True, ustun=11, qator=(0, 0.25, 0.5, 0.75, 0.95))
    o.qosh(L, (180, 34), dona(L, tekis(L, "#8d957f"), 0.10), None)
    bilak(o, teri)
    ich(o, g, "#d0c6ae", "#7a6a4a")
    ishton(o, "#54493a", urug=1215)
    etik(o, "#4f3826", urug=1221)
    # charm fartuk: ko'krakdan tizzagacha, oldida
    ch, on = ((1.5, -40), (1.32, -36), (1.22, -40), (1.0, -62), (0.5, -58)), ((1.5, -320), (1.32, -324), (1.22, -320), (1.0, -298), (0.5, -302))
    F = ki.tepa_kiyim(g, "fartuk", H=330, W=260, tepa=1.345, past=0.56, chap=ch, ong=on, qavat=0.017, qoplama=lambda S, fi: 0.026 * zina(0.94, 0.62, S[..., 1]), urug=1239, etak_burma=0.7, bel_burma=0.8, burma_kuch=0.7, qatlam_h=0, lab=False, ochiq=False,
                      qator=(0, 0.08, 0.18, 0.28, 0.38, 0.45, 0.52, 0.62, 0.75, 0.88, 1), ustun=np.linspace(0, 1, 11))
    F.vazn = lambda P, uv: ki.etak_vazn(P, False)
    c = dona(F, tekis(F, "#8a6440"), 0.16, 7)
    m = np.minimum(F.qirra, np.minimum(F.yoqadan, F.etakdan))
    c = ara(c, r("#4a321e"), zina(0.010, 0.007, m) + np.exp(-((m - 0.018) / 0.002) ** 2) * (np.mod((F.cv + F.cu) * 90, 1) > 0.4) * 0.8)
    c = ara(c, r("#d9cdb2"), zina(1.5, 2.6, shovqin(F.H, F.W, 9, 9, 12)) * 0.65)   # bo'tqa va ohak dog'lari
    c = ara(c, r("#5a3d25"), zina(1.4, 2.4, shovqin(F.H, F.W, 18, 14, 15)) * 0.5)
    o.qosh(F, (240, 280), c, (5, 6), mato="charm")
    for s in (1, -1):  # fartuk tasmasi bo'yin orqasiga
        yol = [(s * 0.082, 1.335, 0.146), (s * 0.092, 1.39, 0.118), (s * 0.086, 1.45, 0.060), (s * 0.072, 1.485, -0.010), (s * 0.045, 1.500, -0.070), (0, 1.500, -0.088)]
        T = bk.naycha("tasma", yol, 0.0095, 120, 24, 8, 5, None, lambda P, uv: ki.tana_vazn(P, False), (1.0, 0.45), (0, 0, 1))
        o.qosh(T, (20, 90), dona(T, tekis(T, "#5a3d25"), 0.1), None, 0.5, mato="charm")
    bel(o, g, "#4a321e", (), urug=1235, y=(1.022, 0.980), qalin=0.024, joy=(320, 34))
    salla(o, "#b9ad92", 0.74, "#6f7a6a", "#5a3a30", urug=1251, soni=6, joy=(380, 145), ustun=25, bezak="#d0c090")
    soqol(o, 0.048, "#4d453d", "#a69c90", 0.7, qalin=0.013, urug=1271, joy=(150, 70), keng=65)
    o.yig(bosh_n=1450, qol_n=290)
