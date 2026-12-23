"""Yer materiallari: game/assets/tabiat/yer_rang.webp (rang + balandlik) va yer_relyef.png (egilish, soya, namlik).

  python3 manba/tabiat/yer_rang.py [ko'rish_papkasi]      (numpy, scipy, numba, pillow; ~2 daqiqa)

Har material 4x4 metr, 1024 nuqta, chetlari ulanadi. Avval balandlik yasaladi, rang va soya undan chiqadi.
Qatlamlar tartibi ground.gdshaderinc dagi bilan bir xil.
"""
import os
import sys

import numpy as np
from numba import njit
from PIL import Image
from scipy import fft

from asos import (M, N, aralash, chastota, normal, rang, shovqin, silliq, sochma, soya, tekisla, voronoy, yumshoq)

CHIQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "game", "assets", "tabiat")
SHAMOL = np.array([0.80, 0.60])  # yer.py dagi shamol, rasm o'qlarida (y pastga = janub)


def tolqin(urug, uzunlik, qadam=260, tarqoq=0.30):
    """Shamol to'lqini: Swift-Hohenberg tenglamasi. Tabiiydagidek qatorlar ayriladi va qo'shiladi."""
    fx, fy = chastota()
    k0 = N / (uzunlik * M)
    k = np.hypot(fx, fy) / k0
    yon = np.where(k > 0, np.abs(fx * SHAMOL[0] + fy * SHAMOL[1]) / np.maximum(np.hypot(fx, fy), 1e-9), 1)
    chiziqli = 0.55 - (1 - k * k) ** 2 * 1.6 - tarqoq * 6 * (1 - yon)
    u = np.random.default_rng(urug).standard_normal((N, N)) * 0.2
    dt = 0.35
    for _ in range(qadam):
        s = fft.fft2(u - dt * u ** 3 + dt * 0.25 * u * u, workers=2)
        u = fft.ifft2(s / (1 - dt * np.minimum(chiziqli, 0.55)), workers=2).real
    return u / np.abs(u).max()


def suril(a, dx, dy):
    """Rasmni nuqtama-nuqta suradi (dx, dy maydon)."""
    from scipy.ndimage import map_coordinates

    y, x = np.mgrid[0:N, 0:N].astype(float)
    return map_coordinates(a, [y + dy, x + dx], order=1, mode="grid-wrap")


@njit(cache=True)
def toshlar(h, kim, x, y, r, cho, bur, past):
    """Yarim ko'milgan toshlarni balandlik maydoniga qo'yadi."""
    n = h.shape[0]
    for i in range(len(x)):
        c, s = np.cos(bur[i]), np.sin(bur[i])
        R = int(r[i] * 1.6) + 2
        cx, cy = int(x[i]), int(y[i])
        for dy in range(-R, R + 1):
            for dx in range(-R, R + 1):
                ax, ay = cx + dx - x[i], cy + dy - y[i]
                u, v = (ax * c + ay * s) / (r[i] * cho[i]), (-ax * s + ay * c) / (r[i] / cho[i])
                q = np.abs(u) ** 2.5 + np.abs(v) ** 2.5
                if q < 1:
                    z = past[i] + r[i] * 0.62 * (1 - q) ** 0.45
                    a, b = (cy + dy) % n, (cx + dx) % n
                    if z > h[a, b]:
                        h[a, b] = z
                        kim[a, b] = i


@njit(cache=True)
def maysa(h, t, tus, x, y, bur, uzun, qalin, egri, rangi):
    """O't barglari: ildizdan uchigacha ko'tariladi, balandi ustda."""
    n = h.shape[0]
    for i in range(len(x)):
        px, py, a = x[i], y[i], bur[i]
        qadam = int(uzun[i])
        for k in range(qadam):
            u = k / qadam
            z = 3.0 + uzun[i] * 0.55 * np.sin(u * 1.9)
            w = qalin[i] * (1 - u * u) + 0.4
            c, s = np.cos(a), np.sin(a)
            W = int(w) + 1
            for j in range(-W, W + 1):
                g = abs(j) / w
                if g > 1:
                    continue
                qx, qy = int(px - s * j) % n, int(py + c * j) % n
                zz = z - g * 1.2
                if zz > h[qy, qx]:
                    h[qy, qx] = zz
                    t[qy, qx] = 0.25 + 0.75 * u - 0.15 * g
                    tus[qy, qx] = rangi[i]
            px += c
            py += s
            a += egri[i]


def qum_tolqinli():
    a = tolqin(3, 0.17)
    a = suril(a, 7 * shovqin(5, 2, 9, 1.2), 7 * shovqin(6, 2, 9, 1.2))
    kuch = np.clip(0.82 + 0.16 * shovqin(7, 1, 5), 0.45, 1.15)
    h = (a * 0.5 + 0.5) ** 1.25 * kuch
    # Shamolga qarama-qarshi tomoni tik: cho'qqi shamol bo'ylab suriladi
    h = suril(h, -SHAMOL[0] * 11 * h, -SHAMOL[1] * 11 * h)
    don = shovqin(8, 160, 512, -0.4)
    h = h * 0.013 + 0.0009 * shovqin(9, 12, 60) + 0.00025 * don
    baland = silliq(0.0, 0.014, h)
    r = aralash(rang(184, 130, 84), rang(226, 174, 120), baland * 0.85 + 0.1)
    r = r * (1 + 0.045 * don[..., None]) * (1 + 0.03 * shovqin(10, 6, 40)[..., None])
    qora = silliq(2.3, 3.2, shovqin(11, 180, 512, -0.5))  # og'ir qora donlar chuqurda yig'iladi
    r = aralash(r, rang(110, 76, 54), qora * (1 - baland) * 0.6)
    return h, r, 0.0


def qum_silliq():
    oqma = shovqin(20, 1, 40, 0.6)
    fx, fy = chastota()
    # Shamol bo'ylab cho'zilgan izlar: qum qiyalikdan oqib tushgan
    s = np.exp(-((fx * SHAMOL[0] + fy * SHAMOL[1]) / 3.0) ** 2) * (np.hypot(fx, fy) > 3) / np.maximum(np.hypot(fx, fy), 1) ** 0.8
    iz = fft.ifft2(fft.fft2(np.random.default_rng(21).standard_normal((N, N))) * s).real
    iz /= iz.std()
    don = shovqin(22, 160, 512, -0.4)
    iz = yumshoq(iz, 1.5)
    h = 0.0006 * iz + 0.0022 * oqma + 0.0003 * don
    r = aralash(rang(210, 157, 105), rang(230, 178, 124), silliq(-2.6, 2.6, iz * 0.30 + oqma))
    return h, r * (1 + 0.04 * don[..., None]), 0.0


def dasht():
    """Lyoss: yupqa qatqaloq, uvoq kesaklar, mayda yoriq, u yer-bu yerda kovul va bahorgi maysa."""
    asos = shovqin(30, 3, 90, 0.7)
    uv = sochma(31, 5200, 9)
    r_ = np.random.default_rng(32)
    n = len(uv)
    h = 0.55 * M * 0.01 * asos + 2.0
    kim = np.full((N, N), -1, np.int64)
    kat = np.clip(r_.lognormal(0.95, 0.42, n), 1.2, 9)
    toshlar(h, kim, uv[:, 0], uv[:, 1], kat, r_.uniform(0.8, 1.35, n), r_.uniform(0, 6.3, n),
            1.4 + 0.5 * 0.01 * M * asos[uv[:, 1].astype(int) % N, uv[:, 0].astype(int) % N])
    h /= M
    d, *_ = voronoy(sochma(33, 520, 34) + 0)
    yoriq = np.exp(-(((d[..., 1] - d[..., 0]) + 1.5 * shovqin(34, 20, 200)) / 2.0) ** 2) * silliq(0.4, 1.4, shovqin(35, 3, 12))
    h -= yoriq * 0.002
    don = shovqin(36, 140, 512, -0.3)
    r = aralash(rang(172, 141, 100), rang(206, 178, 134), silliq(-1.8, 1.8, asos + 0.4 * don))
    kesak = kim >= 0
    tusi = r_.uniform(0.86, 1.12, n)
    r = np.where(kesak[..., None], r * tusi[np.maximum(kim, 0)][..., None], r)
    r = aralash(r, rang(120, 92, 62), yoriq * 0.35)
    # Mayda bahorgi maysa tuplari (rang, qiyoq)
    m = 2600
    dog = silliq(0.2, 1.4, shovqin(37, 2, 14))
    nuq = r_.random((m * 6, 2)) * N
    nuq = nuq[r_.random(len(nuq)) < dog[nuq[:, 1].astype(int), nuq[:, 0].astype(int)]][:m]
    k = len(nuq)
    hh, t, tus = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
    maysa(hh, t, tus, nuq[:, 0], nuq[:, 1], r_.uniform(0, 6.3, k), r_.uniform(7, 20, k), r_.uniform(0.5, 1.1, k),
          r_.normal(0, 0.04, k), r_.random(k))
    bor = hh > 0
    o = aralash(rang(112, 110, 52), rang(182, 164, 96), np.clip(t * 0.6 + tus * 0.5, 0, 1))
    r = np.where(bor[..., None], r * 0.25 + o * 0.75, r)
    h = np.where(bor, h + hh / M * 0.25, h)
    return h, r * (1 + 0.035 * don[..., None]), 0.0


def taqir():
    """Qurigan loy: ko'pburchak plitalar, cheti sal qayrilgan, ichida mayda yoriq, usti sho'rdan oqish."""
    nuq = sochma(40, 330, 42)
    d, kim, *_ = voronoy(nuq)
    egri = 5 * shovqin(41, 4, 30)
    y, x = np.mgrid[0:N, 0:N].astype(float)
    dx, dy = suril(d[..., 1] - d[..., 0], egri, 5 * shovqin(42, 4, 30)), None
    chet = dx
    kim = suril(kim.astype(float), np.round(egri), np.round(5 * shovqin(42, 4, 30))).astype(int) % len(nuq)
    eni = 3.6 + 1.3 * shovqin(43, 2, 9)
    yoriq = 1 - silliq(eni * 0.55, eni * 1.15, chet)
    d2, *_ = voronoy(sochma(44, 1500, 20))
    mayda = np.exp(-(((d2[..., 1] - d2[..., 0]) + 1.0 * shovqin(45, 30, 200)) / 1.3) ** 2) * silliq(-0.2, 0.9, shovqin(46, 2, 12))
    r_ = np.random.default_rng(47)
    qalqon = r_.normal(0, 0.0012, len(nuq))[kim]
    don = shovqin(48, 120, 512, -0.2)
    h = 0.010 + qalqon + 0.004 * np.exp(-((chet - 8) / 7) ** 2) - 0.013 * yoriq - 0.0022 * mayda + 0.0006 * shovqin(49, 6, 60) + 0.0002 * don
    tus = r_.normal(0, 1, len(nuq))[kim]
    r = aralash(rang(188, 165, 130), rang(219, 203, 174), silliq(-2, 2, tus * 0.8 + shovqin(50, 3, 30)))
    r = aralash(r, rang(140, 112, 82), mayda * 0.45)
    r = aralash(r, rang(92, 70, 50), yoriq * 0.85)
    shor = silliq(0.8, 2.2, shovqin(51, 5, 50)) * (1 - yoriq)
    r = aralash(r, rang(236, 230, 216), shor * 0.5)
    return h, r * (1 + 0.025 * don[..., None]), 0.12


def shagal():
    """Mayda tosh to'shama: Nurota etagidagi qoramtir, kulrang va qizg'ish bo'laklar."""
    r_ = np.random.default_rng(60)
    asos = shovqin(61, 4, 80, 0.6)
    h = 1.4 * asos + 4
    kim = np.full((N, N), -1, np.int64)
    X, Y, R = [], [], []
    for soni, oraliq, a, b in ((150, 40, 8, 17), (900, 17, 4.5, 8.5), (5200, 7.5, 2, 4.4)):
        p = sochma(62 + soni, soni, oraliq)
        X.append(p[:, 0]), Y.append(p[:, 1]), R.append(r_.uniform(a, b, len(p)))
    X, Y, R = map(np.concatenate, (X, Y, R))
    n = len(X)
    siyrak = silliq(-1.4, 0.4, shovqin(66, 2, 10))[Y.astype(int) % N, X.astype(int) % N] > r_.random(n) * 0.9
    X, Y, R = X[siyrak], Y[siyrak], R[siyrak]
    n = len(X)
    toshlar(h, kim, X, Y, R, r_.uniform(0.78, 1.3, n), r_.uniform(0, 6.3, n), 2.5 - R * 0.10)
    don = shovqin(67, 140, 512, -0.3)
    h = h / M + 0.0002 * don
    r = aralash(rang(170, 137, 98), rang(204, 172, 128), silliq(-1.8, 1.8, asos + 0.4 * don))
    tuslar = np.stack([rang(*c) for c in ((142, 128, 112), (160, 138, 112), (118, 102, 90), (172, 146, 112), (150, 112, 88), (186, 172, 152))])
    tosh = tuslar[r_.integers(0, 6, n)] * r_.uniform(0.85, 1.12, (n, 1))
    r = np.where((kim >= 0)[..., None], tosh[np.maximum(kim, 0)] * (1 + 0.05 * shovqin(68, 60, 300)[..., None]), r)
    return h, r * (1 + 0.03 * don[..., None]), 0.05


def yol():
    """Bosilgan tuproq yo'l: tuya tovoni, ot tuyog'i izlari va mayin chang."""
    r_ = np.random.default_rng(70)
    asos = shovqin(71, 2, 70, 0.9)
    h = 0.0028 * asos
    y, x = np.mgrid[0:N, 0:N].astype(float)
    ezilgan = np.zeros((N, N))
    for p in np.random.default_rng(72).random((420, 2)) * N:
        tuya = r_.random() < 0.55
        a = r_.uniform(0, 6.3)
        dx, dy = (x - p[0] + N / 2) % N - N / 2, (y - p[1] + N / 2) % N - N / 2
        if tuya:
            dx, dy = dx, dy
            u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
            R = 24 * r_.uniform(0.85, 1.1)
            q = np.sqrt((u / R) ** 2 + (v / (R * 0.86)) ** 2)
            ich = 1 - silliq(0.82, 1.04, q)
            ich *= 1 - 0.55 * np.exp(-(v / 1.8) ** 2) * (u > R * 0.25)  # ikki barmoq orasi
        else:
            u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
            R = 15 * r_.uniform(0.85, 1.1)
            q = np.sqrt((u / R) ** 2 + (v / (R * 0.88)) ** 2)
            ich = (1 - silliq(0.85, 1.05, q)) * (1 - 0.6 * (1 - silliq(0.35, 0.6, np.hypot((u + R * 0.35) / R, v / R))))
        rim = np.exp(-((q - 1.16) / 0.13) ** 2)
        chuq = r_.uniform(0.12, 0.62) ** 1.3
        h = h * (1 - 0.6 * ich) + chuq * (0.0040 * rim - 0.0090 * ich)
        ezilgan = np.maximum(ezilgan, ich * chuq)
    h = suril(h, 3 * shovqin(76, 10, 60), 3 * shovqin(77, 10, 60)) + 0.0014 * shovqin(73, 14, 200, 0.2)
    don = shovqin(74, 150, 512, -0.3)
    h += 0.0002 * don
    r = aralash(rang(196, 165, 120), rang(224, 197, 153), silliq(-0.008, 0.007, h + 0.0015 * don))
    r = aralash(r, rang(172, 139, 98), ezilgan * 0.22)
    kesak = silliq(1.9, 2.4, shovqin(75, 50, 160))
    r = aralash(r, rang(158, 126, 88), kesak * 0.6)
    return h + kesak * 0.002, r * (1 + 0.03 * don[..., None]), 0.10


def maydon():
    """Rabot va shahar atrofidagi bosilgan maydon: supurgi izi, somon, kul va mayda go'ng."""
    r_ = np.random.default_rng(100)
    asos = shovqin(101, 2, 60, 0.9)
    fx, fy = chastota()
    k = np.maximum(np.hypot(fx, fy), 1)
    izlar = np.zeros((N, N))
    for i, (a, b) in enumerate(((0.9, 0.43), (-0.35, 0.94), (0.6, -0.8))):  # supurgi yoysimon izlari, uch tomonga
        s = np.exp(-((fx * a + fy * b) / 2.2) ** 2) * (k > 14) * (k < 150) / k ** 0.5
        z = fft.ifft2(fft.fft2(np.random.default_rng(102 + i).standard_normal((N, N))) * s).real
        izlar += z / z.std() * silliq(0.2, 1.0, shovqin(105 + i, 1, 4))
    izlar = suril(izlar, 10 * shovqin(108, 1, 5), 10 * shovqin(109, 1, 5))
    don = shovqin(110, 150, 512, -0.3)
    h = 0.0022 * asos + 0.0007 * izlar + 0.0010 * shovqin(111, 16, 160, 0.3) + 0.0002 * don
    r = aralash(rang(186, 156, 114), rang(216, 188, 145), silliq(-2.2, 2.2, asos + 0.5 * izlar))
    r = aralash(r, rang(140, 116, 88), silliq(1.3, 2.6, shovqin(112, 3, 30)) * 0.45)
    # Somon
    m = 2300
    p = r_.random((m * 4, 2)) * N
    p = p[r_.random(len(p)) < 0.15 + 0.85 * silliq(0.0, 1.6, shovqin(113, 2, 14))[p[:, 1].astype(int), p[:, 0].astype(int)]][:m]
    k = len(p)
    hh, t, tus = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
    maysa(hh, t, tus, p[:, 0], p[:, 1], r_.uniform(0, 6.3, k), r_.uniform(8, 26, k), r_.uniform(0.4, 0.9, k), r_.normal(0, 0.012, k), r_.random(k))
    r = np.where((hh > 0)[..., None], r * 0.2 + aralash(rang(196, 164, 98), rang(238, 214, 152), tus) * 0.8, r)
    h = h + (hh > 0) * 0.0012
    gong = sochma(114, 150, 26)
    hh2, kim = h * M + 1, np.full((N, N), -1, np.int64)
    n = len(gong)
    R = r_.uniform(2.0, 4.6, n)
    toshlar(hh2, kim, gong[:, 0], gong[:, 1], R, r_.uniform(0.9, 1.3, n), r_.uniform(0, 6.3, n), 1 - R * 0.15)
    r = np.where((kim >= 0)[..., None], rang(104, 80, 54) * (1 + 0.1 * don[..., None]), r)
    return (hh2 - 1) / M, r * (1 + 0.03 * don[..., None]), 0.08


def maysazor():
    r_ = np.random.default_rng(80)
    n = 52000
    p = r_.random((n * 2, 2)) * N
    zich = silliq(-1.9, 0.5, shovqin(81, 2, 26, 0.7))
    p = p[r_.random(len(p)) < 0.25 + 0.75 * zich[p[:, 1].astype(int), p[:, 0].astype(int)]][:n]
    n = len(p)
    asos = shovqin(82, 4, 100, 0.6)
    h, t, tus = asos * 0.8, np.full((N, N), -1.0), np.zeros((N, N))
    uzun = r_.uniform(10, 30, n) * (0.6 + 0.6 * zich[p[:, 1].astype(int), p[:, 0].astype(int)])
    maysa(h, t, tus, p[:, 0], p[:, 1], r_.uniform(0, 6.3, n), uzun, r_.uniform(0.7, 1.7, n), r_.normal(0, 0.035, n), r_.random(n))
    don = shovqin(83, 140, 512, -0.3)
    r = aralash(rang(96, 76, 46), rang(134, 108, 68), silliq(-1.5, 1.5, asos))
    past, tepa = rang(82, 90, 40), aralash(rang(152, 158, 72), rang(204, 192, 116), silliq(0.45, 1.0, tus))
    o = past * (1 - np.clip(t, 0, 1)[..., None]) + tepa * np.clip(t, 0, 1)[..., None]
    r = np.where((t > 0)[..., None], o, r)
    # Sebarga va mayda gullar
    gul = sochma(84, 90, 20)
    y, x = np.mgrid[0:N, 0:N]
    for q in gul:
        i, j = int(q[1]), int(q[0])
        for a in range(-2, 3):
            for b in range(-2, 3):
                if a * a + b * b <= 4:
                    r[(i + a) % N, (j + b) % N] = rang(226, 214, 150)
    return h / M * 0.8, r * (1 + 0.03 * don[..., None]), 0.04


def loy():
    """Qirg'oq loyi: suv yalagan mayin to'lqin, nam va quruq dog'lar, mayda shag'al."""
    a = tolqin(90, 0.10, 200, 0.12)
    a = suril(a, 14 * shovqin(91, 1, 6, 1.0), 14 * shovqin(92, 1, 6, 1.0))
    asos = shovqin(93, 2, 60, 0.9)
    kuch = silliq(-0.8, 1.2, shovqin(94, 1, 6))
    h = 0.0035 * a * kuch + 0.004 * asos
    uv = sochma(95, 900, 12)
    r_ = np.random.default_rng(96)
    n = len(uv)
    hh, kim = h * M + 1, np.full((N, N), -1, np.int64)
    R = np.clip(r_.lognormal(0.9, 0.5, n), 1.2, 9)
    toshlar(hh, kim, uv[:, 0], uv[:, 1], R, r_.uniform(0.8, 1.3, n), r_.uniform(0, 6.3, n), 0.4 - R * 0.05 + h[uv[:, 1].astype(int) % N, uv[:, 0].astype(int) % N] * M)
    h = hh / M
    don = shovqin(97, 140, 512, -0.3)
    r = aralash(rang(104, 82, 56), rang(152, 124, 88), silliq(-2, 2, asos + a * kuch * 0.6))
    tus = r_.uniform(0.75, 1.35, n)
    r = np.where((kim >= 0)[..., None], rang(128, 114, 96) * tus[np.maximum(kim, 0)][..., None], r)
    return h, r * (1 + 0.03 * don[..., None]), 0.75


QATLAM = [("qum", qum_tolqinli, 1.0, 0.65), ("silliq", qum_silliq, 1.0, 0.5), ("dasht", dasht, 1.0, 0.22),
          ("taqir", taqir, 1.0, 0.6), ("shagal", shagal, 0.9, 0.35), ("yol", yol, 1.0, 0.4), ("maysa", maysazor, 0.7, 0.25),
          ("loy", loy, 1.0, 0.35), ("maydon", maydon, 1.0, 0.4)]


def main():
    korish = sys.argv[1] if len(sys.argv) > 1 else None
    A, B = [], []
    for nom, yasa, egil, dog in QATLAM:  # dog: shundan yirik (metr) dog'lar tekislanadi
        h, r, nam = yasa()
        ao = soya(h - yumshoq(h, 0.25 * M))
        r = tekisla(np.clip(r, 0, 1), dog)
        r = np.clip(r * (0.45 + 0.55 * ao[..., None]), 0, 1)
        z = tekisla(h, dog)
        past, tepa = np.percentile(z, [0.5, 99.5])
        nx, ny = normal(yumshoq(h, 0.6) * egil)
        A.append(np.dstack([r, np.clip((z - past) / (tepa - past), 0.004, 1)]))
        # Siqilganda eng aniq kanallar A va G: egilish shularda
        B.append(np.dstack([ao, ny * 0.5 + 0.5, np.full((N, N), nam), nx * 0.5 + 0.5]))
        print(f"{nom:8s} relyef {(tepa - past) * 1000:5.1f} mm, o'rtacha rang", (r.mean((0, 1)) * 255).astype(int), flush=True)
        if korish:
            nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
            nur = np.clip((nx * -0.62 + ny * -0.35 + nz * 0.70), 0, 1)[..., None] * 1.05 + 0.25
            Image.fromarray((np.clip((r ** 2.2 * nur) ** (1 / 2.2), 0, 1) * 255).astype("u1")).save(f"{korish}/{nom}.png")
    os.makedirs(CHIQ, exist_ok=True)
    for nom, q, n in (("yer_rang.webp", A, N), ("yer_relyef.png", B, N // 2)):  # egilish ikki baravar mayda: xotira uchun
        rasm = Image.fromarray((np.concatenate(q) * 255 + 0.5).astype("u1"))
        if n != N:
            rasm = Image.merge("RGBA", [k.resize((n, n * len(q)), Image.BOX) for k in rasm.split()])
        rasm.save(f"{CHIQ}/{nom}", quality=90, method=5, exact=True)
        print(nom, os.path.getsize(f"{CHIQ}/{nom}") // 1024, "KB")


main()
