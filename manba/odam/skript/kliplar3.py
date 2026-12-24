"""Jang kliplari (0.6.0): uch zarba, qalqon, kamon va yuk ko'tarib yurish. Kalit pozalar orasi silliq to'ldiriladi.
harakatlar.glb ichiga qo'shiladi:  python kliplar3.py <harakatlar.glb>"""
import sys

from kliplar2 import *

# bel balandligi va burilishi, umurtqa, ko'krak, bosh, o'ng qo'l joyi, qilich yo'nalishi, chap qo'l joyi
TAYYOR = dict(h=(0, .86, 0), hr=(0, -8, 0), bel=(4, 0, 0), kk=(3, 0, 0), bosh=(-4, 6, 0), o=(-.36, 1.16, .30), u=(.10, .80, .60), c=(.30, 1.10, .34), ch=(.13, .24), og=(-.16, -.22))


def kalit(K, kadrlar, halqa=False):
    """kadrlar: [(vaqt 0..1, {o'zgargan qiymatlar})]; oldingi kalitdan qolgani saqlanadi."""
    T, Q, hozir = [], [], dict(TAYYOR)
    for t, d in kadrlar:
        hozir = {**hozir, **d}
        T.append(t)
        Q.append(dict(hozir))

    def f(k):
        t = k / (K - 1)
        i = max(0, min(len(T) - 2, int(np.searchsorted(T, t, side="right")) - 1))
        s = np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1)
        s = s * s * (3 - 2 * s)
        q = {n: np.array(Q[i][n], float) * (1 - s) + np.array(Q[i + 1][n], float) * s for n in Q[i]}
        p = Poza(tuple(q["h"]), tuple(q["hr"]))
        gavda(p, q["bel"], q["kk"], q["bosh"])
        oyoqlar(p, tuple(q["ch"]), tuple(q["og"]), o_uch=(-0.7, -0.15, 1))
        a = np.array((.35, -.55, .75))
        ushla(p, "Right", q["o"], q["u"], a if abs(np.dot(a, q["u"])) < .9 * np.linalg.norm(q["u"]) else (1, 0, 0), (-1.0, -.35, -.35))
        p.qol("Left", tuple(q["c"]), (0.9, -0.6, -0.2), kaft=(-0.5, -0.1, 0.9), uch=(-0.35, 0.8, 0.3))
        p.musht("Left", .8, .7)
        return p
    return yozma(K, f)


def chop_1():
    """O'ngdan chapga, yuqoridan qiya."""
    return kalit(19, [(0, {}), (.26, dict(h=(-.03, .87, -.06), hr=(0, -26, 0), kk=(-4, -22, 0), bosh=(0, 34, 0), o=(-.56, 1.62, -.06), u=(-.35, .75, -.55), c=(.34, 1.18, .30))),
                      (.48, dict(h=(.02, .82, .12), hr=(4, 10, 0), bel=(9, 6, 0), kk=(8, 12, 0), bosh=(-6, -8, 0), o=(.04, 1.20, .66), u=(.45, .05, .90), ch=(.12, .40))),
                      (.66, dict(hr=(4, 24, 0), kk=(8, 26, 0), bosh=(-4, -30, 0), o=(.42, .92, .36), u=(.90, -.35, .10))), (1, TAYYOR)])


def chop_2():
    """Chapdan o'ngga, bel balandligida."""
    return kalit(19, [(0, {}), (.24, dict(h=(.02, .84, 0), hr=(4, 24, 0), kk=(4, 26, 0), bosh=(-2, -34, 0), o=(.34, 1.16, .30), u=(.80, .25, -.45), c=(.40, 1.00, .10))),
                      (.48, dict(h=(-.02, .81, .12), hr=(4, -8, 0), bel=(8, -6, 0), kk=(6, -10, 0), bosh=(-4, 12, 0), o=(-.14, 1.14, .68), u=(-.30, .05, .95), ch=(.12, .40))),
                      (.66, dict(hr=(2, -26, 0), kk=(2, -26, 0), bosh=(0, 38, 0), o=(-.66, 1.10, .22), u=(-.92, .05, -.25))), (1, TAYYOR)])


def chop_3():
    """Boshdan oshirib, og'ir zarba."""
    return kalit(27, [(0, {}), (.36, dict(h=(0, .89, -.10), hr=(-6, -10, 0), bel=(-8, 0, 0), kk=(-12, -4, 0), bosh=(8, 8, 0), o=(-.14, 1.92, -.10), u=(.05, .35, -.95), c=(.06, 1.80, .02))),
                      (.54, dict(h=(0, .74, .22), hr=(10, 0, 0), bel=(18, 0, 0), kk=(16, 0, 0), bosh=(-20, 0, 0), o=(-.06, .92, .72), u=(.05, -.10, 1.0), c=(.10, .86, .58), ch=(.13, .52), og=(-.15, -.30))),
                      (.74, dict(o=(-.05, .74, .62), u=(.08, -.40, .92))), (1, TAYYOR)])


def qalqon(K=37):
    """Qalqon oldinda, tizzalar bukik."""
    def f(k):
        n = np.sin(tau * k / (K - 1))
        p = Poza((0, .78 + .006 * n, -.02), (6, -30, 0))
        gavda(p, (10, 0, 0), (8, -6, 0), (-12, 34, 0))
        oyoqlar(p, (.17, .30), (-.20, -.24), o_uch=(-0.8, -0.15, 0.9))
        ushla(p, "Right", (-.46, .98 + .006 * n, -.02), (-.25, .85, .45), (.35, -.55, .75), (-1.0, -.35, -.35))
        p.qol("Left", (.10, 1.24 + .008 * n, .46), (.9, -.7, .1), kaft=(-.1, .05, -1), uch=(-1, .25, .15))
        p.musht("Left", 1.0, 1.0)
        return p
    return yozma(K, f)


def otish(K=31):
    """Kamon tortib, qo'yib yuboradi. Chap yelka nishonda."""
    def f(k):
        t = k / (K - 1)
        s = lambda a, b: float(np.clip((t - a) / (b - a), 0, 1)) ** 2 * (3 - 2 * float(np.clip((t - a) / (b - a), 0, 1)))
        kir, tort, otdi, chiq = s(0, .22), s(.22, .55), s(.68, .73), s(.84, 1)
        q = kir * (1 - chiq)
        p = Poza((0, .87, 0), (0, -66 * q, 0))
        gavda(p, (0, 0, 0), (-2, -10 * q, 0), (-2, 70 * q, 0))
        oyoqlar(p, (.10 + .02 * q, .10 + .20 * q), (-.12, -.06 - .20 * q), ch_uch=(.15 - .5 * q, -.15, 1), o_uch=(-.35 - .8 * q, -.15, 1 - .4 * q))
        chap = np.array((.26, 1.02, .22)) * (1 - q) + np.array((.10, 1.47, .74)) * q
        ong0 = np.array((-.26, 1.02, .22)) * (1 - q) + np.array((.05, 1.46, .60)) * q
        ong = ong0 * (1 - tort) + np.array((-.06, 1.50, .06)) * tort
        ong = ong * (1 - otdi) + np.array((-.22, 1.50, -.18)) * otdi
        if chiq > 0:
            ong = ong * (1 - chiq) + np.array((-.26, 1.02, .22)) * chiq
        ushla(p, "Left", tuple(chap), (.0, 1, .02), (-.2, 0, 1), (.9, -.5, -.3))
        p.qol("Right", tuple(ong), (-1, .15, -.5), kaft=(.3, .1, .4), uch=(.2, .2, 1))
        p.musht("Right", .75 * (1 - otdi) + .2, .6)
        return p
    return yozma(K, f)


def yukli(K=25):
    """Yelkasida qop bilan qochadi: gavda bukik, ikki qo'l qopda."""
    def f(k):
        t = tau * k / (K - 1)
        n = np.sin(t)
        p = Poza((0, .80 + .03 * np.cos(2 * t), 0), (14, 4 * n, 0))
        gavda(p, (12, 0, 2 * n), (12, -3 * n, 0), (-16, 0, 0))
        for s, q, a in (("Left", 1, t), ("Right", -1, t + np.pi)):
            z, y = .34 * np.cos(a), max(0.0, -np.sin(a)) * .24
            p.oyoq(s, (q * .10, TIK + y, z - .02), (q * .2, .2, 1.4), (q * .12, -.1 - y * 1.8, 1))
        p.qol("Right", (-.30, 1.42, .16), (-1, -.4, .2), kaft=(.2, .3, -1), uch=(.6, .7, -.3))
        p.qol("Left", (.30, 1.40, .18), (1, -.4, .2), kaft=(-.2, .3, -1), uch=(-.6, .7, -.3))
        for s in ("Left", "Right"):
            p.musht(s, .7, .5)
        return p
    return yozma(K, f)


def hammasi3():
    o = []
    for nom, (D, H), halqa in (("chop_1", chop_1(), 0), ("chop_2", chop_2(), 0), ("chop_3", chop_3(), 0), ("otish", otish(), 0), ("qalqon", qalqon(), 1), ("yukli", yukli(), 1)):
        D, JT = etak(D, H, usul=ETAK_JANG)
        L = mahalliy(D)
        T = np.einsum("ji,kj->ki", sk.R0[0], H)
        if halqa:
            L[-1], T[-1] = L[0], T[0]
            for x in JT.values():
                x[-1] = x[0]
        o.append((nom + ("-loop" if halqa else ""), sk.kvat(L), T, JT))
    return o


if __name__ == "__main__":
    qosh(sys.argv[1], hammasi3())
