"""Hamma klip shu yerda yig'iladi: (nom, kvaternionlar, hips joyi). "-loop" qo'shimchasini Godot halqa deb tushunadi."""
import os
import pickle
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "/tmp/odam_py"]
import numpy as np
from scipy import ndimage as nd
from scipy.spatial.transform import Rotation as Ro

import skelet as sk
from harakat import *
from tor import egri, zina

KLIP = ["2Sword_Regular_Combo", "1Idle_Loop", "1Walk_Loop", "1Jog_Fwd_Loop", "1Idle_Talking_Loop", "1Hit_Chest", "1Death01", "1Sword_Attack", "2Sword_Block", "2Sword_Regular_C", "2Sword_Regular_A", "1Sword_Idle"]
KESH = "/tmp/odam_ish/manba.pkl"
tau = 2 * np.pi


def ochish(D, gr=7.0, tirsak=0.0):
    """Qo'llarni gavdadan sal uzoqlashtirish (kiyim qalin)."""
    L = mahalliy(D)
    for s, k in (("Left", 1), ("Right", -1)):
        i, o = I[s + "UpperArm"], I[s + "Shoulder"]
        r = Ro.from_euler("z", gr * k, degrees=True).as_matrix()
        # dunyo o'qi bo'ylab: D' = r D
        for k2 in range(len(L)):
            L[k2, i] = D[k2, o].T @ r @ D[k2, o] @ L[k2, i]
    return globalga(L)


def tiklash(D, kokrak=8.0, bosh=11.0):
    """Gavdani tikroq, boshni to'g'riroq qiladi (manba kliplar jangovar, oldinga egilgan). Qo'l yo'nalishi o'zgarmaydi."""
    D = D.copy()
    for k in range(len(D)):
        old = D[k, I["Hips"]] @ sk.R0[I["Hips"]].T @ Z
        yon = np.cross(Y, old * (1, 0, 1))
        yon /= np.linalg.norm(yon)
        for n, a in (("Spine", 0.35 * kokrak), ("Chest", 0.7 * kokrak), ("UpperChest", kokrak), ("Neck", (kokrak + bosh) / 2), ("Head", bosh)):
            D[k, I[n]] = Ro.from_rotvec(-np.radians(a) * yon).as_matrix() @ D[k, I[n]]
    return D


def barmoq(D, chap=0.35, ong=0.35, bosh=0.4):
    """Barmoqlarni yumshoq bukilgan holatga keltiradi."""
    p = Poza().hisob()
    p.musht("Left", chap, bosh)
    p.musht("Right", ong, bosh)
    L = mahalliy(D)
    for s in ("Left", "Right"):
        for n in ("MiddleProximal", "MiddleIntermediate", "ThumbProximal", "ThumbDistal"):
            L[:, I[s + n]] = p.L[I[s + n]]
    return globalga(L)


def tezlik(D, H, fps=30):
    """Yurish tezligi: yerdagi oyoqning orqaga siljishi (m/s)."""
    P = joylar(D, H)
    v = []
    for s, k in (("Left", 1), ("Right", -1)):
        i = I[s + "Toes"]
        l = sk.R0[i].T @ (np.array([0.12 * k, 0.0, 0.12]) - sk.BOSH[i])
        q = P[:, i] + np.einsum("kij,j->ki", D[:, i], l)
        dz = -np.gradient(q[:, 2]) * fps
        m = q[:, 1] < q[:, 1].min() + 0.012
        v.append(np.median(dz[m]))
    return float(np.mean(v))


def oyoq_yigish(D, H, k=0.60):
    """Keng turgan oyoqlarni tabiiyroq yaqinlashtiradi (tovon joyi X bo'yicha qisqaradi)."""
    D = D.copy()
    for f in range(len(D)):
        p = asosdan(D, H, f)
        for s in ("Left", "Right"):
            j = p.P[I[s + "Foot"]] * (k, 1, 0.62) + (0, 0, -0.025)
            tz = p.P[I[s + "LowerLeg"]] - (p.P[I[s + "UpperLeg"]] + p.P[I[s + "Foot"]]) / 2
            old = D[f, I[s + "Foot"]] @ sk.R0[I[s + "Foot"]].T @ Z
            old[1] = 0
            p.oyoq(s, j, tz + (0, 0, 0.05), old)
        D[f] = p.D
    return D, H


def asosdan(D, H, k):
    p = Poza()
    p.L, p.H = mahalliy(D[k:k + 1])[0], H[k].copy()
    return p.hisob()


def yozma(K, f):
    """f(kadr/K) -> Poza; hamma kadrni yig'adi."""
    q = [f(k) for k in range(K)]
    return np.array([p.D for p in q]), np.array([p.H for p in q])


def botmasin(D, H):
    """Oyoq yer ostiga tushgan kadrlarda gavdani ko'taradi (sakrashga tegmaydi)."""
    y = np.minimum(taglik(D, joylar(D, H)).min(1), 0)
    H = H.copy()
    H[:, 1] -= np.minimum(nd.gaussian_filter1d(nd.minimum_filter1d(y, 3), 1.0), y)
    return H


ETAK_MIN = {"Front": (0.98, 0.90), "Side": (0.86, 0.85), "Back": (0.25, 0.10)}
ETAK_OTIR = {"Front": (0.96, 0.80), "Side": (0.92, 0.55), "Back": ("burchak", 90, 91)}
ETAK_JANG = {"Front": (0.97, 0.45, 0.60), "Side": (0.60, 0.60, 0.35), "Back": (1.0, 0.40, 0.35)}
ETAK_YIQ = {"Front": (0.75, 0.6), "Side": (0.55, 0.5), "Back": (0.70, 0.6)}


def minish(K, yur):
    """Tuyada: Root = egar o'rindig'i ustidagi nuqta. yur: tuya qadamidagi chayqalish."""
    def f(k):
        t = tau * k / (K - 1)
        a = yur
        nafas = np.sin(t * (1 if yur else 2)) * (1 - 0.6 * a)
        yon, old = np.sin(t) * a, np.sin(2 * t + 0.6) * a
        p = Poza((0.022 * yon, 0.105 + 0.014 * np.cos(2 * t) * a, 0.016 * old), (-6 + 4.0 * old, 2.5 * yon, -3.5 * yon))
        p.bur("Spine", (5 - 3.0 * old + 0.6 * nafas, -1.5 * yon, 2.4 * yon))
        p.bur("Chest", (4 - 2.0 * old - 0.8 * nafas, -1.0 * yon, 1.8 * yon))
        p.bur("UpperChest", (1 - 1.0 * nafas, 0, 0.8 * yon))
        p.bur("Neck", (2 + 1.5 * old, 0, -0.6 * yon))
        p.bur("Head", (-4 + 1.6 * old, (6 * np.sin(t) if not yur else 2 * yon), -0.8 * yon))
        p.hisob()
        for s, q in (("Left", 1), ("Right", -1)):
            hp = p.P[I[s + "UpperLeg"]]
            tz = 0.012 * np.sin(2 * t + q) * a
            # oyoq egarga yopishgan: joyi Root ga nisbatan deyarli qimirlamaydi
            p.oyoq(s, (q * (0.385), -0.455, 0.175 + tz), (q * 0.55, 0.35, 0.95), (q * 0.42, -0.10, 1))
        k2 = 0.012 * old
        c = p.P[I["UpperChest"]]
        p.qol("Left", (0.080 + 0.01 * yon, 0.310 + k2, 0.295 + k2), (0.75, -0.55, -0.35), kaft=(-0.75, -0.35, -0.25), uch=(-0.50, -0.05, 0.85))
        p.qol("Right", (-0.095 + 0.01 * yon, 0.290 + k2, 0.285 + k2), (-0.75, -0.55, -0.35), kaft=(0.75, -0.35, -0.25), uch=(0.50, -0.05, 0.85))
        p.musht("Left", 0.95, 1.0)
        p.musht("Right", 0.95, 1.0)
        return p
    return yozma(K, f)


def otirish(K=121, gap=False):
    """Chordona. gap: o'ng qo'l bilan gapirib o'tiradi, chap qo'l tizzada."""
    def f(k):
        t = tau * k / (K - 1)
        n = np.sin(2 * t)
        q_ = np.sin(t)
        p = Poza((0.006 * q_, 0.140, -0.02), (-10, 0, 0))
        p.bur("Spine", (13 + 0.8 * n, 1.5 * q_, 0.8 * q_))
        p.bur("Chest", (9 - 0.8 * n, 1.5 * q_, 0))
        p.bur("UpperChest", (3 - 0.9 * n, 0, 0))
        p.bur("Neck", (4, 2 * q_, 0))
        p.bur("Head", (2 + 2 * np.sin(t + 1), 7 * q_, 0) if not gap else (-7 + 3.5 * np.sin(3 * t), 9 * np.sin(t + 0.6), 3 * np.sin(2 * t)))
        p.hisob()
        p.oyoq("Left", (-0.015, 0.098, 0.345), (1.0, 0.18, 0.55), (-0.90, -0.10, 0.42))
        p.oyoq("Right", (0.030, 0.088, 0.225), (-1.0, 0.16, 0.55), (0.90, -0.12, 0.42))
        g = zina(0.2, 0.6, np.sin(t * 1.0 - 0.6))  # qo'llarini olovga tutadi
        a, b = np.array([0.255, 0.285, 0.205]), np.array([0.105, 0.335 + 0.008 * np.sin(4 * t), 0.400])
        for s, q in (("Left", 1), ("Right", -1)):
            m = np.array([q, 1, 1])
            if gap:
                if s == "Left":
                    g = 0.0
                else:
                    e, w = 0.5 - 0.5 * np.cos(2 * t), 0.5 - 0.5 * np.cos(3 * t + 0.5)
                    p.qol(s, (-0.17 - 0.10 * e, 0.37 + 0.09 * w, 0.33 + 0.05 * e), (-0.8, -0.6, -0.4), kaft=(0.45 - 0.2 * e, 0.75, 0.25), uch=(-0.05 - 0.35 * e, 0.25 + 0.2 * w, 1))
                    p.musht(s, 0.16 + 0.12 * w, 0.2)
                    continue
            j = (a * (1 - g) + b * g) * m
            ka = np.array([0, -1, 0.15]) * (1 - g) + np.array([-0.15 * q, -0.75, 0.65]) * g
            u = np.array([0.10 * q, -0.25, 1]) * (1 - g) + np.array([-0.12 * q, 0.35, 1]) * g
            p.qol(s, j, (q * 0.8, -0.35, -0.45), kaft=ka, uch=u)
            p.musht(s, 0.22, 0.3)
        return p
    return yozma(K, f)


def salom(D0, H0, K=75):
    """Qo'l ko'ksida, yengil ta'zim."""
    def f(k):
        s = k / 30
        q, e = zina(0.05, 0.65, s) * zina(2.45, 1.80, s), zina(0.35, 0.95, s) * zina(2.25, 1.55, s)
        p = asosdan(D0, H0, k % len(D0))
        for n, x in (("Hips", 5), ("Spine", 8), ("Chest", 7), ("UpperChest", 3), ("Neck", 3), ("Head", 2)):
            p.bur(n, (x * e, 0, 0))
        p.H[2] -= 0.030 * e
        p.hisob()
        oy = [np.array(sk.fk(D0[k % len(D0)], H0[k % len(D0)])[I[x + "Foot"]]) for x in ("Left", "Right")]
        for x, j, z in (("Left", oy[0], 0.1), ("Right", oy[1], -0.1)):
            old = D0[k % len(D0), I[x + "Foot"]] @ sk.R0[I[x + "Foot"]].T @ Z
            p.oyoq(x, j, (z, 0, 1), old)
        b0 = p.P[I["RightHand"]].copy()
        uc = p.D[I["UpperChest"]] @ sk.R0[I["UpperChest"]].T
        yurak = p.P[I["UpperChest"]] + uc @ np.array([-0.045, -0.040, 0.186])
        yoy = np.array([-0.05, 0.02, 0.13]) * np.sin(np.pi * q)
        j = b0 * (1 - q) + yurak * q + yoy
        L0, D1 = p.L.copy(), p.D.copy()
        p.qol("Right", j, (-0.75, -0.55, -0.05 - 0.2 * (1 - q)), kaft=uc @ np.array([0.10, 0.0, -1.0]), uch=uc @ np.array([1.0, 0.32, 0.12]))
        # boshlanish va tugashda asl pozaga silliq qaytish
        for n in ("RightUpperArm", "RightLowerArm", "RightHand"):
            a, b = Ro.from_matrix(L0[I[n]]), Ro.from_matrix(p.L[I[n]])
            p.L[I[n]] = Slerp([0, 1], Ro.concatenate([a, b]))(zina(0, 0.55, q)).as_matrix()
        p.hisob()
        p.musht("Right", 0.35 * (1 - q) + 0.06 * q, 0.3)
        return p
    return yozma(K, f)


def sotish(D0, H0, K=120):
    """Molni ko'rsatish: chap kaftda mato, o'ng qo'l taklif qiladi."""
    def f(k):
        t = tau * k / (K - 1)
        p = asosdan(D0, H0, int(round(k * (len(D0) - 1) * 2 / (K - 1))) % (len(D0) - 1))
        a = 0.5 - 0.5 * np.cos(t)
        b = 0.5 - 0.5 * np.cos(2 * t)
        p.bur("Spine", (4 * a, -5 * np.sin(t), 0))
        p.bur("Chest", (4 * a, -5 * np.sin(t), 0))
        p.bur("Head", (6 * (1 - a) - 2, 6 * np.sin(t), 4 * np.sin(t)))
        p.hisob()
        o = p.P[I["UpperChest"]]
        c = o + np.array([0.155, -0.175 + 0.025 * a, 0.275 + 0.06 * a])
        p.qol("Left", c, (0.6, -0.9, -0.3), kaft=(-0.10, 1, 0.10), uch=(-0.35, 0.10, 1))
        r = o + np.array([-0.05, -0.10 + 0.05 * b, 0.33]) * (1 - a) + np.array([-0.30, -0.12, 0.36]) * a
        p.qol("Right", r, (-0.8, -0.75, -0.3), kaft=np.array([0.25, -1, 0.1]) * (1 - a) + np.array([0.35, 0.95, 0.35]) * a + np.array([0, 0, 0.6]) * np.sin(np.pi * a), uch=np.array([0.55, -0.05, 1]) * (1 - a) + np.array([-0.35, 0.12, 1]) * a)
        p.musht("Left", 0.14, 0.2)
        p.musht("Right", 0.20 * (1 - a) + 0.08 * a, 0.2)
        return p
    return yozma(K, f)


def gap2(D0, H0, K=151):
    """Tinch gapirish: bir qo'l bel oldida ochilib-yopiladi, ikkinchisi yonda."""
    def f(k):
        t = tau * k / (K - 1)
        p = asosdan(D0, H0, int(round(k * (len(D0) - 1) * 2 / (K - 1))) % (len(D0) - 1))
        a, b, c = 0.5 - 0.5 * np.cos(t), 0.5 - 0.5 * np.cos(2 * t + 0.5), 0.5 - 0.5 * np.cos(3 * t)
        p.bur("Chest", (1.5 * a, 4 * np.sin(t), 0))
        p.bur("UpperChest", (1.0 * b, 3 * np.sin(t), 1.0 * np.sin(2 * t)))
        p.bur("Head", (2.5 * np.sin(3 * t) - 1, -5 * np.sin(t), 3.5 * np.sin(2 * t + 1)))
        p.hisob()
        u = p.P[I["UpperChest"]]
        j = u + np.array([-0.150 - 0.085 * a, -0.205 + 0.085 * b * a + 0.02 * c, 0.285 + 0.055 * a])
        p.qol("Right", j, (-0.75, -0.85, -0.35), kaft=(0.55 - 0.35 * a, 0.55 + 0.35 * a, 0.10), uch=(0.35 - 0.60 * a, 0.12 + 0.15 * b, 1))
        p.musht("Right", 0.26 - 0.16 * a, 0.25)
        return p
    return yozma(K, f)


def tinglash(D0, H0, K=121):
    """Tinglab turish: bosh irg'aydi, gavda sal oldinga, og'irlik oyoqdan oyoqqa."""
    def f(k):
        t = tau * k / (K - 1)
        p = asosdan(D0, H0, int(round(k * (len(D0) - 1) * 2 / (K - 1))) % (len(D0) - 1))
        n = np.exp(-((k - 26) / 6.0) ** 2) + 0.75 * np.exp(-((k - 41) / 6.0) ** 2) + 0.9 * np.exp(-((k - 92) / 7.0) ** 2)
        p.bur("Spine", (2.5, 0, 0.8 * np.sin(t)))
        p.bur("Chest", (1.5, 1.5 * np.sin(t), 0.8 * np.sin(t)))
        p.bur("Neck", (3.5 * n, 0, 1.5 * np.sin(t)))
        p.bur("Head", (7.5 * n - 1.0, 3 * np.sin(t + 0.8), 4.5 + 2.0 * np.sin(t)))
        return p.hisob()
    return yozma(K, f)


def tayoqli(D0, H0, yur):
    """O'ng qo'lda tik tayoq yoki nayza."""
    K = len(D0)

    def f(k):
        t = tau * k / (K - 1)
        p = asosdan(D0, H0, k)
        el = p.P[I["RightUpperArm"]]
        if yur:
            z = 0.26 + 0.10 * np.sin(t + yur)
            j = np.array([el[0] - 0.105, 1.115 + 0.020 * np.cos(t + yur), z])
            u = np.array([0.0, 1, 0.16 * np.sin(t + yur)])
        else:
            j, u = np.array([el[0] - 0.115, 1.155, 0.255]), np.array([0.0, 1, 0.02])
        u /= np.linalg.norm(u)
        # buyum o'qi (HandItem Y) u ga, barmoqlar oldinga-ichkariga
        a = np.array([0.25, 0, 1.0])
        a -= u * (a @ u)
        a /= np.linalg.norm(a)
        kf = np.cross(a, u)  # kaft chapga (ichkariga)
        kf = kf if kf[0] > 0 else -kf
        p.qol("Right", j, (-0.65, -0.9, -0.35), kaft=kf, uch=a)
        p.musht("Right", 1.0, 1.0)
        return p
    return yozma(K, f)


def hammasi():
    if os.path.exists(KESH):
        M = pickle.load(open(KESH, "rb"))
    else:
        M = manba_oqi(KLIP)
        pickle.dump(M, open(KESH, "wb"))
    o, hisob = [], {}

    def qosh(nom, D, H, usul="qobiq", halqa=False, inert=2.0, eslat="", siq=None):
        D, JT = etak(D, H, usul=usul, halqa=halqa, inert=inert, siq=siq)
        L = mahalliy(D)
        oz = sk.R0[0]
        T = np.einsum("ji,kj->ki", oz, H)
        if halqa:
            L[-1], T[-1] = L[0], T[0]
        if halqa:
            for x in JT.values():
                x[-1] = x[0]
        o.append((nom + ("-loop" if halqa else ""), sk.kvat(L), T, JT))
        hisob[nom] = dict(sek=round((len(D) - 1) / 30, 2), halqa=halqa, eslat=eslat)
        return D, H

    def ol(n, qol=0.35, ong=None, gr=2.0, tik=(8, 11)):
        D, H, _ = kochir(M[n])
        D = tiklash(D, *tik)
        return barmoq(ochish(D, gr), qol, qol if ong is None else ong), H

    D0, H0 = ol("1Idle_Loop")
    D0, H0 = yerga(*oyoq_yigish(D0, H0))
    D0, H0 = ulash(D0, H0, 6)
    qosh("turish", D0, H0, halqa=True)
    Dw, Hw = ol("1Walk_Loop", gr=3, tik=(10, 11))
    Dw, Hw = yerga(*ulash(Dw, Hw, 4))
    v = tezlik(Dw, Hw)
    qosh("yurish", Dw, Hw, halqa=True, inert=1.2, eslat=f"{v:.2f} m/s")
    hisob["yurish"]["tezlik"] = v
    Dj, Hj = ol("1Jog_Fwd_Loop", 0.8, gr=4, tik=(18, 13))
    Dj, Hj = ulash(Dj, Hj, 3)
    y = taglik(Dj, joylar(Dj, Hj)).min()
    Hj = Hj - (0, y, 0)
    v = tezlik(Dj, Hj)
    qosh("yugurish", Dj, Hj, ETAK_JANG, halqa=True, eslat=f"{v:.2f} m/s")
    hisob["yugurish"]["tezlik"] = v
    D, H = minish(121, 0.0)
    qosh("minish_turish", D, H, ETAK_MIN, True)
    D, H = minish(61, 1.0)
    qosh("minish_yurish", D, H, ETAK_MIN, True)
    D, H = ol("1Idle_Talking_Loop", 0.25)
    qosh("gaplashish", *ulash(*yerga(*oyoq_yigish(D, H)), 6), halqa=True)
    D, H = sotish(D0, H0)
    qosh("sotish", D, H, halqa=True)
    D, H = otirish()
    qosh("otirish", D, H, ETAK_OTIR, True)
    qosh("gaplashish_2", *gap2(D0, H0), halqa=True)
    qosh("tinglash", *tinglash(D0, H0), halqa=True)
    D, H = otirish(151, True)
    qosh("otirish_gap", D, H, ETAK_OTIR, True)
    D, H = ol("2Sword_Regular_C", 0.5, 1.0)
    qosh("hujum", D, botmasin(D, H), ETAK_JANG)
    D, H = ol("2Sword_Block", 0.6, 1.0)
    qosh("himoya", D, botmasin(D, H), ETAK_JANG)
    D, H = ol("1Hit_Chest", 0.4, tik=(3, 0))
    qosh("zarba", D, botmasin(D, H))
    D, H = ol("1Death01", 0.3)
    H = botmasin(D, H)
    y = zina(0.35, 0.75, np.linspace(0, 1, len(H)))
    H[:, 1] += 0.056 * y  # yotganda kiyim qalinligi
    qosh("yiqilish", D, H, ETAK_YIQ, siq=y)
    D, H = salom(D0, H0)
    qosh("salom", D, H)
    D, H = tayoqli(D0, H0, 0)
    qosh("tayoq_turish", D, H, halqa=True)
    D, H = tayoqli(Dw, Hw, 0.001)
    qosh("tayoq_yurish", D, H, halqa=True, inert=1.2)
    return o, hisob


if __name__ == "__main__":
    o, h = hammasi()
    for k, x in h.items():
        print(k, x)
    pickle.dump((o, h), open("/tmp/odam_ish/klip.pkl", "wb"))
