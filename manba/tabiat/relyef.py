"""yer.bin dan rasm uchun ikki xarita: game/assets/tabiat/yer_shakl.png va yer_tur.png (har 4 metrda bitta nuqta).

  python3 manba/tabiat/relyef.py     yer.bin o'zgarsa, qayta ishga tushir (numpy, scipy, pillow)

Balandlik yer.bin dan o'qiladi va o'zgartirilmaydi. Bu yerda faqat ko'rinish uchun kerak narsa bor:
yer_shakl: R, G qiyalik (sharqqa, janubga), B barxan qirrasi (shamol tomoni 0, qirra 0.5, orqasi 1),
           A yo'l o'rtasidan masofa, chap va o'ng ishorasi bilan (0.5 o'rtasi, 16 birlik = 1 metr)
yer_tur:   R ko'kat, G yer turi (0 taqir, 0.5 oddiy, 1 shag'al), B yo'l (1) yoki qirg'oq (0), A tepa (1) yoki chuqur (0)
oqim.png:  daryo oqimi yo'nalishi (R sharqqa, G janubga), har 32 metrda
"""
import json
import os
import struct
import sys
import zlib

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

ILDIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "game")
CHIQ = os.path.join(ILDIZ, "assets", "tabiat")
SHAMOL = (0.80, -0.60)  # scripts/yer.py dagi bilan bir xil


def silliq(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


xom = open(os.path.join(ILDIZ, "data", "yer.bin"), "rb").read()
x0, y0, qadam, eni, boyi = struct.unpack("<5i", xom[12:32])
xom = zlib.decompress(xom[32:])
n = eni * boyi
h = np.frombuffer(xom[:n * 2], "<f2").reshape(boyi, eni).astype(float)
belgi = np.frombuffer(xom[n * 2:], "u1").reshape(boyi, eni, 4) / 255.0
X, Y = np.meshgrid(x0 + np.arange(eni) * float(qadam), y0 + np.arange(boyi) * float(qadam))
m = json.load(open(os.path.join(ILDIZ, "data", "map.json"), encoding="utf-8"))


def shovqin(olcham, urug, a=X, b=Y):
    """scripts/yer.py dagi Perlin shovqini: yo'l va qirralar xuddi o'sha joydan o'tishi kerak."""
    u, v = a / olcham + 1000, b / olcham + 1000
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    f, g = u - i, v - j
    burchak = np.random.default_rng(urug).random((256, 256)) * 2 * np.pi

    def nur(di, dj):
        q = burchak[(j + dj) % 256, (i + di) % 256]
        return np.cos(q) * (f - di) + np.sin(q) * (g - dj)

    s = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    past = nur(0, 0) * (1 - s(f)) + nur(1, 0) * s(f)
    tepa = nur(0, 1) * (1 - s(f)) + nur(1, 1) * s(f)
    return (past * (1 - s(g)) + tepa * s(g)) * 1.5


# Yo'l: o'ng va chap tomoni ishorasi bilan, shunda g'ildirak izi 4 metrlik to'rda ham aniq chiqadi
EX, EY = X + 9 * shovqin(130, 1), Y + 9 * shovqin(130, 2)
joy = {k: v["at"] for k, v in m["places"].items()}
yol, ishora = np.full(X.shape, 1e9), np.ones(X.shape)
for r in m["roads"].values():
    chiziq = [joy[p] if isinstance(p, str) else p for p in r["via"]]
    for (ax, ay), (bx, by) in zip(chiziq, chiziq[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((EX - ax) * dx + (EY - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(EX - ax - t * dx, EY - ay - t * dy)
        yaqin = d < yol
        yol = np.where(yaqin, d, yol)
        ishora = np.where(yaqin, np.sign((EX - ax) * dy - (EY - ay) * dx), ishora)

# Barxan qirrasi: yer.py dagi asosiy to'lqin (96 m) fazasidan
UZUN = 96
faza = X * SHAMOL[0] + Y * SHAMOL[1] + UZUN * 0.9 * shovqin(UZUN * 2.6, 10)
gy, gx = np.gradient(faza, qadam)
t = (faza / UZUN) % 1.0
metr = (t - 0.68) * UZUN / np.maximum(np.hypot(gx, gy), 0.35)  # qirragacha, orqa tomonda musbat
qirra = np.clip(0.5 + metr / 16.0, 0, 1)
qirra = np.where(metr > 8, 1 - silliq(0.80, 1.0, t), qirra)
qirra = np.where((metr < -8) & (t < 0.1), 0.0, qirra)

# Qiyalik. Qirra yonida har tomon o'z qiyaligini saqlaydi (o'rtachasi olinmaydi), shader ularni qirrada ulaydi
hy, hx = np.gradient(h, qadam)
hx, hy = gaussian_filter(hx, 0.7), gaussian_filter(hy, 0.7)

kokat, tepa = belgi[..., 1], belgi[..., 3]
qiya = np.hypot(hx, hy)
past = gaussian_filter(h, 14) - h
# Taqir: qumtepalar orasidagi tekis chuqurlar. Shag'al: Qarnob adirlari va tepalarning shamol yalagan boshi
quruq = 1 - silliq(0.25, 0.45, kokat)
taqir = silliq(0.35, 1.6, past) * (1 - silliq(0.05, 0.12, qiya)) * silliq(-0.05, 0.22, shovqin(330, 60) + 0.25 * shovqin(60, 61))
qarnob = silliq(0.04, 0.10, kokat) * quruq
shagal = silliq(0.02, 0.30, shovqin(210, 62) + 0.3 * shovqin(48, 63) - 0.12 + 0.35 * (tepa - 0.5)) * qarnob
chet = 1 - silliq(0, 14, np.where(belgi[..., 2] > 0, 14 * (1 - belgi[..., 2]), 99))
daryo_yoni = silliq(0.35, 0.8, belgi[..., 2]) * silliq(-0.1, 0.25, shovqin(90, 64))  # keng shag'alli qirg'oq
tog = silliq(9, 15, h) * silliq(1840, 1960, X)  # tog' faqat kunchiqarda: tepalari tosh, shader shundan biladi
turi = 0.5 - 0.5 * taqir * quruq * (1 - tog) + 0.5 * np.maximum(np.maximum(shagal * quruq * (1 - taqir), daryo_yoni), tog)

yol_kuch = belgi[..., 0] * (1 - belgi[..., 2])  # yo'l va joylar atrofidagi bosilgan yer
B = np.where(yol_kuch > belgi[..., 2], 0.5 + 0.5 * yol_kuch, 0.5 - 0.5 * belgi[..., 2])


def yoz(nom, *kanal):
    q = np.stack([np.clip(k, 0, 1) for k in kanal], -1)
    Image.fromarray((q * 255 + 0.5).astype("u1")).save(f"{CHIQ}/{nom}.png", optimize=True)
    print(nom, q.shape, os.path.getsize(f"{CHIQ}/{nom}.png") // 1024, "KB")


os.makedirs(CHIQ, exist_ok=True)
# Janub +z: shuning uchun shimolga qiyalik ishorasi almashadi
yoz("yer_shakl", hx / 1.6 + 0.5, -hy / 1.6 + 0.5, qirra, 0.5 + np.clip(yol, 0, 7.9) * ishora / 16.0)
yoz("yer_tur", kokat, turi, B, tepa)

# Daryo oqimi
k = 8
ox, oy, og = (np.zeros(((boyi + k - 1) // k, (eni + k - 1) // k)) for _ in range(3))
qx, qy = X[::k, ::k], Y[::k, ::k]
eng = np.full(qx.shape, 1e9)
for chiziq in m["rivers"].values():
    for (ax, ay), (bx, by) in zip(chiziq, chiziq[1:]):
        dx, dy = bx - ax, by - ay
        L = np.hypot(dx, dy)
        t = np.clip(((qx - ax) * dx + (qy - ay) * dy) / (L * L), 0, 1)
        w = 1 / (1 + np.hypot(qx - ax - t * dx, qy - ay - t * dy)) ** 3
        ox += w * dx / L
        oy += w * dy / L
L = np.hypot(ox, oy) + 1e-12
yoz("oqim", ox / L * 0.5 + 0.5, -oy / L * 0.5 + 0.5, np.zeros(ox.shape))
if len(sys.argv) > 1:
    nur = np.clip(0.75 + 1.3 * -(hx * -0.7 + hy * 0.5), 0.2, 1.4)
    c = np.stack([nur * (1 - 0.5 * (turi < 0.3)), nur * (1 - 0.4 * (turi > 0.7)), nur * (1 - 0.7 * (yol < 4))], -1)
    Image.fromarray((np.clip(c, 0, 1.2) / 1.2 * 255).astype("u1")[::-1]).save(sys.argv[1])
