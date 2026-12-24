#!/usr/bin/env python3
"""Xarita oynasining rasmi: haqiqiy O'rta Osiyo tabiiy xaritasi, o'yin koordinatasiga moslab egilgan.

  python3 scripts/xarita.py [ko'rish.jpg]     (numpy, scipy, numba, pillow; 1 daqiqa)

Tog' tizmalari haqiqiy joyidan olingan (Natural Earth relyef xaritasidan ko'chirib yozilgan tizma chiziqlari,
jamoat mulki). Tog' yuzasi daryo o'yishini hisoblab yasaladi, vohalar o'yin yeridan (yer.bin) olinadi.
Shaharlar o'yinda siljitilgan, shuning uchun har nuqta avval o'yindan haqiqiy kenglik va uzunlikka o'giriladi.
"""
import json
import math
import os
import struct
import sys
import zlib

import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, zoom

ILDIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game")
CHAP, PAST, ONG, TEPA = -3400, -2000, 5000, 2900  # rasm qoplaydigan yer, metr (map_sheet.gd dagi LAND bilan bir xil)
ENI = 4032
BOYI = round(ENI * (TEPA - PAST) / (ONG - CHAP) / 4) * 4
M = (ONG - CHAP) / ENI  # bir nuqta necha metr

# Haqiqiy uzunlik, kenglik
SHAHAR = {
    "samarqand": (66.96, 39.65), "buxoro": (64.42, 39.77), "xiva": (60.36, 41.38), "shahrisabz": (66.83, 39.06),
    "nasaf": (65.79, 38.86), "amul": (63.58, 39.07), "karmana": (65.36, 40.13), "gijduvon": (64.68, 40.10),
    "vobkent": (64.52, 40.03), "hazorasp": (61.07, 41.32), "tuyamoyin": (61.40, 41.15), "urgut": (67.24, 39.40),
    "raboti_malik": (65.15, 40.12), "nurota": (65.69, 40.56), "tuproqqala": (60.82, 41.93), "ayozqala": (61.03, 42.01),
    "temur_darvozasi": (67.72, 40.05), "mirzachol_sardoba": (68.35, 40.50), "chinoz": (68.76, 40.94), "toshkent": (69.24, 41.30),
    "oratepa": (68.99, 39.92), "xojand": (69.62, 40.26), "ohangaron": (69.64, 40.91), "qamchiq": (70.25, 40.98), "oqjar": (70.65, 40.72), "qoqon": (70.94, 40.48),
}
# Tizmalar: balandlik (0..1), kengligi (gradus), nuqtalar
TIZMA = [
    (0.42, 0.10, [(65.87, 40.73), (66.40, 40.77), (66.87, 40.63), (67.33, 40.40), (67.60, 40.23)]),  # Nurota
    (0.36, 0.09, [(65.20, 40.57), (65.73, 40.40), (66.33, 40.27), (67.00, 40.10), (67.33, 39.93)]),  # Oqtov, Qoratov
    (0.24, 0.08, [(64.95, 40.02), (65.45, 39.97), (65.75, 39.86), (65.92, 39.80)]),  # Ziyovuddin, Zirabuloq
    (0.62, 0.10, [(66.48, 39.47), (66.93, 39.34), (67.50, 39.30), (68.30, 39.30), (69.60, 39.32)]),  # Zarafshon tizmasi
    (0.80, 0.11, [(67.67, 39.57), (68.30, 39.70), (69.60, 39.75), (70.60, 39.85), (72.20, 39.80)]),  # Turkiston tizmasi
    (0.44, 0.08, [(67.50, 40.18), (67.70, 40.08)]), (0.46, 0.08, [(67.78, 40.00), (68.05, 39.82), (68.40, 39.72)]),  # Molguzar, orasida darvoza
    (0.60, 0.09, [(69.35, 40.62), (69.85, 40.78), (70.35, 41.00), (70.90, 41.22), (71.60, 41.42)]),  # Qurama
    (0.86, 0.12, [(69.80, 41.35), (70.20, 41.60), (70.80, 41.80), (71.60, 42.00), (72.60, 42.10)]),  # Chotqol
    (0.80, 0.12, [(70.00, 42.00), (70.70, 42.30), (71.80, 42.50)]),  # Piskom, Talas
    (1.00, 0.14, [(69.60, 39.03), (68.50, 38.97), (67.67, 38.72), (67.13, 38.37), (66.75, 38.00), (66.47, 37.70)]),  # Hisor
    (0.66, 0.10, [(67.45, 38.85), (67.00, 38.72), (66.45, 38.32), (65.95, 37.90)]),  # Yakkabog', Boysun
    (0.16, 0.07, [(64.20, 41.63), (64.73, 41.69)]), (0.13, 0.05, [(64.80, 41.38), (65.15, 41.30)]),  # Tomditov
    (0.16, 0.06, [(63.40, 41.20), (64.00, 41.27)]), (0.16, 0.06, [(63.13, 40.97), (63.93, 40.87)]),  # Quljuqtov
    (0.17, 0.07, [(62.93, 42.60), (63.60, 42.70)]), (0.12, 0.06, [(64.90, 42.10), (65.40, 42.08)]),  # Bukantov
    (0.17, 0.05, [(60.80, 42.17), (61.08, 42.10), (61.40, 42.03)]),  # Sulton Uvays
]
SIR_BOSHI = [(72.6, 41.0), (71.8, 40.95), (71.3, 40.85)]
SIR_OXIRI = [(68.3, 42.1), (68.1, 42.6), (67.8, 43.1), (67.2, 43.6)]
AMU_BOSHI = [(67.2, 37.2), (66.4, 37.35), (65.6, 37.6), (65.1, 37.9), (64.4, 38.5)]
AMU_OXIRI = [(60.0, 42.2), (59.5, 42.55), (59.1, 43.0), (58.9, 43.6)]


def silliq(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def shovqin(shakl, olcham, urug, oktava=5, kuch=0.5):
    """Silliq tasodifiy maydon, o'rtacha 0, chayqalishi 1. `olcham`: eng yirik to'lqin, nuqta."""
    rng = np.random.default_rng(urug)
    out = np.zeros(shakl, "f4")
    for o in range(oktava):
        q = max(olcham / 2 ** o, 1.0)
        n = (int(shakl[0] / q) + 4, int(shakl[1] / q) + 4)
        a = rng.normal(size=n).astype("f4")
        y = (np.arange(shakl[0]) / q + rng.random()).astype("f4")
        x = (np.arange(shakl[1]) / q + rng.random()).astype("f4")
        out += kuch ** o * map_coordinates(a, np.meshgrid(y, x, indexing="ij"), order=3, mode="wrap", prefilter=False)
    return (out - out.mean()) / out.std()


def chiziq(nuqta, qadam):
    """Siniq chiziqni silliqlab, mayda nuqtalarga bo'ladi."""
    p = np.array(nuqta, float)
    for _ in range(3):
        a, b = p[:-1], p[1:]
        p = np.concatenate([p[:1], np.stack([a * 0.75 + b * 0.25, a * 0.25 + b * 0.75], 1).reshape(-1, 2), p[-1:]])
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    s = np.arange(0, d[-1], qadam)
    return np.stack([np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], 1)


@njit(cache=True)
def oydir(h, kotar, qattiq, qadam, marta, K, m, bosh_maydon):
    """Tog'ni daryolar o'yadi: suv yig'ilgan sari chuqurroq (Braun va Willett usuli)."""
    n0, n1 = h.shape
    n = n0 * n1
    h = h.copy().ravel()
    u = kotar.ravel()
    qat = qattiq.ravel()
    oqadi = np.empty(n, np.int32)
    uzoq = np.empty(n, np.float32)
    tartib = np.empty(n, np.int32)
    soni = np.empty(n + 1, np.int32)
    bola = np.empty(n, np.int32)
    maydon = np.empty(n, np.float32)
    for _ in range(marta):
        soni[:] = 0
        for i in range(n):
            y, x = divmod(i, n1)
            eng, qayer, d = 0.0, i, 1.0
            if 0 < y < n0 - 1 and 0 < x < n1 - 1:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dy or dx:
                            j = i + dy * n1 + dx
                            l = 1.4142 if dy and dx else 1.0
                            s = (h[i] - h[j]) / l
                            if s > eng:
                                eng, qayer, d = s, j, l
            oqadi[i], uzoq[i] = qayer, d * qadam
            soni[qayer + 1] += 1
        for i in range(n):
            soni[i + 1] += soni[i]
        orin = soni[:-1].copy()
        for i in range(n):
            bola[orin[oqadi[i]]] = i
            orin[oqadi[i]] += 1
        k = 0
        for i in range(n):  # og'zidan boshiga qarab
            if oqadi[i] == i:
                tartib[k] = i
                bosh = k
                k += 1
                while bosh < k:
                    q = tartib[bosh]
                    bosh += 1
                    for c in range(soni[q], soni[q + 1]):
                        if bola[c] != q:
                            tartib[k] = bola[c]
                            k += 1
        maydon[:] = 1.0
        for i in range(n - 1, -1, -1):
            q = tartib[i]
            if oqadi[q] != q:
                maydon[oqadi[q]] += maydon[q]
        for i in range(n):
            q = tartib[i]
            r = oqadi[q]
            h[q] += u[q]
            if r != q:
                a = maydon[q]
                f = K * qat[q] * a ** m * a / (a + bosh_maydon) / uzoq[q]  # tepada jilg'a yo'q, faqat yonbag'ir
                h[q] = (h[q] + f * h[r]) / (1.0 + f)
        for y in range(1, n0 - 1):  # yonbag'ir sekin to'kiladi
            for x in range(1, n1 - 1):
                i = y * n1 + x
                h[i] += 0.10 * ((h[i - 1] + h[i + 1] + h[i - n1] + h[i + n1]) * 0.17 + (h[i - n1 - 1] + h[i - n1 + 1] + h[i + n1 - 1] + h[i + n1 + 1]) * 0.08 - h[i])
    return h.reshape(n0, n1), maydon.reshape(n0, n1)


def main():
    xarita = json.load(open(os.path.join(ILDIZ, "data", "map.json"), encoding="utf-8"))
    joy = {k: xarita["places"][k]["at"] for k in SHAHAR}
    # O'yin metri <-> gradus. Biroz yumshoq, aks holda tog'lar g'ijimlanadi
    oyin = np.array([joy[k] for k in SHAHAR], float) / 1000
    haq = np.array([SHAHAR[k] for k in SHAHAR])
    gradusga = RBFInterpolator(oyin, haq, kernel="thin_plate_spline", smoothing=0.02)
    metrga = RBFInterpolator(haq, oyin, kernel="thin_plate_spline", smoothing=0.02)

    gx, gy = np.linspace(CHAP, ONG, 97), np.linspace(TEPA, PAST, 75)
    G = gradusga(np.stack(np.meshgrid(gx, gy), -1).reshape(-1, 2) / 1000).reshape(75, 97, 2)

    # --- balandlik, kichik to'rda ---
    k_eni, k_boyi = ENI // 3, BOYI // 3
    yy, xx = np.meshgrid(np.linspace(0, 74, k_boyi), np.linspace(0, 96, k_eni), indexing="ij")
    lon = map_coordinates(G[..., 0], [yy, xx], order=3).astype("f4")
    lat = map_coordinates(G[..., 1], [yy, xx], order=3).astype("f4")
    shakl = (k_boyi, k_eni)
    lon += 0.035 * shovqin(shakl, 60, 1, 4)
    lat += 0.030 * shovqin(shakl, 60, 2, 4)
    kotar = np.zeros(shakl, "f4")
    for kuch, keng, nuqta in TIZMA:
        eng = np.full(shakl, 9.0, "f4")
        p = np.array(nuqta)
        for a, b in zip(p[:-1], p[1:]):
            c = math.cos(math.radians(40))
            v = np.array([(b[0] - a[0]) * c, b[1] - a[1]])
            wx, wy = (lon - a[0]) * c, lat - a[1]
            t = np.clip((wx * v[0] + wy * v[1]) / (v @ v), 0, 1)
            eng = np.minimum(eng, np.hypot(wx - t * v[0], wy - t * v[1]))
        kotar = np.maximum(kotar, kuch * np.exp(-(eng / (keng * 1.5)) ** 2))
    kotar[kotar < 0.012] = 0
    tasodif = shovqin(shakl, 40, 3, 5)
    kotar *= np.clip(1 + 0.35 * shovqin(shakl, 90, 4, 3), 0.3, 2)
    qattiq = np.exp(0.55 * shovqin(shakl, 14, 6, 3)).astype("f4")
    h, suv = oydir(kotar * 0.5 * (1 + 0.35 * tasodif) + 0.02 * np.abs(tasodif), kotar * 0.05 * (1 + 0.3 * shovqin(shakl, 9, 8, 2)).astype("f4"), qattiq, 1.0, 130, 0.10, 0.42, 7.0)
    h = h / np.percentile(h, 99.7)
    tog = np.clip(gaussian_filter(kotar, 5) * 5, 0, 1)

    # --- to'liq o'lchamda ---
    S = (BOYI, ENI)
    katta = lambda a: zoom(a, (BOYI / a.shape[0], ENI / a.shape[1]), order=3)[:BOYI, :ENI].astype("f4")
    # Katakli to'rning tik va yotiq izlari yo'qolsin: biroz to'lqinlatib kattalashtiriladi
    egri = [2.6 * katta(shovqin(shakl, 22, u, 3)) + 1.1 * katta(shovqin(shakl, 7, u + 1, 2)) for u in (41, 43)]
    iy, ix = np.meshgrid(np.linspace(0, k_boyi - 1, BOYI), np.linspace(0, k_eni - 1, ENI), indexing="ij")
    h = map_coordinates(h, [iy + egri[0], ix + egri[1]], order=3, mode="nearest").astype("f4")
    tog = np.clip(katta(tog), 0, 1)
    X = np.linspace(CHAP, ONG, ENI, dtype="f4")[None].repeat(BOYI, 0)
    Y = np.linspace(TEPA, PAST, BOYI, dtype="f4")[:, None].repeat(ENI, 1)

    # Daryolar: o'yin ichida o'yindagidek, chetda haqiqiy yo'li bilan davom etadi
    dar = {k: [list(map(float, p)) for p in v] for k, v in xarita["rivers"].items()}
    chet = lambda p: (metrga(np.array(p)) * 1000).tolist()
    amu = chet(AMU_BOSHI) + dar["amudaryo"] + chet(AMU_OXIRI)
    zar = [[5300, -690]] + dar["zarafshon"]
    sir = [p for p in chet(SIR_BOSHI) if p[0] > 4650] + dar["sirdaryo"] + chet(SIR_OXIRI)
    amu = [p for i, p in enumerate(amu) if not (i < 5 and p[1] > -1050)]

    def masofa(nuqta, ilon):
        p = chiziq(nuqta, 3.0)
        d = np.gradient(p, axis=0)
        d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        s = np.arange(len(p)) * 3.0
        p = p + np.stack([-d[:, 1], d[:, 0]], 1) * (ilon * (np.sin(s / 61.0) * 0.6 + np.sin(s / 27.0 + 1.3) * 0.4))[:, None]
        niqob = np.ones(S, bool)
        ix = np.round((p[:, 0] - CHAP) / M).astype(int)
        iy = np.round((TEPA - p[:, 1]) / M).astype(int)
        ok = (ix >= 0) & (ix < ENI) & (iy >= 0) & (iy < BOYI)
        niqob[iy[ok], ix[ok]] = False
        return distance_transform_edt(niqob).astype("f4") * M

    d_amu, d_zar, d_sir = masofa(amu, 12.0), masofa(zar, 7.0), masofa(sir, 14.0)
    toqay = shovqin(S, 90, 7, 5)
    daryo = np.maximum.reduce([silliq(19, 13, d_amu + 3 * toqay), silliq(9.5, 6, d_zar + 1.5 * toqay), silliq(17, 12, d_sir + 3 * toqay)])
    qirgoq = np.maximum.reduce([silliq(34, 17, d_amu + 5 * toqay), silliq(18, 9, d_zar + 2 * toqay), silliq(30, 15, d_sir + 5 * toqay)])

    # Voha: o'yin yeridagi ko'kat, chetda daryo bo'yi
    xom = open(os.path.join(ILDIZ, "data", "yer.bin"), "rb").read()
    x0, y0, q, en, bo = struct.unpack("<5i", xom[12:32])
    b = np.frombuffer(zlib.decompress(xom[32:]), "u1", offset=en * bo * 2).reshape(bo, en, 4)[..., 1].astype("f4") / 255
    ko = map_coordinates(b, [(Y - y0) / q, (X - x0) / q], order=1, cval=0.0)
    ichki = silliq(0, 260, np.minimum.reduce([X - x0, x0 + (en - 1) * q - X, Y - y0, y0 + (bo - 1) * q - Y]))
    tashqi = np.maximum.reduce([silliq(190, 40, d_amu + 55 * toqay), silliq(270, 60, d_zar + 60 * toqay), 0.8 * silliq(240, 60, d_sir + 60 * toqay)])
    voha = lambda k, r: silliq(r, r * 0.35, np.hypot(X - xarita["places"][k]["at"][0], Y - xarita["places"][k]["at"][1]) + 0.25 * r * toqay)
    kokat = np.maximum(tashqi, 0.22 * ko * ichki)  # haqiqiy voha daryo bo'yida, qolgani och dasht
    for shahar, kuch, uzun in [("buxoro", 1, 430), ("vobkent", 1, 330), ("samarqand", 1, 360), ("karmana", 0.9, 330), ("dabusiya", 0.9, 330),
                               ("xiva", 1, 560), ("hazorasp", 0.9, 330), ("shahrisabz", 0.8, 330), ("nasaf", 0.6, 210), ("nurota", 0.5, 120), ("amul", 0.9, 260),
                               ("toshkent", 1, 380), ("chinoz", 0.7, 220), ("ohangaron", 0.8, 200), ("qoqon", 1, 520), ("xojand", 1, 260), ("oratepa", 0.7, 180)]:
        kokat = np.maximum(kokat, kuch * voha(shahar, uzun))
    kokat = np.clip(kokat + 0.10 * toqay * (kokat > 0.3), 0, 1)
    kokat *= 1 - silliq(0.10, 0.3, h) * 0.9

    # --- qum tepalari va mayda relyef ---
    cho_l = np.clip(1 - 2.2 * kokat, 0, 1) * (1 - np.clip(tog * 1.6, 0, 1))
    kop = [((p[0] - CHAP) / M, (TEPA - p[1]) / M) for p in amu]
    garb = Image.new("L", (ENI, BOYI))
    ImageDraw.Draw(garb).polygon([(-99, BOYI + 99), *kop, (-99, -99)], fill=1)  # Amudaryoning Qoraqum tomoni
    qizil = 1 - gaussian_filter(np.asarray(garb).astype("f4"), 12)
    burish = 26 * shovqin(S, 260, 11, 4)
    burchak = math.radians(24)
    along = (X * math.cos(burchak) + Y * math.sin(burchak)) / M + burish
    kuch = np.clip(0.55 + 0.6 * shovqin(S, 320, 12, 3), 0, 1.6)
    barxan = (np.abs(((along / 15.0) % 1.0) - 0.62) * 1.6 + 0.3 * shovqin(S, 12, 13, 2)) * kuch
    mayda = shovqin(S, 24, 14, 5, 0.62)
    yirik = shovqin(S, 420, 15, 4)
    Z = h * 95 + 2.4 * mayda * np.clip(tog * 2, 0, 1) * np.clip(h * 4, 0.1, 1) + barxan * 0.95 * cho_l + 0.30 * mayda + 1.5 * yirik
    Z -= 1.6 * qirgoq

    dy, dx = np.gradient(gaussian_filter(Z, 0.6))
    # Yorug'lik shimoli-g'arbdan, xaritalardagidek
    norm = 1 / np.sqrt(dx * dx + dy * dy + 1)
    nur = (0.50 * -dx * -1 * -1 + 0.50 * -dy * -1 * -1 + 0.72) * norm
    nur = np.clip(0.5 + (nur - 0.72) * 1.15, 0.0, 1.25)
    soya = gaussian_filter(Z, 14) - Z  # chuqurlik biroz to'q
    nur = nur - np.clip(soya * 0.012, -0.05, 0.14)

    # --- rang ---
    C = lambda *c: np.array(c, "f4")
    ara = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
    rang = ara(C(222, 194, 146), C(212, 169, 120), qizil)  # Qoraqum sarg'ish, Qizilqum qizg'ish
    rang = ara(rang, C(205, 184, 134), 0.8 * silliq(200, 900, X + 0.2 * Y + 90 * toqay))  # kunchiqarda quruq dasht
    rang = rang * (1 + 0.035 * yirik + 0.03 * mayda)[..., None]
    taqir = silliq(1.35, 1.9, shovqin(S, 60, 21, 4)) * cho_l
    rang = ara(rang, C(232, 218, 190), 0.75 * taqir)  # sho'rxok va taqir
    etak = np.clip(tog * 1.5, 0, 1) * silliq(0.30, 0.04, h)
    rang = ara(rang, C(178, 168, 110), 0.7 * etak)  # tog' etagi ko'karadi
    rang = ara(rang, C(158, 128, 98), silliq(0.05, 0.28, h + 0.03 * mayda))
    rang = ara(rang, C(176, 158, 138), silliq(0.32, 0.66, h + 0.03 * mayda))
    rang = ara(rang, C(246, 245, 242), silliq(0.66, 0.84, h + 0.035 * mayda))  # qor
    # Dalalar: kichik ola-bula bo'laklar
    rng = np.random.default_rng(31)
    dala = rng.random((BOYI // 7 + 3, ENI // 9 + 3)).astype("f4")
    ola = map_coordinates(dala, [Y / M / 7 + 900 + 0.8 * toqay, X / M / 9 + 900 + 0.8 * mayda], order=0, mode="wrap")
    yashil = ara(C(132, 148, 78), C(96, 122, 62), ola)
    yashil = ara(yashil, C(186, 178, 104), 0.8 * silliq(0.80, 0.86, ola))
    rang = rang + (yashil - rang) * (silliq(0.18, 0.62, kokat) * 0.92)[..., None]
    rang = ara(rang, C(92, 118, 66), 0.55 * silliq(70, 20, np.minimum(d_amu, d_zar * 1.6) + 10 * toqay) * (kokat > 0.1))
    rang = rang * (0.50 + nur)[..., None]
    rang = ara(rang, C(238, 220, 178), 0.55 * qirgoq * (1 - daryo))
    rang = ara(rang, ara(C(74, 128, 146), C(48, 98, 124), silliq(12, 2, np.minimum(d_amu, d_zar * 2))), daryo)
    # Qog'oz tusi: ranglar bir oilada, mayda don siqilishda yo'l-yo'l chiqarmaydi
    rang = rang * C(1.0, 0.985, 0.945) + np.random.default_rng(5).normal(0, 1.6, S)[..., None]
    im = Image.fromarray(np.clip(rang, 0, 255).astype("u1"))
    chiq = os.path.join(ILDIZ, "assets", "ui", "xarita", "yer.webp")
    os.makedirs(os.path.dirname(chiq), exist_ok=True)
    im.save(chiq, quality=90, method=5)
    print("yer.webp", im.size, os.path.getsize(chiq) // 1024, "KB")
    if len(sys.argv) > 1:
        im.resize((ENI // 2, BOYI // 2), Image.LANCZOS).save(sys.argv[1], quality=88)


main()
