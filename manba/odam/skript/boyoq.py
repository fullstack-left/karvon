"""Bo'yoq: naqshlar va yakuniy "qo'lda bo'yalgan" ko'rinish. Rasm fayli ishlatilmaydi."""
import numpy as np
from scipy import ndimage as nd

from tor import shovqin, zina


def r(hx):
    hx = hx.lstrip("#")
    return np.array([int(hx[i:i + 2], 16) for i in (0, 2, 4)]) / 255


def tekis(T, rang):
    return np.ones((T.H, T.W, 1)) * r(rang)


def ara(a, b, k):
    return a * (1 - k[..., None]) + b * k[..., None]


def dona(T, rang, kuch=0.05, urug=1):
    """Rang yakdil bo'lmasin: katta dog'lar va mayda to'quv."""
    H, W = T.H, T.W
    n = shovqin(H, W, H / 9, W / 9, urug, T.davriy) * kuch * 0.5 + shovqin(H, W, 0.7, 0.7, urug + 1, T.davriy) * kuch * 0.35
    return np.clip(rang * (1 + n[..., None]) * (1 + np.array([0.3, 0, -0.35]) * n[..., None]), 0, 1)


def hoshiya(rang, masofa, en, c1, c2=None, chiz=0.004):
    """Chet jiyagi: masofa metr."""
    k = zina(en + 0.0015, en - 0.0015, masofa)
    rang = ara(rang, r(c1), k)
    if c2:
        for m in (en, en * 0.18):
            rang = ara(rang, r(c2), np.exp(-((masofa - m) / chiz) ** 2))
    return rang


def jiyak(T, rang, qaysi, en, c1, c2, naqsh="romb"):
    """Kashtali chet: qaysi = "qirra", "yoqa", "etak" yoki "uch" (yeng uchi). Ichida zanjir naqsh."""
    m, b = {"qirra": lambda: (T.qirra, T.cv), "yoqa": lambda: (T.yoqadan, T.cu), "etak": lambda: (np.maximum(T.etakdan - 0.022, 0), T.cu),
            "uch": lambda: (np.maximum(T.uchidan - 0.014, 0), T.cu)}[qaysi]()
    rang = hoshiya(rang, m, en, c1, c2, 0.0022)
    q = en * 0.95
    n = np.round(np.median(b.max(1 if qaysi != "qirra" else 0)) / q)
    q = np.median(b.max(1 if qaysi != "qirra" else 0)) / max(n, 1)
    x, y = np.abs(np.mod(b / q, 1) - 0.5) * 2, (m / en - 0.55) / 0.36
    ich = zina(1.0, 0.97, m / en)
    if naqsh == "romb":
        d = x * 0.9 + np.abs(y)
        k = zina(0.95, 0.80, d) * zina(0.40, 0.55, d) + zina(0.28, 0.16, d) + np.exp(-(((1 - x) / 0.16) ** 2 + (y / 0.35) ** 2)) * 0.9
    elif naqsh == "tolqin":
        k = np.exp(-((y - 0.75 * np.cos(np.pi * (1 - x))) / 0.24) ** 2) + np.exp(-(((1 - x) / 0.2) ** 2 + ((y - 0.3) / 0.3) ** 2)) * 0.7
    else:
        k = np.exp(-((y - 0.0) / 0.22) ** 2) * (x > 0.4)
    return ara(rang, r(c2), np.clip(k, 0, 1) * ich * 0.85)


def yollar(x, ranglar, enlar):
    """Yo'l-yo'l mato: x metr (yoki daraja), ranglar va enlar takrorlanadi."""
    c = np.cumsum(enlar)
    t = np.mod(x, c[-1])
    o = np.zeros(x.shape + (3,))
    a = 0
    for q, b in zip(ranglar, c):
        o[(t >= a) & (t < b)] = r(q)
        a = b
    return o


def silliq(im, s, davriy=False):
    return np.stack([nd.gaussian_filter(im[..., k], s, mode=("nearest", "wrap" if davriy else "nearest")) for k in range(3)], 2)


def abr(T, U, V, fon, ranglar, eni=0.17, boyi=0.26, urug=3):
    """Abr (ikat) naqshi: chetlari ip bo'ylab "yugurgan" yirik romb va tomchilar. U, V metr."""
    rg = np.random.default_rng(urug)
    n = 4096
    yug = nd.gaussian_filter1d(rg.normal(size=n), 1.3) * 0.010 + nd.gaussian_filter1d(rg.normal(size=n), 9) * 0.016
    iu = (np.mod(U / eni, 64) / 64 * (n - 1)).astype(int)
    v = V + yug[iu]
    a = np.abs(np.mod(U / eni, 1) - 0.5) * 2         # 0 = o'rta, 1 = chet
    ust = np.floor(U / eni)
    b = np.mod(v / boyi + 0.5 * np.mod(ust, 2), 1)
    d = a * 0.95 + np.abs(b - 0.5) * 2 * 0.95
    o = np.ones(U.shape + (3,)) * r(fon)
    for q, m in zip(ranglar, (0.88, 0.66, 0.44, 0.20)):
        o = ara(o, r(q), zina(m + 0.035, m - 0.035, d))
    d2 = a * 1.5 + (1 - np.abs(b - 0.5) * 2) * 1.6
    o = ara(o, r(ranglar[1]), zina(0.36, 0.30, d2))
    o = ara(o, r(ranglar[0]), zina(0.17, 0.12, d2))
    return o


def gul(U, V, qadam=0.09, k=0.30, urug=0):
    """Ipak matodagi mayda gul naqshi niqobi (sakkiz bargli)."""
    s = np.floor(V / qadam)
    x = np.mod(U / qadam + 0.5 * np.mod(s, 2), 1) - 0.5
    y = np.mod(V / qadam, 1) - 0.5
    d, a = np.hypot(x, y), np.arctan2(y, x)
    return zina(0.02, -0.02, d - k * (0.72 + 0.28 * np.cos(8 * a))), zina(0.02, -0.02, d - k * 0.33)


def qavima(T, masofa, qadam=0.036, chuq=0.0016):
    """Qavilgan chopon: tik chok chiziqlari; balandlik va qorayish qaytaradi."""
    d = np.abs(np.mod(masofa / qadam, 1) - 0.5) * 2 * qadam / 2
    return -chuq * np.exp(-(d / 0.004) ** 2) + chuq * 0.8 * np.sqrt(np.clip(d / (qadam / 2), 0, 1)), np.exp(-(d / 0.0022) ** 2)


def soyala(rang, s):
    """Soya iliq-to'q, yorug' joy iliq-och: bo'yoqdek."""
    s = s[..., None]
    q = rang * np.clip(s, 0, 1) ** (np.array([0.88, 1.02, 1.05]))
    y = np.clip(s - 1, 0, 1)
    return np.clip(q + (np.array([1.0, 0.95, 0.84]) - q) * y * 0.55, 0, 1)
