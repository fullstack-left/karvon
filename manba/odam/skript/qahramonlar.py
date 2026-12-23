"""Olti qahramonning tarkibi: tana + kiyim + bosh kiyimi + soqol + rang. Yangi variant = yangi funksiya yoki boshqa ranglar."""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/tmp/odam_py"]
import bpy  # noqa: F401  (mathutils shu bilan ochiladi)
import numpy as np

import boshkiyim as bk
import kiyim as ki
from boyoq import *
from boyoq import jiyak as jiyak_
from kiyim import Gavda
from tor import burma, egri, shovqin, zina
from yasa import Odam
from yuzlar import KISHI

OLD_CHAP = ((1.50, 42), (1.42, 25), (1.30, 7), (1.20, -6), (1.0, -16), (0.85, -14), (0.50, -9), (0.1, -6))
OLD_ONG = ((1.50, -42), (1.42, -25), (1.30, -7), (1.20, 5), (1.0, 13), (0.85, 10), (0.50, 3), (0.1, 1))


def etik_rang(T, charm, sol, naqsh=None):
    c = dona(T, tekis(T, charm), 0.10, 3)
    c = ara(c, r(charm) * 0.62, zina(0.32, 0.46, T.v) * zina(0.62, 0.46, T.v) * 0.5)
    c = ara(c, r(sol), zina(0.016, 0.009, T.y) * (T.v > 0.5))
    if naqsh:
        c = ara(c, r(naqsh), np.exp(-((T.v - 0.045) / 0.007) ** 2) + np.exp(-((T.v - 0.085) / 0.004) ** 2) * 0.8)
        c = ara(c, r(naqsh), 0.8 * np.exp(-((T.v - 0.70 - 0.05 * np.cos(np.linspace(0, 2 * np.pi, T.W) * 2)[None]) / 0.006) ** 2))
    return c


def salla_rang(T, asos, chiziq=None, kuch=0.05):
    c = dona(T, tekis(T, asos), kuch, 5)
    c = c * (0.93 + 0.05 * np.sin(T.idx * 2.1))[..., None]
    if chiziq:
        k = np.exp(-((np.abs(T.ichki) - 0.62) / 0.09) ** 2) + np.exp(-((np.abs(T.ichki) - 0.36) / 0.05) ** 2) * 0.7
        c = ara(c, r(chiziq), np.clip(k, 0, 1) * 0.75)
    return ara(c, r(asos) * 0.55, (T.idx == 0) * 0.6)


def pichoq(o, g, fi=38, y=1.035, dasta="#e6d9bd", qin="#5a2a1c", temir="#c9a24a"):
    """Belbog'ga qistirilgan egma pichoq (qinida)."""
    q = g.qator(np.array([1.0]))[0]
    p = g.nuqta(q, fi) * (1.10, 1, 1.12)
    n = np.array([np.sin(np.radians(fi)), 0, np.cos(np.radians(fi))])
    t = np.array([n[2], 0, -n[0]])
    yol = [p + (0, 0.115, 0) + n * 0.040 + t * 0.050, p + (0, 0.050, 0) + n * 0.034 + t * 0.022, p + (0, -0.02, 0) + n * 0.026, p + (0, -0.09, 0) + n * 0.030 - t * 0.016, p + (0, -0.155, 0) + n * 0.040 - t * 0.014]
    v = np.linspace(0, 1, 160)
    rad = egri(v, (0, 0.012), (0.03, 0.017), (0.10, 0.013), (0.28, 0.012), (0.32, 0.016), (0.36, 0.0185), (0.7, 0.016), (0.94, 0.009), (1, 0.004))
    T = bk.naycha("pichoq", yol, rad, 160, 64, 9, 7, None, lambda P, uv: ki.tana_vazn(P * (1, 0, 1) + (0, 0.985, 0), False), (0.62, 1.15), n)
    c = tekis(T, qin)
    c = ara(c, r(dasta), zina(0.315, 0.305, T.v))
    for m, e in ((0.33, 0.022), (0.55, 0.012), (0.97, 0.035), (0.0, 0.03)):
        c = ara(c, r(temir), zina(e + 0.004, e, np.abs(T.v - m)))
    c = ara(c, r(temir), np.exp(-((T.v - 0.44 - 0.03 * np.cos(T.a * 3)) / 0.010) ** 2) * 0.8)
    o.qosh(T, (56, 200), dona(T, c, 0.05), None, 0.6)


def chopon_rang(T, asos, jiyak, chiziq, qavilgan=True, urug=2, en=0.030, ichki=None):
    c = dona(T, tekis(T, asos), 0.09, urug)
    if qavilgan:
        x = np.radians(T.fi) * 0.165 if hasattr(T, "fi") else T.a * 0.066
        _, k = qavima(T, x, 0.036 if hasattr(T, "fi") else 0.034)
        c = ara(c, r(asos) * 0.62, k * 0.55)
        c = ara(c, np.clip(r(asos) * 1.22, 0, 1), 0.25 * np.clip(np.abs(np.mod(x / 0.036, 1) - 0.5) * 2, 0, 1) ** 2 * 0 + 0.0)
    return c


def karvonboshi(nom="karvonboshi", chopon="#2b5560", jiyak="#c08a3a", chiziq="#7d2a22", salla="#d9ceb6", salla_yol="#b5733a", belbog="#a5362b", ishton="#6b5236", charm="#5b3320", qalpoq="#8c2f28"):
    o = Odam(nom, KISHI["karvonboshi"], 1.0, soqol=0.0014, soqol_past=0.001, soqol_tur=dict(yonoq=-1.0, bakan=0.35, moylov=0.70, past=1.6))
    o.yuz_c = dict(teri="#d3a27c", soch="#1d130e", soqol_kuch=0.82, siyrak=0.75, lab="#a85c4c", koz="#4b2c16", xol=((-4.6, 72.0, 0.10),))
    o.kesim = lambda q: q[:, 1] > 81.6 + (q[:, 2] - 3) * 0.17
    g = Gavda(keng=1.0, qalin=0.004)

    def qav(S, fi):
        return qavima(None, np.radians(fi) * 0.165)[0] * zina(1.47, 1.42, S[..., 1])

    T = ki.tepa_kiyim(g, H=420, W=600, past=0.50, chap=OLD_CHAP, ong=OLD_ONG, urug=3, qoplama=qav,
                      qator=np.r_[0, 0.045, 0.10, 0.155, 0.21, 0.27, 0.34, 0.41, 0.465, 0.50, 0.535, 0.58, 0.65, 0.73, 0.81, 0.89, 0.96, 0.985, 1],
                      ustun=np.r_[0, 0.025, 0.06, 0.10, np.linspace(0.15, 0.85, 19), 0.90, 0.94, 0.975, 1])
    c = chopon_rang(T, chopon, jiyak, chiziq)
    c = jiyak_(T, c, "qirra", 0.026, jiyak, chiziq)
    c = jiyak_(T, c, "yoqa", 0.024, jiyak, chiziq)
    c = jiyak_(T, c, "etak", 0.026, jiyak, chiziq)
    c = ara(c, r(chiziq) * 0.8, zina(0.022, 0.018, T.etakdan))
    o.qosh(T, (560, 400), c, (9, 11), 1.0)
    Y = ki.yeng(H=240, W=256, urug=7, radius=((0, 0.066), (0.05, 0.076), (0.12, 0.083), (0.27, 0.073), (0.42, 0.065), (0.56, 0.061)))
    Y.h += qavima(None, Y.a * 0.070, 0.036)[0]
    c = chopon_rang(Y, chopon, jiyak, chiziq)
    c = jiyak_(Y, c, "uch", 0.030, jiyak, chiziq)
    c = ara(c, r(chiziq) * 0.7, zina(0.013, 0.010, Y.uchidan))
    o.qosh(Y, (250, 230), c, (5, 6))
    kq = ki.tepa_kiyim(g, "koylak", H=120, W=140, tepa=1.494, past=1.16, chap=((1.0, 47),), ong=((1.0, -407),), qavat=-0.014, urug=9, lab=False, ochiq=True,
                       qator=np.linspace(0, 1, 6), ustun=np.linspace(0, 1, 9), burma_kuch=0.12, qatlam_h=0)
    kq.vazn = lambda P, uv: ki.tana_vazn(P)
    c = hoshiya(dona(kq, tekis(kq, "#d8cfbb"), 0.04), kq.yoqadan, 0.016, "#d9cdb2", chiziq, 0.0025)
    o.qosh(kq, (120, 96), c, None)
    I = ki.ishton()
    o.qosh(I, (150, 130), dona(I, tekis(I, ishton), 0.10), (4, 6))
    E = ki.etik()
    o.qosh(E, (210, 220), etik_rang(E, charm, "#2a1a12", "#b98544"), (5, 6))
    b = ki.belbog(g, qator=6, ustun=19)
    v = np.linspace(-1, 1, b.H)[:, None] * np.ones((1, b.W))
    c = dona(b, tekis(b, belbog), 0.08)
    c = ara(c, r("#d9b36a"), np.exp(-((np.abs(np.sin(v * 5 + 1.2 * np.sin(np.radians(b.fi) * 2))) - 0.0) / 0.14) ** 2) * 0.6)
    o.qosh(b, (400, 50), c, (2, 9))
    for i, (f, u, e, og) in enumerate(((-20, 0.27, 0.088, -8), (-9, 0.20, 0.080, 6))):
        t = ki.uchi(g, f, 1.01, u, e, urug=41 + i, og=og, qatlam=0.022 + 0.006 * i)
        c = dona(t, tekis(t, belbog), 0.08)
        for m in (0.80, 0.88):
            c = ara(c, r("#e3c27a"), np.exp(-((t.v - m) / 0.014) ** 2))
        c = ara(c, r("#d9b36a"), zina(0.94, 0.955, t.v) * (np.sin(np.linspace(0, 70, t.W)) > 0)[None])
        o.qosh(t, (44, 110), c, (3, 2) if i == 0 else None)
    pichoq(o, g)
    S = bk.salla(1.0, qator=9, ustun=31)
    o.qosh(S, (430, 170), salla_rang(S, salla, salla_yol), (5, 9))
    q = bk.qalpoq(1.746, 0.080, 0.062, uchli=0.5)
    c = dona(q, tekis(q, qalpoq), 0.06)
    c = ara(c, r("#d3a24d"), np.exp(-(np.abs(np.sin(np.radians(q.f) * 4)) / 0.10) ** 2) * 0.8)
    o.qosh(q, (120, 44), c, (2, 6))
    d = bk.dumcha()
    c = dona(d, tekis(d, salla), 0.05)
    for m in (0.72, 0.78, 0.90):
        c = ara(c, r(salla_yol), np.exp(-((d.v - m) / 0.012) ** 2) * 0.85)
    o.qosh(d, (44, 130), c, (3, 2))
    o.yig(bosh_n=1690, qol_n=330)
    return o



def koylak(o, g, rang="#d8cfbb", jiyak="#7d2a22", joy=(120, 96), urug=9):
    """Chopon yoqasidan ko'rinib turgan ich ko'ylak."""
    kq = ki.tepa_kiyim(g, "koylak", H=120, W=140, tepa=1.494, past=1.16, chap=((1.0, 47),), ong=((1.0, -407),), qavat=-0.014, urug=urug, lab=False, ochiq=True,
                       qator=np.linspace(0, 1, 6), ustun=np.linspace(0, 1, 8), burma_kuch=0.12, qatlam_h=0)
    kq.vazn = lambda P, uv: ki.tana_vazn(P)
    o.qosh(kq, joy, hoshiya(dona(kq, tekis(kq, rang), 0.04), kq.yoqadan, 0.016, rang, jiyak, 0.0025), None)


USTUN = np.r_[0, 0.03, 0.08, np.linspace(0.14, 0.86, 16), 0.92, 0.97, 1]
QATOR_T = np.r_[0, 0.045, 0.10, 0.155, 0.21, 0.28, 0.35, 0.42, 0.465, 0.50, 0.535, 0.59, 0.68, 0.78, 0.88, 0.96, 0.985, 1]
QATOR_U = np.r_[0, 0.035, 0.08, 0.125, 0.17, 0.22, 0.28, 0.33, 0.365, 0.395, 0.43, 0.48, 0.56, 0.65, 0.74, 0.83, 0.92, 0.985, 1]


def tayoq_yoli(o, past, tepa, rad, rang, nom="tayoq", joy=(32, 200), egik=0.0, qator=4, ustun=6):
    """O'ng qo'ldagi uzun buyum: HandItem o'qi bo'ylab (tinch holatda oldinga)."""
    c = ki.sk.BOSH[ki.sk.IDX["RightHandItem"]]
    zz = np.linspace(-past, tepa, 5)
    T = bk.naycha(nom, [c + (0, egik * np.sin(i * 1.7), z) for i, z in enumerate(zz)], rad, 200, 48, qator, ustun, None, lambda P, uv: bk.nuqta_vazn(len(P), RightHandItem=1.0))
    o.qosh(T, joy, dona(T, tekis(T, rang), 0.12, 9), (2, 4), 0.6, qurol=True, ao=0)
    return T


def qilich(o, temir="#c9ccd0", dasta="#4a2a1a", bronza="#b98f42"):
    """Egma qilich o'ng qo'lda."""
    c = ki.sk.BOSH[ki.sk.IDX["RightHandItem"]]
    vz = lambda P, uv: bk.nuqta_vazn(len(P), RightHandItem=1.0)
    s = np.linspace(0, 1, 7)
    yol = [c + (0, 0.004 + 0.135 * k ** 2.0, 0.055 + 0.80 * k) for k in s]
    v = np.linspace(0, 1, 200)
    T = bk.naycha("tig", yol, egri(v, (0, 0.0165), (0.6, 0.0165), (0.78, 0.019), (0.9, 0.014), (1, 0.001)), 200, 32, 9, 5, None, vz, (0.16, 1.0))
    x = np.linspace(0, 2 * np.pi, T.W)[None]
    k = dona(T, tekis(T, temir), 0.05)
    k = ara(k, r("#f4f6f8"), np.clip(np.exp(-((np.sin(x) + 0.75) / 0.2) ** 2) * np.ones((T.H, 1)), 0, 1) * 0.8)
    k = ara(k, r("#7e848c"), np.exp(-((np.sin(x) - 0.25) / 0.16) ** 2) * (T.v < 0.75) * 0.7)
    o.qosh(T, (32, 200), k, (4, 3), 0.4, qurol=True, ao=0)
    v = np.linspace(0, 1, 120)
    D = bk.naycha("dasta", [c + (0, -0.022, -0.085), c + (0, -0.004, -0.06), c, c + (0, 0.003, 0.055)], egri(v, (0, 0.013), (0.12, 0.017), (0.25, 0.0125), (1, 0.0135)), 120, 32, 5, 6, None, vz, (0.75, 1.1))
    k = ara(tekis(D, dasta), r(bronza), zina(0.17, 0.14, D.v) + (np.sin(D.v * 60) > 0.75) * 0.5)
    o.qosh(D, (24, 60), k, None, 0.4, qurol=True, ao=0)
    G = bk.naycha("qalqoncha", [c + (0, -0.062, 0.060), c + (0, 0.0, 0.056), c + (0, 0.066, 0.060)], egri(v, (0, 0.009), (0.5, 0.0125), (1, 0.009)), 120, 32, 4, 6, None, vz, (1, 1), (0, 0, 1))
    o.qosh(G, (24, 40), dona(G, tekis(G, bronza), 0.08), None, 0.4, qurol=True, ao=0)


def qin(o, g, fi=70, rang="#2d1b14", temir="#a98443"):
    """Chap yondagi qilich qini."""
    p = g.nuqta(g.qator(np.array([1.0]))[0], fi) * (1.14, 1, 1.14)
    yol = [p + (0.0, 0.055, 0.060), p + (0.015, -0.05, -0.035), p + (0.04, -0.19, -0.17), p + (0.052, -0.33, -0.345), p + (0.055, -0.44, -0.54)]
    T = bk.naycha("qin", yol, egri(np.linspace(0, 1, 200), (0, 0.021), (0.8, 0.019), (0.97, 0.014), (1, 0.003)), 200, 48, 8, 6, None, None, (0.5, 1.15))
    from tor import nuqta_vazn
    T.vazn = lambda P, uv: nuqta_vazn(len(P), Hips=0.65, SkirtSideL1=0.35)
    c = tekis(T, rang)
    for m, e in ((0.02, 0.035), (0.30, 0.016), (0.55, 0.016), (0.95, 0.05)):
        c = ara(c, r(temir), zina(e + 0.005, e, np.abs(T.v - m)))
    o.qosh(T, (40, 180), dona(T, c, 0.06), (3, 3), 0.5)


def tangacha(T, U, V, a="#8f7a58", b="#4b3423", ip="#8c2f28", eni=0.030, boyi=0.044):
    """Lamellyar zirh: qator-qator plastinkalar, ip bilan bog'langan."""
    s = np.floor(V / boyi)
    x = np.mod(U / eni + 0.5 * np.mod(s, 2), 1)
    y = np.mod(V / boyi, 1)
    c = np.ones(U.shape + (3,)) * r(a)
    c = c * (0.80 + 0.42 * np.sin(np.pi * np.clip(x, 0, 1)) ** 0.7)[..., None] * (1.08 - 0.42 * y ** 2.2)[..., None]
    c = ara(c, r(b) * 0.55, np.maximum(zina(0.10, 0.03, x) + zina(0.90, 0.97, x), zina(0.90, 0.99, y)))
    c = ara(c, r(ip), np.exp(-(((x - 0.5) / 0.09) ** 2 + ((y - 0.24) / 0.06) ** 2)) + 0.0)
    return c, 0.0035 * np.sin(np.pi * x) ** 0.5 + 0.0045 * y


def savdogar(nom="savdogar", ranglar=("#7a2430", "#c79a45", "#7a2430", "#2f5a4a", "#d8c48e", "#2f5a4a"), salla="#ddd6c6", belbog="#d9c79a", jiyak="#3a2a1c", soch="#5a524b"):
    o = Odam(nom, KISHI["savdogar"], 1.0, soqol=0.004)
    o.yuz_c = dict(teri="#d3a27e", soch=soch, soqol="#5e5650", soqol_kuch=0.92, lab="#a35f50", koz="#4b2f1a", qari=0.45, qosh=1.1)
    o.kesim = lambda q: q[:, 1] > 81.4 + (q[:, 2] - 3) * 0.17
    g = Gavda(semiz=0.85, keng=1.10, qalin=0.006)
    ch = ((1.50, 44), (1.42, 28), (1.30, 12), (1.20, 0), (1.0, -14), (0.6, -12), (0.1, -8))
    on = ((1.50, -44), (1.42, -28), (1.30, -12), (1.20, -1), (1.0, 11), (0.6, 8), (0.1, 3))
    T = ki.tepa_kiyim(g, H=460, W=600, past=0.085, chap=ch, ong=on, urug=13, qator=QATOR_U, ustun=USTUN, etak_burma=1.15)
    c = yollar(T.fi + 3 * np.sin(T.y * 9), ranglar, (9, 1.6, 4, 7, 1.2, 4))
    c = dona(T, silliq(c, 0.9), 0.07, 3)
    c = jiyak_(T, c, "qirra", 0.042, jiyak, "#c79a45")
    c = jiyak_(T, c, "yoqa", 0.040, jiyak, "#c79a45")
    c = jiyak_(T, c, "etak", 0.030, jiyak, "#c79a45")
    o.qosh(T, (560, 430), c, (10, 11))
    Y = ki.yeng(H=240, W=256, urug=17, radius=((0, 0.070), (0.05, 0.082), (0.12, 0.092), (0.27, 0.086), (0.42, 0.080), (0.57, 0.080)), oxir=0.565, burma_kuch=1.5)
    c = dona(Y, silliq(yollar(np.degrees(Y.a) * 0.42 + 2 * np.sin(Y.t * 20), ranglar, (9, 1.6, 4, 7, 1.2, 4)), 0.9), 0.07, 3)
    c = jiyak_(Y, c, "uch", 0.040, jiyak, "#c79a45")
    o.qosh(Y, (250, 210), c, (5, 6))
    koylak(o, g, "#ece4d2", "#8a6a34")
    E = ki.etik(uch=0.030, qator=[0, 0.2, 0.42, 0.5, 0.58, 0.66, 0.76, 0.86, 0.94, 1])
    o.qosh(E, (180, 150), etik_rang(E, "#6a3a22", "#2a1a12", "#c79a45"), (4, 5))
    b = ki.belbog(g, y0=1.055, y1=0.945, qalin=0.016, qator=6, ustun=19, urug=35)
    c = dona(b, tekis(b, belbog), 0.06)
    o.qosh(b, (400, 60), c, (2, 9))
    t = ki.uchi(g, 14, 1.0, 0.34, 0.10, urug=44, qatlam=0.020)
    c = dona(t, tekis(t, belbog), 0.05)
    for m in (0.78, 0.84, 0.90):
        c = ara(c, r("#8a3a2c"), np.exp(-((t.v - m) / 0.012) ** 2))
    o.qosh(t, (50, 130), c, (3, 2))
    S = bk.salla(1.42, qator=9, ustun=29, soni=10, urug=57, old=81.0)
    o.qosh(S, (430, 180), salla_rang(S, salla), (5, 9))
    q = bk.qalpoq(1.775, 0.082, 0.060, uchli=0.5)
    o.qosh(q, (110, 40), dona(q, tekis(q, "#2f5a4a"), 0.06), (2, 6))
    bsh = bk.BoshShakl(o.B)
    s = bk.soqol(bsh, 0.085, qalin=0.015)
    c = dona(s, tekis(s, "#6a625b"), 0.10)
    c = ara(c, r("#a59c92"), zina(0.9, 1.6, shovqin(s.H, s.W, 30, 1.6, 5)) * 0.7)
    o.qosh(s, (160, 90), c, (4, 4))
    o.yig(bosh_n=1300, qol_n=260)
    return o


def qaroqchi(nom="qaroqchi", chopon="#4a3a30", salla="#3d3a3c", romol="#5d2a26", belbog="#6e2b24", ishton="#3a332c", charm="#2f211b"):
    o = Odam(nom, KISHI["qaroqchi"], 1.0)
    o.yuz_c = dict(teri="#bd8a66", soch="#17110e", lab="#8f4d40", koz="#3a2212", qosh=1.35, qizil=0.7, qari=0.25)
    o.kesim = lambda q: (q[:, 1] > 81.0 + (q[:, 2] - 3) * 0.17) | (q[:, 1] < 70.5)
    g = Gavda(qalin=0.004)
    T = ki.tepa_kiyim(g, H=400, W=560, past=0.56, chap=OLD_CHAP, ong=OLD_ONG, urug=23, qator=QATOR_T, ustun=USTUN, burma_kuch=1.4, etak_burma=1.2)
    c = dona(T, tekis(T, chopon), 0.16, 5)
    c = hoshiya(c, T.qirra, 0.016, "#2c211b")
    c = ara(c, r("#2c211b"), zina(0.03, 0.026, T.etakdan) * 0.8)
    o.qosh(T, (540, 370), c, (9, 11))
    Y = ki.yeng(H=240, W=256, urug=27, burma_kuch=1.35)
    c = dona(Y, tekis(Y, chopon), 0.16, 6)
    c = ara(c, r("#5b3a26"), zina(0.115, 0.108, Y.uchidan) * 0.95)  # charm bilaguzuk
    for m in (0.02, 0.055, 0.095):
        c = ara(c, r("#2a1a12"), np.exp(-((Y.uchidan - m) / 0.004) ** 2) * 0.9)
    o.qosh(Y, (240, 210), c, (5, 6))
    I = ki.ishton(urug=15)
    o.qosh(I, (150, 120), dona(I, tekis(I, ishton), 0.12), (3, 5))
    E = ki.etik(urug=25)
    o.qosh(E, (200, 200), etik_rang(E, charm, "#120c09"), (5, 6))
    b = ki.belbog(g, qator=5, ustun=17, urug=37)
    o.qosh(b, (380, 46), dona(b, tekis(b, belbog), 0.10), (2, 9))
    t = ki.uchi(g, -30, 1.01, 0.26, 0.085, urug=46, og=-6, uchli=True)
    o.qosh(t, (44, 100), dona(t, tekis(t, belbog), 0.10), (2, 2))
    qin(o, g)
    koylak(o, g, "#6a5a48", "#3a2c20", (96, 80))
    R = bk.yuz_romol(bk.BoshShakl(o.B))
    c = dona(R, tekis(R, romol), 0.10)
    c = ara(c, r("#a8703a"), np.exp(-((R.v - 0.05) / 0.012) ** 2) * 0.6)
    o.qosh(R, (400, 190), c, (4, 7))
    S = bk.salla(0.86, qator=8, ustun=25, urug=67, soni=7, balandlik=1.05, burilish=0.028)
    o.qosh(S, (400, 160), salla_rang(S, salla, None, 0.09), (5, 9))
    q = bk.qalpoq(1.742, 0.080, 0.045)
    o.qosh(q, (100, 36), dona(q, tekis(q, "#2a2627"), 0.08), (2, 6))
    d = bk.dumcha(150, 0.34, en=0.075, urug=69)
    o.qosh(d, (44, 130), dona(d, tekis(d, salla), 0.09), (3, 2))
    qilich(o)
    o.yig(bosh_n=900, qol_n=300)
    return o


def qoriqchi(nom="qoriqchi", chopon="#7c3128", jiyak="#c08a3a", ishton="#4d4436", charm="#40291c", plastinka="#8d8577", ip="#a03a2c"):
    o = Odam(nom, KISHI["qoriqchi"], 1.0, soqol=0.0030)
    o.yuz_c = dict(teri="#c49069", soch="#17100c", soqol_kuch=0.78, lab="#98523f", koz="#3f2514", qosh=1.2)
    o.kesim = lambda q: q[:, 1] > 81.2 + (q[:, 2] - 3) * 0.14
    g = Gavda(qalin=0.005, elka=1.03)
    T = ki.tepa_kiyim(g, H=400, W=560, past=0.50, chap=OLD_CHAP, ong=OLD_ONG, urug=33, qator=QATOR_T, ustun=USTUN)
    c = dona(T, tekis(T, chopon), 0.10, 5)
    c = jiyak_(T, c, "qirra", 0.024, jiyak, "#3a1a14")
    c = jiyak_(T, c, "etak", 0.030, jiyak, "#3a1a14")
    o.qosh(T, (500, 350), c, (8, 10))
    Y = ki.yeng(H=240, W=256, urug=47)
    c = dona(Y, tekis(Y, chopon), 0.10, 6)
    c = ara(c, r("#4a2f20"), zina(0.150, 0.143, Y.uchidan))
    c = ara(c, r(plastinka), zina(0.135, 0.130, Y.uchidan) * zina(0.018, 0.024, Y.uchidan) * (np.abs(np.sin(Y.a * 5)) > 0.35))
    o.qosh(Y, (220, 200), c, (5, 5))
    koylak(o, g, "#d9ccb2", "#7a5a30", (96, 80))
    # zirh
    ch, on = ((1.5, 40), (1.42, 30), (1.34, 14), (1.2, 4), (0.8, 3)), ((1.5, -40), (1.42, -30), (1.34, -14), (1.2, 2), (0.8, 2))
    z = lambda S, fi: tangacha(None, np.radians(fi) * 0.17, 1.5 - S[..., 1])[1]
    Zr = ki.tepa_kiyim(g, "zirh", H=330, W=520, tepa=1.474, past=0.845, chap=ch, ong=on, urug=39, qavat=0.010, burma_kuch=0.0, etak_burma=0.0, bel_burma=0.0, qoplama=z,
                       qator=np.r_[0, 0.07, 0.15, 0.23, 0.32, 0.43, 0.54, 0.63, 0.70, 0.76, 0.82, 0.90, 0.975, 1], ustun=np.r_[0, 0.05, np.linspace(0.12, 0.88, 15), 0.95, 1])
    c = tangacha(Zr, np.radians(Zr.fi) * 0.17, 1.5 - Zr.y, plastinka, "#3a2a1e", ip)[0]
    c = hoshiya(c, np.minimum(np.minimum(Zr.qirra, Zr.yoqadan), np.maximum(Zr.etakdan - 0.02, 0)), 0.018, "#5a3522", "#2a1810", 0.003)
    o.qosh(Zr, (460, 260), c, (6, 9), 0.7)
    El = ki.yeng("yelkalik", H=120, W=256, urug=49, oxir=0.150, qavat=0.012, burma_kuch=0, radius=((0, 0.068), (0.05, 0.078), (0.12, 0.088), (0.2, 0.094)), qator=np.r_[0.10, 0.25, 0.42, 0.65, 0.88, 0.97])
    c, h = tangacha(El, El.a * 0.075, El.t, plastinka, "#3a2a1e", ip)
    o.qosh(El, (200, 80), hoshiya(c, np.maximum(El.uchidan - 0.006, 0), 0.014, "#5a3522"), (3, 5), 0.6)
    I = ki.ishton(urug=16)
    o.qosh(I, (130, 110), dona(I, tekis(I, ishton), 0.10), (3, 5))
    E = ki.etik(urug=26)
    o.qosh(E, (180, 180), etik_rang(E, charm, "#170f0a", "#8a6a3c"), (4, 6))
    b = ki.belbog(g, y0=1.022, y1=0.978, qalin=0.024, qator=4, ustun=17, charm=True)
    v = np.linspace(-1, 1, b.H)[:, None]
    c = dona(b, tekis(b, "#3a2318"), 0.08)
    k = np.abs(np.mod(b.fi / 18, 1) - 0.5) * 2
    c = ara(c, r("#c9a256"), zina(0.42, 0.36, k) * zina(0.75, 0.65, np.abs(v)))
    o.qosh(b, (300, 28), c, (2, 8), 0.5)
    H = bk.dubulga()
    c = dona(H, tekis(H, "#8f9499"), 0.07)
    c = c * (0.80 + 0.35 * np.abs(np.sin(np.radians(H.f) * 9)) ** 0.6)[..., None]
    c = ara(c, r("#c29a4c"), zina(0.145, 0.135, H.v) + np.exp(-((H.v - 0.74) / 0.02) ** 2) + zina(0.80, 0.84, H.v) * 0.9)
    c = ara(c, r("#5b3a1a"), np.exp(-((H.v - 0.07) / 0.05) ** 2) * (np.abs(np.sin(np.radians(H.f) * 7)) > 0.8) * 0.6)
    o.qosh(H, (260, 130), c, (5, 8), 0.8)
    A = bk.zirh_parda()
    x, y = np.mgrid[0:A.H, 0:A.W]
    k = 0.5 + 0.5 * np.sin(x * 0.9 + np.pi * (np.floor(y / 5) % 2)) * np.sin(y * 1.25)
    c = tekis(A, "#83878b") * (0.62 + 0.55 * k)[..., None]
    c = ara(c, r("#c29a4c"), zina(0.945, 0.96, A.v))
    o.qosh(A, (260, 90), c, (3, 7), 0.8)
    n = tayoq_yoli(o, 1.13, 0.98, 0.0135, "#7b5433", "nayza", (28, 200), qator=3)
    cc = ki.sk.BOSH[ki.sk.IDX["RightHandItem"]]
    vz = lambda P, uv: bk.nuqta_vazn(len(P), RightHandItem=1.0)
    U = bk.naycha("nayza_uchi", [cc + (0, 0, 0.94), cc + (0, 0, 1.08), cc + (0, 0, 1.25)], egri(np.linspace(0, 1, 120), (0, 0.016), (0.25, 0.016), (0.42, 0.030), (1, 0.001)), 120, 32, 6, 5, None, vz, (0.32, 1))
    x = np.linspace(0, 2 * np.pi, U.W)[None] * np.ones((U.H, 1))
    o.qosh(U, (28, 80), ara(dona(U, tekis(U, "#b9bdc1"), 0.05), r("#eef1f3"), np.clip(np.cos(x * 2), 0, 1) * 0.5), (3, 3), 0.3, qurol=True, ao=0)
    B = bk.naycha("popuk", [cc + (0, 0, 0.93), cc + (0, 0, 0.90), cc + (0, 0, 0.80)], egri(np.linspace(0, 1, 60), (0, 0.014), (0.3, 0.030), (0.8, 0.036), (1, 0.010)), 60, 48, 5, 7, None, vz)
    o.qosh(B, (40, 40), dona(B, tekis(B, "#a02c22"), 0.2, 4), None, 0.3, qurol=True, ao=0)
    o.yig(bosh_n=1000, qol_n=240, bosh_joy=(440, 290))
    return o


def ayol(nom="ayol", fon="#8e2338", naqsh=("#1f3f5c", "#e3b04a", "#f0e6d0", "#8e2338"), chopon="#3f6f6a", jiyak="#d9b25c", romol="#dccfb6", romol_jiyak="#b5552f"):
    o = Odam(nom, KISHI["ayol"], 1.03)
    o.masshtab = 0.94
    o.yuz_c = dict(teri="#cfa180", soch="#1b120e", lab="#b4564e", koz="#4f2e17", qosh=0.85, ayol=True, qizil=0.9)
    o.kesim = lambda q: q[:, 1] > 86.0 - np.clip(8 - q[:, 2], 0, 20) * 1.2
    g = Gavda(belsiz=0.40, kokrak=0.85, elka=0.90, keng=1.06, qalin=-0.004)
    q_ = [0, 0.04, 0.085, 0.13, 0.175, 0.22, 0.27, 0.32, 0.37, 0.42, 0.50, 0.60, 0.70, 0.80, 0.90, 0.985, 1]
    T = ki.tepa_kiyim(g, "koylak", H=480, W=600, past=0.05, yopiq=True, urug=43, etak_burma=1.5, bel_burma=0.9, burma_kuch=0.9, qator=q_, ustun=np.linspace(0, 1, 23))
    c = dona(T, silliq(abr(T, np.radians(T.fi) * 0.185, 1.5 - T.y, fon, naqsh, eni=0.1162, boyi=0.19), 0.8, True), 0.05, 3)
    c = jiyak_(T, c, "yoqa", 0.020, jiyak, "#6b1f2c")
    c = jiyak_(T, c, "etak", 0.050, "#1f3f5c", jiyak)
    o.qosh(T, (500, 370), c, (9, 10))
    rd = ((0, 0.058), (0.05, 0.066), (0.12, 0.069), (0.27, 0.066), (0.40, 0.074), (0.55, 0.098))
    Y = ki.yeng(H=240, W=256, urug=53, radius=rd, oxir=0.548, burma_kuch=1.2)
    c = dona(Y, silliq(abr(Y, Y.a * 0.075, Y.t + 0.1, fon, naqsh, eni=0.118, boyi=0.19), 0.8, True), 0.05, 4)
    c = jiyak_(Y, c, "uch", 0.030, "#1f3f5c", jiyak)
    o.qosh(Y, (200, 160), c, (5, 6))
    ch = ((1.50, 46), (1.42, 36), (1.27, 34), (1.0, 30), (0.6, 34), (0.3, 38))
    on = tuple((a, -b) for a, b in ch)
    N_ = ki.tepa_kiyim(g, "nimcha", H=430, W=520, past=0.34, chap=ch, ong=on, urug=59, qavat=0.011, qoplama=lambda S, fi: 0.020 * zina(0.95, 0.75, S[..., 1]), etak_burma=0.9, bel_burma=0.5, burma_kuch=0.6, qatlam_h=0.0,
                       qator=np.r_[0, 0.05, 0.10, 0.155, 0.21, 0.27, 0.34, 0.41, 0.48, 0.56, 0.67, 0.78, 0.89, 0.985, 1], ustun=np.linspace(0, 1, 18))
    c = dona(N_, tekis(N_, chopon), 0.07, 5)
    gl, oz = gul(np.radians(N_.fi) * 0.19, N_.y, 0.075)
    c = ara(ara(c, r(jiyak) * 0.95, gl * 0.75), r("#a23b34"), oz * 0.9)
    c = hoshiya(c, np.minimum(N_.qirra, N_.yoqadan), 0.030, "#7b2430", jiyak)
    c = jiyak_(N_, c, "etak", 0.030, "#7b2430", jiyak)
    o.qosh(N_, (400, 280), c, (8, 9))
    K = ki.yeng("kalta_yeng", H=140, W=256, urug=61, oxir=0.225, radius=tuple((a, b + 0.010) for a, b in rd[:3]) + ((0.27, 0.086),), burma_kuch=0.7, qator=np.r_[0.06, 0.18, 0.32, 0.50, 0.75, 0.96, 1], ustun=10)
    c = dona(K, tekis(K, chopon), 0.07, 5)
    gl, oz = gul(K.a * 0.0716, K.t, 0.075)
    c = ara(ara(c, r(jiyak) * 0.95, gl * 0.75), r("#a23b34"), oz * 0.9)
    o.qosh(K, (200, 100), hoshiya(c, np.maximum(K.uchidan - 0.008, 0), 0.026, "#7b2430", jiyak), (3, 5))
    E = ki.etik(uch=0.024, qonj=0.30, keng=0.052, qator=[0, 0.42, 0.5, 0.58, 0.66, 0.76, 0.86, 0.94, 1], ustun=9)
    o.qosh(E, (150, 130), etik_rang(E, "#8a3427", "#2a1a12", jiyak), (4, 5))
    R = bk.romol()
    c = dona(R, tekis(R, romol), 0.04)
    ch_ = np.minimum((1 - np.abs(R.w)) * 0.30, R.v * 0.5)
    c = hoshiya(c, np.maximum(ch_, 0), 0.016, romol, romol_jiyak, 0.003)
    c = hoshiya(c, np.maximum((1 - R.v) * 0.5 - 0.004, 0), 0.030, romol_jiyak, jiyak, 0.003)
    gl, oz = gul(R.w * 0.42, R.v * 0.62, 0.085, 0.20)
    c = ara(c, r(romol_jiyak), gl * 0.45 * zina(0.25, 0.4, R.v))
    o.qosh(R, (330, 240), c, (7, 9))
    F = bk.romol_oldi()
    o.qosh(F, (200, 90), dona(F, tekis(F, romol), 0.04), (3, 5))
    O = bk.orim()
    c = dona(O, tekis(O, "#241812"), 0.12)
    c = ara(c, r(jiyak), zina(0.90, 0.915, O.v) * zina(0.965, 0.95, O.v))
    o.qosh(O, (40, 200), c, None, 1.3)
    o.yig(bosh_n=1150, qol_n=240, bosh_joy=(440, 300))
    return o


def chol(nom="chol", chopon="#8a7a5e", salla="#dad3c2", belbog="#6d6048", ishton="#5b5140", charm="#4b3324"):
    o = Odam(nom, KISHI["chol"], 1.0, soqol=0.005)
    o.masshtab = 0.97
    o.yuz_c = dict(teri="#cd9c79", soch="#d9d4cb", soqol="#e2ddd3", soqol_kuch=0.95, qosh_rang="#cfc9be", lab="#a0604f", koz="#54361f", qari=1.0, qosh=1.3)
    o.kesim = lambda q: q[:, 1] > 81.0 + (q[:, 2] - 3) * 0.17
    g = Gavda(keng=1.05, elka=0.96, qalin=0.002)
    T = ki.tepa_kiyim(g, H=440, W=560, past=0.26, chap=OLD_CHAP, ong=OLD_ONG, urug=73, qator=QATOR_U, ustun=USTUN, burma_kuch=1.5, etak_burma=1.25)
    c = dona(T, tekis(T, chopon), 0.13, 5)
    c = ara(c, r(chopon) * 0.72, (np.abs(np.mod(T.fi / 6.5, 1) - 0.5) < 0.10) * 0.35)
    c = hoshiya(c, T.qirra, 0.018, "#6a5a42")
    c = ara(c, r("#6b5b45"), zina(0.10, 0.03, T.etakdan) * 0.45)
    o.qosh(T, (540, 410), c, (9, 11))
    Y = ki.yeng(H=240, W=256, urug=77, burma_kuch=1.5, radius=((0, 0.064), (0.05, 0.073), (0.12, 0.080), (0.27, 0.074), (0.40, 0.070), (0.56, 0.070)))
    c = dona(Y, tekis(Y, chopon), 0.13, 6)
    o.qosh(Y, (240, 210), hoshiya(c, np.maximum(Y.uchidan - 0.014, 0), 0.018, "#6a5a42"), (5, 6))
    koylak(o, g, "#ddd3bf", "#9a8a6a")
    E = ki.etik(urug=28, keng=0.058)
    o.qosh(E, (180, 170), etik_rang(E, charm, "#1d130d"), (5, 6))
    I = ki.ishton(urug=18, radius=((0.90, 0.066), (0.75, 0.066), (0.60, 0.052), (0.50, 0.050), (0.44, 0.054), (0.38, 0.050), (0.30, 0.050)))
    o.qosh(I, (120, 100), dona(I, tekis(I, ishton), 0.10), None)
    b = ki.belbog(g, qator=5, ustun=17, urug=79)
    o.qosh(b, (380, 46), dona(b, tekis(b, belbog), 0.10), (2, 9))
    t = ki.uchi(g, -18, 1.0, 0.24, 0.07, urug=81)
    o.qosh(t, (40, 90), dona(t, tekis(t, belbog), 0.10), (2, 2))
    S = bk.salla(0.90, qator=8, ustun=25, urug=83, soni=7)
    o.qosh(S, (400, 160), salla_rang(S, salla), (5, 9))
    q = bk.qalpoq(1.744, 0.080, 0.050)
    o.qosh(q, (100, 36), dona(q, tekis(q, "#7d7360"), 0.08), (2, 6))
    s = bk.soqol(bk.BoshShakl(o.B), 0.215, qalin=0.019, uchli=1.15, qator=10, ustun=13)
    c = dona(s, tekis(s, "#e4dfd6"), 0.05)
    c = ara(c, r("#a9a296"), zina(0.5, 1.6, shovqin(s.H, s.W, 34, 1.5, 5)) * 0.7)
    o.qosh(s, (170, 150), c, (4, 5))
    tayoq_yoli(o, 1.13, 0.36, egri(np.linspace(0, 1, 200), (0, 0.011), (0.7, 0.014), (0.95, 0.018), (1, 0.021)), "#6d4a2d", egik=0.006, qator=8)
    o.yig(bosh_n=1380, qol_n=260)
    return o


HAMMA = {f.__name__: f for f in (karvonboshi, savdogar, qaroqchi, qoriqchi, ayol, chol)}
VARIANT = {  # rang variantlari: xuddi shu shakl, boshqa ranglar
    "savdogar_2": lambda: savdogar("savdogar_2", ("#2b4a6b", "#d9c48c", "#2b4a6b", "#7d5a2c", "#e6dcc0", "#7d5a2c"), "#dbd4c4", "#8a2f2a", "#4a2030", "#4a403a"),
    "qaroqchi_2": lambda: qaroqchi("qaroqchi_2", "#6b5638", "#5a4a3a", "#2f3a3f", "#3a4a3c", "#4a4034", "#3a261c"),
    "qoriqchi_2": lambda: qoriqchi("qoriqchi_2", "#2f4a3c", "#b98a44", "#4a3c30", "#40291c", "#7a5a3c", "#c9a256"),
}
if __name__ == "__main__":  # qahramonlar.py [--hd] [nom ...]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import kliplar
    import yasa
    import odamlar2  # noqa: F401  (ODAMLAR ga qo'shiladi)
    from odamlar import ODAMLAR
    yasa.SINOV = ("/tmp/odam_ish/sinov", kliplar.hammasi()[0])
    os.makedirs(yasa.SINOV[0], exist_ok=True)
    yasa.sifat("hd" if "--hd" in sys.argv else "tel")
    jami = HAMMA | VARIANT | ODAMLAR
    for n in ([a for a in sys.argv[1:] if a[0] != "-"] or list(jami)):
        jami[n]()
