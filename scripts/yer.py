"""Cho'l relyefini oldindan hisoblab, game/data/yer.bin ga yozadi (telefon buni o'zi hisoblamaydi).

  python3 scripts/yer.py             map.json o'zgarsa, qayta ishga tushir (numpy va scipy kerak)
  python3 scripts/yer.py --tekshir   yer.bin xaritaga mosmi (kutubxona kerak emas)
  python3 scripts/yer.py --rasm a.png   yuqoridan ko'rinishi

Fayl: "YER1", xarita izi (8 bayt), son: x0, y0, qadam, eni, bo'yi (5 ta int32), keyin zlib:
balandlik (float16, metr) va belgilar (4 bayt: yo'l, ko'kat, daryo bo'yi, tepalik toni).
Qator janubdan shimolga, ustun g'arbdan sharqqa.
"""
import hashlib
import json
import os
import struct
import sys
import zlib

ILDIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "data")
FAYL = os.path.join(ILDIZ, "yer.bin")
QADAM = 4  # metr
CHEKKA = 400  # xarita chegarasidan tashqarida ham ko'rinadigan yer
SHAMOL = (0.80, -0.60)  # tepaliklar shu tomonga suriladi
BALAND = {"qizilqum": 12.0, "qalalar": 7.0, "qarnob": 6.0, "zarafshon": 1.3, "xorazm": 1.0, "mirzachol": 2.6, "chotqol": 5.0, "vodiy": 1.2}
KOKAT = {"qizilqum": 0.0, "qalalar": 0.0, "qarnob": 0.12, "zarafshon": 0.6, "xorazm": 0.6, "mirzachol": 0.16, "chotqol": 0.42, "vodiy": 0.66}
DARYO = {"zarafshon": 11.0, "amudaryo": 24.0, "sirdaryo": 21.0}  # yarim eni
# Tog' tizmalari: balandligi (metr), yarim eni, nuqtalari. Yo'l kesib o'tgan joyda o'zi dovon bo'lib qoladi
TOG = [
    (46, 95, [(1950, 1080), (2130, 800), (2290, 520), (2345, 432)]),  # Nurota etagi, darvozagacha
    (46, 95, [(2356, 368), (2420, 250), (2520, 130), (2640, -20)]),  # Molguzar, darvozadan keyin
    (60, 150, [(2640, -20), (2900, -90), (3300, -120), (3800, -90), (4300, -160), (4700, -260)]),  # Turkiston tizmasi
    (52, 130, [(3560, 900), (3800, 960), (3990, 905), (4180, 960), (4420, 900), (4700, 980)]),  # Qurama, Qamchiq shu yerda
    (70, 170, [(3720, 2050), (3950, 1830), (4180, 1660), (4420, 1560), (4750, 1500)]),  # Chotqol
    (62, 150, [(2760, -760), (3100, -840), (3700, -880), (4300, -900), (4750, -940)]),  # Zarafshon tizmasi
    (30, 90, [(3900, 1640), (4040, 1720), (4150, 1660)]),  # Konsoy
]
VERSIYA = 2  # relyef formulasi o'zgarsa, oshir


def iz(xarita):
    kerak = {k: xarita[k] for k in ("edge", "places", "roads", "rivers", "zones", "fords")}
    matn = json.dumps([VERSIYA, kerak], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(matn.encode()).digest()[:8]


def hisobla(m):
    import numpy as np
    from scipy.ndimage import gaussian_filter

    x0, y0 = m["edge"][0] - CHEKKA, m["edge"][1] - CHEKKA
    eni = (m["edge"][2] + CHEKKA - x0) // QADAM + 1
    boyi = (m["edge"][3] + CHEKKA - y0) // QADAM + 1
    X, Y = np.meshgrid(x0 + np.arange(eni) * QADAM, y0 + np.arange(boyi) * QADAM)
    X, Y = X.astype(float), Y.astype(float)

    def shovqin(olcham, urug, a=X, b=Y):
        """Silliq shovqin, -1..1 atrofida (Perlin)."""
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

    def silliq(a, b, t):
        t = np.clip((t - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    # Yo'l va daryo xaritada to'g'ri chiziq. Ko'zga tabiiy ko'rinishi uchun ozgina egiladi.
    EX, EY = X + 9 * shovqin(130, 1), Y + 9 * shovqin(130, 2)

    def uzoqlik(chiziq):
        d = np.full(X.shape, 1e9)
        for (ax, ay), (bx, by) in zip(chiziq, chiziq[1:]):
            k = (bx - ax) ** 2 + (by - ay) ** 2
            t = np.clip(((EX - ax) * (bx - ax) + (EY - ay) * (by - ay)) / k, 0, 1)
            d = np.minimum(d, np.hypot(EX - ax - t * (bx - ax), EY - ay - t * (by - ay)))
        return d

    joy = {k: v["at"] for k, v in m["places"].items()}
    yol = np.full(X.shape, 1e9)
    for r in m["roads"].values():
        yol = np.minimum(yol, uzoqlik([joy[p] if isinstance(p, str) else p for p in r["via"]]))

    def uzaytir(chiziq):
        """Xarita chetiga yaqin tugagan daryo ko'rinmas joygacha davom etadi."""
        v = [np.array(p, float) for p in chiziq]
        for uch, oldingi, joyi in ((v[0], v[1], 0), (v[-1], v[-2], len(v) + 1)):
            e = m["edge"]
            if min(uch[0] - e[0], uch[1] - e[1], e[2] - uch[0], e[3] - uch[1]) < 250:
                yon = (uch - oldingi) / np.linalg.norm(uch - oldingi)
                v.insert(joyi, uch + yon * 900)
        return [tuple(p) for p in v]

    suv = {k: uzoqlik(uzaytir(v)) - DARYO[k] for k, v in m["rivers"].items()}  # qirg'oqgacha
    qirgoq = np.minimum.reduce(list(suv.values()))

    # Hududlar (Land.zone bilan bir xil qoida, chegarasi yumshatilgan)
    amu = np.array(m["rivers"]["amudaryo"], float)
    garb = X < np.interp(Y, amu[:, 1], amu[:, 0])
    ZX, ZY = X + 70 * shovqin(300, 50), Y + 70 * shovqin(300, 51)  # chegara chizg'ichdek to'g'ri bo'lmasin
    hudud = np.select([(ZX > 3250) & (ZY > 780), ZX > 3250, ZX > 2150, (ZX <= -1000) & (ZY > 1500), garb, ZX <= 0, ZY > 300],
                      ["chotqol", "vodiy", "mirzachol", "qalalar", "xorazm", "qizilqum", "zarafshon"], "qarnob")
    baland, kokat = np.zeros(X.shape), np.zeros(X.shape)
    for h in BALAND:
        ulush = gaussian_filter((hudud == h).astype(float), 60 / QADAM)
        baland += ulush * BALAND[h]
        kokat += ulush * KOKAT[h]

    # Tepaliklar: shamol tomoni yotiq, orqasi tik, cho'qqisi uzilib-uzilib turadi
    def tepalik(uzunlik, urug):
        yur = X * SHAMOL[0] + Y * SHAMOL[1] + uzunlik * 0.9 * shovqin(uzunlik * 2.6, urug)
        t = (yur / uzunlik) % 1.0
        shakl = np.where(t < 0.68, silliq(0, 0.68, t), 1 - silliq(0.68, 1.0, t))
        return shakl * (0.35 + 0.65 * silliq(-0.45, 0.45, shovqin(uzunlik * 1.9, urug + 1)))

    qum = tepalik(96, 10) + 0.28 * tepalik(41, 20)
    tekis = silliq(12, 48, yol)  # yo'l ustida 0
    for p in m["places"].values():
        r = 190 if "sh" in p["type"] else (30 if "s" in p["type"] else 80 if "f" in p["type"] else 58)  # binolar tekis yerda tursin
        tekis = np.minimum(tekis, silliq(r, r + 60, np.hypot(X - p["at"][0], Y - p["at"][1])))
    kenglik = 5.0 + 4.0 * shovqin(620, 30) + 0.5 * shovqin(90, 31)
    h = np.maximum(kenglik, 1.0) * (0.12 + 0.88 * silliq(10, 260, qirgoq)) + 0.35
    h += qum * baland * (0.06 + 0.94 * tekis) * silliq(8, 90, qirgoq)
    # Tog'lar: tizma chizig'idan pastga qarab yumshaydi, yelkasi jo'yak-jo'yak
    togi = np.zeros(X.shape)
    for baland_, yarim, nuqta in TOG:
        d = uzoqlik(nuqta) * (1 + 0.35 * shovqin(210, 70) + 0.18 * shovqin(64, 71))
        shakl = np.exp(-(np.maximum(d, 0) / yarim) ** 2 * 1.4)
        jyak = 1 - np.abs(shovqin(150, 72)) * 0.55 - np.abs(shovqin(52, 73)) * 0.22
        togi = np.maximum(togi, baland_ * shakl * np.clip(jyak, 0.25, 1))
    dara = silliq(9, 62, yol)  # yo'l tog' orasidan tekis o'tadi
    for p in m["places"].values():
        r = 170 if "sh" in p["type"] else 64
        dara = np.minimum(dara, silliq(r, r + 80, np.hypot(X - p["at"][0], Y - p["at"][1])))
    togi *= dara * silliq(6, 120, qirgoq)
    dovon = np.exp(-(yol / 200.0) ** 2) * gaussian_filter(np.maximum(togi, 0), 30) * 0.35  # dovon tepaga chiqib tushadi
    h += togi + dovon * silliq(20, 160, qirgoq)
    h = h * silliq(-2, 14, qirgoq) - 3.0 * (1 - silliq(-9, 5, qirgoq))  # o'zan
    for x, y, r in m.get("fords", []):  # sayoz kechuv: tizzagacha suv, tubi shag'al
        yaqin = 1 - silliq(r, r + 18, np.hypot(X - x, Y - y))
        h = h * (1 - yaqin) + np.maximum(h, -1.22) * yaqin

    ton = gaussian_filter(h, 10) - h  # chuqurlik musbat, cho'qqi manfiy
    kokat = kokat * (1 - 0.75 * silliq(14, 40, togi))  # tepasi tosh
    kokat = np.maximum(kokat, 0.95 * (1 - silliq(15, 130, qirgoq)))
    kokat = np.clip(kokat + 0.30 * shovqin(70, 40) * np.clip(kokat * 8, 0, 1), kokat * 0.6, 1)
    # Shahar, rabot va ovulda yer bosilgan: buta o'smaydi, qum to'lqini yo'q
    bosilgan = np.zeros(X.shape)
    for p in m["places"].values():
        tur = p["type"]
        ich, chet, kuch = (92, 132, 0.62) if "sh" in tur else (22, 40, 0.5) if set(tur) & {"r", "o", "q"} else (0, 1, 0)
        bosilgan = np.maximum(bosilgan, kuch * (1 - silliq(ich, chet, np.hypot(EX - p["at"][0], EY - p["at"][1]))))
    belgi = np.stack([
        np.maximum(np.exp(-(yol / 5.0) ** 2), bosilgan) * silliq(0, 8, qirgoq),
        kokat,
        1 - silliq(0, 14, qirgoq),
        np.clip(0.5 - ton / 7.0, 0, 1),
    ], axis=-1)
    # Yaxlitlash ko'zga ko'rinmaydi, lekin fayl ikki baravar kichrayadi
    return x0, y0, (np.round(h * 32) / 32).astype("<f2"), (np.round(belgi * 31) * 255 / 31).astype("u1")


def main():
    m = json.load(open(os.path.join(ILDIZ, "map.json"), encoding="utf-8"))
    if "--tekshir" in sys.argv:
        bosh = open(FAYL, "rb").read(12) if os.path.exists(FAYL) else b""
        if bosh != b"YER1" + iz(m):
            sys.exit("XATO: yer.bin eskirgan, `python3 scripts/yer.py` ni ishga tushir")
        print("NATIJA: relyef xaritaga mos")
        return
    x0, y0, h, belgi = hisobla(m)
    boyi, eni = h.shape
    with open(FAYL, "wb") as f:
        f.write(b"YER1" + iz(m) + struct.pack("<5i", x0, y0, QADAM, eni, boyi))
        f.write(zlib.compress(h.tobytes() + belgi.tobytes(), 9))
    print('endi: python3 manba/tabiat/relyef.py va tools/joylar.gd')
    print(f"yer.bin: {eni}x{boyi}, balandlik {h.min():.1f}..{h.max():.1f} m, {os.path.getsize(FAYL) // 1024} KB")
    if "--rasm" in sys.argv:
        rasm(h.astype(float), belgi / 255.0, sys.argv[-1])


def rasm(h, b, fayl):
    import numpy as np
    from PIL import Image

    gy, gx = np.gradient(h, QADAM)
    nur = np.clip((1 - 1.6 * gx + 1.2 * gy) / 1.7, 0.2, 1.3)[..., None]
    c = np.array([214, 166, 110.0]) * (1 - b[..., 1:2]) + np.array([140, 140, 74.0]) * b[..., 1:2]
    c = c * nur * (1 - b[..., 0:1]) + np.array([240, 214, 170.0]) * b[..., 0:1]
    c = np.where(h[..., None] < -1.0, np.array([70, 120, 130.0]), c)
    Image.fromarray(np.clip(c, 0, 255).astype("u1")[::-1]).save(fayl)


main()
