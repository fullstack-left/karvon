"""0.5.0 kliplari: jangdagi uch belgi, savdogarning uch kayfiyati va yo'ldagi sahnalar. Hammasi qo'lda yozilgan poza.
harakatlar.glb ichiga qo'shiladi (eskilari o'zgarmaydi):  python kliplar2.py <harakatlar.glb>"""
import json
import os
import pickle
import struct
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np

import skelet as sk
from glb import Glb
from harakat import *
from kliplar import ETAK_JANG, ETAK_OTIR, KESH, asosdan, barmoq, ochish, otirish, oyoq_yigish, tiklash, yozma

tau = 2 * np.pi
TIK = 0.095  # to'piq balandligi


def ushla(p, s, j, u, a, qutb):
    """Buyum o'qi u bo'ylab turadigan qilib ushlaydi; a: barmoqlar qaragan tomon."""
    u = np.array(u, float)
    u /= np.linalg.norm(u)
    a = np.array(a, float)
    a -= u * (a @ u)
    a /= np.linalg.norm(a)
    kf = np.cross(a, u) * (1 if s == "Right" else -1)
    p.qol(s, j, qutb, kaft=kf, uch=a)
    p.musht(s, 1.0, 1.0)


def gavda(p, bel=(0, 0, 0), kokrak=(0, 0, 0), bosh=(0, 0, 0)):
    b, c, h = (np.array(q, float) for q in (bel, kokrak, bosh))
    p.bur("Spine", b * 0.6)
    p.bur("Chest", b * 0.4 + c * 0.5)
    p.bur("UpperChest", c * 0.5)
    p.bur("Neck", h * 0.4)
    p.bur("Head", h * 0.6)
    return p.hisob()


def oyoqlar(p, chap, ong, ch_uch=(0.15, -0.15, 1), o_uch=(-0.35, -0.15, 1), tizza=0.5):
    p.oyoq("Left", (chap[0], chap[1] if len(chap) > 2 else TIK, chap[-1]), (0.25, 0.2, tizza + 0.5), ch_uch)
    p.oyoq("Right", (ong[0], ong[1] if len(ong) > 2 else TIK, ong[-1]), (-0.25, 0.2, tizza + 0.5), o_uch)


def tepa(K=37):
    """Qilich bosh ustida: tepadan uradi."""
    def f(k):
        t = tau * k / (K - 1)
        n = np.sin(t)
        p = Poza((0.01, 0.875 + 0.008 * n, -0.05), (-4, -14, 0))
        gavda(p, (-6, 4, 0), (-7 + n, 6, 0), (10, 6, 0))
        oyoqlar(p, (0.15, 0.27), (-0.17, -0.27), o_uch=(-0.7, -0.15, 1))
        ushla(p, "Right", (-0.20 + 0.01 * n, 1.80 + 0.012 * n, -0.02), (0.30, 0.50, -0.95), (0.3, 1, 0.2), (-1.0, 0.1, 0.35))
        p.qol("Left", (0.30, 1.30 + 0.01 * n, 0.42), (0.9, -0.5, -0.2), kaft=(-0.2, -0.3, 1), uch=(-0.2, 1, 0.3))
        p.musht("Left", 0.25, 0.3)
        return p
    return yozma(K, f)


def yon(K=37):
    """Past turib, qilichni yonga ochadi: yondan aylanib o'tadi."""
    def f(k):
        t = tau * k / (K - 1)
        n = np.sin(t)
        p = Poza((-0.15 + 0.03 * n, 0.70 + 0.01 * np.cos(2 * t), 0.0), (12, -16, 0))
        gavda(p, (12, -8, 9), (6, -10, 6), (-16, 26, -10))
        oyoqlar(p, (0.46, 0.05), (-0.48, 0.0), (0.55, -0.15, 1), (-0.75, -0.15, 1), 0.3)
        ushla(p, "Right", (-0.78 + 0.03 * n, 0.86, 0.16), (-0.75, -0.10, 0.66), (-0.5, -0.2, -0.6), (-0.3, -0.6, -0.8))
        p.qol("Left", (0.42 + 0.02 * n, 0.98, 0.30), (0.8, -0.3, -0.6), kaft=(0.1, -1, 0.2), uch=(0.6, 0, 0.8))
        p.musht("Left", 0.35, 0.3)
        return p
    return yozma(K, f)


def chekin(K=37):
    """Orqaga tortiladi: kafti oldinda, qilichi yashirin."""
    def f(k):
        t = tau * k / (K - 1)
        n = np.sin(t)
        p = Poza((0.0, 0.85, -0.24 + 0.02 * n), (-9, 24, 0))
        gavda(p, (-7, 6, 0), (-5, 10, 0), (12, -34, 0))
        oyoqlar(p, (0.13, 0.115, 0.30), (-0.12, -0.36), (0.1, 0.25, 1), (-0.9, -0.15, 0.8))
        ushla(p, "Right", (-0.42, 0.98, -0.42), (-0.15, -0.45, -0.85), (-0.3, -1, 0.2), (-0.8, 0.1, -0.9))
        p.qol("Left", (0.10 + 0.02 * n, 1.36 + 0.02 * n, 0.40), (0.8, -0.7, 0.1), kaft=(0, 0.05, 1), uch=(0.05, 1, 0.12))
        p.musht("Left", 0.05, 0.1)
        return p
    return yozma(K, f)


def tur(D0, H0, k, K):
    return asosdan(D0, H0, int(round(k * (len(D0) - 1) / (K - 1))) % (len(D0) - 1))


def silkish(D0, H0, K=46):
    """Uzoqdan qo'l silkiydi."""
    def f(k):
        t = tau * k / (K - 1)
        p = tur(D0, H0, k, K)
        gavda(p, (0, 0, 3 * np.sin(2 * t)), (-3, 0, 2 * np.sin(2 * t)), (-3, 0, 0))
        x = np.sin(2 * t)
        p.qol("Right", (-0.34 - 0.17 * x, 1.86 - 0.03 * x * x, 0.10), (-1, 0.1, 0.1), kaft=(0, 0.1, 1), uch=(-0.45 * x, 1, 0))
        p.musht("Right", 0.08, 0.1)
        return p
    return yozma(K, f)


def qovush(D0, H0, K=91):
    """Qo'l qovushtirib, bosh chayqaydi: rozi emas."""
    def f(k):
        t = tau * k / (K - 1)
        p = tur(D0, H0, k, K)
        gavda(p, (-3, -4, 0), (-3 + 0.8 * np.sin(2 * t), -5, 0), (3, 9 * np.sin(2 * t) * np.exp(-((k - 34) / 16.0) ** 2) + 6, 3))
        u = p.P[I["UpperChest"]]
        p.qol("Left", u + (-0.150, -0.150, 0.205), (0.9, -0.65, 0.15), kaft=(-0.1, -0.35, -1), uch=(-1, 0.25, 0.0))
        p.qol("Right", u + (0.150, -0.115, 0.245), (-0.9, -0.65, 0.15), kaft=(0.1, -0.35, -1), uch=(1, 0.15, -0.1))
        p.musht("Left", 0.3, 0.2)
        p.musht("Right", 0.3, 0.2)
        return p
    return yozma(K, f)


def oylash(D0, H0, K=121):
    """Soqolini silab o'ylaydi."""
    def f(k):
        t = tau * k / (K - 1)
        s = 0.5 - 0.5 * np.cos(3 * t)
        p = tur(D0, H0, k, K)
        gavda(p, (2, 3, 0), (2, 3 * np.sin(t), 0), (5, 5 * np.sin(t), 5))
        h = p.P[I["Head"]]
        u = p.P[I["UpperChest"]]
        p.qol("Left", u + (-0.10, -0.235, 0.235), (0.9, -0.7, 0.0), kaft=(-0.1, 0.9, -0.5), uch=(-1, 0.1, 0.15))
        p.qol("Right", h + (-0.035, -0.115 - 0.05 * s, 0.185), (-0.75, -0.9, 0.25), kaft=(0.25, 0.1, -1), uch=(0.45, 0.85, -0.1))
        p.musht("Right", 0.55, 0.5)
        p.musht("Left", 0.3, 0.2)
        return p
    return yozma(K, f)


def qol_berish(D0, H0, K=31):
    """Qo'l tashlash: qo'lni ushlab silkitadi."""
    def f(k):
        t = tau * k / (K - 1)
        x = np.sin(2 * t)
        p = tur(D0, H0, k * 2, K * 2)
        gavda(p, (5, 8, 0), (5, 9 + 2 * x, 0), (-5, -9, 2 * np.sin(t)))
        u = p.P[I["UpperChest"]]
        p.qol("Right", u + (0.06, -0.27 + 0.075 * x, 0.50), (-0.7, -0.9, -0.2), kaft=(1, 0.1, 0.1), uch=(0.12, -0.05, 1))
        p.musht("Right", 0.45, 0.3)
        return p
    return yozma(K, f)


def kurash(K=61):
    """Belbog'dan ushlab, yelkama-yelka."""
    def f(k):
        t = tau * k / (K - 1)
        x = np.sin(t)
        p = Poza((0.05 * x, 0.76 + 0.012 * np.sin(2 * t), -0.05), (22, 6 * x, 0))
        gavda(p, (16, 4 * x, 4 * x), (10, 3 * x, 0), (-20, 5 * x, 0))
        oyoqlar(p, (0.30 + 0.02 * x, 0.20), (-0.28, -0.32), (0.4, -0.15, 1), (-0.5, -0.15, 1))
        for s, q in (("Left", 1), ("Right", -1)):
            p.qol(s, (q * 0.17 + 0.05 * x, 0.94 + 0.03 * q * x, 0.52), (q * 1.0, -0.3, -0.2), kaft=(-q * 0.8, 0.5, -0.3), uch=(-q * 0.4, -0.1, 1))
            p.musht(s, 0.9, 0.8)
        return p
    return yozma(K, f)


def holsiz(K=91):
    """Chordona o'tirib, boshi egik: holi yo'q."""
    D, H = otirish(K)

    def f(k):
        t = tau * k / (K - 1)
        n = np.sin(2 * t)
        p = asosdan(D, H, k)
        gavda(p, (15 + 1.2 * n, 0, 3), (12 - 1.2 * n, 0, 3), (24 + 3 * np.sin(t), 4 * np.sin(t), 6))
        for s, q in (("Left", 1), ("Right", -1)):
            p.qol(s, (q * 0.17, 0.20, 0.33), (q * 1.0, 0.2, -0.2), kaft=(0, -1, 0.1), uch=(-q * 0.4, -0.3, 1))
            p.musht(s, 0.35, 0.3)
        return p
    return yozma(K, f)


def qazish(K=46):
    """Tiz cho'kib, qumni ikki qo'llab kovlaydi."""
    def f(k):
        t = tau * k / (K - 1)
        a, b = 0.5 - 0.5 * np.cos(t), np.sin(t)
        p = Poza((0, 0.42 + 0.03 * a, -0.10 - 0.05 * a), (28 - 8 * a, 0, 0))
        gavda(p, (24 - 12 * a, 0, 3 * b), (16 - 6 * a, 0, 0), (-10, 0, 0))
        for s, q in (("Left", 1), ("Right", -1)):
            p.oyoq(s, (q * 0.15, 0.10, -0.42), (q * 0.35, -0.6, 1.0), (q * 0.1, -1, -0.35))
            p.qol(s, (q * 0.13, 0.10 + 0.24 * a, 0.58 - 0.26 * a + 0.05 * b), (q * 1.0, 0.35, -0.2), kaft=(-q * 0.35, 0.3 + 0.7 * a, -0.8), uch=(-q * 0.15, -0.8 + 0.7 * a, 0.7))
            p.musht(s, 0.35, 0.3)
        return p
    return yozma(K, f)


def hammasi2():
    M = pickle.load(open(KESH, "rb"))
    D, H, _ = kochir(M["1Idle_Loop"])
    D0, H0 = yerga(*oyoq_yigish(barmoq(ochish(tiklash(D), 2.0)), H))
    D0, H0 = ulash(D0, H0, 6)
    o = []
    for nom, (D, H), usul in (
            ("tepa", tepa(), ETAK_JANG), ("yon", yon(), ETAK_JANG), ("chekin", chekin(), ETAK_JANG), ("kurash", kurash(), ETAK_JANG),
            ("silkish", silkish(D0, H0), "qobiq"), ("qovush", qovush(D0, H0), "qobiq"), ("oylash", oylash(D0, H0), "qobiq"),
            ("qol_berish", qol_berish(D0, H0), "qobiq"), ("holsiz", holsiz(), ETAK_OTIR), ("qazish", qazish(), ETAK_JANG)):
        D, JT = etak(D, H, usul=usul)
        L = mahalliy(D)
        T = np.einsum("ji,kj->ki", sk.R0[0], H)
        L[-1], T[-1] = L[0], T[0]
        for x in JT.values():
            x[-1] = x[0]
        o.append((nom + "-loop", sk.kvat(L), T, JT))
    return o


def qosh(yol, kliplar):
    """glb ga kliplarni qo'shadi; shu nomdagi eskisi o'rniga yoziladi."""
    b = open(yol, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    g = Glb()
    g.j.update(j)
    yangi = {k[0] for k in kliplar}
    g.j["animations"] = [a for a in g.j["animations"] if a["name"] not in yangi]
    kerak = {a for m in g.j["meshes"] for p in m["primitives"] for a in list(p["attributes"].values()) + [p["indices"]]}
    kerak |= {s["inverseBindMatrices"] for s in g.j["skins"]}
    kerak |= {x for a in g.j["animations"] for s in a["samplers"] for x in (s["input"], s["output"])}
    bin_ = b[28 + n:]
    korlar, g.j["bufferViews"], eski = g.j["bufferViews"], [], g.j["accessors"]
    yx = {}
    g.j["accessors"] = []
    g.b = bytearray()
    kv = {}

    def kor(i):
        if i not in kv:
            v = korlar[i]
            kv[i] = g.kor(bin_[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]], v.get("target"))
        return kv[i]
    for i in sorted(kerak):
        a = dict(eski[i])
        a["bufferView"] = kor(a["bufferView"])
        g.j["accessors"].append(a)
        yx[i] = len(g.j["accessors"]) - 1
    for im in g.j.get("images", []):
        im["bufferView"] = kor(im["bufferView"])
    for m in g.j["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: yx[v] for k, v in p["attributes"].items()}
            p["indices"] = yx[p["indices"]]
    for s in g.j["skins"]:
        s["inverseBindMatrices"] = yx[s["inverseBindMatrices"]]
    for a in g.j["animations"]:
        for s in a["samplers"]:
            s["input"], s["output"] = yx[s["input"]], yx[s["output"]]
    for k in kliplar:
        g.harakat(*k)
    g.saqla(yol)


if __name__ == "__main__":
    qosh(sys.argv[1], hammasi2())
