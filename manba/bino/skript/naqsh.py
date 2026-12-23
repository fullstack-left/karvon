"""naqsh.png: bitta umumiy naqsh varag'i, 512x1024. Hammasi shu yerda chiziladi (rasm olinmagan).

Har naqsh butun kenglikdagi yo'l: U bo'yicha cheksiz takrorlanadi, V bo'yicha yo'l ichida qoladi.
  python3 naqsh.py chiqish.png   ->  naqsh.png va naqsh.json (yo'llar joyi, o'rtacha rangi)
"""
import json
import sys

import numpy as np
from PIL import Image

W, H, K, PAD = 512, 1024, 4, 4
rng = np.random.default_rng(1449)
# nom, balandlik (px), bir balandlikka to'g'ri keladigan eni (1 = kvadrat katak), kataklar soni
YOL = [("yulduz", 128, 4), ("girih", 128, 4), ("bannoi", 128, 4), ("gisht", 128, 4), ("paxsa", 128, 4),
       ("bezak", 64, 8), ("toquv", 64, 8), ("eshik", 128, 4), ("ikat", 64, 8), ("kigiz", 64, 8)]


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def shovqin(h, w, nx, ny, seed):
    """Chetlari ulanadigan yumshoq shovqin 0..1."""
    r = np.random.default_rng(seed)
    g = r.random((ny, nx))
    y, x = np.mgrid[0:h, 0:w]
    fx, fy = x / w * nx, y / h * ny
    i, j = fx.astype(int), fy.astype(int)
    a, b = fx - i, fy - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    g00, g10 = g[j % ny, i % nx], g[j % ny, (i + 1) % nx]
    g01, g11 = g[(j + 1) % ny, i % nx], g[(j + 1) % ny, (i + 1) % nx]
    return (g00 * (1 - a) + g10 * a) * (1 - b) + (g01 * (1 - a) + g11 * a) * b


def fbm(h, w, nx, ny, seed, o=4):
    s, k = 0, 0
    for i in range(o):
        s = s + shovqin(h, w, nx * 2 ** i, ny * 2 ** i, seed + i) * 0.5 ** i
        k += 0.5 ** i
    return s / k


def koord(h, w, n):
    """Har katakda -0.5..0.5 va katak raqami."""
    y, x = np.mgrid[0:h, 0:w]
    u, v = (x + 0.5) / w * n, 1 - (y + 0.5) / h
    return u % 1 - 0.5, v - 0.5, np.floor(u).astype(int)


def qoy(im, mask, c):
    im[mask] = c


def yulduz8(x, y):
    a, b = np.abs(x), np.abs(y)
    return np.minimum(np.maximum(a, b), (a + b) * 0.70711)


def tish(x, y, n, R, r):
    """n uchli yulduz: 1 dan kichik bo'lsa ichida."""
    t = np.arctan2(y, x) % (2 * np.pi / n)
    t = np.minimum(t, 2 * np.pi / n - t)
    d = np.hypot(x, y)
    px, py = d * np.cos(t), d * np.sin(t)
    vx, vy = r * np.cos(np.pi / n), r * np.sin(np.pi / n)
    # uch (R,0) dan chuqurlik (vx,vy) gacha chiziq
    nx, ny = vy, R - vx
    return (px * nx + py * ny) / (R * nx)


def ch_yulduz(h, w, n):
    x, y, i = koord(h, w, n)
    im = np.empty((h, w, 3))
    im[:] = rgb("1f8f96")
    d = yulduz8(x, y)
    c = np.minimum(np.abs(x), np.abs(y)) + 0.0
    # xoch ichidagi oq gul
    xx, yy = (x + 1) % 1 - 0.5, (y + 1) % 1 - 0.5
    e = np.abs(xx) + np.abs(yy)
    qoy(im, e < 0.17, rgb("e9dfc4"))
    qoy(im, e < 0.125, rgb("17357f"))
    qoy(im, e < 0.05, rgb("d8a94a"))
    qoy(im, d < 0.352, rgb("efe5cb"))
    qoy(im, d < 0.322, rgb("16337c"))
    t = tish(x, y, 8, 0.27, 0.13)
    qoy(im, t < 1, rgb("2ba3a6"))
    qoy(im, t < 0.62, rgb("efe5cb"))
    qoy(im, np.hypot(x, y) < 0.055, rgb("c98f35"))
    qoy(im, (np.minimum(0.5 - np.abs(x), 0.5 - np.abs(y)) < 0.012) & (c > 0.352), rgb("efe5cb"))
    im *= (0.86 + 0.26 * fbm(h, w, 32, 8, 5, 2))[..., None]
    return im


def ch_girih(h, w, n):
    """Peshtoq uchun yirik yulduz: g'isht zaminda ko'k va feruza."""
    x, y, i = koord(h, w, n)
    im = np.empty((h, w, 3))
    im[:] = rgb("cda873")
    v = 1 - np.mgrid[0:h, 0:w][0] / h
    im *= (0.93 + 0.12 * (np.floor(v * 24) % 2))[..., None]
    oq, kok, fer = rgb("efe4c8"), rgb("17377f"), rgb("1f9aa0")
    xx, yy = (x + 1) % 1 - 0.5, (y + 1) % 1 - 0.5
    for X, Y, R in ((x, y, 0.46), (xx, yy, 0.235)):
        t = tish(X, Y, 10 if R > 0.3 else 8, R, R * 0.68)
        qoy(im, t < 1.0, oq)
        qoy(im, t < 0.93, fer)
        t = tish(X, Y, 10 if R > 0.3 else 8, R * 0.70, R * 0.40)
        qoy(im, t < 1.0, oq)
        qoy(im, t < 0.90, kok)
        t = tish(X, Y, 10 if R > 0.3 else 8, R * 0.33, R * 0.17)
        qoy(im, t < 1.0, oq)
        qoy(im, t < 0.6, rgb("cf9a3f"))
    # yulduzlarni bog'lovchi chiziq
    l = np.minimum(np.abs(np.abs(x) - 0.5), np.abs(np.abs(y) - 0.5))
    qoy(im, (l < 0.012) & (np.hypot(xx, yy) > 0.24), kok)
    im *= (0.88 + 0.22 * fbm(h, w, 32, 8, 15, 2))[..., None]
    return im


def ch_bannoi(h, w, n):
    """Bannoi: g'isht orasiga terilgan sirli g'ishtchalar, zinapoyali romb."""
    g = 24
    x, y, i = koord(h, w, n)
    a, b = np.floor((x + 0.5) * g).astype(int), np.floor((y + 0.5) * g).astype(int)
    p, q = np.abs(a - g // 2), np.abs(b - g // 2)
    e = p + q
    c = np.zeros((h, w), int)
    c[(e == 12) | (e == 0) | (e == g)] = 1
    c[(e == 11) | (e == 13)] = 2
    c[(e == 7)] = 2
    c[((p == 0) & (q <= 4)) | ((q == 0) & (p <= 4))] = 1
    c[(p == 2) & (q == 2)] = 2
    p2, q2 = np.minimum(a, g - a), np.minimum(b, g - b)
    c[((p2 == 0) & (q2 <= 4)) | ((q2 == 0) & (p2 <= 4))] = 1
    c[(p2 + q2 == 7)] = 2
    ton = rng.random((g, g * n))
    j = ton[b, a + i * g]
    im = rgb("cfae7c") * (0.90 + 0.16 * j)[..., None]
    qoy(im, c == 1, rgb("209aa0"))
    qoy(im, c == 2, rgb("1c3f8c"))
    im[c > 0] *= (0.85 + 0.3 * j[c > 0])[..., None]
    fx, fy = ((x + 0.5) * g) % 1, ((y + 0.5) * g) % 1
    chok = (fx < 0.09) | (fy < 0.14)
    im[chok] *= 0.80
    return im


def ch_gisht(h, w, n):
    """Pishiq g'isht 27x5 sm, keng choklar. Och: rangni nuqta rangi beradi."""
    q, m = 24, 24
    y, x = np.mgrid[0:h, 0:w]
    v, u = (1 - (y + 0.5) / h) * q, (x + 0.5) / w * m
    r = np.floor(v).astype(int)
    sur = np.array([0, .5, .17, .66, .33, .83, .1, .6] * 3)
    uu = u + sur[r % q]
    k = np.floor(uu).astype(int) % m
    ton = rng.random((q, m))[r % q, k]
    im = np.array([0.97, 0.91, 0.83]) * (0.85 + 0.15 * ton)[..., None]
    im[ton > 0.95] *= np.array([1.0, 0.94, 0.88])
    fy, fx = v % 1, uu % 1
    f = np.clip(np.minimum(np.minimum(fy, 1 - fy) / 0.20, np.minimum(fx, 1 - fx) / 0.05), 0, 1)
    im *= (0.80 + 0.20 * f)[..., None]
    im *= (0.90 + 0.18 * fbm(h, w, 12, 4, 33, 3))[..., None]
    return np.clip(im, 0, 1)


def ch_paxsa(h, w, n):
    """Paxsa va somonli loy suvoq: 2 metr balandlikda ikki qatlam, tik yoriqlar."""
    y, x = np.mgrid[0:h, 0:w]
    v, u = 1 - (y + 0.5) / h, (x + 0.5) / w
    a = fbm(h, w, 10, 3, 41, 5)
    im = 0.82 + 0.20 * (a - 0.5)
    im += 0.10 * (fbm(h, w, 96, 6, 51, 2) - 0.5)
    im += 0.16 * (fbm(h, w, 40, 24, 55, 3) - 0.5)
    egri = (shovqin(h, w, 18, 2, 61) - 0.5) * 0.05
    for lv in (0.0, 0.5, 1.0):
        d = np.abs(v + egri - lv)
        im -= 0.13 * np.exp(-(d / 0.016) ** 2)
        im += 0.06 * np.exp(-((v + egri - lv - 0.05) / 0.03) ** 2)
    for lv in (0, 1):
        for k in range(7):  # tik yoriqlar
            c = (k + rng.random() * 0.8) / 7 + (shovqin(h, w, 1, 9, 70 + k + lv * 9) - 0.5) * 0.018
            d = np.abs((u - c + 0.5) % 1 - 0.5) * 4
            uz = np.clip((0.5 * rng.uniform(0.5, 1.0) - np.abs(v - lv * 0.5 - rng.uniform(.1, .4))) * 8, 0, 1)
            im -= 0.085 * np.exp(-(d / 0.008) ** 2) * uz * ((v > lv * 0.5) & (v < lv * 0.5 + 0.5))
    for k in range(420):  # somon
        cx, cy = rng.random() * w, rng.random() * h
        L, t = rng.uniform(8, 26), rng.uniform(-0.7, 0.7)
        xs = (cx + np.linspace(0, L, 24) * np.cos(t)).astype(int) % w
        ys = (cy + np.linspace(0, L, 24) * np.sin(t)).astype(int) % h
        im[ys, xs] += rng.choice([0.10, -0.09])
        im[(ys + 1) % h, xs] += rng.choice([0.08, -0.05])
    return np.clip(im[..., None] * np.array([1.0, 0.955, 0.885]), 0, 1)


def ch_bezak(h, w, n):
    """Raboti Malik: o'yma sopol, o'zaro chirmashgan sakkiz qirrali yulduzlar."""
    x, y, i = koord(h, w, n)
    im = np.full((h, w), 0.68)
    d = yulduz8(x, y)
    xx = (x + 1) % 1 - 0.5
    d2 = yulduz8(xx, y)
    im[(np.hypot(x, y) < 0.13)] = 0.80
    im[tish(x, y, 8, 0.20, 0.10) < 1] = 0.86
    im[np.hypot(x, y) < 0.05] = 0.55
    im[np.abs(xx) + np.abs(y) < 0.13] = 0.82
    for D in (d, d2):
        im[np.abs(D - 0.33) < 0.075] = 0.52
        im[np.abs(D - 0.33) < 0.048] = 0.97
    im[np.abs(y) > 0.43] = 0.55
    im[np.abs(y) > 0.455] = 0.95
    im *= 0.92 + 0.14 * fbm(h, w, 64, 8, 81, 2)
    return np.clip(im[..., None] * np.array([1.0, 0.94, 0.86]), 0, 1)


def ch_toquv(h, w, n):
    """Minora belbog'i: juft g'ishtdan terilgan romb va savat naqshi."""
    g = 16
    x, y, i = koord(h, w, n)
    a, b = np.floor((x + 0.5) * g).astype(int), np.floor((y + 0.5) * g).astype(int)
    p, q = np.abs(a - 8), np.abs(b - 8)
    e = (p + q) % 8
    im = np.where((e == 0) | (e == 1), 0.98, np.where(e == 4, 0.94, 0.72))
    ton = rng.random((g, g * n))[b, a + i * g]
    im = im * (0.90 + 0.15 * ton)
    fx, fy = ((x + 0.5) * g) % 1, ((y + 0.5) * g) % 1
    im = np.where((fy < 0.2) | (fx < 0.12), im * 0.78, im)
    return np.clip(im[..., None] * np.array([1.0, 0.945, 0.87]), 0, 1)


def ch_eshik(h, w, n):
    """O'yma yog'och eshik tavaqasi, ikki xil."""
    x, y, i = koord(h, w, n)
    v = y + 0.5
    im = np.empty((h, w, 3))
    tola = fbm(h, w, 128, 3, 91, 3)
    yog = rgb("7a4f2c")
    im[:] = yog
    chet = np.minimum(0.5 - np.abs(x), 0.5 - np.abs(y))
    im[chet < 0.075] = rgb("8d6038")
    qoy(im, np.abs(chet - 0.08) < 0.010, rgb("3a2212"))
    # uchta bo'lak: past, katta o'rta, yuqori
    for a0, b0 in ((0.10, 0.27), (0.31, 0.72), (0.76, 0.91)):
        c = (a0 + b0) / 2
        hy, hx = (b0 - a0) / 2, 0.37
        dd = np.minimum(hx - np.abs(x), hy - np.abs(v - c))
        qoy(im, dd > 0, rgb("5f3b1f"))
        qoy(im, (dd > 0) & (dd < 0.014), rgb("2f1b0e"))
        ich = dd > 0.03
        X, Y = x, (v - c)
        s = 0.12
        dx, dy = (X / s + 0.5) % 1 - 0.5, (Y / s + 0.5) % 1 - 0.5
        A = np.abs(yulduz8(dx, dy) - 0.30) < 0.055
        B = np.hypot(dx, dy) < 0.13
        juft = i % 2 == 0
        C = (np.abs(np.sin((X + Y) * 34)) < 0.28) | (np.abs(np.sin((X - Y) * 34)) < 0.28)
        qoy(im, ich & juft & (A | B), rgb("a8794a"))
        qoy(im, ich & ~juft & C, rgb("a8794a"))
    for px, py in ((-0.38, 0.29), (0.38, 0.29), (-0.38, 0.74), (0.38, 0.74), (0.0, 0.29), (0.0, 0.74)):
        r = np.hypot(x - px, v - py)
        qoy(im, r < 0.022, rgb("c9a35a"))
    r = np.hypot(x - 0.36, v - 0.52)
    qoy(im, np.abs(r - 0.045) < 0.014, rgb("d0a85a"))
    qoy(im, np.abs(x) > 0.488, rgb("22140a"))
    im *= (0.78 + 0.42 * tola)[..., None]
    return np.clip(im, 0, 1)


def ch_ikat(h, w, n):
    """Abr (ikat): tuk chetli tomchilar, qirmizi, sariq, oq, nil."""
    x, y, i = koord(h, w, n)
    y2, x2 = np.mgrid[0:h, 0:w]
    tuk = (rng.random((1, w // 6 + 1)).repeat(6, 1)[:, :w] - 0.5) * 0.12
    Y = y + tuk
    im = np.empty((h, w, 3))
    im[:] = rgb("a8322c")
    im[(i % 2) == 1] = rgb("b98a3c")
    d = (np.abs(x) / 0.40) ** 1.5 + (np.abs(Y) / 0.52) ** 1.7
    im[d < 1] = rgb("ead9b4")
    im[d < 0.74] = rgb("27406f")
    im[(d < 0.74) & (i % 2 == 1)] = rgb("8f2a2a")
    im[d < 0.40] = rgb("d9a63e")
    im[(d < 0.40) & (i % 2 == 1)] = rgb("2f7d78")
    im[d < 0.14] = rgb("a22a2a")
    im[np.abs(np.abs(x) - 0.475) < 0.02] = rgb("ead9b4")
    im *= (0.88 + 0.2 * rng.random((1, w // 3 + 1)).repeat(3, 1)[:, :w])[..., None]
    return np.clip(im, 0, 1)


def ch_kigiz(h, w, n):
    """O'tov bog'ichi va gilam: turkman guli, qizg'ish jigarrang zamin."""
    x, y, i = koord(h, w, n)
    g = 20
    X, Y = (np.floor((x + .5) * g) + .5) / g - .5, (np.floor((y + .5) * g) + .5) / g - .5
    im = np.empty((h, w, 3))
    im[:] = rgb("8c2b22")
    e = np.abs(X) * 1.0 + np.abs(Y) * 1.25
    qoy(im, e < 0.46, rgb("e6d6b2"))
    qoy(im, e < 0.40, rgb("2a2430"))
    qoy(im, e < 0.31, rgb("a93a28"))
    qoy(im, e < 0.20, rgb("e6d6b2"))
    qoy(im, e < 0.12, rgb("26406a"))
    k = ((np.abs(X) > 0.38) & (np.abs(Y) > 0.12) & (np.abs(Y) < 0.30))
    qoy(im, k, rgb("d08a38"))
    qoy(im, np.abs(y) > 0.40, rgb("2a2430"))
    qoy(im, np.abs(y) > 0.43, rgb("e6d6b2"))
    qoy(im, np.abs(y) > 0.47, rgb("7b241d"))
    im *= (0.86 + 0.22 * rng.random((h // 4 + 1, w // 4 + 1)).repeat(4, 0).repeat(4, 1)[:h, :w])[..., None]
    return np.clip(im, 0, 1)


def main():
    chiq = sys.argv[1]
    varaq = np.zeros((H, W, 3))
    jadval, y0 = {}, 0
    for nom, h, n in YOL:
        ich = h - 2 * PAD
        im = np.clip(globals()["ch_" + nom](ich * K, W * K, n), 0, 1)
        lin = im ** 2.2
        lin = lin.reshape(ich, K, W, K, 3).mean((1, 3))
        ort = lin.mean((0, 1))
        im = lin ** (1 / 2.2)
        takror = nom in ("yulduz", "girih", "bannoi", "gisht", "paxsa")
        tepa, past = (im[-PAD:], im[:PAD]) if takror else (im[:1].repeat(PAD, 0), im[-1:].repeat(PAD, 0))
        varaq[y0:y0 + h] = np.concatenate([tepa, im, past])
        jadval[nom] = {"v0": (y0 + h - PAD) / H, "v1": (y0 + PAD) / H, "katak": n, "ort": [round(float(c), 4) for c in ort]}
        y0 += h
    assert y0 == H, y0
    Image.fromarray((varaq * 255 + 0.5).astype("uint8")).save(chiq, optimize=True)
    json.dump(jadval, open(chiq.replace(".png", ".json"), "w"), indent=1)
    print(jadval)


main()
